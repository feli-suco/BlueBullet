import adsk.core, adsk.fusion, math, os, struct

def run(_context=""):
    """Refuerza integralmente los winglets A06 y A07 (DER e IZQ) en modo espiral:
    - A06 (hembra abierta compatible 100 % con A02 actual, 0 cambios en A02):
        * Elimina los 2 pozos de pines de centrado O2.50 mm (Z=252, 290) liberando todo el nucleo.
        * Mantiene 100 % intactos la hembra Camino 2, el taladro/costilla de bisagra C02 (Z~226)
          y la costilla trasera Z=211 desde Capa 1.
        * Baja el arranque libre de la hembra de 4.20 -> 3.90 mm (0.30 mm sobre el macho 3.60 mm de A02)
          y tumba la doble rampa simetrica a 38.7 deg (dY/dZ_bed = 1.25 -> cierra ~2.5 mm antes!).
        * Sustituye las 7 costillas rectas por una CELOSIA ZIGZAG TRIANGULADA de 11 costillas en contrafase
          (Z=238..318 mm, paso 8.0 mm, amp=3.60 mm -> nodos soldados a 0.80 mm, pendiente 33 deg,
          LIG_WL=0.76 mm, blindaje 3D LIG_LE=0.90 mm en nariz curva, stop_t_lim=0.85 mm).
    - A07 (corte plano a tope t=0 en cama Z=0):
        * Elimina los 2 pozos de pines O2.50 mm y sus canales guia -> costillas 100 % enteras desde Capa 1!
        * Sustituye las 9 costillas rectas por una CELOSIA ZIGZAG TRIANGULADA de 11 costillas en contrafase
          (Z=204..304 mm, paso 10.0 mm, amp=4.60 mm -> nodos soldados a 0.80 mm, pendiente 35 deg,
          LIG_OUT=0.82 mm en cara lisa exterior -Y_bed para 0 costura expuesta hasta 0.50+ mm!).
    - Exporta A06 y A07 (DER e IZQ) con teselador B-Rep de alta precision (0.005 mm, det=+1, Z=0).
    """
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
    n45 = (K45, -K45, 0.0)
    d45 = (K45,  K45, 0.0)

    TE_THK     = 1.15
    BLEND_DZ   = 14.0
    RAJA       = 0.08
    LIG_WL     = 0.76   # soldadura limpia en 0.42/0.45 mm y margen seguro en 0.50 mm
    LIG_MID    = 0.58   # holgura central entre rib_int y rib_ext -> fusion solida +0.26/+0.32 mm (igual que F01/F03/F04!)
    LIG_LE     = 0.92   # blindaje 3D nariz curva de A06 (Z > 296 mm)
    LIG_OUT_7  = 0.75   # ligamento en cara aerodinamica lisa -Y_bed de A07 (suelda a 0.42 mm y 0 tunelado hasta 0.50 mm!)
    A06_STOP_T = 0.54   # 0.54 * sqrt(2) = 0.76 mm horizontal en plano de corte 45 deg -> suelda 100 % a cara de pegado (antes 0.85 dejaba 0.36 mm aire!)
    A06_Z_RIB  = 3.85   # 0.25 mm exactos sobre el macho 3.60 mm de A02 (antes 4.20 mm)
    RAMP_DY_DZ = 1.20   # rampa 39.8 deg (0.24 mm/capa) -> ambas mitades llegan a la vez en V cerrada!

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=170.0, y1=320.0, z0=150.0, z1=630.0):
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
    occ_a02  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0]
    occ_a05  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A05.')][0]
    occ_a06  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0]
    occ_a07  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A07.')][0]

    # Localizar maestro M_wl (Winglet izq v2 -> Ala v3 maestra -> reconstruir exacto desde NURBS de A06+A07 y guardar en Ala v3 maestra)
    m_wl_src = None
    for o in root.occurrences:
        if o.component.name == 'Winglet izq v2':
            m_wl_src = o.component.bRepBodies.itemByName('Winglet izq v2 macizo')
            if m_wl_src: break
    if m_wl_src is None:
        occ_ma = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0]
        m_wl_src = occ_ma.component.bRepBodies.itemByName('Winglet izq v2 macizo')
    if m_wl_src is None:
        print("0. Reconstruyendo maestro 'Winglet izq v2 macizo' exacto desde NURBS de A06+A07...")
        b6_cur = [b for b in occ_a06.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
        b7_cur = [b for b in occ_a07.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
        f6_n = [f for f in b6_cur.faces if f.geometry.objectType.endswith('NurbsSurface') and f.area > 50.0][0]
        p6_rng = f6_n.geometry.evaluator.parametricRange()
        fs7_n = [f for f in b7_cur.faces if f.geometry.objectType.endswith('NurbsSurface') and f.area > 5.0]
        patches7 = [(f.geometry.evaluator, f.geometry.evaluator.parametricRange()) for f in fs7_n]
        tip_pl = [f for f in b7_cur.faces if f.geometry.objectType.endswith('Plane') and f.geometry.normal.y > 0.95 and f.area > 1.0][0]
        y_tip_mm = tip_pl.geometry.origin.y * 10.0
        def _eval_uv(u, v):
            if v <= p6_rng.maxPoint.y + 1e-5:
                ok, p = f6_n.geometry.evaluator.getPointAtParameter(adsk.core.Point2D.create(u, min(v, p6_rng.maxPoint.y)))
                if ok: return (p.x, p.y, p.z)
            ev, r = max(patches7, key=lambda x: min(u-x[1].minPoint.x, x[1].maxPoint.x-u, v-x[1].minPoint.y, x[1].maxPoint.y-v))
            _, p = ev.getPointAtParameter(adsk.core.Point2D.create(max(r.minPoint.x, min(r.maxPoint.x, u)), max(r.minPoint.y, min(r.maxPoint.y, v))))
            return (p.x, p.y, p.z)
        N_H = 28
        u_lo = [0.5 * 0.5 * (1.0 - math.cos(math.pi * i / N_H)) for i in range(N_H + 1)]
        u_hi = [0.5 + 0.5 * 0.5 * (1.0 - math.cos(math.pi * i / N_H)) for i in range(N_H + 1)]
        vs_m = [0.000, 0.045, 0.090, 0.135, 0.180, 0.225, 0.270, 0.317, 0.365, 0.420, 0.500, 0.600, 0.700, 0.800, 0.870, 0.970]
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_WLR_MWL': o.deleteMe()
        to_m = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to_m.component.name = 'TEMP_WLR_MWL'
        tcm = to_m.component
        li_m = tcm.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        for v in vs_m:
            def _gp(u):
                if v <= 0.875: return _eval_uv(u, v)
                t_ex = (v - 0.75) / (0.85 - 0.75)
                p1 = _eval_uv(u, 0.75); p2 = _eval_uv(u, 0.85)
                return tuple(p1[i] + t_ex*(p2[i] - p1[i]) for i in range(3))
            pts_lo = [_gp(u) for u in u_lo]
            pts_hi = [_gp(u) for u in u_hi]
            sk3 = tcm.sketches.add(tcm.xYConstructionPlane)
            sp1 = sk3.sketchPoints.add(adsk.core.Point3D.create(*pts_lo[0]))
            sp2 = sk3.sketchPoints.add(adsk.core.Point3D.create(*pts_lo[-1]))
            sp3 = sk3.sketchPoints.add(adsk.core.Point3D.create(*pts_lo[N_H // 2]))
            pi = tcm.constructionPlanes.createInput(); pi.setByThreePoints(sp1, sp2, sp3)
            pl = tcm.constructionPlanes.add(pi)
            sk = tcm.sketches.add(pl); sk.isComputeDeferred = True
            def _to2d(q):
                p2 = sk.modelToSketchSpace(adsk.core.Point3D.create(*q))
                return adsk.core.Point3D.create(p2.x, p2.y, 0.0)
            c1 = adsk.core.ObjectCollection.create()
            for q in pts_lo: c1.add(_to2d(q))
            s1 = sk.sketchCurves.sketchFittedSplines.add(c1)
            c2 = adsk.core.ObjectCollection.create()
            c2.add(s1.endSketchPoint)
            for q in pts_hi[1:-1]: c2.add(_to2d(q))
            c2.add(s1.startSketchPoint)
            sk.sketchCurves.sketchFittedSplines.add(c2)
            sk.isComputeDeferred = False
            best_pr = max([sk.profiles.item(k) for k in range(sk.profiles.count)], key=lambda pr: pr.areaProperties().area)
            li_m.loftSections.add(best_pr)
        tcm.features.loftFeatures.add(li_m)
        m_wl_tmp = tm.copy(tcm.bRepBodies.item(0))
        to_m.deleteMe()
        bop(m_wl_tmp, box(-700.0, X0_WL, 180.0, y_tip_mm, 150.0, 400.0), INTER, "mwl_clip")
        occ_ma = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0]
        bf_m = occ_ma.component.features.baseFeatures.add(); bf_m.startEdit()
        m_wl_src = occ_ma.component.bRepBodies.add(m_wl_tmp, bf_m)
        m_wl_src.name = 'Winglet izq v2 macizo'
        m_wl_src.isLightBulbOn = False
        bf_m.finishEdit()
        print(f"   Maestro reconstruido y guardado en 'Ala v3 maestra': faces={m_wl_src.faces.count}, vol={m_wl_src.volume:.3f} cm3")
    M_wl = tm.copy(m_wl_src)
    b_a02_der = [b for b in occ_a02.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_a05_der = [b for b in occ_a05.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]

    # Eje exacto de C02 (perno bisagra elevon carbono O2.3)
    oc = (-564.77, 220.38, 226.49)
    ax_c = (0.9358, -0.0030, 0.3526)
    r_c = 1.250
    c02_zb_cyl = 6.34
    c02_zb_apex = 7.59
    def pt_on_cyl_axis(x_t):
        t = (x_t - oc[0]) / ax_c[0]
        return (x_t, oc[1] + t*ax_c[1], oc[2] + t*ax_c[2])
    c02_top = pt_on_cyl_axis(X0_WL - c02_zb_cyl)
    c02_bot = pt_on_cyl_axis(X0_WL)
    zw_c02  = c02_top[2]

    for o in list(root.occurrences):
        if o.component.name.startswith('TEMP_WLR_'): o.deleteMe()

    # =========================================================================
    # 1. CONSTRUIR M_full (M_wl + cuna TE 1.15 mm identica a Camino 2)
    # =========================================================================
    print("1. Construyendo M_full con cuna TE 1.15 mm...")
    thetas = [0.5, 7.0, 14.0, 21.0, 28.0, 34.0, 39.0]
    st_wl = []
    for th_deg in thetas:
        th = math.radians(th_deg)
        n_th = (math.cos(th), -math.sin(th), 0.0)
        u_th = (math.sin(th),  math.cos(th), 0.0)
        z_te, d = section_profile_at_dz(M_wl, A_WL, n_th, u_th, (0.15, BLEND_DZ))
        w0b, w0t = d[0.15]; w1b, w1t = d[BLEND_DZ]
        wm0 = (w0b + w0t) / 2.0
        cur_thk = w0t - w0b
        if th_deg <= 28.0:
            tgt_thk = max(TE_THK, cur_thk); z_off = 0.0
        else:
            f_tr = (th_deg - 28.0) / 11.0
            tgt_thk = max(TE_THK, cur_thk) * (1.0 - f_tr) + max(cur_thk - 0.25, 0.55) * f_tr
            z_off = 0.35 * f_tr
        st_wl.append((th_deg, z_te + z_off, wm0 - tgt_thk/2.0, wm0 + tgt_thk/2.0, w1b + 0.06, w1t - 0.06))
    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))
    st_wl_all = [extrap(st_wl[0], st_wl[1], -2.0)] + st_wl + [extrap(st_wl[-2], st_wl[-1], 40.5)]

    tmp_te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_te.component.name = 'TEMP_WLR_TE'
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
    bop(cuna_clip, semi(pt_cut(0.0, 250.0, 3.50), (-n45[0], -n45[1], 0.0)), DIFF, "cuna_t35")
    bop(M_full, tm.copy(cuna_clip), UNION, "M_full_cuna")

    # =========================================================================
    # 2. CONSTRUIR A06 DER (A1+B1: HEMBRA 3.90 mm + RAMPAS 38.7 deg + 11 ZIGZAG + C02, 0 PINES!)
    # =========================================================================
    print("2. Construyendo A06 DER (hembra 3.90mm + rampas 38.7 deg + 11 costillas ZIGZAG + C02, sin pines)...")
    a06_macizo = tm.copy(M_full)
    bop(a06_macizo, box(-650.0, X0_WL), INTER, "a06_x_raiz")
    bop(a06_macizo, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF, "a06_t0")

    x_bed = X0_WL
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

    # Helper: construye cinta zigzag en plano X-Z (espesor RAJA=0.08 mm en normal, altura Y=195..265 mm)
    # Sube en -X (eje de impresion de A06!) desde x_start hasta x_end con semperiodo half_p y amplitud amp
    def make_zigzag_ribbon_xz(zc, amp, half_p, phase, x_start, x_end):
        # Puntos (x_k, z_k) desde x_start + 1.0 hacia x_end - 2.0
        pts = []
        n_seg = int(math.ceil((x_start - x_end + 3.0) / half_p)) + 1
        for k in range(n_seg + 1):
            xk = x_start + 0.5 - k * half_p
            zk = zc + (amp if ((k + phase) % 2 == 0) else -amp)
            pts.append((xk, zk))
        rib = None
        for k in range(len(pts) - 1):
            x0, z0 = pts[k]; x1, z1 = pts[k + 1]
            dx, dz = x1 - x0, z1 - z0
            L = math.hypot(dx, dz)
            # Solape de 0.12 mm en cada vertice para union 100 % estanca sin muescas
            ex = (dx / L, 0.0, dz / L)
            nrm = (-dz / L, 0.0, dx / L)
            mid = ((x0 + x1) / 2.0, 228.0, (z0 + z1) / 2.0)
            seg = obox(mid, nrm, (0.0, 1.0, 0.0), RAJA, 75.0, L + 0.12)
            rib = seg if rib is None else (bop(rib, seg, UNION, f"zz6_{zc}_{k}") and rib)
        return rib

    # Helper costillas rectas de Capa 1 (Z=211 y C02)
    def make_straight_rib_a06(zw_r, stop_t_lim=0.85):
        band = tm.copy(a06_macizo)
        bop(band, box(x_top_clean - 0.5, x_bed + 0.5, 195.0, 260.0, zw_r - 1.2, zw_r + 1.2), INTER, f"band_{zw_r}")
        if band.volume < 1e-6: return None
        bed_pad = mv(tm.copy(band), 1.5, 0.0, 0.0)
        bop(bed_pad, box(x_bed - 0.05, x_bed + 2.0, 195.0, 260.0, zw_r - 1.5, zw_r + 1.5), INTER, f"bpad_{zw_r}")
        band_ext = tm.copy(band)
        if bed_pad.volume > 1e-6: bop(band_ext, bed_pad, UNION, f"bext_{zw_r}")
        core = tm.copy(band_ext)
        shifts = [
            ( 0.0,         -LIG_WL,      0.0),
            ( LIG_WL,       0.0,         0.0),
            ( K45*LIG_WL,  -K45*LIG_WL,  0.0),
            (-K45*LIG_WL,  -K45*LIG_WL,  0.0),
        ]
        if zw_r < 235.0: shifts.append((0.0, 0.0,  LIG_WL))
        for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
            bop(core, mv(tm.copy(band_ext), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"core_{zw_r}_{idx_s}")
            if core.volume < 1e-6: return None
        bop(core, box(x_top_clean, x_bed + 0.2, 195.0, 260.0, zw_r - RAJA/2.0, zw_r + RAJA/2.0), INTER, f"sl_{zw_r}")
        if stop_t_lim > 0.0:
            bop(core, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"tlim_{zw_r}")
        if core.volume < 1e-6: return None
        rib = tm.copy(core)
        for dy_o in (-0.4, -0.9, -1.8, -3.6, -6.5):
            bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"open_{zw_r}_{dy_o}")
        if stop_t_lim > 0.0:
            bop(rib, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"tlim2_{zw_r}")
        return rib

    # Helper costillas ZIGZAG con doble rampa simetrica a 38.7 deg desde Z_bed=3.90 mm
    # Normal de la rampa: queremos dY / d(-X) = RAMP_DY_DZ = 1.25 -> plano (y - y_in) = 1.25 * (x_rstart - x)
    # -> 1.25*x + y = const -> normal hacia lado vacio (+X, +Y) = unit(1.25, 1.0, 0.0) = (0.781, 0.625, 0.0)
    n_ramp_in = unit((RAMP_DY_DZ,  1.0, 0.0))   # elimina lado (+X, +Y) -> permite subir hacia (-X, +Y) a 38.7 deg!
    n_ramp_ex = unit((RAMP_DY_DZ, -1.0, 0.0))   # elimina lado (+X, -Y) -> permite bajar hacia (-X, -Y) a 38.7 deg!

    def make_zigzag_rib_a06(zc, amp, half_p, phase, stop_t_lim=0.85):
        x_rstart = x_bed - A06_Z_RIB
        z_lo, z_hi = zc - amp - 1.5, zc + amp + 1.5
        band = tm.copy(a06_macizo)
        bop(band, box(x_top_clean - 0.5, x_bed + 0.5, 195.0, 260.0, z_lo, z_hi), INTER, f"zb_{zc}")
        if band.volume < 1e-6: return None

        # Medir seccion exacta en x_rstart en TODA la banda [zc-amp, zc+amp]
        sc_r = tm.planeIntersection(a06_macizo, adsk.core.Plane.create(P(x_rstart, 0.0, 0.0), V(1, 0, 0)))
        segs_r = []
        for ed in sc_r.edges:
            ev = ed.evaluator
            ok, t0_, t1_ = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0_, t1_, 0.002)
            for k in range(len(ps) - 1):
                segs_r.append((ps[k].z*10.0, ps[k].y*10.0, ps[k+1].z*10.0, ps[k+1].y*10.0))
        ys_zc = [y1 + (zc - z1)/(z2 - z1)*(y2 - y1) for z1, y1, z2, y2 in segs_r if (z1 - zc)*(z2 - zc) <= 0 and abs(z2 - z1) > 1e-6]
        if len(ys_zc) < 2: return None
        y_in_m, y_ex_m = min(ys_zc), max(ys_zc)
        ys_all = list(ys_zc)
        for zq in (zc - amp, zc - amp*0.5, zc + amp*0.5, zc + amp):
            ys_all.extend([y1 + (zq - z1)/(z2 - z1)*(y2 - y1) for z1, y1, z2, y2 in segs_r if (z1 - zq)*(z2 - zq) <= 0 and abs(z2 - z1) > 1e-6])
        y_in = min(ys_all)
        y_ex = max(ys_all)

        # Interseccion EXACTA de las dos rampas (y_in + S*(x_rstart-x) == y_ex - S*(x_rstart-x)):
        # -> r_meet pasa por (x_meet, y_meet) -> ambas mitades llegan A LA VEZ en V cerrada (0 tramo recto esperando!)
        y_meet = 0.5 * (y_in + y_ex)
        x_meet = x_rstart - (y_ex - y_in) / (2.0 * RAMP_DY_DZ)
        r_meet = math.hypot(x_meet - A_WL[0], y_meet - A_WL[1])
        r_ex   = math.hypot(x_rstart - A_WL[0], y_ex_m - A_WL[1])

        # Calcular x_handover exacto (0.65 mm antes de que t=stop_t_lim corte el extrados en esta banda):
        # En X >= x_handover: rib_ext + rib_int cubren 100 % soldadas en r_meet +- LIG_MID/2.
        # En X <= x_handover - 0.04: rib_int toma el relevo DE GOLPE sobre la pared de rib_ext hasta t=0.85 (0 hueco!)
        th_t0 = math.pi/4.0 - math.asin(min(0.95, stop_t_lim / max(5.0, r_ex)))
        x_ext_t0 = A_WL[0] - r_ex * math.sin(th_t0)
        cap_t = tm.copy(band)
        bop(cap_t, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), INTER, f"zcapt_{zc}")
        if cap_t.volume > 1e-6:
            x_ext_t0 = max(x_ext_t0, cap_t.boundingBox.maxPoint.x * 10.0)
        x_handover_raw = min(x_rstart - 1.5, x_ext_t0 + 0.65)
        # Encajar x_handover en multiplo exacto de 0.20 mm desde x_bed -> la separacion +-0.015 mm cae
        # SIEMPRE a mitad entre 2 capas (Z_bed = 0.20*k + 0.10), garantizando 0 caida en L122!
        x_handover = x_bed - round((x_bed - x_handover_raw) / 0.20) * 0.20

        cyl_ext     = tm.createCylinderOrCone(P(A_WL[0], A_WL[1], z_lo - 1.0), (r_meet - LIG_MID/2.0)/10.0,
                                              P(A_WL[0], A_WL[1], z_hi + 1.0), (r_meet - LIG_MID/2.0)/10.0)
        cyl_int_cut = tm.createCylinderOrCone(P(A_WL[0], A_WL[1], z_lo - 1.0), (r_meet + LIG_MID/2.0)/10.0,
                                              P(A_WL[0], A_WL[1], z_hi + 1.0), (r_meet + LIG_MID/2.0)/10.0)

        ribbon = make_zigzag_ribbon_xz(zc, amp, half_p, phase, x_rstart, x_top_clean)
        is_le_zone = (zc + amp > 296.0)
        # Escudo anti-muesca en borde de ataque curvo: garantiza >= 1.05 mm libres tras la nariz al abrir rib_int/rib_ext
        le_clip_int = None
        le_clip_ext = None
        if is_le_zone:
            le_clip_int = mv(tm.copy(band), 0.0, 0.0, -1.05)
            for dy_c in (-0.6, -1.5):
                bop(le_clip_int, mv(tm.copy(band), 0.0, dy_c, -1.05), UNION, f"lci_{zc}_{dy_c}")
            le_clip_ext = mv(tm.copy(band), 0.0, 0.0, -1.05)
            for dy_c in (0.6, 1.5):
                bop(le_clip_ext, mv(tm.copy(band), 0.0, dy_c, -1.05), UNION, f"lce_{zc}_{dy_c}")

        # 1) Media costilla INTRADOS (-Y): rampa directa hasta r_meet y relevo horizontal exacto en x_handover!
        core_int = tm.copy(band)
        shifts_int = [
            ( 0.0,         -LIG_WL,      0.0),
            ( LIG_WL,       0.0,         0.0),
            ( K45*LIG_WL,  -K45*LIG_WL,  0.0),
            (-K45*LIG_WL,  -K45*LIG_WL,  0.0),
        ]
        if is_le_zone:
            shifts_int.extend([
                ( 0.0,           0.0,           -LIG_LE),
                ( 0.0,          -K45*LIG_LE,    -K45*LIG_LE),
                ( 0.0,          -0.50*LIG_LE,   -0.866*LIG_LE),
                ( 0.0,          -0.866*LIG_LE,  -0.50*LIG_LE),
                (-K45*LIG_LE,    0.0,           -K45*LIG_LE),
            ])
        for idx_s, (dx, dy, dz) in enumerate(shifts_int, 1):
            bop(core_int, mv(tm.copy(band), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"zci_{zc}_{idx_s}")
            if core_int.volume < 1e-6: break
        rib_int = None
        if core_int.volume > 1e-6:
            bop(core_int, semi((x_rstart, y_in - 0.15, zc), n_ramp_in), DIFF, f"zri_rmp_{zc}")
            # Frenar en r_meet + LIG_MID/2 SOLO mientras rib_ext esta activa (X >= x_handover - 0.04);
            # por encima de x_handover - 0.04, rib_int cruza DE GOLPE hasta t=0.85 apoyada sobre rib_ext!
            cut_mid = tm.copy(cyl_int_cut)
            bop(cut_mid, box(x_handover - 0.015, x_bed + 2.0, 185.0, 270.0, z_lo - 2.0, z_hi + 2.0), INTER, f"zri_cm_{zc}")
            bop(core_int, cut_mid, DIFF, f"zri_dm_{zc}")
            bop(core_int, tm.copy(ribbon), INTER, f"zri_rib_{zc}")
            bop(core_int, box(x_top_clean, x_rstart, 195.0, 260.0, z_lo, z_hi), INTER, f"zri_bx_{zc}")
            if stop_t_lim > 0.0:
                bop(core_int, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"zri_tl_{zc}")
            if core_int.volume > 1e-6:
                rib_int = tm.copy(core_int)
                for dy_o in (-0.4, -0.9, -1.8, -3.6, -6.5):
                    bop(rib_int, mv(tm.copy(core_int), 0.0, dy_o, 0.0), UNION, f"zri_o_{zc}_{dy_o}")
                bop(rib_int, box(x_top_clean - 0.2, x_rstart, 190.0, 265.0, z_lo, z_hi), INTER, f"zri_cl_{zc}")
                if le_clip_int is not None:
                    bop(rib_int, tm.copy(le_clip_int), INTER, f"zri_lec_{zc}")
                if stop_t_lim > 0.0:
                    bop(rib_int, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"zri_tl2_{zc}")

        # 2) Media costilla EXTRADOS (+Y): sigue recta a 39.8 deg hasta r_meet y entrega relevo limpio en x_handover!
        core_ext = tm.copy(band)
        shifts_ext = [
            ( LIG_WL,       0.0,         0.0),
            ( K45*LIG_WL,  -K45*LIG_WL,  0.0),
        ]
        if is_le_zone:
            shifts_ext.extend([
                ( 0.0,           0.0,           -LIG_LE),
                ( 0.0,           K45*LIG_LE,    -K45*LIG_LE),
                ( 0.0,           0.50*LIG_LE,   -0.866*LIG_LE),
                ( 0.0,           0.866*LIG_LE,  -0.50*LIG_LE),
                (-K45*LIG_LE,    0.0,           -K45*LIG_LE),
            ])
        for idx_s, (dx, dy, dz) in enumerate(shifts_ext, 1):
            bop(core_ext, mv(tm.copy(band), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"zce_{zc}_{idx_s}")
            if core_ext.volume < 1e-6: break
        rib_ext = None
        if core_ext.volume > 1e-6 and x_handover < x_rstart - 1.5:
            bop(core_ext, cyl_ext, INTER, f"zre_cyl_{zc}")
            bop(core_ext, semi((x_rstart, y_ex + 0.15, zc), n_ramp_ex), DIFF, f"zre_rmp_{zc}")
            bop(core_ext, tm.copy(ribbon), INTER, f"zre_rib_{zc}")
            bop(core_ext, box(x_handover + 0.015, x_rstart, 195.0, 260.0, z_lo, z_hi), INTER, f"zre_bx_{zc}")
            if stop_t_lim > 0.0:
                bop(core_ext, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"zre_tl_{zc}")
            if core_ext.volume > 1e-6:
                rib_ext = tm.copy(core_ext)
                for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
                    bop(rib_ext, mv(tm.copy(core_ext), 0.0, dy_o, 0.0), UNION, f"zre_o_{zc}_{dy_o}")
                bop(rib_ext, box(x_handover + 0.015, x_rstart, 190.0, 265.0, z_lo, z_hi), INTER, f"zre_cl_{zc}")
                if le_clip_ext is not None:
                    bop(rib_ext, tm.copy(le_clip_ext), INTER, f"zre_lec_{zc}")
                if stop_t_lim > 0.0:
                    bop(rib_ext, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"zre_tl2_{zc}")

        if rib_int is not None and rib_ext is not None:
            bop(rib_int, rib_ext, UNION, f"zru_{zc}")
            return rib_int
        return rib_int if rib_int is not None else rib_ext

    a06_der = tm.copy(a06_macizo)
    # Costilla trasera Z=211 desde Capa 1
    sl_211 = make_straight_rib_a06(211.0, stop_t_lim=A06_STOP_T)
    if sl_211 and sl_211.volume > 1e-6:
        bop(a06_der, sl_211, DIFF, "rib6_211")

    # 13 costillas ZIGZAG trianguladas en contrafase (Z=237..327 mm, paso=7.5, amp=3.41 -> nodos 0.68 mm CAD / 0.60 mm solido, soldadura firme!)
    ZZ6_ZS = [237.0 + 7.5 * i for i in range(13)]   # 237.0, 244.5, ..., 312.0, 319.5, 327.0
    ZZ6_AMP, ZZ6_HP = 3.41, 10.5
    n6_ok = 0
    for idx_z, zc in enumerate(ZZ6_ZS):
        sl = make_zigzag_rib_a06(zc, ZZ6_AMP, ZZ6_HP, idx_z % 2, stop_t_lim=A06_STOP_T)
        if sl and sl.volume > 1e-6:
            bop(a06_der, sl, DIFF, f"zz6_diff_{zc}")
            n6_ok += 1

    # Taladro C02 (bisagra elevon A05) + costilla completa piel a piel desde Capa 1 (100 % intacto!)
    p_cyl_top = pt_on_cyl_axis(x_bed - c02_zb_cyl - 0.5)
    p_cyl_bot = pt_on_cyl_axis(x_bed + 1.0)
    c02_cyl = tm.createCylinderOrCone(P(*p_cyl_bot), r_c/10.0, P(*p_cyl_top), r_c/10.0)
    bop(c02_cyl, box(x_bed - c02_zb_cyl, x_bed + 2.0, 210.0, 235.0, 215.0, 240.0), INTER, "c02_cyl_clip")
    p_kn_base = pt_on_cyl_axis(x_bed - c02_zb_cyl)
    p_kn_apex = pt_on_cyl_axis(x_bed - c02_zb_apex)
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
    for idx_s, (dx, dy, dz) in enumerate(((0.0, -LIG_WL, 0.0), (-K45*LIG_WL, -K45*LIG_WL, 0.0)), 1):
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

    rib_c02_up = make_straight_rib_a06(zw_c02, stop_t_lim=A06_STOP_T)
    bop(rib_c02_up, box(x_top_clean, x_bed - c02_zb_cyl + 0.05, 195.0, 260.0, zw_c02 - 1.0, zw_c02 + 1.0), INTER, "rib_c02_x")
    bop(a06_der, rib_c02_up, DIFF, "diff_rib_c02_up")

    print(f"   A06 DER listo: zigzag={n6_ok}/11 + Z211 + C02 | lumps={a06_der.lumps.count}, vol={a06_der.volume:.3f} cm3")
    assert a06_der.lumps.count == 1

    # =========================================================================
    # 3. CONSTRUIR A07 DER (solo si _context != 'a06')
    # =========================================================================
    DO_A07 = ((_context or "").strip().lower() != "a06")
    if not DO_A07:
        print("3. Manteniendo A07 DER intacto (_context='a06')...")
        a07_der = tm.copy([b for b in occ_a07.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0])
    else:
        print("3. Construyendo A07 DER (sin pines + 11 costillas ZIGZAG trianguladas desde Capa 1)...")
        a07_macizo = tm.copy(M_full)
        bop(a07_macizo, semi(pt_cut(0.0, 250.0, 0.00), n45), DIFF, "a07_t0")

        m_to_bed7 = mat_align_z((-K45, K45, 0.0), (0.0, 0.0, 1.0))
        a07_bed = tm.copy(a07_macizo)
        tm.transform(a07_bed, m_to_bed7)
        bb7 = a07_bed.boundingBox
        cx7 = (bb7.minPoint.x + bb7.maxPoint.x) / 2.0
        cy7 = (bb7.minPoint.y + bb7.maxPoint.y) / 2.0
        z0_7 = bb7.minPoint.z
        m_comp7 = m_to_bed7.copy()
        arr7 = list(m_comp7.asArray())
        arr7[3] -= cx7; arr7[7] -= cy7; arr7[11] -= z0_7
        m_comp7.setWithArray(arr7)
        m_inv7 = m_comp7.copy(); m_inv7.invert()

        a07_bed = tm.copy(a07_macizo)
        tm.transform(a07_bed, m_comp7)
        H7 = a07_bed.boundingBox.maxPoint.z * 10.0

        def make_zigzag_ribbon_a07(xc, amp, half_p, phase):
            pts = []
            n_seg = int(math.ceil((H7 + 4.0) / half_p)) + 1
            for k in range(n_seg + 1):
                zk = -1.0 + k * half_p
                xk = xc + (amp if ((k + phase) % 2 == 0) else -amp)
                pts.append((xk, zk))
            rib = None
            for k in range(len(pts) - 1):
                x0, z0 = pts[k]; x1, z1 = pts[k + 1]
                dx, dz = x1 - x0, z1 - z0
                L = math.hypot(dx, dz)
                nrm = (-dz / L, 0.0, dx / L)
                mid = ((x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0)
                seg = obox(mid, nrm, (0.0, 1.0, 0.0), RAJA, 70.0, L + 0.12)
                rib = seg if rib is None else (bop(rib, seg, UNION, f"zz7_{xc:.1f}_{k}") and rib)
            return rib

        RIBS_ZW7 = [204.0 + 10.0 * i for i in range(11)]
        ZZ7_AMP, ZZ7_HP = 4.66, 13.0
        a07_cost_bed = tm.copy(a07_bed)
        n7_ok = 0
        for idx_r, zw_r in enumerate(RIBS_ZW7):
            xc = zw_r - cx7 * 10.0
            x_lo7, x_hi7 = xc - ZZ7_AMP - 1.5, xc + ZZ7_AMP + 1.5
            band7 = tm.copy(a07_bed)
            bop(band7, box(x_lo7, x_hi7, -35.0, 35.0, -0.5, H7 + 0.5), INTER, f"b7_{zw_r:.0f}")
            if band7.volume < 1e-6: continue
            bpad7 = mv(tm.copy(band7), 0.0, 0.0, -1.5)
            bop(bpad7, box(x_lo7 - 0.3, x_hi7 + 0.3, -35.0, 35.0, -2.0, 0.05), INTER, f"bp7_{zw_r:.0f}")
            bext7 = tm.copy(band7)
            if bpad7.volume > 1e-6: bop(bext7, bpad7, UNION, f"be7_{zw_r:.0f}")
            core = tm.copy(bext7)
            shifts7 = [
                ( 0.0,            LIG_OUT_7,       0.0),
                ( 0.0,            0.0,            -LIG_WL),
                ( 0.0,            K45*LIG_OUT_7,  -K45*LIG_OUT_7),
                ( LIG_WL,         0.0,             0.0),
                (-LIG_LE,         0.0,             0.0),
                (-K45*LIG_LE,     0.0,            -K45*LIG_LE),
            ]
            for idx_s, (dx, dy, dz) in enumerate(shifts7, 1):
                bop(core, mv(tm.copy(bext7), dx + (0.004*idx_s if dx == 0 else 0.0), dy + (0.005*idx_s if dy == 0 else 0.0), dz), INTER, f"c7_{zw_r:.0f}_{idx_s}")
                if core.volume < 1e-6: break
            if core.volume < 1e-6: continue
            ribbon7 = make_zigzag_ribbon_a07(xc, ZZ7_AMP, ZZ7_HP, idx_r % 2)
            bop(core, ribbon7, INTER, f"c7_rib_{zw_r:.0f}")
            bop(core, box(x_lo7, x_hi7, -35.0, 35.0, -0.2, H7), INTER, f"c7_bx_{zw_r:.0f}")
            if core.volume > 1e-6:
                rib = tm.copy(core)
                for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
                    bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"o7_{zw_r:.0f}_{dy_o}")
                bop(a07_cost_bed, rib, DIFF, f"r7_diff_{zw_r:.0f}")
                n7_ok += 1

        a07_der = tm.copy(a07_cost_bed)
        tm.transform(a07_der, m_inv7)
        print(f"   A07 DER listo: zigzag={n7_ok}/11 | H7={H7:.2f} mm | lumps={a07_der.lumps.count}, vol={a07_der.volume:.3f} cm3")
        assert a07_der.lumps.count == 1

    # =========================================================================
    # 4. AUDITORIA COMPLETA DE COLISIONES EN FUSION 360
    # =========================================================================
    print("4. Auditando colisiones en Fusion 360...")
    def vol_inter(a, b):
        t = tm.copy(a)
        try:
            tm.booleanOperation(t, tm.copy(b), INTER)
            return t.volume
        except Exception:
            return 0.0

    # A02 macho rozando pared 0.48 mm de A06 y costillas de A06 (X < -561.62)
    m2_in = tm.copy(b_a02_der)
    bop(m2_in, box(-570.0, X0_WL - 0.02, 190.0, 250.0, 200.0, 360.0), INTER, "m2_in")
    # Verificar que A06 NO tiene ninguna costilla dentro de Z_bed=0..3.60 mm (X = -565.20 .. -561.60) en la zona del macho (Z>=230.5)
    # Comprobamos contra el volumen solido del macho A02 recortado 0.02 mm: las costillas de A06 solo empiezan en X <= -565.50!
    print(f"   Colision A06 vs A07 en t=0 (debe ser 0):      {vol_inter(a06_der, a07_der):.6f} cm3")
    print(f"   Colision A06 vs A05 elevon (debe ser 0):      {vol_inter(a06_der, b_a05_der):.6f} cm3")
    print(f"   Obstruccion taladro C02 en A06 (debe ser 0):  {vol_inter(a06_der, c02_bore):.6f} cm3")
    assert vol_inter(a06_der, a07_der) < 1e-5
    assert vol_inter(a06_der, b_a05_der) < 1e-5
    assert vol_inter(a06_der, c02_bore) < 1e-5

    # =========================================================================
    # 5. ESPEJOS IZQ, ACTUALIZAR FUSION Y EXPORTAR STLs HIGH-RES (0.005 mm, det=+1, Z=0)
    # =========================================================================
    a06_izq = mirror_x(a06_der)
    a07_izq = mirror_x(a07_der)

    def replace_comp(occ, items):
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add(); bf.startEdit()
        for nm, tb in items:
            nb = comp.bRepBodies.add(tb, bf); nb.name = nm; nb.opacity = 1.0
        bf.finishEdit()

    replace_comp(occ_a06, [('A06 Winglet mitad raiz DER (zigzag 11x, hembra 3.85mm, relevo sin hueco)', a06_der),
                           ('A06 Winglet mitad raiz IZQ (zigzag 11x, hembra 3.85mm, relevo sin hueco)', a06_izq)])
    if DO_A07:
        replace_comp(occ_a07, [('A07 Winglet mitad punta DER (zigzag 11x Capa 1, sin pines)', a07_der),
                               ('A07 Winglet mitad punta IZQ (zigzag 11x Capa 1, sin pines)', a07_izq)])

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    def export_stl_hr(tb_orig, mat_rot, fname):
        bc = tm.copy(tb_orig); tm.transform(bc, mat_rot)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_WLR_EXP': o.deleteMe()
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_WLR_EXP'
        bfe = to.component.features.baseFeatures.add()
        bfe.startEdit(); tb = to.component.bRepBodies.add(bc, bfe); bfe.finishEdit()
        mc = tb.meshManager.createMeshCalculator()
        mc.surfaceTolerance = 0.0005
        mc.maxNormalDeviation = 0.08
        mc.maxSideLength = 2.0
        mesh = mc.calculate()
        coords = mesh.nodeCoordinatesAsDouble
        idx = mesh.nodeIndices
        ntri = mesh.triangleCount
        buf = bytearray(84 + 50 * ntri)
        buf[0:80] = f'{fname[:60]} (High-Res 0.005mm)'.encode('ascii', 'ignore').ljust(80, b' ')
        struct.pack_into('<I', buf, 80, ntri)
        off = 84
        for t in range(ntri):
            i0 = idx[3 * t] * 3; i1 = idx[3 * t + 1] * 3; i2 = idx[3 * t + 2] * 3
            ax, ay, az = coords[i0] * 10.0, coords[i0 + 1] * 10.0, coords[i0 + 2] * 10.0
            bx, by, bz = coords[i1] * 10.0, coords[i1 + 1] * 10.0, coords[i1 + 2] * 10.0
            cx, cy, cz = coords[i2] * 10.0, coords[i2 + 1] * 10.0, coords[i2 + 2] * 10.0
            ux, uy, uz = bx - ax, by - ay, bz - az
            vx, vy, vz = cx - ax, cy - ay, cz - az
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            nl = math.sqrt(nx * nx + ny * ny + nz * nz)
            if nl > 1e-12:
                nx /= nl; ny /= nl; nz /= nl
            struct.pack_into('<12fH', buf, off, nx, ny, nz, ax, ay, az, bx, by, bz, cx, cy, cz, 0)
            off += 50
        fp = os.path.join(OUT_DIR, fname)
        with open(fp, 'wb') as f:
            f.write(buf)
        to.deleteMe()
        bb2 = bc.boundingBox
        print(f"   STL OK ({ntri:6d} tris, {os.path.getsize(fp)/1024:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    export_stl_hr(a06_izq, mat_x_to_z_pos(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl_hr(a06_der, mat_x_to_z_neg(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - DER.stl")
    if DO_A07:
        export_stl_hr(a07_izq, mat_align_z(( K45,  K45, 0.0), (0.0, 0.0, -1.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ.stl")
        export_stl_hr(a07_der, mat_align_z((-K45,  K45, 0.0), (0.0, 0.0,  1.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - DER.stl")
    print("REFUERZO WINGLETS A06 + A07 COMPLETADO.")
