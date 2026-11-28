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
    TE_THK = 1.15      # Mismo espesor exacto que los elevones A04/A05 -> enrase 100% continuo en todo el ala!
    BLEND_DZ = 14.0    # Transicion suave de 14 mm hacia el perfil MH60 original

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=180.0, y1=260.0, z0=150.0, z1=650.0):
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
    def vol_inter(a, b):
        t = tm.copy(a)
        try:
            tm.booleanOperation(t, tm.copy(b), INTER)
            return t.volume
        except:
            return 0.0

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    # Utilidad ultra-rapida: medir (w_min, w_max) en una seccion plana por strokes (sin pointContainment!)
    def section_profile_at_dz(body, origin_pt, normal_v, u_thick_v, dz_list):
        """Intersecta body con plano (origin_pt, normal_v).
        u_thick_v es el vector unitario de espesor (en el plano), y (0,0,1) es la direccion de la cuerda Z."""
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
    occ_02b = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]

    occ_a01 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A01.')][0]
    occ_a02 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0]
    occ_a04 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A04.')][0]
    occ_a05 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A05.')][0]
    occ_a06 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0]
    occ_a07 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A07.')][0]
    occ_ap01 = [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP01.')][0]

    H_orig = tm.copy([o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0].component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)'))
    M_wl = tm.copy([o for o in root.occurrences if o.component.name == 'Winglet izq v2'][0].component.bRepBodies.itemByName('Winglet izq v2 macizo'))

    # =========================================================================
    # 1. ARREGLAR A01 (ALA TRAMO RAIZ): BORDE DE FUGA SUAVE A 1.15 mm + RANURAS ABIERTAS AL INTRADOS
    # =========================================================================
    print("1. Construyendo cuna Loft TE 1.15 mm para A01 (Ala tramo raiz)...")
    a01_orig = tm.copy(occ_a01.component.bRepBodies.item(0))
    bb_a01 = a01_orig.boundingBox
    x0_a1, x1_a1 = bb_a01.minPoint.x * 10.0, bb_a01.maxPoint.x * 10.0   # [-315.40, -71.75]

    xs_a1 = [-315.0, -290.0, -260.0, -230.0, -200.0, -170.0, -140.0, -110.0, -85.0, -72.0]
    st_a1 = []
    for x in xs_a1:
        z_te, d = section_profile_at_dz(H_orig, (x, 0.0, 0.0), (1, 0, 0), (0, 1, 0), (0.12, BLEND_DZ))
        y0b, y0t = d[0.12]
        y1b, y1t = d[BLEND_DZ]
        ym0 = (y0b + y0t) / 2.0
        # Solape transversal 0.06 mm dentro del perfil en dz=BLEND_DZ -> 0 tangencias ASM!
        st_a1.append((x, z_te, ym0 - TE_THK/2.0, ym0 + TE_THK/2.0, y1b + 0.06, y1t - 0.06))

    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))

    st_a1_all = [extrap(st_a1[0], st_a1[1], x0_a1 - 3.0)] + st_a1 + [extrap(st_a1[-2], st_a1[-1], x1_a1 + 3.0)]

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_A01_TE': o.deleteMe()
    tmp1 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp1.component.name = 'TEMP_LOFT_A01_TE'
    tc1 = tmp1.component
    loft1 = tc1.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for (x, z_te, y0b, y0t, y1b, y1t) in st_a1_all:
        pi = tc1.constructionPlanes.createInput()
        pi.setByOffset(tc1.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
        pl = tc1.constructionPlanes.add(pi)
        sk = tc1.sketches.add(pl)
        pts3 = [P(x, y0b, z_te), P(x, y0t, z_te), P(x, y1t, z_te + BLEND_DZ), P(x, y1b, z_te + BLEND_DZ)]
        pts2 = [sk.modelToSketchSpace(q) for q in pts3]
        for i in range(4):
            sk.sketchCurves.sketchLines.addByTwoPoints(pts2[i], pts2[(i+1)%4])
        loft1.loftSections.add(sk.profiles.item(0))
    tc1.features.loftFeatures.add(loft1)
    cuna_a01 = tm.copy(tc1.bRepBodies.item(0))
    tmp1.deleteMe()
    tm.booleanOperation(cuna_a01, box(x0_a1, x1_a1), INTER)
    print(f"  Cuna A01 creada: vol={cuna_a01.volume:.3f} cm3, faces={cuna_a01.faces.count}")

    # CRITICO (modo espiral): extraer las ranuras de costillas existentes en A01 en la zona de cuna_a01,
    # extenderlas hacia abajo (-Y) para que sigan 100% abiertas al nuevo intrados (0 cavidades cerradas!)
    zona_slots = tm.copy(cuna_a01)
    # Engordar zona_slots un poco hacia +Y/-Y para capturar el espesor completo de las ranuras en esa franja
    tm.booleanOperation(zona_slots, mv(tm.copy(cuna_a01), 0, 1.5, 0), UNION)
    tm.booleanOperation(zona_slots, mv(tm.copy(cuna_a01), 0, -1.5, 0), UNION)
    h_loc = tm.copy(H_orig)
    tm.booleanOperation(h_loc, box(x0_a1 + 0.05, x1_a1 - 0.05), INTER)
    tm.booleanOperation(h_loc, zona_slots, INTER)
    slots_a01 = tm.copy(h_loc)
    tm.booleanOperation(slots_a01, tm.copy(a01_orig), DIFF)
    print(f"  Ranuras existentes capturadas en franja TE de A01: vol={slots_a01.volume:.4f} cm3, lumps={slots_a01.lumps.count}")

    # Extender esas ranuras solo hacia abajo (-Y: -0.25, -0.50, -0.80 mm) para atravesar el nuevo intrados limpio!
    slots_ext = tm.copy(slots_a01)
    for dy in (-0.20, -0.40, -0.65, -0.90):
        tm.booleanOperation(slots_ext, mv(tm.copy(slots_a01), 0.0, dy, 0.0), UNION)

    # Unir cuna_a01 a A01 y abrir las ranuras hacia abajo!
    a01_new_izq = tm.copy(a01_orig)
    tm.booleanOperation(a01_new_izq, cuna_a01, UNION)
    if slots_ext.volume > 1e-7:
        tm.booleanOperation(a01_new_izq, slots_ext, DIFF)
    a01_new_der = mirror_x(a01_new_izq)

    # Verificar espesor real del TE de A01
    print("  Verificando TE real de A01_IZQ nuevo:")
    for x in (-73.0, -150.0, -230.0, -314.0):
        z_te, d = section_profile_at_dz(a01_new_izq, (x, 0.0, 0.0), (1, 0, 0), (0, 1, 0), (0.08, 2.0, 6.0))
        print(f"    x={x:6.1f} zTE={z_te:6.2f}: +0.08={d[0.08][1]-d[0.08][0]:.2f}mm, +2.0={d[2.0][1]-d[2.0][0]:.2f}mm, +6.0={d[6.0][1]-d[6.0][0]:.2f}mm")

    # =========================================================================
    # 2. ARREGLAR A06 (WINGLET MITAD RAIZ): BORDE DE FUGA 1.15 mm ENRASADO CON A05 Y A07
    # =========================================================================
    # En winglet_forma.py, el borde de fuga ya se engrosaba a partir de theta=25 deg hasta ~1.24 mm en 45 deg,
    # pero en theta=0..25 deg (junto a A05!) media solo 0.35 mm.
    # Construimos una cuna Loft radial en theta = -2, 0, 7, 14, 21, 28, 35, 42 deg alrededor de A=(-561.6, 263.77, 0)
    # y la recortamos estrictamente a X <= -561.60 y detras del corte 45 deg antes de la rampa del macho!
    print("2. Construyendo cuna Loft radial TE 1.15 mm para A06 (Winglet raiz)...")
    a06_orig = tm.copy(occ_a06.component.bRepBodies.item(0))
    a07_orig = tm.copy(occ_a07.component.bRepBodies.item(0))
    X0_WL, Y0_WL, R_WL = -561.6, 219.07, 44.7
    A_WL = (X0_WL, Y0_WL + R_WL, 0.0)   # (-561.6, 263.77, 0.0)

    # En cada angulo theta (0 deg = raiz en X=-561.6, 45 deg = plano de corte):
    #   normal del plano radial: n_th = (cos th, -sin th, 0)  (a th=0 -> (1,0,0), a th=45 -> (cos45,-sin45,0))
    #   vector de espesor radial (extradós): u_th = (sin th, cos th, 0) (a th=0 -> (0,1,0))
    # Nota: el centro de la seccion esta en A_WL - R_WL * u_th -> w = -R_WL!
    thetas = [0.5, 6.0, 12.0, 18.0, 24.0, 30.0, 36.0, 41.5]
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
        # Asegurar minimo TE_THK = 1.15 mm (si ya es >= 1.15 mm como cerca de 41.5 deg, usar cur_thk para transicion 0 escalon!)
        tgt_thk = max(TE_THK, cur_thk)
        st_wl.append((th_deg, z_te, wm0 - tgt_thk/2.0, wm0 + tgt_thk/2.0, w1b + 0.06, w1t - 0.06))
        print(f"    th={th_deg:4.1f} deg: zTE={z_te:6.2f} cur={cur_thk:.2f} -> tgt={tgt_thk:.2f}mm | +{BLEND_DZ:.0f}mm={w1t-w1b:.2f}mm")

    # Extrapolar a th = -2.0 deg (para cubrir X=-561.60 limpio) y th = 43.0 deg
    st_wl_all = [extrap(st_wl[0], st_wl[1], -2.0)] + st_wl + [extrap(st_wl[-2], st_wl[-1], 43.0)]

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_A06_TE': o.deleteMe()
    tmp2 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp2.component.name = 'TEMP_LOFT_A06_TE'
    tc2 = tmp2.component
    loft2 = tc2.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    # Eje Z pasando por A_WL para crear planos radiales girando YZ alrededor de A_WL
    sk_ax = tc2.sketches.add(tc2.xYConstructionPlane)
    ax_pt = sk_ax.modelToSketchSpace(P(*A_WL))
    # Construir planos por 3 puntos (ConstructionPlaneInput.setByThreePoints) usando SketchPoints -> 100% exacto!
    for (th_deg, z_te, w0b, w0t, w1b, w1t) in st_wl_all:
        th = math.radians(th_deg)
        u_th = (math.sin(th), math.cos(th), 0.0)
        def p3(w, z): return P(A_WL[0] + u_th[0]*w, A_WL[1] + u_th[1]*w, z)
        # Crear 3 puntos 3D de construccion en un sketch 3D para definir el plano radial exacto
        sk3 = tc2.sketches.add(tc2.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(p3(w0b, z_te))
        sp2 = sk3.sketchPoints.add(p3(w0t, z_te))
        sp3 = sk3.sketchPoints.add(p3(w1t, z_te + BLEND_DZ))
        pi = tc2.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tc2.constructionPlanes.add(pi)
        sk = tc2.sketches.add(pl)
        pts3 = [p3(w0b, z_te), p3(w0t, z_te), p3(w1t, z_te + BLEND_DZ), p3(w1b, z_te + BLEND_DZ)]
        pts2 = [sk.modelToSketchSpace(q) for q in pts3]
        for i in range(4):
            sk.sketchCurves.sketchLines.addByTwoPoints(pts2[i], pts2[(i+1)%4])
        loft2.loftSections.add(sk.profiles.item(0))
    tc2.features.loftFeatures.add(loft2)
    cuna_a06 = tm.copy(tc2.bRepBodies.item(0))
    tmp2.deleteMe()

    # Recortar cuna_a06 estrictamente al dominio de A06: X <= -561.60 y antes de la rampa del macho (t_n >= 1.60 mm)!
    # En winglet_corte.py: n = (cos45, -sin45, 0) apunta hacia la raiz, rampa empieza en t = RAMPA_WL = 1.5 mm!
    th45 = math.radians(45.0)
    n45 = (math.cos(th45), -math.sin(th45), 0.0)
    p_cut45 = (A_WL[0] + n45[0]*1.55, A_WL[1] + n45[1]*1.55, 0.0)
    tm.booleanOperation(cuna_a06, box(-650.0, X0_WL, 180.0, 320.0, 150.0, 360.0), INTER)
    tm.booleanOperation(cuna_a06, semi(p_cut45, (-n45[0], -n45[1], 0.0)), DIFF)
    print(f"  Cuna A06 creada y recortada: vol={cuna_a06.volume:.3f} cm3")

    # A06 no tiene costillas en los ultimos 30 mm del borde de fuga (BF=30mm) -> UNION directo 100% limpio!
    a06_new_izq = tm.copy(a06_orig)
    tm.booleanOperation(a06_new_izq, cuna_a06, UNION)
    a06_new_der = mirror_x(a06_new_izq)

    # A07 ya tiene borde de fuga engrosado en winglet_forma.py; lo conservamos y corregimos su exportacion a 45 deg!
    a07_izq = tm.copy(a07_orig)
    a07_der = tm.copy(occ_a07.component.bRepBodies.item(1))

    # =========================================================================
    # 3. AUDITORIA COMPLETA DE LUMPS Y COLISIONES
    # =========================================================================
    b_a02 = occ_a02.component.bRepBodies.item(0)
    b_a04 = occ_a04.component.bRepBodies.item(0)
    b_a05 = occ_a05.component.bRepBodies.item(0)
    b_ap01 = occ_ap01.component.bRepBodies.item(0)

    print("=== AUDITORIA A01 Y A06 NUEVOS ===")
    for nm, b in (('A01_IZQ', a01_new_izq), ('A01_DER', a01_new_der), ('A06_IZQ', a06_new_izq), ('A06_DER', a06_new_der)):
        bb = b.boundingBox
        print(f"  {nm}: lumps={b.lumps.count}, vol={b.volume:.3f} cm3, faces={b.faces.count}, X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    print(f"  Colision A01_IZQ vs A02_IZQ:  {vol_inter(a01_new_izq, b_a02):.6f} cm3")
    print(f"  Colision A01_IZQ vs A04_IZQ:  {vol_inter(a01_new_izq, b_a04):.6f} cm3")
    print(f"  Colision A01_IZQ vs AP01_IZQ: {vol_inter(a01_new_izq, b_ap01):.6f} cm3")
    print(f"  Colision A06_IZQ vs A02_IZQ:  {vol_inter(a06_new_izq, b_a02):.6f} cm3")
    print(f"  Colision A06_IZQ vs A05_IZQ:  {vol_inter(a06_new_izq, b_a05):.6f} cm3")
    print(f"  Colision A06_IZQ vs A07_IZQ:  {vol_inter(a06_new_izq, a07_izq):.6f} cm3")

    # =========================================================================
    # 4. ACTUALIZAR A01 Y A06 EN 00. BLUE BULLET v3 - DEFINITIVO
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
        bf.finishEdit()

    replace_02a(occ_a01, [('A01 Ala tramo raiz IZQ (TE 1.15mm)', a01_new_izq), ('A01 Ala tramo raiz DER (TE 1.15mm)', a01_new_der)])
    replace_02a(occ_a06, [('A06 Winglet mitad raiz IZQ (TE 1.15mm)', a06_new_izq), ('A06 Winglet mitad raiz DER (TE 1.15mm)', a06_new_der)])
    print("Actualizados A01 y A06 en 00. BLUE BULLET v3 - DEFINITIVO.")

    # =========================================================================
    # 5. EXPORTAR STLs (A01, A06 Y A07 CORREGIDO A 45 DEG EN CAMA Z=0, det = +1!)
    # =========================================================================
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
        # ey = ez x ex_hint, ex = ey x ez -> det = +1 exacto!
        ey = unit((ez[1]*ex_hint[2]-ez[2]*ex_hint[1], ez[2]*ex_hint[0]-ez[0]*ex_hint[2], ez[0]*ex_hint[1]-ez[1]*ex_hint[0]))
        ex = unit((ey[1]*ez[2]-ey[2]*ez[1], ey[2]*ez[0]-ey[0]*ez[2], ey[0]*ez[1]-ey[1]*ez[0]))
        det = ex[0]*(ey[1]*ez[2]-ey[2]*ez[1]) + ex[1]*(ey[2]*ez[0]-ey[0]*ez[2]) + ex[2]*(ey[0]*ez[1]-ey[1]*ez[0])
        assert abs(det - 1.0) < 1e-6, f"det={det}"
        m = adsk.core.Matrix3D.create()
        m.setWithArray([
            ex[0], ex[1], ex[2], 0.0,
            ey[0], ey[1], ey[2], 0.0,
            ez[0], ez[1], ez[2], 0.0,
            0.0,   0.0,   0.0,   1.0
        ])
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
            if o.component.name == 'TEMP_EXPORT_ALA': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_EXPORT_ALA'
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

    # A01 y A06: IZQ sube hacia -X (mat_x_to_z_neg), DER sube hacia +X (mat_x_to_z_pos)
    export_stl(a01_new_izq, mat_x_to_z_neg(), "A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a01_new_der, mat_x_to_z_pos(), "A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - DER.stl")
    export_stl(a06_new_izq, mat_x_to_z_neg(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a06_new_der, mat_x_to_z_pos(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - DER.stl")
    # A07: cara plana de corte a 45 deg en Z=0!
    # IZQ: n45=(+cos45,-sin45,0) apunta hacia la raiz -> sube hacia -n45 = (-cos45, +sin45, 0)
    # DER: espejo X -> sube hacia (+cos45, +sin45, 0)
    K45 = math.sqrt(0.5)
    export_stl(a07_izq, mat_align_z((-K45, K45, 0.0), (0.0, 0.0, 1.0)),
               "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a07_der, mat_align_z(( K45, K45, 0.0), (0.0, 0.0, 1.0)),
               "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - DER.stl")
    print("COMPLETADO CON EXITO.")
