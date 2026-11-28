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
    A_WL = (X0_WL, Y0_WL + R_WL, 0.0)   # (-561.6, 263.77, 0.0)
    K45 = math.sqrt(0.5)
    n45 = (K45, -K45, 0.0)              # normal del corte 45 deg apuntando hacia la raiz (A06)
    d45 = (K45,  K45, 0.0)              # vector de espesor en el corte 45 deg (hacia extrados)
    RAJA = 0.08
    TE_THK = 1.15
    BLEND_DZ = 14.0

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=-200.0, y1=350.0, z0=-200.0, z1=400.0):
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
    # PARTE 1: RECONSTRUIR A07 (WINGLET MITAD PUNTA)
    #   - Costillas nacen abiertas en +Y (cara interior del winglet) y crecen hacia -Y a 42 deg!
    #   - Como el winglet se inclina hacia +Y (+0.48 mm/mmZ), la pared opuesta (-Y) VIENE AL ENCUENTRO:
    #     velocidad de cruce = 0.90 + 0.48 = 1.38 mm/mmZ -> en solo 11 mm (Z=4 -> Z=15 mm) cruzan 100% DE PIEL A PIEL!
    #   - Ademas la cara exterior visible (-Y) queda 100% LISA sin lineas de costilla!
    # =========================================================================
    print("1. Reconstruyendo A07 con costillado rapido de piel a piel (arranque 42 deg desde cara interior +Y)...")
    m_to_bed = adsk.core.Matrix3D.create()
    m_to_bed.setWithArray([
        0.0,  0.0,  1.0, 0.0,
        K45,  K45,  0.0, 0.0,
       -K45,  K45,  0.0, 0.0,
        0.0,  0.0,  0.0, 1.0
    ])
    a07_bed = tm.copy(punta_lisa)
    tm.transform(a07_bed, m_to_bed)
    bb7 = a07_bed.boundingBox
    cx7 = (bb7.minPoint.x + bb7.maxPoint.x) / 2.0
    cy7 = (bb7.minPoint.y + bb7.maxPoint.y) / 2.0
    z0_7 = bb7.minPoint.z
    m_shift = adsk.core.Matrix3D.create()
    m_shift.translation = V(-cx7, -cy7, -z0_7)
    tm.transform(a07_bed, m_shift)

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

    # Calcular volumen seguro de costillas 'techo_a07' en 2 segundos (sobre a07_bed de 5 caras -> 0 timeout!):
    # 1) Proteger -Y (cara exterior visible), +Z (punta superior) y +-X (TE/LE) con LIG7 = 0.90 mm
    #    SIN desplazar hacia -Y (asi +Y queda ya a ras de la piel superior!)
    # 2) Unir UNA sola copia desplazada +3.5 mm en +Y (con -0.05 en Z para 0 coplanaridad) -> abre 100% hacia +Y
    #    sin estrechar X ni crear ninguna rendija desconectada en el borde de fuga!
    LIG7 = 0.90
    techo_a07 = tm.copy(a07_bed)
    for idx_d, (dx, dy, dz) in enumerate((
        (0.0,  1.0, 0.0),          # protege -Y (cara exterior visible!)
        (0.0,  0.0, -1.0),         # protege +Z (punta superior!)
        (0.0,  K45, -K45),         # protege esquina (-Y, +Z)
        (1.0,  0.0, 0.0),          # protege -X (TE)
        (-1.0, 0.0, 0.0),          # protege +X (LE)
        (K45,  K45, 0.0),          # protege (-X, -Y)
        (-K45, K45, 0.0),          # protege (+X, -Y)
    ), 1):
        dz_off = dz * LIG7 if dz != 0 else -0.015 * idx_d
        tm.booleanOperation(techo_a07, mv(tm.copy(a07_bed), dx*LIG7, dy*LIG7, dz_off), INTER)
    tm.booleanOperation(techo_a07, mv(tm.copy(techo_a07), 0.0, 3.5, -0.05), UNION)

    def sec_bounds_z(body, z_mm):
        sc = tm.planeIntersection(body, adsk.core.Plane.create(P(0, 0, z_mm), V(0, 0, 1)))
        sbb = sc.boundingBox
        return sbb.minPoint.x*10, sbb.maxPoint.x*10, sbb.minPoint.y*10, sbb.maxPoint.y*10

    xte4, xle4, ylo4, yhi4 = sec_bounds_z(a07_bed, 4.0)
    xte50, xle50, ylo50, yhi50 = sec_bounds_z(a07_bed, 50.0)
    print(f"  A07 Z=4:  TE={xte4:.2f}, LE={xle4:.2f}, Y=[{ylo4:.2f},{yhi4:.2f}]")
    print(f"  A07 Z=50: TE={xte50:.2f}, LE={xle50:.2f}, Y=[{ylo50:.2f},{yhi50:.2f}]")

    # 1) Hembra lisa (Z <= 4.0 mm) + RAMPA DE ARRANQUE EN ANGULO 42 DEG desde +Y hacia -Y!
    #    En Z = 4.0 mm: el borde en +Y esta en yhi4 = -3.97 mm.
    #    La frontera permitida avanza hacia -Y a razon dY/dZ = -0.90 (42 deg exactos respecto a la vertical!):
    #      Y >= (yhi4 + 0.5) - 0.90 * (Z - 4.0)
    #    Prohibido: (Y - (yhi4 + 0.5)) + 0.90 * (Z - 4.0) < 0  =>  normal prohibida = (0, -1, -0.90)!
    #    Comprobacion:
    #      Z =  4.0: Y >= -3.47 (fuera -> profundidad 0 mm, hembra 100% lisa!)
    #      Z = 10.0: Y >= -8.87 (entra 8 mm hacia -Y!)
    #      Z = 16.0: Y >= -14.27 (en Z=16 el intrados ya esta en Y=-13.2 -> YA CRUZO EL 100% DE PIEL A PIEL!!)
    Z_HEMBRA = 4.0
    n_arranque = unit((0.0, -1.0, -0.90))
    tm.booleanOperation(techo_a07, semi((0.0, yhi4 + 0.5, Z_HEMBRA), n_arranque), DIFF)
    tm.booleanOperation(techo_a07, box(-100.0, 100.0, -40.0, 40.0, -10.0, Z_HEMBRA), DIFF)
    tm.booleanOperation(techo_a07, box(-100.0, 100.0, -40.0, 40.0, 61.5, 80.0), DIFF)

    # 2) Fronteras TE (+14.0 mm) y LE (-3.5 mm) biseladas a 40 deg hacia +Y (cara donde nacen las ranuras!)
    #    Asi toda costilla que arranque junto al TE o LE nace progresivamente desde +Y hacia -Y!
    n_te_in = unit((46.0, 0.0, -(xte50 - xte4)))
    p_te_lim = (xte4 + 16.0, yhi4, 4.0)
    n_te_cut = unit((-n_te_in[0], -0.55, -n_te_in[2]))   # mas restrictivo hacia -Y -> cuña desde +Y!
    tm.booleanOperation(techo_a07, semi(p_te_lim, n_te_cut), DIFF)

    n_le_out = unit((46.0, 0.0, -(xle50 - xle4)))
    p_le_lim = (xle4 - 3.5, yhi4, 4.0)
    n_le_cut = unit((n_le_out[0], -0.55, n_le_out[2]))   # mas restrictivo hacia -Y -> cuña desde +Y!
    tm.booleanOperation(techo_a07, semi(p_le_lim, n_le_cut), DIFF)

    # 3) Costillas cruzadas a +-45 deg en XZ (paso 26 mm)
    PASO_A07 = 26.0
    a07_cost_bed = tm.copy(a07_bed)
    n_ribs = 0
    for sgn in (1.0, -1.0):
        nrm = (K45, 0.0, sgn * K45)
        for k in range(-6, 7):
            d = k * PASO_A07 + (6.5 if sgn > 0 else -6.5)
            c_rib = (d * nrm[0], 0.0, d * nrm[2])
            sl = obox(c_rib, nrm, (0, 1, 0), RAJA, 80.0, 220.0)
            tm.booleanOperation(sl, tm.copy(techo_a07), INTER)
            if sl.volume > 1e-6:
                tm.booleanOperation(a07_cost_bed, sl, DIFF)
                n_ribs += 1
    print(f"  A07 costillado OK: {n_ribs} ranuras +-45 deg, lumps={a07_cost_bed.lumps.count}, vol={a07_cost_bed.volume:.3f} cm3")

    bad_a07 = []
    z_chk = 0.4
    while z_chk < H7 - 0.3:
        sc = tm.planeIntersection(a07_cost_bed, adsk.core.Plane.create(P(0, 0, z_chk), V(0, 0, 1)))
        if sc.wires.count != 1:
            bad_a07.append((round(z_chk, 2), sc.wires.count))
        z_chk += 0.4
    print(f"  Check wires A07 (0.4..{H7-0.3:.1f}mm): {len(bad_a07)} capas != 1 wire -> {bad_a07[:10]}")

    a07_new_izq = tm.copy(a07_cost_bed)
    tm.transform(a07_new_izq, m_inv_7)
    a07_new_der = mirror_x(a07_new_izq)

    # =========================================================================
    # PARTE 2: RECONSTRUIR A06 (WINGLET MITAD RAIZ) CON UNION A TOPE 0.00 mm CONTRA A07!
    #   - Cuerpo exterior de A06 llega COMPLETO hasta t = 0.00 mm (plano exacto donde nace A07 -> 0.00 mm grieta!)
    #   - Incluye la cuna TE 1.15 mm desde X=-561.6 (enrase con A05) hasta t = 0.00 mm (enrase con A07!)
    #   - Macho continuo por Loft CAD desde t = 0.00 mm hacia adentro de A07:
    #       t = +0.05..0.00 -> t = -0.55 (rampa de entrada 0 -> 0.60 mm hacia adentro -> 0 voladizo!)
    #       t = -0.55 -> t = -3.40 (macho recto de 2.85 mm con inset 0.60 mm -> entra holgado en la hembra 4.0 mm de A07!)
    #   - Cero escalon en borde de ataque y cero grieta en borde de fuga!
    # =========================================================================
    print("2. Reconstruyendo A06 con union a tope 0.00 mm en t=0 y macho Loft hacia adentro de A07...")

    # 2A) Construir cuna radial TE 1.15 mm desde th = -2 deg hasta th = 46 deg (cubre hasta t = 0.00 mm exacto!)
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
        # En th=45 deg, hacer que coincida exacto con el perfil de A07 en t=0 (cur_thk o TE_THK)!
        # Nota: en th=45 deg, A07 mide ~0.73 en +0.2 y ~1.24 en +1.0; poner 1.15 en th=0..35 y fundirlo a cur_thk en 45 deg
        # o mejor: mantener max(TE_THK, cur_thk) en 0..38 deg y transicion limpia hasta th=45 deg para enrase 0 escalon con A07!
        if th_deg <= 35.0:
            tgt_thk = max(TE_THK, cur_thk)
        else:
            f_tr = (th_deg - 35.0) / 10.0  # 0 en 35 deg -> 1 en 45 deg
            tgt_thk = max(TE_THK, cur_thk) * (1.0 - f_tr) + max(cur_thk, 0.90) * f_tr
        st_wl.append((th_deg, z_te, wm0 - tgt_thk/2.0, wm0 + tgt_thk/2.0, w1b + 0.06, w1t - 0.06))

    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))

    st_wl_all = [extrap(st_wl[0], st_wl[1], -2.0)] + st_wl + [extrap(st_wl[-2], st_wl[-1], 47.0)]

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_A06_TE2': o.deleteMe()
    tmp_te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_te.component.name = 'TEMP_LOFT_A06_TE2'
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
    cuna_te_a06 = tm.copy(tcte.bRepBodies.item(0))
    tmp_te.deleteMe()

    # 2B) Cuerpo base de A06:
    #     - De X = -561.60 hasta t = +1.50 mm: conserva las costillas, cajeras AP03 y perno elevon de raiz_cost_orig!
    #     - De t = +1.50 mm hasta t = 0.00 mm (plano exacto de A07!): piel exterior COMPLETA de M_wl (sin estrechar!),
    #       reemplazando la vieja rampa escalonada que dejaba grieta!
    a06_cost_part = tm.copy(raiz_cost_orig)
    tm.booleanOperation(a06_cost_part, semi(pt_cut(0.0, 250.0, 1.55), (-n45[0], -n45[1], 0.0)), DIFF)

    a06_collar_ext = tm.copy(M_wl)
    tm.booleanOperation(a06_collar_ext, semi(pt_cut(0.0, 250.0, 1.60), n45), DIFF)                  # t <= +1.60 (solapa 0.05 mm con a06_cost_part)
    tm.booleanOperation(a06_collar_ext, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF)  # t >= 0.00 (a ras 0.00 mm de A07!)

    # Unir cuerpo costillado + collar exterior hasta t=0 + cuna TE 1.15 mm (recortada a X <= -561.60 y t >= 0.00!)
    tm.booleanOperation(cuna_te_a06, box(-650.0, X0_WL, 180.0, 320.0, 150.0, 360.0), INTER)
    tm.booleanOperation(cuna_te_a06, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF)

    a06_body = tm.copy(a06_cost_part)
    tm.booleanOperation(a06_body, a06_collar_ext, UNION)
    tm.booleanOperation(a06_body, cuna_te_a06, UNION)

    # 2C) Macho continuo por Loft CAD NACIDO EN t = 0.00 mm hacia adentro de A07 (t = 0.00 -> -3.40 mm):
    #     Medimos el contorno EXACTO de la cara superior t = 0.00 mm de A07 (punta_lisa) para que el macho
    #     entre con holgura EXACTA de 0.60 mm dentro de la pared de A07 (0.45 mm pared + 0.15 mm holgura pegamento!)
    sc_cut = tm.planeIntersection(punta_lisa, adsk.core.Plane.create(P(*pt_cut(0.0, 0.0, -0.05)), V(*n45)))
    w_wire = sc_cut.wires.item(0)
    pts_wz = []
    for ce in w_wire.coEdges:
        ev = ce.edge.evaluator
        ok, t0, t1 = ev.getParameterExtents()
        ok, ps = ev.getStrokes(t0, t1, 0.001)
        ps = list(ps)
        if ce.isOpposedToEdge:
            ps.reverse()
        for q in ps:
            w = (q.x*10 - A_WL[0])*d45[0] + (q.y*10 - A_WL[1])*d45[1]
            z = q.z*10
            if not pts_wz or math.hypot(w - pts_wz[-1][0], z - pts_wz[-1][1]) > 0.15:
                pts_wz.append((w, z))

    segs_wz = [(pts_wz[i], pts_wz[(i+1)%len(pts_wz)]) for i in range(len(pts_wz))]
    zs_all = [q[1] for q in pts_wz]
    z_lo, z_hi = min(zs_all), max(zs_all)
    def w_bounds_at_z(z_q):
        ws = []
        for a_, b_ in segs_wz:
            if (a_[1] - z_q) * (b_[1] - z_q) <= 0 and abs(b_[1] - a_[1]) > 1e-7:
                ws.append(a_[0] + (z_q - a_[1]) / (b_[1] - a_[1]) * (b_[0] - a_[0]))
        return (min(ws), max(ws)) if len(ws) >= 2 else None

    INSET_M = 0.65   # 0.45 mm pared de A07 + 0.20 mm holgura limpia de montaje!
    z_m_lo = z_lo + 1.0
    while z_m_lo < z_hi - 20.0:
        wb = w_bounds_at_z(z_m_lo)
        if wb and (wb[1] - wb[0]) >= (2.0 * INSET_M + 0.90):
            break
        z_m_lo += 0.5
    z_m_hi = z_hi - INSET_M - 0.5
    print(f"  Seccion real A07 en t=0: z=[{z_lo:.2f},{z_hi:.2f}] | Macho A06: z=[{z_m_lo:.2f},{z_m_hi:.2f}] (inset={INSET_M}mm)")

    N_ST = 32
    def sample_poly(za, zb, inset_w):
        upper, lower = [], []
        for i in range(N_ST):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za + f * (zb - za)
            wb = w_bounds_at_z(zq)
            if not wb: continue
            w0, w1 = wb[0] + inset_w, wb[1] - inset_w
            if w1 - w0 < 0.75:
                wm = (wb[0] + wb[1]) / 2.0
                w0, w1 = wm - 0.375, wm + 0.375
            upper.append((w1, zq))
            lower.append((w0, zq))
        lower.reverse()
        return upper + lower

    poly_in = sample_poly(z_m_lo, z_m_hi, INSET_M)
    # Extruir el macho desde t = +0.20 (bien anclado dentro de a06_body) hasta t = -3.20 mm (3.2 mm de insercion en hembra 4.0 mm!)
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_A06_PIN': o.deleteMe()
    tmp_p = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_p.component.name = 'TEMP_LOFT_A06_PIN'
    tcp = tmp_p.component

    def make_sk(t_val, poly):
        sk3 = tcp.sketches.add(tcp.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 200.0, t_val)))
        sp2 = sk3.sketchPoints.add(P(*pt_cut(-35.0, 200.0, t_val)))
        sp3 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 300.0, t_val)))
        pi = tcp.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tcp.constructionPlanes.add(pi)
        sk = tcp.sketches.add(pl)
        pts2 = [sk.modelToSketchSpace(P(*pt_cut(w, z, t_val))) for (w, z) in poly]
        lines = sk.sketchCurves.sketchLines
        for i in range(len(pts2)):
            lines.addByTwoPoints(pts2[i], pts2[(i+1)%len(pts2)])
        return sk.profiles.item(0)

    p0 = make_sk(0.25, poly_in)
    p1 = make_sk(-3.20, poly_in)
    lp = tcp.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lp.loftSections.add(p0); lp.loftSections.add(p1)
    tcp.features.loftFeatures.add(lp)
    b_pin = tm.copy(tcp.bRepBodies.item(0))
    tmp_p.deleteMe()

    a06_new_izq = tm.copy(a06_body)
    tm.booleanOperation(a06_new_izq, b_pin, UNION)

    # Recortar cuspide ultra-fina de A06 donde dY < 1.35 mm para garantizar 0 zonas grises sin laminar arriba!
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
    tm.booleanOperation(a06_new_izq, box(x_top_clean, x_bed_6 + 1.0, 180.0, 320.0, 150.0, 360.0), INTER)

    a06_new_der = mirror_x(a06_new_izq)

    # =========================================================================
    # PARTE 3: ACTUALIZAR A06 Y A07 EN 00. BLUE BULLET v3 - DEFINITIVO + EXPORTAR STLs
    # =========================================================================
    def replace_02a(occ, bodies_named):
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        for nm, tb in bodies_named:
            nb = comp.bRepBodies.add(tb, bf)
            nb.name = nm
            nb.opacity = 0.40
        bf.finishEdit()

    replace_02a(occ_a06, [('A06 Winglet mitad raiz IZQ (enrase 0mm + macho 3.2mm)', a06_new_izq),
                          ('A06 Winglet mitad raiz DER (enrase 0mm + macho 3.2mm)', a06_new_der)])
    replace_02a(occ_a07, [('A07 Winglet mitad punta IZQ (costillado piel a piel 42 deg)', a07_new_izq),
                          ('A07 Winglet mitad punta DER (costillado piel a piel 42 deg)', a07_new_der)])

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
            if o.component.name == 'TEMP_EXPORT_WL': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_EXPORT_WL'
        tc = tmp_e.component
        bf = tc.features.baseFeatures.add()
        bf.startEdit()
        tc.bRepBodies.add(b_copy, bf)
        bf.finishEdit()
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
    export_stl(a07_new_izq, mat_align_z((-K45, K45, 0.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a07_new_der, mat_align_z(( K45, K45, 0.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - DER.stl")

    # =========================================================================
    # PARTE 4: CAPTURA DE VERIFICACION DE LA UNION A06 + A07 AL 40% (MISMO ANGULO QUE EL USUARIO!)
    # =========================================================================
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.target = P(-600.0, 245.0, 250.0)
    cam.eye = P(-730.0, 260.0, 250.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "winglet_a06_a07_union_v3.png"), 1200, 900)
    print("COMPLETADO CON EXITO.")
