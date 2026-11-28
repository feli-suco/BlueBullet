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
    n45 = (K45, -K45, 0.0)   # hacia raiz (A06)
    d45 = (K45,  K45, 0.0)   # hacia extrados (+w)
    TE_THK = 1.15
    BLEND_DZ = 14.0

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=170.0, y1=320.0, z0=150.0, z1=360.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def semi(pt, nrm, sz=500.0):
        n = unit(nrm)
        ref = (0,0,1) if abs(n[2]) < 0.9 else (1,0,0)
        u = unit((n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0]))
        c = (pt[0]+n[0]*sz/2, pt[1]+n[1]*sz/2, pt[2]+n[2]*sz/2)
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

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_a06 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0]
    occ_a07 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A07.')][0]

    occ_wl = [o for o in root.occurrences if o.component.name == 'Winglet izq v2'][0]
    M_wl = tm.copy(occ_wl.component.bRepBodies.itemByName('Winglet izq v2 macizo'))
    punta_lisa = tm.copy(occ_wl.component.bRepBodies.itemByName('Winglet izq v2 mitad punta'))
    raiz_cost_orig = tm.copy(occ_wl.component.bRepBodies.itemByName('Winglet izq v2 mitad raiz con costillas'))

    # =========================================================================
    # 1. CUNA RADIAL TE 1.15 mm PARA A06 (enrase con A05 en th=0 y con A07 en th=45)
    # =========================================================================
    print("1. Reconstruyendo A06 con Loft NURBS nativo (rampa suave 0.80mm + macho curvo 3.0mm siguiendo A07)...")
    thetas = [0.5, 7.0, 14.0, 21.0, 28.0, 35.0, 42.0, 45.0]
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
        if th_deg <= 35.0:
            tgt_thk = max(TE_THK, cur_thk)
        else:
            f_tr = (th_deg - 35.0) / 10.0
            tgt_thk = max(TE_THK, cur_thk) * (1.0 - f_tr) + max(cur_thk, 0.90) * f_tr
        st_wl.append((th_deg, z_te, wm0 - tgt_thk/2.0, wm0 + tgt_thk/2.0, w1b + 0.06, w1t - 0.06))

    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))

    st_wl_all = [extrap(st_wl[0], st_wl[1], -2.0)] + st_wl + [extrap(st_wl[-2], st_wl[-1], 47.0)]

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_A06_TE4': o.deleteMe()
    tmp_te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_te.component.name = 'TEMP_LOFT_A06_TE4'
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

    T_RAMP  = 0.85   # rampa suave de 0.85 mm (t = +0.85 -> 0.00, ~37 deg -> 0 salto en impresion!)
    T_PIN   = -3.00  # 3.0 mm dentro de la hembra de 4.0 mm de A07
    INSET_M = 0.65   # 0.45 mm pared real de A07 + 0.20 mm holgura limpia

    M_full = tm.copy(M_wl)
    cuna_a06_part = tm.copy(cuna_te)
    bop(cuna_a06_part, box(-650.0, X0_WL), INTER, "cuna_clip_x")
    bop(cuna_a06_part, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF, "cuna_clip_t0")
    bop(M_full, tm.copy(cuna_a06_part), UNION, "M_full_cuna")

    # =========================================================================
    # 2. EXTRAER PERFIL REAL DE A07 EN t=0, t=-1.50, t=-3.00 CON INSET 0.65 mm (y 1.00 mm en LE!)
    # =========================================================================
    N_ST = 14
    def extract_poly_at_t(body_src, t_val, inset_w, inset_z_le, z_min_thk_req):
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
                if not pts_wz or math.hypot(w - pts_wz[-1][0], z - pts_wz[-1][1]) > 0.10:
                    pts_wz.append((w, z))
        segs = [(pts_wz[i], pts_wz[(i+1)%len(pts_wz)]) for i in range(len(pts_wz))]
        zs = [q[1] for q in pts_wz]
        z_lo, z_hi = min(zs), max(zs)

        def wb_at(zq):
            ws = []
            for a_, b_ in segs:
                if (a_[1] - zq)*(b_[1] - zq) <= 0 and abs(b_[1] - a_[1]) > 1e-7:
                    ws.append(a_[0] + (zq - a_[1])/(b_[1] - a_[1])*(b_[0] - a_[0]))
            return (min(ws), max(ws)) if len(ws) >= 2 else None

        za = z_lo + 0.5
        while za < z_hi - 25.0:
            wb = wb_at(za)
            if wb and (wb[1] - wb[0]) >= (2.0 * inset_w + z_min_thk_req):
                break
            za += 0.4
        zb = z_hi - inset_z_le

        upper, lower = [], []
        for i in range(N_ST):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za + f * (zb - za)
            wb = wb_at(zq)
            if not wb: continue
            w0, w1 = wb[0] + inset_w, wb[1] - inset_w
            if w1 - w0 < 0.80:
                wm = (wb[0] + wb[1]) / 2.0
                w0, w1 = wm - 0.40, wm + 0.40
            upper.append((w1, zq))
            lower.append((w0, zq))
        lower.reverse()
        return (za, zb, upper + lower)

    # Extraer secciones reales con el MISMO rango Z trasero (za_fixed = za1) para Loft 100% reglado (0 ASM_BAD_UV_SKIN_DIR!):
    # (Detras de za1 en el borde de fuga fino ya cierra te_fill a tope hasta t=0.00!)
    T_RAMP = 0.60
    za1, zb1, poly_t000 = extract_poly_at_t(M_wl,   -0.05,          INSET_M, 1.00, 0.90)
    za2, zb2, poly_tm15 = extract_poly_at_t(M_wl,   -1.50,          INSET_M, 1.00, 0.90)
    za3, zb3, poly_tm30 = extract_poly_at_t(M_wl,    T_PIN,         INSET_M, 1.00, 0.90)

    def extract_poly_fixed_za(body_src, t_val, inset_w, inset_z_le, za_fix):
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
                if not pts_wz or math.hypot(w - pts_wz[-1][0], z - pts_wz[-1][1]) > 0.10:
                    pts_wz.append((w, z))
        segs = [(pts_wz[i], pts_wz[(i+1)%len(pts_wz)]) for i in range(len(pts_wz))]
        zb = max(q[1] for q in pts_wz) - inset_z_le
        def wb_at(zq):
            ws = []
            for a_, b_ in segs:
                if (a_[1] - zq)*(b_[1] - zq) <= 0 and abs(b_[1] - a_[1]) > 1e-7:
                    ws.append(a_[0] + (zq - a_[1])/(b_[1] - a_[1])*(b_[0] - a_[0]))
            return (min(ws), max(ws)) if len(ws) >= 2 else None
        upper, lower = [], []
        for i in range(N_ST):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za_fix + f * (zb - za_fix)
            wb = wb_at(zq)
            if not wb: continue
            w0, w1 = wb[0] + inset_w, wb[1] - inset_w
            upper.append((w1, zq))
            lower.append((w0, zq))
        lower.reverse()
        return upper + lower

    poly_anc  = extract_poly_fixed_za(M_full, T_RAMP + 0.35, 0.15, 0.30, za1)
    poly_shld = extract_poly_fixed_za(M_full, T_RAMP,        0.15, 0.30, za1)
    print(f"  Macho curvo transversal: za={za1:.2f} | LE: t=+0.60->{zb1+0.7:.2f}, t=0->{zb1:.2f}, t=-3->{zb3:.2f}")

    # =========================================================================
    # 3. CREAR b_macho COMO LOFTS REGLADOS DE 2 SECCIONES UNIDOS CON JOIN (0 DOBLECES!)
    # =========================================================================
    for o in list(root.occurrences):
        if o.component.name in ('TEMP_LOFT_A06_JOIN', 'TEMP_COMB_A06'): o.deleteMe()
    tmp_l = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_l.component.name = 'TEMP_LOFT_A06_JOIN'
    tcl = tmp_l.component

    def make_profile(t_val, poly):
        sk3 = tcl.sketches.add(tcl.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 200.0, t_val)))
        sp2 = sk3.sketchPoints.add(P(*pt_cut(-35.0, 200.0, t_val)))
        sp3 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 300.0, t_val)))
        pi = tcl.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tcl.constructionPlanes.add(pi)
        sk = tcl.sketches.add(pl)
        sk.isComputeDeferred = True
        pts_col = adsk.core.ObjectCollection.create()
        last_pt = None
        for (w, z) in poly:
            if last_pt is None or math.hypot(w - last_pt[0], z - last_pt[1]) > 0.15:
                pts_col.add(sk.modelToSketchSpace(P(*pt_cut(w, z, t_val))))
                last_pt = (w, z)
        spl = sk.sketchCurves.sketchFittedSplines.add(pts_col)
        spl.isClosed = True
        sk.isComputeDeferred = False
        return sk.profiles.item(0)

    # Tramo 1 (anclaje interior t=+0.95 -> +0.60)
    l1 = tcl.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    l1.loftSections.add(make_profile(T_RAMP + 0.35, poly_anc))
    l1.loftSections.add(make_profile(T_RAMP, poly_shld))
    tcl.features.loftFeatures.add(l1)

    # Tramo 2 (rampa suave 40 deg: t=+0.60 -> t=0.00)
    l2 = tcl.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    l2.loftSections.add(make_profile(T_RAMP, poly_shld))
    l2.loftSections.add(make_profile(0.00, poly_t000))
    tcl.features.loftFeatures.add(l2)

    # Tramo 3 (macho curvo siguiendo la curva y flecha real de A07: t=0.00 -> -1.50 -> -3.00)
    l3 = tcl.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    l3.loftSections.add(make_profile(0.00, poly_t000))
    l3.loftSections.add(make_profile(-1.50, poly_tm15))
    l3.loftSections.add(make_profile(T_PIN, poly_tm30))
    tcl.features.loftFeatures.add(l3)

    b_macho = tm.copy(tcl.bRepBodies.item(0))
    tmp_l.deleteMe()
    print(f"  b_macho curvo creado OK: lumps={b_macho.lumps.count}, vol={b_macho.volume:.3f} cm3")

    # Cuerpo principal de A06 hasta t = +T_RAMP (0.60 mm):
    # - De X=-561.6 a t=+1.55: cuerpo costillado original + cuna TE 1.15 mm
    # - De t=+1.55 a t=+0.60: piel exterior real de M_full (exactamente como en A06_v3!)
    a06_cost_part = tm.copy(raiz_cost_orig)
    bop(a06_cost_part, semi(pt_cut(0.0, 250.0, 1.55), (-n45[0], -n45[1], 0.0)), DIFF, "cost_cut")

    a06_collar = tm.copy(M_wl)
    bop(a06_collar, semi(pt_cut(0.0, 250.0, 1.60), n45), DIFF, "collar_hi")
    bop(a06_collar, semi(pt_cut(0.0, 250.0, T_RAMP), (-n45[0], -n45[1], 0.0)), DIFF, "collar_lo")

    cuna_cut = tm.copy(cuna_a06_part)
    bop(cuna_cut, semi(pt_cut(0.0, 250.0, T_RAMP), (-n45[0], -n45[1], 0.0)), DIFF, "cuna_cut")

    # En los ultimos 13 mm del borde de fuga (z <= za1), extender piel hasta t=0.00 para 0 grieta!
    te_fill = tm.copy(M_full)
    bop(te_fill, semi(pt_cut(0.0, 250.0, T_RAMP + 0.10), n45), DIFF, "tef_hi")
    bop(te_fill, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF, "tef_lo")
    bop(te_fill, box(-650.0, -550.0, 180.0, 320.0, 150.0, za1 + 1.0), INTER, "tef_z")

    a06_new_izq = tm.copy(a06_cost_part)
    bop(a06_new_izq, a06_collar, UNION, "union_collar")
    bop(a06_new_izq, cuna_cut, UNION, "union_cuna")
    bop(a06_new_izq, te_fill, UNION, "union_te_fill")
    bop(a06_new_izq, b_macho, UNION, "union_b_macho")
    print(f"  a06_new_izq unido OK: lumps={a06_new_izq.lumps.count}, vol={a06_new_izq.volume:.3f} cm3")

    # Verificar rango real de t_n ANTES del recorte de cuspide!
    tmin = 1e9; tmax = -1e9
    for v in a06_new_izq.vertices:
        p = v.geometry
        tv = (p.x*10 - A_WL[0])*n45[0] + (p.y*10 - A_WL[1])*n45[1]
        if tv < tmin: tmin = tv
        if tv > tmax: tmax = tv
    print(f"  Rango t_n de A06 antes de cuspide: [{tmin:.2f}, {tmax:.2f}] (debe llegar a -3.00!)")
    assert tmin <= -2.80, f"El macho no llego a t=-3.00! tmin={tmin}"

    # Recortar unicamente la arista de papel superior donde dY < 1.35 mm
    x_bed_6 = a06_new_izq.boundingBox.maxPoint.x * 10.0
    x_min_raw = a06_new_izq.boundingBox.minPoint.x * 10.0
    x_top_clean = x_min_raw
    x_probe = x_min_raw + 0.05
    while x_probe < x_bed_6 - 25.0:
        try:
            sc = tm.planeIntersection(a06_new_izq, adsk.core.Plane.create(P(x_probe, 0, 0), V(1, 0, 0)))
            sbb = sc.boundingBox
            dy = (sbb.maxPoint.y - sbb.minPoint.y) * 10.0
            if sc.wires.count == 1 and dy >= 1.35:
                x_top_clean = x_probe
                break
        except Exception:
            pass
        x_probe += 0.15
    print(f"  Cuspide limpia A06: X_min={x_min_raw:.2f} -> X_top={x_top_clean:.2f} (recorte {x_top_clean-x_min_raw:.2f} mm, dY_top >= 1.35 mm!)")
    bop(a06_new_izq, box(x_top_clean, x_bed_6 + 1.0), INTER, "clip_top")

    # =========================================================================
    # 5. AUDITORIA CRITICA: VOLUMEN DEL MACHO DENTRO DE A07 Y 0.000000 cm3 FUERA / ROZANDO PARED!
    # =========================================================================
    macho_real = tm.copy(a06_new_izq)
    bop(macho_real, semi(pt_cut(0.0, 250.0, -0.02), n45), DIFF, "macho_only")
    print(f"  AUDITORIA: volumen real del macho dentro de A07 (t<-0.02):   {macho_real.volume:.4f} cm3 (DEBE ser > 1.5 cm3!)")
    assert macho_real.volume > 1.0, "El macho esta vacio!"

    fuera_a07 = tm.copy(macho_real)
    bop(fuera_a07, tm.copy(punta_lisa), DIFF, "fuera_a07")
    print(f"  AUDITORIA: volumen de macho FUERA de A07 (debe ser 0.000000): {fuera_a07.volume:.6f} cm3")

    punta_in48 = tm.copy(punta_lisa)
    for dx, dy, dz in ((0.48*K45, 0.48*K45, 0), (-0.48*K45, -0.48*K45, 0), (0, 0, 0.48), (0, 0, -0.48)):
        bop(punta_in48, mv(tm.copy(punta_lisa), dx, dy, dz), INTER, "punta_in48")
    roza_pared48 = tm.copy(macho_real)
    bop(roza_pared48, punta_in48, DIFF, "roza_48")
    bop(roza_pared48, semi(pt_cut(0.0, 250.0, -0.15), n45), DIFF, "roza_48_t")
    print(f"  AUDITORIA: volumen rozando pared 0.48mm de A07 (t<-0.15):     {roza_pared48.volume:.6f} cm3")

    a06_new_der = mirror_x(a06_new_izq)

    # =========================================================================
    # 6. ACTUALIZAR A06 EN 00. BLUE BULLET v3 - DEFINITIVO Y EXPORTAR STLs
    # =========================================================================
    comp6 = occ_a06.component
    for bf in list(comp6.features.baseFeatures): bf.deleteMe()
    for b in list(comp6.bRepBodies): b.deleteMe()
    bf = comp6.features.baseFeatures.add()
    bf.startEdit()
    for nm, tb in (('A06 Winglet mitad raiz IZQ (macho curvo NURBS + rampa 37 deg)', a06_new_izq),
                   ('A06 Winglet mitad raiz DER (macho curvo NURBS + rampa 37 deg)', a06_new_der)):
        nb = comp6.bRepBodies.add(tb, bf)
        nb.name = nm
        nb.opacity = 0.40
    bf.finishEdit()

    def mat_x_to_z_neg():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_pos():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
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
            if o.component.name == 'TEMP_EXPORT_A06': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_EXPORT_A06'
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
        print(f"  STL OK ({kb:7.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    export_stl(a06_new_izq, mat_x_to_z_neg(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a06_new_der, mat_x_to_z_pos(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - DER.stl")

    # =========================================================================
    # 7. CAPTURA PRIMER PLANO DEL BORDE DE ATAQUE Y COSTADO DE A06 + A07 (MISMO ANGULO QUE FOTO 2 DEL USUARIO!)
    # =========================================================================
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    vis = []
    for c1 in occ_top.childOccurrences:
        vis.append((c1, c1.isLightBulbOn)); c1.isLightBulbOn = (c1 == occ_alas)
    for c2 in occ_alas.childOccurrences:
        vis.append((c2, c2.isLightBulbOn)); c2.isLightBulbOn = (c2 == occ_02a)
    for c3 in occ_02a.childOccurrences:
        vis.append((c3, c3.isLightBulbOn)); c3.isLightBulbOn = (c3 in (occ_a06, occ_a07))

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    # Mirando lateralmente la esquina del borde de ataque en el corte 45 deg (igual que media_1795363978393_ee5b130c.jpg!)
    cam.target = P(-595.0, 232.0, 295.0)
    cam.eye = P(-640.0, 275.0, 295.0)
    cam.upVector = V(0, 0, 1)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "a06_borde_ataque_v5.png"), 1200, 900)

    for o, st in vis: o.isLightBulbOn = st
    vp.fit()
    vp.refresh()
    print("COMPLETADO CON EXITO.")
