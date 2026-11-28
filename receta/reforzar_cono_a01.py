import adsk.core, adsk.fusion, math, os

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    exp_mgr = des.exportManager

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    # =========================================================================
    # REFUERZO CONO PERNO ELEVON EN A01 (IZQ Y DER):
    #   1. Parchea localmente el antiguo alojamiento del perno (X=[-315.40,-303.50],
    #      Z=[315.0,330.0]) con la superficie maestra H_orig (sin tocar el TE 1.15 mm,
    #      ni el conducto, ni C01, ni el resto de costillas).
    #   2. Prolonga la costilla diagonal A (kk=6, x + z = 16.504 mm) de piel a piel
    #      desde X = -301.90 mm hasta el punto exacto de corte con el eje del perno
    #      p_int = (-307.09, 219.56, 323.59).
    #   3. En p_int, la ranura continua (RAJA = 0.08 mm) gira suavemente de 45 deg al
    #      plano del eje del perno (20.6 deg) y sube de piel a piel completa
    #      (intrados -> 0.70 mm del extrados) hasta X = -315.40 mm.
    #   4. El cono del agujero O2.50 mm nace exactamente en p_int (embutido en la
    #      costilla de piel a piel) y se abre suavemente en 2.44 mm hasta p_fin
    #      (X = -309.37 mm), bajando el voladizo de 0.44 mm -> <= 0.22 mm/capa.
    # =========================================================================
    XC = 38.38
    X_CORTE = -315.40
    RAJA = 0.08
    LIG = 0.70
    R_PIN = 1.25
    k = math.sqrt(0.5)
    C_RIBA = 11.67 / k   # x + z = 16.50387 mm (Costilla A kk=6)

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=190.0, y1=250.0, z0=150.0, z1=650.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r/10.0, P(*b), r/10.0)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx/10.0, dy/10.0, dz/10.0)
        tm.transform(b, m)
        return b
    def bop(a, b, op, tag=""):
        if not tm.booleanOperation(a, b, op):
            raise RuntimeError(f"Boolean FAILED at {tag}")
        return a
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

    # Localizar componentes en 00. BLUE BULLET v3 - DEFINITIVO
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_a01 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A01.')][0]
    occ_a02 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0]
    occ_a04 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A04.')][0]
    occ_ap01 = [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP01.')][0]

    H_orig = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0].component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)')

    # Buscar A01 DER (lado X < XC, [-315.40, -71.75])
    a01_der_orig = None
    for i in range(occ_a01.component.bRepBodies.count):
        b = occ_a01.component.bRepBodies.item(i)
        if b.boundingBox.minPoint.x * 10.0 < 0.0:
            a01_der_orig = tm.copy(b)
            break
    if a01_der_orig is None:
        raise RuntimeError("No se encontro A01 DER (X < 0)")

    # Geometria exacta del eje del Perno raiz O3
    pb = None
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName('Perno raiz O3')
        if b:
            pb = b
            break
    cyl_g = [f.geometry for f in pb.faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
    o_pin = (cyl_g.origin.x * 10.0, cyl_g.origin.y * 10.0, cyl_g.origin.z * 10.0)
    a_pin = (cyl_g.axis.x, cyl_g.axis.y, cyl_g.axis.z)
    if a_pin[0] < 0:
        a_pin = (-a_pin[0], -a_pin[1], -a_pin[2])
    def p_pin(s):
        return (o_pin[0] + a_pin[0]*s, o_pin[1] + a_pin[1]*s, o_pin[2] + a_pin[2]*s)

    s_top = (X_CORTE - 1.5 - o_pin[0]) / a_pin[0]
    s_fin = (pb.boundingBox.maxPoint.x * 10.0 + 0.3 - o_pin[0]) / a_pin[0]
    s_int = (C_RIBA - (o_pin[0] + o_pin[2])) / (a_pin[0] + a_pin[2])
    p_fin = p_pin(s_fin)
    p_int = p_pin(s_int)
    p_top = p_pin(s_top)
    print(f"Eje perno a = ({a_pin[0]:.4f}, {a_pin[1]:.4f}, {a_pin[2]:.4f})")
    print(f"  p_int (cruce Costilla A): X={p_int[0]:.2f}, Y={p_int[1]:.2f}, Z={p_int[2]:.2f} (s={s_int:.3f})")
    print(f"  p_fin (base cilindro):    X={p_fin[0]:.2f}, Y={p_fin[1]:.2f}, Z={p_fin[2]:.2f} (s={s_fin:.3f}, dS_cono={s_int-s_fin:.2f}mm)")

    # 1. Parche local sobre antiguo cono + cilindro + rj + al
    #    (Z in [314, 331] esta > 16 mm por delante del TE 1.15 mm y > 12 mm detras del conducto!)
    patch = tm.copy(H_orig)
    bop(patch, box(X_CORTE, -303.50, 190.0, 250.0, 314.0, 331.0), INTER, "patch_clip")
    a01_new_der = tm.copy(a01_der_orig)
    bop(a01_new_der, patch, UNION, "patch_union")
    print(f"1. Parche local aplicado: lumps={a01_new_der.lumps.count}, vol={a01_new_der.volume:.3f} cm3")

    # 2. Calcular techo_loc(LIG = 0.70 mm) localmente para cortar ranuras de piel a piel
    H_loc = tm.copy(H_orig)
    bop(H_loc, box(X_CORTE - 2.0, -299.0, 190.0, 250.0, 310.0, 335.0), INTER, "H_loc")
    techo = mv(tm.copy(H_loc), 0.0, -LIG, 0.0)
    for ang in (25.0, 45.0, 60.0):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for sg in (1.0, -1.0):
            bop(techo, mv(tm.copy(H_loc), 0.0, -LIG * ca, sg * LIG * sa), INTER, f"techo_{ang}_{sg}")
    banda = mv(tm.copy(H_loc), 0.0, -LIG, 0.0)
    bop(banda, mv(tm.copy(H_loc), 0.0, 0.60, 0.0), DIFF, "banda")
    bop(techo, banda, UNION, "techo_open_bot")
    # Extender hacia -Y para asegurar apertura limpia en intrados
    bop(techo, mv(tm.copy(banda), 0.0, -3.0, 0.0), UNION, "techo_bot_ext")

    # 3. Construir ranura continua:
    #    Tramo A: Costilla A (x + z = C_RIBA) desde X = -301.50 (solape 0.40 mm con existente) hasta X = p_int[0]
    p_rib_start = (-301.50, 220.0, C_RIBA - (-301.50))
    p_rib_end   = (p_int[0], 220.0, p_int[2])
    mid_rib = ((p_rib_start[0] + p_rib_end[0])/2.0, 220.0, (p_rib_start[2] + p_rib_end[2])/2.0)
    len_rib = math.hypot(p_rib_end[0] - p_rib_start[0], p_rib_end[2] - p_rib_start[2]) + 0.04
    slit_rib = obox(mid_rib, (k, 0.0, k), (0.0, 1.0, 0.0), RAJA, 60.0, len_rib)
    bop(slit_rib, box(p_int[0] - 0.5, -301.40, 190.0, 250.0, 314.0, 331.0), INTER, "slit_rib_box")

    #    Inglete cilindrico exacto de radio RAJA/2 en (p_int[0], y, p_int[2]) para empalme sin hueco ni astillas
    miter_cyl = cil((p_int[0], 190.0, p_int[2]), (p_int[0], 250.0, p_int[2]), RAJA / 2.0)

    #    Tramo B: Alma continua sobre el eje del perno desde p_int hasta X = X_CORTE - 1.5
    ah = unit((a_pin[0], 0.0, a_pin[2]))
    mid_pin = ((p_top[0] + p_int[0])/2.0, 220.0, (p_top[2] + p_int[2])/2.0)
    len_pin = math.hypot(p_int[0] - p_top[0], p_int[2] - p_top[2])
    slit_pin = obox(mid_pin, ah, (0.0, 1.0, 0.0), len_pin, 60.0, RAJA)

    #    Unir toda la ranura continua y recortar al techo (piel a piel: intrados -> 0.70 mm del extrados)
    slit_all = tm.copy(slit_rib)
    bop(slit_all, miter_cyl, UNION, "slit_u_miter")
    bop(slit_all, slit_pin, UNION, "slit_u_pin")
    bop(slit_all, tm.copy(techo), INTER, "slit_techo")
    bop(a01_new_der, slit_all, DIFF, "cut_slit_all")

    # 4. Cortar cilindro recto O2.50 mm (p_top -> p_fin) + cono suave (p_fin -> p_int)
    pin_cyl = cil(p_top, p_fin, R_PIN)
    pin_cone = tm.createCylinderOrCone(P(*p_fin), R_PIN/10.0, P(*p_int), 0.0005)
    # Solape de 0.02 mm en la junta cilindro-cono para evitar aristas coplanares ASM
    p_fin_ov = p_pin(s_fin - 0.02)
    pin_cone = tm.createCylinderOrCone(P(*p_fin_ov), R_PIN/10.0, P(*p_int), 0.0005)
    pin_all = tm.copy(pin_cyl)
    bop(pin_all, pin_cone, UNION, "pin_u_cone")
    bop(a01_new_der, pin_all, DIFF, "cut_pin_all")

    # Limpieza de posibles micro-astillas sin volumen (< 1e-4 cm3)
    for _ in range(3):
        chicos = [l.boundingBox for l in a01_new_der.lumps if l.volume < 1e-4]
        if not chicos:
            break
        for bb in chicos:
            bop(a01_new_der, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2, (bb.minPoint.y+bb.maxPoint.y)/2, (bb.minPoint.z+bb.maxPoint.z)/2),
                V(1,0,0), V(0,1,0),
                bb.maxPoint.x-bb.minPoint.x+0.0004, bb.maxPoint.y-bb.minPoint.y+0.0004, bb.maxPoint.z-bb.minPoint.z+0.0004)), DIFF, "clean_sliver")

    a01_new_izq = mirror_x(a01_new_der)

    # 5. Auditoria topologica y colisiones
    b_a02 = [occ_a02.component.bRepBodies.item(i) for i in range(occ_a02.component.bRepBodies.count) if occ_a02.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]
    b_a04 = [occ_a04.component.bRepBodies.item(i) for i in range(occ_a04.component.bRepBodies.count) if occ_a04.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]
    b_ap01 = [occ_ap01.component.bRepBodies.item(i) for i in range(occ_ap01.component.bRepBodies.count) if occ_ap01.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]

    print("=== AUDITORIA A01 REFORZADO ===")
    for nm, b in (('A01_DER', a01_new_der), ('A01_IZQ', a01_new_izq)):
        bb = b.boundingBox
        print(f"  {nm}: lumps={b.lumps.count}, vol={b.volume:.3f} cm3, X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")
        if b.lumps.count != 1:
            raise RuntimeError(f"{nm} tiene {b.lumps.count} lumps!")

    # Verificar continuidad de 1 solo lazo por capa en la zona modificada (X = -300 a -315.2)
    bad_w = 0
    for ix in range(3000, 3154, 2):
        xv = -ix / 10.0
        pl = adsk.core.Plane.create(P(xv, 0.0, 0.0), V(1, 0, 0))
        sc = tm.planeIntersection(a01_new_der, pl)
        if sc.wires.count != 1:
            print(f"  AVISO wires!=1 en X={xv:.1f}: wires={sc.wires.count}")
            bad_w += 1
    print(f"  Check BRep wires en X=[-315.2,-300.0] paso 0.2mm: bad_w={bad_w}")

    print(f"  Colision A01_DER vs A02_DER:  {vol_inter(a01_new_der, b_a02):.6f} cm3")
    print(f"  Colision A01_DER vs A04_DER:  {vol_inter(a01_new_der, b_a04):.6f} cm3")
    print(f"  Colision A01_DER vs AP01_DER: {vol_inter(a01_new_der, b_ap01):.6f} cm3")

    # 6. Actualizar A01 en 00. BLUE BULLET v3 - DEFINITIVO (manteniendo convencion aeronautica DER / IZQ)
    comp = occ_a01.component
    for bf in list(comp.features.baseFeatures): bf.deleteMe()
    for b in list(comp.bRepBodies): b.deleteMe()
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    nb_der = comp.bRepBodies.add(a01_new_der, bf); nb_der.name = 'A01 Ala tramo raiz DER (TE 1.15mm, cono unido a costilla)'
    nb_izq = comp.bRepBodies.add(a01_new_izq, bf); nb_izq.name = 'A01 Ala tramo raiz IZQ (TE 1.15mm, cono unido a costilla)'
    bf.finishEdit()
    print("Actualizado A01 (DER e IZQ) en 00. BLUE BULLET v3 - DEFINITIVO.")

    # 7. Exportar ambos STLs planos en cama (det = +1)
    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,   1, 0, 0, 0,  0, 0, 0, 1])

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_A01': o.deleteMe()

    for side, body_src, mat in (('DER', a01_new_der, mat_neg), ('IZQ', a01_new_izq, mat_pos)):
        bc = tm.copy(body_src)
        tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        fpath = os.path.join(OUT_DIR, f"A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - {side}.stl")
        tmp_o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_o.component.name = 'TEMP_EXP_A01'
        bf_e = tmp_o.component.features.baseFeatures.add()
        bf_e.startEdit(); tmp_o.component.bRepBodies.add(bc, bf_e); bf_e.finishEdit()
        opts = exp_mgr.createSTLExportOptions(tmp_o.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_o.deleteMe()
        bb2 = bc.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"  STL {side}: {kb:.1f} KB | {(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm -> {fpath}")
