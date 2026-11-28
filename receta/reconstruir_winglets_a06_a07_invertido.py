import adsk.core, adsk.fusion, math, os

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    XC = 38.38
    X0_WL, Y0_WL, R_WL = -561.6, 219.07, 44.7
    A_WL = (X0_WL, Y0_WL + R_WL, 0.0)
    K45 = math.sqrt(0.5)
    n45 = (K45, -K45, 0.0)   # normal plano de corte 45 deg hacia raiz (+t dentro de A06, -t dentro de A07)
    d45 = (K45,  K45, 0.0)   # vector espesor hacia extrados (+w)
    TE_THK   = 1.15
    BLEND_DZ = 14.0
    RAJA     = 0.08
    LIG      = 0.85

    # Parametros del machihembrado invertido (A06 = HEMBRA arriba, A07 = MACHO abajo en cama!)
    T_PIN_7  = 3.00   # macho de A07 entra 3.00 mm dentro de A06 (t = +3.00 -> +0.15)
    T_FLARE0 = 0.15   # inicio de la rampa de expansion (t=+0.15 -> -0.30, en t=0 inset=0.44 > 0.42 pared A06!)
    T_RAMP_7 = -0.30  # fin de la rampa en piel exterior exacta de M_full (solo 0.30 mm micro-bisel!)
    INSET_M  = 0.65   # 0.42 mm pared de A06 + 0.23 mm holgura limpia de pegamento
    T_HEMBRA = 3.60   # costillas de A06 se retiran limpiamente a 45 deg en t = +3.60 mm (0.60 mm margen)
    Z_TE_LAP = 204.0  # frontera exacta complementaria Z + t = 204.0 para solape TE 100% a ras (0 hueco!)

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=170.0, y1=320.0, z0=150.0, z1=360.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def semi(pt, nrm, sz=500.0):
        n = unit(nrm)
        ref = (0,0,1) if abs(n[2]) < 0.9 else (1,0,0)
        u = unit((n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0]))
        c = (pt[0]+n[0]*sz/2.0, pt[1]+n[1]*sz/2.0, pt[2]+n[2]*sz/2.0)
        return obox(c, n, u, sz, sz, sz)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx/10.0, dy/10.0, dz/10.0)
        tm.transform(b, m); return b
    def pt_cut(w, z, t=0.0):
        return (A_WL[0] + d45[0]*w + n45[0]*t, A_WL[1] + d45[1]*w + n45[1]*t, z)
    def bop(a, b, op, tag=""):
        ok = tm.booleanOperation(a, b, op)
        if not ok:
            raise RuntimeError(f"Boolean {op} FAILED at '{tag}'")
        return a

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    def section_profile_at_dz(body, origin_pt, normal_v, u_thick_v, dz_list):
        pl = adsk.core.Plane.create(P(*origin_pt), V(*unit(normal_v)))
        sc = tm.planeIntersection(body, pl)
        z_te = sc.boundingBox.minPoint.z * 10.0
        u = unit(u_thick_v)
        segs = []
        for ed in sc.edges:
            ev = ed.evaluator
            ok, t0, t1 = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0, t1, 0.001)
            for k in range(len(ps) - 1):
                p0, p1 = ps[k], ps[k+1]
                w0 = (p0.x*10 - origin_pt[0])*u[0] + (p0.y*10 - origin_pt[1])*u[1]
                w1 = (p1.x*10 - origin_pt[0])*u[0] + (p1.y*10 - origin_pt[1])*u[1]
                segs.append((p0.z*10, w0, p1.z*10, w1))
        out = {}
        for dz in dz_list:
            zq = z_te + dz
            ws = []
            for za, wa, zb, wb in segs:
                if (za <= zq and zb >= zq) or (zb <= zq and za >= zq):
                    if abs(zb - za) > 1e-7:
                        ws.append(wa + (zq - za) / (zb - za) * (wb - wa))
            out[dz] = (min(ws), max(ws)) if len(ws) >= 2 else None
        return z_te, out

    occ_top  = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a  = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b  = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_a06  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0]
    occ_a07  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A07.')][0]
    occ_ap03 = [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP03.')][0]

    occ_wl = [o for o in root.occurrences if o.component.name == 'Winglet izq v2'][0]
    M_wl = tm.copy(occ_wl.component.bRepBodies.itemByName('Winglet izq v2 macizo'))
    punta_lisa = tm.copy(occ_wl.component.bRepBodies.itemByName('Winglet izq v2 mitad punta'))

    # Medir eje exacto de C02 del A06 DER actual
    b_der_curr = [b for b in occ_a06.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    cyl_face = [f for f in b_der_curr.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType][0]
    cone_face = [f for f in b_der_curr.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.ConeSurfaceType][0]
    cg = cyl_face.geometry
    ax_c = (cg.axis.x, cg.axis.y, cg.axis.z)
    if ax_c[0] < 0: ax_c = (-ax_c[0], -ax_c[1], -ax_c[2])
    oc = (cg.origin.x*10.0, cg.origin.y*10.0, cg.origin.z*10.0)
    r_c = cg.radius * 10.0
    x_bed = X0_WL
    c02_zb_cyl = x_bed - cyl_face.boundingBox.minPoint.x * 10.0
    c02_zb_apex = x_bed - cone_face.boundingBox.minPoint.x * 10.0
    def pt_on_cyl_axis(x_t):
        t = (x_t - oc[0]) / ax_c[0]
        return (x_t, oc[1] + t*ax_c[1], oc[2] + t*ax_c[2])
    kng = cone_face.geometry
    kax = (kng.axis.x, kng.axis.y, kng.axis.z)
    if kax[0] > 0: kax = (-kax[0], -kax[1], -kax[2])
    koc = (kng.origin.x*10.0, kng.origin.y*10.0, kng.origin.z*10.0)
    def pt_on_cone_axis(x_t):
        t = (x_t - koc[0]) / kax[0]
        return (x_t, koc[1] + t*kax[1], koc[2] + t*kax[2])
    c02_top = pt_on_cyl_axis(x_bed - c02_zb_cyl)
    c02_bot = pt_on_cyl_axis(x_bed)
    zw_c02 = c02_top[2]

    # =========================================================================
    # 1. CUNA TE 1.15 mm EN A06 (enrase con A05 en th=0, desvanecida dentro de M_wl antes de t=+3.5 mm!)
    # =========================================================================
    print("1. Construyendo cuna TE 1.15 mm y solido exterior limpio de A06 (HEMBRA arriba en t=0)...")
    thetas = [0.5, 7.0, 14.0, 21.0, 28.0, 34.0, 39.0]
    st_wl = []
    for th_deg in thetas:
        th = math.radians(th_deg)
        n_th = (math.cos(th), -math.sin(th), 0.0)
        u_th = (math.sin(th),  math.cos(th), 0.0)
        z_te, d = section_profile_at_dz(M_wl, A_WL, n_th, u_th, (0.15, BLEND_DZ))
        w0b, w0t = d[0.15]
        w1b, w1t = d[BLEND_DZ]
        wm0 = (w0b + w0t) / 2.0
        cur_thk = w0t - w0b
        if th_deg <= 28.0:
            tgt_thk = max(TE_THK, cur_thk)
            z_off = 0.0
        else:
            f_tr = (th_deg - 28.0) / 11.0
            # Desvanecer suavemente HACIA DENTRO de M_wl antes de th=39 deg (t ~ +4.5 mm) -> 0 escalon en la union A06-A07!
            tgt_thk = max(TE_THK, cur_thk) * (1.0 - f_tr) + max(cur_thk - 0.25, 0.55) * f_tr
            z_off = 0.35 * f_tr
        st_wl.append((th_deg, z_te + z_off, wm0 - tgt_thk/2.0, wm0 + tgt_thk/2.0, w1b + 0.06, w1t - 0.06))

    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))
    st_wl_all = [extrap(st_wl[0], st_wl[1], -2.0)] + st_wl + [extrap(st_wl[-2], st_wl[-1], 40.5)]

    for o in list(root.occurrences):
        if o.component.name in ('TEMP_INV_TE', 'TEMP_INV_MACHO7'): o.deleteMe()
    tmp_te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_te.component.name = 'TEMP_INV_TE'
    tcte = tmp_te.component
    loft_te = tcte.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for (th_deg, z_te, w0b, w0t, w1b, w1t) in st_wl_all:
        th = math.radians(th_deg)
        u_th = (math.sin(th), math.cos(th), 0.0)
        def p3(w, z): return P(A_WL[0] + u_th[0]*w, A_WL[1] + u_th[1]*w, z)
        sk3 = tcte.sketches.add(tcte.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(p3(w0b, z_te))
        sp2 = sk3.sketchPoints.add(p3(w0t, z_te))
        sp3 = sk3.sketchPoints.add(p3(w1t, z_te + BLEND_DZ))
        pi = tcte.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tcte.constructionPlanes.add(pi)
        sk = tcte.sketches.add(pl)
        pts3 = [p3(w0b, z_te), p3(w0t, z_te), p3(w1t, z_te + BLEND_DZ), p3(w1b, z_te + BLEND_DZ)]
        pts2 = [sk.modelToSketchSpace(q) for q in pts3]
        for i in range(4):
            sk.sketchCurves.sketchLines.addByTwoPoints(pts2[i], pts2[(i+1)%4])
        loft_te.loftSections.add(sk.profiles.item(0))
    tcte.features.loftFeatures.add(loft_te)
    cuna_te = tm.copy(tcte.bRepBodies.item(0))
    tmp_te.deleteMe()

    M_full = tm.copy(M_wl)
    cuna_clip = tm.copy(cuna_te)
    bop(cuna_clip, box(-650.0, X0_WL), INTER, "cuna_x")
    bop(cuna_clip, semi(pt_cut(0.0, 250.0, T_PIN_7 + 0.50), (-n45[0], -n45[1], 0.0)), DIFF, "cuna_t35")
    bop(M_full, tm.copy(cuna_clip), UNION, "M_full_cuna")

    # =========================================================================
    # 2. CONSTRUIR A06 (HEMBRA ARRIBA EN t=0.00 mm, CERO ESCALON DE 80 DEG!)
    #    - En la zona de borde de fuga fino (Z <= Z_TE_LAP=202 mm), A06 cede 3.15 mm a la lamina TE de A07
    #      con transicion suave a 45 deg en Z=202..205 mm -> 0 voladizo y 0 hueco en el TE!
    # =========================================================================
    a06_macizo = tm.copy(M_full)
    bop(a06_macizo, box(-650.0, X0_WL), INTER, "a06_x_raiz")
    bop(a06_macizo, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF, "a06_t0")

    # Recorte complementario exacto del solape TE en A06:
    #   Quita la region (t <= +3.06) Y (Z + t <= Z_TE_LAP + 0.06) -> encaja exacto con te_wedge_a07 (0.06 mm holgura)!
    te_lap_cut = semi(pt_cut(0.0, 250.0, T_PIN_7 + 0.06), (-n45[0], -n45[1], 0.0))  # t <= +3.06
    bop(te_lap_cut, semi(pt_cut(0.0, Z_TE_LAP + 0.06, 0.00), (K45, -K45, 1.0)), DIFF, "te_lap_bevel")
    bop(a06_macizo, te_lap_cut, DIFF, "a06_te_lap_cut")

    # Recortar unicamente la arista ultra-fina de papel superior donde dY < 0.48 mm (casi 0 recorte en LE!)
    x_min_raw = a06_macizo.boundingBox.minPoint.x * 10.0
    x_top_clean = x_min_raw
    x_probe = x_min_raw + 0.02
    while x_probe < x_bed - 25.0:
        try:
            sc = tm.planeIntersection(a06_macizo, adsk.core.Plane.create(P(x_probe, 0, 0), V(1, 0, 0)))
            sbb = sc.boundingBox
            if sc.wires.count == 1 and (sbb.maxPoint.y - sbb.minPoint.y) * 10.0 >= 0.48:
                x_top_clean = x_probe
                break
        except Exception:
            pass
        x_probe += 0.06
    bop(a06_macizo, box(x_top_clean, x_bed), INTER, "a06_clip_top")
    print(f"   a06_macizo (hembra limpia) listo: X=[{a06_macizo.boundingBox.minPoint.x*10:.2f}, {x_bed:.2f}] (recorte LE={x_top_clean-x_min_raw:.2f}mm), vol={a06_macizo.volume:.3f} cm3")

    # =========================================================================
    # 3. COSTILLADO DE A06 (9 COSTILLAS PIEL A PIEL DESDE CAPA 1, RETIRADA 45 DEG EN t=+3.60 mm!)
    # =========================================================================
    print(f"2. Cortando 9 costillas piel a piel en A06 (hembra lisa t=0..+{T_HEMBRA:.1f} mm)...")
    def make_rib_a06(zw_r):
        band = tm.copy(a06_macizo)
        bop(band, box(x_top_clean - 0.5, x_bed + 0.5, 195.0, 260.0, zw_r - 1.2, zw_r + 1.2), INTER, f"band_{zw_r}")
        if band.volume < 1e-6: return None
        bed_pad = mv(tm.copy(band), 1.5, 0.0, 0.0)
        bop(bed_pad, box(x_bed - 0.05, x_bed + 2.0, 195.0, 260.0, zw_r - 1.5, zw_r + 1.5), INTER, f"bpad_{zw_r}")
        band_ext = tm.copy(band)
        if bed_pad.volume > 1e-6: bop(band_ext, bed_pad, UNION, f"bext_{zw_r}")
        core = tm.copy(band_ext)
        shifts = [
            ( 0.0,      -LIG,      0.0),
            ( LIG,       0.0,      0.0),
            ( K45*LIG,  -K45*LIG,  0.0),
            (-K45*LIG,  -K45*LIG,  0.0),
        ]
        if zw_r < 235.0: shifts.append((0.0, 0.0,  LIG))
        if zw_r > 302.0: shifts.append((0.0, 0.0, -LIG))
        for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
            bop(core, mv(tm.copy(band_ext), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"core_{zw_r}_{idx_s}")
            if core.volume < 1e-6: return None
        # Recortar a lamina RAJA=0.08 mm y retirar a 45 deg exactos en t = +T_HEMBRA (+3.60 mm)!
        bop(core, box(x_top_clean, x_bed + 0.2, 195.0, 260.0, zw_r - RAJA/2.0, zw_r + RAJA/2.0), INTER, f"sl_{zw_r}")
        bop(core, semi(pt_cut(0.0, 250.0, T_HEMBRA), (-n45[0], -n45[1], 0.0)), DIFF, f"hembra_{zw_r}")
        if core.volume < 1e-6: return None
        rib = tm.copy(core)
        for dy_o in (-0.4, -0.9, -1.8, -3.6):
            bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"open_{zw_r}_{dy_o}")
        # Asegurar que la apertura -Y no invade la zona de hembra t < T_HEMBRA!
        bop(rib, semi(pt_cut(0.0, 250.0, T_HEMBRA), (-n45[0], -n45[1], 0.0)), DIFF, f"hembra2_{zw_r}")
        return rib

    a06_der = tm.copy(a06_macizo)
    for zw_r in (211.0, 238.0, 267.0, 283.0, 314.0, 326.0):
        sl = make_rib_a06(zw_r)
        if sl and sl.volume > 1e-6:
            bop(a06_der, sl, DIFF, f"rib6_{zw_r}")

    # Taladro C02 + costilla completa piel a piel desde Capa 1 hasta t=+3.60
    p_cyl_top = pt_on_cyl_axis(x_bed - c02_zb_cyl - 1.0)
    p_cyl_bot = pt_on_cyl_axis(x_bed + 1.0)
    c02_cyl = tm.createCylinderOrCone(P(*p_cyl_bot), r_c/10.0, P(*p_cyl_top), r_c/10.0)
    bop(c02_cyl, box(x_bed - c02_zb_cyl, x_bed + 2.0, 210.0, 235.0, 215.0, 240.0), INTER, "c02_cyl_clip")
    p_kn_base = pt_on_cone_axis(x_bed - c02_zb_cyl)
    p_kn_apex = pt_on_cone_axis(x_bed - c02_zb_apex)
    c02_cone = tm.createCylinderOrCone(P(*p_kn_base), r_c/10.0, P(*p_kn_apex), 0.01/10.0)
    c02_bore = tm.copy(c02_cyl)
    bop(c02_bore, c02_cone, UNION, "c02_bore_union")
    bop(a06_der, tm.copy(c02_bore), DIFF, "diff_c02_bore")

    band_c02 = tm.copy(a06_macizo)
    bop(band_c02, box(x_bed - c02_zb_cyl - 1.0, x_bed + 0.5, 195.0, 250.0, 224.0, 229.5), INTER, "band_c02")
    pad_c02 = mv(tm.copy(band_c02), 1.5, 0.0, 0.0)
    bop(pad_c02, box(x_bed - 0.05, x_bed + 2.0, 195.0, 250.0, 224.0, 229.5), INTER, "pad_c02")
    bext_c02 = tm.copy(band_c02)
    if pad_c02.volume > 1e-6: bop(bext_c02, pad_c02, UNION, "bext_c02")
    top_c02 = tm.copy(bext_c02)
    for idx_s, (dx, dy, dz) in enumerate(((0.0, -LIG, 0.0), (-K45*LIG, -K45*LIG, 0.0)), 1):
        bop(top_c02, mv(tm.copy(bext_c02), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"top_c02_{idx_s}")
    top_c02_open = tm.copy(top_c02)
    for dy_o in (-0.8, -2.0, -4.5):
        bop(top_c02_open, mv(tm.copy(top_c02), 0.0, dy_o, 0.0), UNION, f"top_c02_o_{dy_o}")

    dir_c = unit((ax_c[0], 0.0, ax_c[2]))
    n_slit_c = (-dir_c[2], 0.0, dir_c[0])
    c_slit_c = ((c02_bot[0] + c02_top[0])/2.0, c02_top[1], (c02_bot[2] + c02_top[2])/2.0)
    slit_c02_cyl = obox(c_slit_c, n_slit_c, (0.0, 1.0, 0.0), RAJA, 20.0, 12.0)
    bop(slit_c02_cyl, top_c02_open, INTER, "slit_c02_top")
    bop(slit_c02_cyl, box(x_bed - c02_zb_cyl - 0.02, x_bed + 1.0, 205.0, 240.0, 223.5, 229.5), INTER, "slit_c02_x")
    bop(a06_der, slit_c02_cyl, DIFF, "diff_slit_c02")

    rib_c02_up = make_rib_a06(zw_c02)
    bop(rib_c02_up, box(x_top_clean, x_bed - c02_zb_cyl + 0.05, 195.0, 260.0, zw_c02 - 1.0, zw_c02 + 1.0), INTER, "rib_c02_x")
    bop(a06_der, rib_c02_up, DIFF, "diff_rib_c02_up")

    # Dos cajeras AP03 + costillas completas piel a piel desde Capa 1 hasta t=+3.60
    WL_W, WL_H, WL_D = 10.30, 2.60, 8.30
    for tag, zw_c, y_c in (("AP03_rear", 252.00, 220.47), ("AP03_front", 300.00, 219.30)):
        pock = box(x_bed - (WL_D + WL_W/2.0 + 0.2), x_bed + 1.0, y_c - WL_H/2.0, y_c + WL_H/2.0, zw_c - WL_W/2.0, zw_c + WL_W/2.0)
        bop(pock, semi((x_bed - WL_D, y_c, zw_c + WL_W/2.0), (-K45, 0.0,  K45)), DIFF, f"{tag}_rh")
        bop(pock, semi((x_bed - WL_D, y_c, zw_c - WL_W/2.0), (-K45, 0.0, -K45)), DIFF, f"{tag}_rl")
        bop(a06_der, pock, DIFF, f"diff_{tag}_p")
        bop(a06_der, make_rib_a06(zw_c), DIFF, f"diff_{tag}_r")

    print(f"   A06 DER listo: lumps={a06_der.lumps.count}, vol={a06_der.volume:.3f} cm3")

    # =========================================================================
    # 4. CONSTRUIR A07 (MACHO DE 3.00 mm EN CAMA + RAMPA COMPACTA 0.45 mm + CUNA TE EXACTA DE M_full!)
    #    - a07_shell se corta en UNA SOLA PIEZA desde M_full: punta (t <= T_RAMP_7) + cuna TE exacta (Z + t <= Z_TE_LAP)
    #    - b_macho_7 se construye con N_ST=16 estaciones suaves con cierre puntual unico en za y zb (0 autointerseccion!)
    # =========================================================================
    print("3. Construyendo A07 con macho curvo en base (Z_bed=0), rampa compacta 0.45 mm y solape TE exacto...")
    N_ST = 16
    def extract_a07_section(body_src, t_val, inset_body, inset_le):
        sc = tm.planeIntersection(body_src, adsk.core.Plane.create(P(*pt_cut(0.0, 250.0, t_val)), V(*n45)))
        w_wire = sc.wires.item(0)
        pts_wz = []
        for ce in w_wire.coEdges:
            ev = ce.edge.evaluator
            ok, t0, t1 = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0, t1, 0.0008)
            ps = list(ps)
            if ce.isOpposedToEdge: ps.reverse()
            for q in ps:
                w = (q.x*10 - A_WL[0])*d45[0] + (q.y*10 - A_WL[1])*d45[1]
                z = q.z*10
                if not pts_wz or math.hypot(w - pts_wz[-1][0], z - pts_wz[-1][1]) > 0.08:
                    pts_wz.append((w, z))
        segs = [(pts_wz[i], pts_wz[(i+1)%len(pts_wz)]) for i in range(len(pts_wz))]
        zs = [q[1] for q in pts_wz]
        z_hi = max(zs)
        def wb_at(zq):
            ws = []
            for a_, b_ in segs:
                if (a_[1] - zq)*(b_[1] - zq) <= 0 and abs(b_[1] - a_[1]) > 1e-7:
                    ws.append(a_[0] + (zq - a_[1])/(b_[1] - a_[1])*(b_[0] - a_[0]))
            return (min(ws), max(ws)) if len(ws) >= 2 else None

        # El macho Loft empieza en za = Z_TE_LAP - 4.0 (200.0 mm, dentro de la cuna TE!) y cierra suavemente en zb
        za = Z_TE_LAP - 4.0
        zb = z_hi - inset_le
        wb_za = wb_at(za)
        wb_zb = wb_at(min(zb, z_hi - 0.15))
        wm_za = (wb_za[0] + wb_za[1]) / 2.0
        wm_zb = (wb_zb[0] + wb_zb[1]) / 2.0
        upper, lower = [], []
        for i in range(1, N_ST - 1):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za + f * (zb - za)
            wb = wb_at(zq)
            if not wb: continue
            w0, w1 = wb[0] + inset_body, wb[1] - inset_body
            if w1 - w0 < 0.50:
                wm = (wb[0] + wb[1]) / 2.0
                w0, w1 = wm - 0.25, wm + 0.25
            upper.append((w1, zq))
            lower.append((w0, zq))
        lower.reverse()
        # Misma cantidad exacta de puntos y correspondencia 1-a-1 entre secciones!
        return [(wm_za, za)] + upper + [(wm_zb, zb)] + lower

    poly_p30 = extract_a07_section(M_wl, T_PIN_7,         INSET_M, 0.65)
    poly_p15 = extract_a07_section(M_wl, 1.50,            INSET_M, 0.65)
    poly_p01 = extract_a07_section(M_wl, T_FLARE0,        INSET_M, 0.65)
    poly_m03 = extract_a07_section(M_wl, T_RAMP_7,        0.02,    0.03)
    poly_anc = extract_a07_section(M_wl, T_RAMP_7 - 0.45, 0.08,    0.10)

    tmp7 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp7.component.name = 'TEMP_INV_MACHO7'
    tc7 = tmp7.component
    def make_prof7(t_val, poly):
        sk3 = tc7.sketches.add(tc7.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 200.0, t_val)))
        sp2 = sk3.sketchPoints.add(P(*pt_cut(-35.0, 200.0, t_val)))
        sp3 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 300.0, t_val)))
        pi = tc7.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tc7.constructionPlanes.add(pi)
        sk = tc7.sketches.add(pl)
        sk.isComputeDeferred = True
        pts_col = adsk.core.ObjectCollection.create()
        for (w, z) in poly:
            pts_col.add(sk.modelToSketchSpace(P(*pt_cut(w, z, t_val))))
        spl = sk.sketchCurves.sketchFittedSplines.add(pts_col)
        spl.isClosed = True
        sk.isComputeDeferred = False
        return sk.profiles.item(0)

    # Tramo 1: macho curvo (t = +3.00 -> +1.50 -> +0.15)
    la = tc7.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    la.loftSections.add(make_prof7(T_PIN_7,  poly_p30))
    la.loftSections.add(make_prof7(1.50,     poly_p15))
    la.loftSections.add(make_prof7(T_FLARE0, poly_p01))
    tc7.features.loftFeatures.add(la)
    # Tramo 2: rampa compacta (t = +0.15 -> -0.30) hasta piel exterior exacta de M_full!
    lb = tc7.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    lb.loftSections.add(make_prof7(T_FLARE0, poly_p01))
    lb.loftSections.add(make_prof7(T_RAMP_7, poly_m03))
    tc7.features.loftFeatures.add(lb)
    # Tramo 3: anclaje interior en punta (t = -0.30 -> -0.75)
    lc = tc7.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    lc.loftSections.add(make_prof7(T_RAMP_7,        poly_m03))
    lc.loftSections.add(make_prof7(T_RAMP_7 - 0.45, poly_anc))
    tc7.features.loftFeatures.add(lc)
    b_macho_7 = tm.copy(tc7.bRepBodies.item(0))
    tmp7.deleteMe()

    # Cuerpo exterior continuo de A07 en UNA SOLA PIEZA desde M_full:
    #   Quita t > +3.00 Y quita la region (t > T_RAMP_7) & (Z + t > Z_TE_LAP)
    #   -> conserva toda la punta (t <= T_RAMP_7) + cuna TE exacta (t in [T_RAMP_7, +3.00], Z + t <= 204.0)!
    a07_macizo = tm.copy(M_full)
    bop(a07_macizo, semi(pt_cut(0.0, 250.0, T_PIN_7), n45), DIFF, "a07_clip_t3")
    cut_macho_zone = semi(pt_cut(0.0, 250.0, T_RAMP_7), n45)                               # t >= T_RAMP_7
    bop(cut_macho_zone, semi(pt_cut(0.0, Z_TE_LAP, 0.00), (K45, -K45, 1.0)), INTER, "cmz_bevel") # & Z + t >= 204.0
    bop(a07_macizo, cut_macho_zone, DIFF, "a07_cut_macho_zone")
    bop(a07_macizo, b_macho_7, UNION, "a07_union_macho")
    print(f"   a07_macizo con macho en base + TE exacto OK: lumps={a07_macizo.lumps.count}, vol={a07_macizo.volume:.3f} cm3")
    assert a07_macizo.volume > 69.0, f"a07_macizo perdio volumen: {a07_macizo.volume}"

    # =========================================================================
    # 5. LLEVAR A07 A CAMA (Z=0 en t=+3.00 mm, det=+1) Y CORTAR 9 COSTILLAS DESDE Z=0 HASTA LA PUNTA!
    # =========================================================================
    m_to_bed = adsk.core.Matrix3D.create()
    m_to_bed.setWithArray([
        0.0,  0.0,  1.0, 0.0,
        K45,  K45,  0.0, 0.0,
       -K45,  K45,  0.0, 0.0,
        0.0,  0.0,  0.0, 1.0
    ])
    a07_bed = tm.copy(a07_macizo)
    tm.transform(a07_bed, m_to_bed)
    bb7 = a07_bed.boundingBox
    cx7 = (bb7.minPoint.x + bb7.maxPoint.x) / 2.0
    cy7 = (bb7.minPoint.y + bb7.maxPoint.y) / 2.0
    z0_7 = bb7.minPoint.z
    m_sh = adsk.core.Matrix3D.create()
    m_sh.translation = V(-cx7, -cy7, -z0_7)
    tm.transform(a07_bed, m_sh)

    m_comp_7 = adsk.core.Matrix3D.create()
    m_comp_7.setWithArray([
        0.0,  0.0,  1.0, -cx7,
        K45,  K45,  0.0, -cy7,
       -K45,  K45,  0.0, -z0_7,
        0.0,  0.0,  0.0,  1.0
    ])
    m_inv_7 = m_comp_7.copy()
    m_inv_7.invert()
    H7 = a07_bed.boundingBox.maxPoint.z * 10.0
    print(f"4. A07 en cama (macho en Z=0..3.00 mm): H7={H7:.2f} mm -> cortando 9 costillas desde Z=0 hasta punta...")

    def make_rib_a07(xr):
        band = tm.copy(a07_bed)
        bop(band, box(xr - 1.2, xr + 1.2, -30.0, 30.0, -0.5, H7 + 0.5), INTER, f"b7_{xr}")
        if band.volume < 1e-6: return None
        # Extender -1.5 mm UNICAMENTE bajo la cama (Z <= 0) para proteger +Z sin comer el arranque en Z=0!
        bpad = mv(tm.copy(band), 0.0, 0.0, -1.5)
        bop(bpad, box(xr - 1.5, xr + 1.5, -30.0, 30.0, -2.0, 0.05), INTER, f"bp7_{xr}")
        bext = tm.copy(band)
        if bpad.volume > 1e-6: bop(bext, bpad, UNION, f"be7_{xr}")
        core = tm.copy(bext)
        shifts = [
            ( 0.0,      LIG,       0.0),     # protege -Y (cara exterior visible LISA y pared del macho!)
            ( 0.0,      0.0,      -LIG),     # protege +Z (punta superior!)
            ( 0.0,      K45*LIG,  -K45*LIG), # protege cara inclinada (-Y, +Z)
            ( LIG,      0.0,       0.0),     # protege TE (-X)
            (-LIG,      0.0,       0.0),     # protege LE (+X)
            (-K45*LIG,  0.0,      -K45*LIG), # protege LE en flecha (+X, +Z)
        ]
        for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
            bop(core, mv(tm.copy(bext), dx, dy + (0.005*idx_s if dy == 0 else 0.0), dz), INTER, f"c7_{xr}_{idx_s}")
            if core.volume < 1e-6: return None
        bop(core, box(xr - RAJA/2.0, xr + RAJA/2.0, -30.0, 30.0, -0.2, H7), INTER, f"s7_{xr}")
        if core.volume < 1e-6: return None
        rib = tm.copy(core)
        for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
            bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"o7_{xr}_{dy_o}")
        return rib

    RIBS_X7 = (-50.0, -37.0, -24.0, -11.0, 2.0, 15.0, 28.0, 41.0, 54.0)
    a07_cost_bed = tm.copy(a07_bed)
    for xr in RIBS_X7:
        sl = make_rib_a07(xr)
        if sl and sl.volume > 1e-6:
            bop(a07_cost_bed, sl, DIFF, f"r7_{xr}")
            sbb = sl.boundingBox
            print(f"   Costilla A07 X={xr:+5.1f} OK (Z=[{sbb.minPoint.z*10:.1f}..{sbb.maxPoint.z*10:.1f} mm])")

    a07_der = tm.copy(a07_cost_bed)
    tm.transform(a07_der, m_inv_7)

    # =========================================================================
    # 6. AUDITORIA COMPLETA DE ENCAJE Y COLISIONES EN FUSION 360
    # =========================================================================
    print("5. Auditando encajes, colisiones e integridad en Fusion 360...")
    assert a06_der.lumps.count == 1 and a07_der.lumps.count == 1

    c02_chk = tm.copy(c02_bore)
    bop(c02_chk, tm.copy(a06_der), INTER, "chk_c02")
    print(f"   Obstruccion taladro C02 (debe ser 0):         {c02_chk.volume:.6f} cm3")
    assert c02_chk.volume < 1e-5

    b_ap03_der = [b for b in occ_ap03.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    ap03_chk = tm.copy(b_ap03_der)
    bop(ap03_chk, tm.copy(a06_der), INTER, "chk_ap03")
    print(f"   Colision A06 vs AP03 DER (debe ser 0):        {ap03_chk.volume:.6f} cm3")
    assert ap03_chk.volume < 1e-5

    # Macho real de A07 (t > +0.02, Z >= Z_TE_LAP + 2.0): debe estar 100% dentro de a06_macizo y 0 rozando pared 0.48mm!
    macho7_in = tm.copy(a07_der)
    bop(macho7_in, semi(pt_cut(0.0, 250.0, 0.02), (-n45[0], -n45[1], 0.0)), DIFF, "m7_only")
    print(f"   Volumen macho A07 dentro de A06 (t>+0.02):    {macho7_in.volume:.4f} cm3")
    fuera_mwl = tm.copy(macho7_in)
    bop(fuera_mwl, tm.copy(M_full), DIFF, "m7_vs_mfull")
    print(f"   Macho A07 fuera de piel M_full (debe ser ~0): {fuera_mwl.volume:.6f} cm3")
    assert fuera_mwl.volume < 0.002

    # Verificar que en la zona de hembra (t in [0.15, 3.00], Z >= 205), macho7 no toca la pared 0.48mm de A06!
    mwl_in48 = tm.copy(M_wl)
    for dx, dy, dz in ((0.48*K45, 0.48*K45, 0), (-0.48*K45, -0.48*K45, 0), (0, 0, 0.48), (0, 0, -0.48)):
        bop(mwl_in48, mv(tm.copy(M_wl), dx, dy, dz), INTER, "mwl_in48")
    roza48 = tm.copy(macho7_in)
    bop(roza48, mwl_in48, DIFF, "m7_roza48")
    bop(roza48, box(-650, -550, 180, 320, Z_TE_LAP + 3.0, 340), INTER, "m7_roza48_z")
    bop(roza48, semi(pt_cut(0.0, 250.0, 0.15), (-n45[0], -n45[1], 0.0)), DIFF, "m7_roza48_t")
    print(f"   Macho A07 rozando pared 0.48mm de A06:        {roza48.volume:.6f} cm3")

    # Verificar 0 colision en el solape TE (Z + t <= Z_TE_LAP + 0.02)!
    col_te = tm.copy(a06_der)
    bop(col_te, tm.copy(a07_der), INTER, "col_te_chk")
    bop(col_te, semi(pt_cut(0.0, Z_TE_LAP + 0.02, 0.00), (K45, -K45, 1.0)), DIFF, "col_te_bevel")
    print(f"   Colision A06 vs A07 en solape TE (debe ser 0):{col_te.volume:.6f} cm3")
    assert col_te.volume < 1e-5

    # =========================================================================
    # 7. ESPEJOS AVIACION IZQ (X > 38.38), ACTUALIZAR FUSION Y EXPORTAR 4 STLs
    # =========================================================================
    a06_izq = mirror_x(a06_der)
    a07_izq = mirror_x(a07_der)
    assert (a06_der.boundingBox.minPoint.x*10 < 0 and a06_izq.boundingBox.minPoint.x*10 > 0)
    assert (a07_der.boundingBox.minPoint.x*10 < 0 and a07_izq.boundingBox.minPoint.x*10 > 0)

    def replace_comp(occ, items):
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        for nm, tb in items:
            nb = comp.bRepBodies.add(tb, bf)
            nb.name = nm
            nb.opacity = 1.0
        bf.finishEdit()

    replace_comp(occ_a06, [('A06 Winglet mitad raiz DER (hembra 45 deg + 9 costillas)', a06_der),
                           ('A06 Winglet mitad raiz IZQ (hembra 45 deg + 9 costillas)', a06_izq)])
    replace_comp(occ_a07, [('A07 Winglet mitad punta DER (macho base 3mm + 9 costillas)', a07_der),
                           ('A07 Winglet mitad punta IZQ (macho base 3mm + 9 costillas)', a07_izq)])

    def mat_x_to_z_neg():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_pos():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_align_z(ez_world, ex_hint=(0.0, 0.0, 1.0)):
        ez = unit(ez_world)
        ey = unit((ez[1]*ex_hint[2]-ez[2]*ex_hint[1], ez[2]*ex_hint[0]-ez[0]*ex_hint[2], ez[0]*ex_hint[1]-ez[1]*ex_hint[0]))
        ex = unit((ey[1]*ez[2]-ey[2]*ez[1], ey[2]*ez[0]-ey[0]*ez[2], ey[0]*ez[1]-ey[1]*ez[0]))
        m = adsk.core.Matrix3D.create()
        m.setWithArray([ex[0],ex[1],ex[2],0, ey[0],ey[1],ey[2],0, ez[0],ez[1],ez[2],0, 0,0,0,1])
        return m

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    exp_mgr = des.exportManager

    def export_stl(tb_orig, mat_rot, fname):
        b_copy = tm.copy(tb_orig)
        tm.transform(b_copy, mat_rot)
        bb = b_copy.boundingBox
        cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
        cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
        z0 = bb.minPoint.z
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-cx, -cy, -z0)
        tm.transform(b_copy, mt)
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_EXPORT_INV': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_EXPORT_INV'
        tc = tmp_e.component
        bf2 = tc.features.baseFeatures.add()
        bf2.startEdit()
        tc.bRepBodies.add(b_copy, bf2)
        bf2.finishEdit()
        fpath = os.path.join(OUT_DIR, fname)
        opts = exp_mgr.createSTLExportOptions(tc.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_e.deleteMe()
        bb2 = b_copy.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"   STL OK ({kb:7.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    export_stl(a06_izq, mat_x_to_z_pos(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a06_der, mat_x_to_z_neg(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - DER.stl")
    export_stl(a07_izq, mat_align_z(( K45, K45, 0.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a07_der, mat_align_z((-K45, K45, 0.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - DER.stl")

    # Render opaco exterior desde el MISMO angulo que la foto del usuario (para verificar 0 grieta en LE y TE!)
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    vis = []
    for c1 in occ_top.childOccurrences:
        vis.append((c1, c1.isLightBulbOn)); c1.isLightBulbOn = (c1 == occ_alas)
    for c2 in occ_alas.childOccurrences:
        vis.append((c2, c2.isLightBulbOn)); c2.isLightBulbOn = (c2 == occ_02a)
    for c3 in occ_02a.childOccurrences:
        vis.append((c3, c3.isLightBulbOn)); c3.isLightBulbOn = (c3 in (occ_a06, occ_a07))
    for b in occ_a06.component.bRepBodies: b.opacity = 1.0
    for b in occ_a07.component.bRepBodies: b.opacity = 1.0

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    # 1. Vista completa identica a la foto del usuario (LE + codo + TE + punta)
    cam.target = P(-595.0, 260.0, 250.0)
    cam.eye    = P(-430.0, 330.0, 110.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 18.0
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "a06_a07_vista_completa_3d.png"), 1200, 900)

    # 2. Zoom primer plano en TE (zona circulo rojo derecho)
    cam.target = P(-595.0, 240.0, 200.0)
    cam.eye    = P(-520.0, 275.0, 140.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 4.5
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "a06_a07_zoom_te_3d.png"), 1200, 900)

    # 3. Zoom primer plano en LE (zona circulo rojo izquierdo)
    cam.target = P(-596.0, 244.0, 313.0)
    cam.eye    = P(-535.0, 275.0, 375.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 4.5
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "a06_a07_zoom_le_3d.png"), 1200, 900)

    for o, st in vis: o.isLightBulbOn = st
    vp.fit()
    vp.refresh()
    print("OPCION A (A06 HEMBRA + A07 MACHO EN BASE, SEAM A RAS) COMPLETADA CON EXITO.")
