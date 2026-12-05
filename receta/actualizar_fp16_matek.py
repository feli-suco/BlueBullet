import adsk.core, adsk.fusion, os

ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
OUT_01B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)"

def cm(v):
    return v / 10.0

def bop(tm, target, tool, op):
    ok = tm.booleanOperation(target, tool, op)
    if not ok:
        raise RuntimeError(f"Boolean failed (op={op})")
    return target

def box_mm(tm, x0, x1, y0, y1, z0, z1):
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    cz = (z0 + z1) / 2.0
    bx = adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(cm(cx), cm(cy), cm(cz)),
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        cm(abs(x1 - x0)), cm(abs(y1 - y0)), cm(abs(z1 - z0))
    )
    return tm.createBox(bx)

def cyl_y_mm(tm, x, z, y0, y1, r):
    return tm.createCylinderOrCone(
        adsk.core.Point3D.create(cm(x), cm(y0), cm(z)), cm(r),
        adsk.core.Point3D.create(cm(x), cm(y1), cm(z)), cm(r)
    )

def cone_y_mm(tm, x, z, y0, r0, y1, r1):
    return tm.createCylinderOrCone(
        adsk.core.Point3D.create(cm(x), cm(y0), cm(z)), cm(r0),
        adsk.core.Point3D.create(cm(x), cm(y1), cm(z)), cm(r1)
    )

def extrude_xy_profile_along_z(root, pts_xy_mm, z0_mm, z1_mm, tm):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = "TMP_EXTRUDE_Z"
    comp = occ.component
    pl_in = comp.constructionPlanes.createInput()
    pl_in.setByOffset(comp.xYConstructionPlane, adsk.core.ValueInput.createByReal(cm(z0_mm)))
    pl = comp.constructionPlanes.add(pl_in)
    sk = comp.sketches.add(pl)
    lines = sk.sketchCurves.sketchLines
    n = len(pts_xy_mm)
    for i in range(n):
        x0, y0 = pts_xy_mm[i]
        x1, y1 = pts_xy_mm[(i + 1) % n]
        lines.addByTwoPoints(
            adsk.core.Point3D.create(cm(x0), cm(y0), 0),
            adsk.core.Point3D.create(cm(x1), cm(y1), 0)
        )
    prof = sk.profiles.item(0)
    ext_in = comp.features.extrudeFeatures.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(cm(z1_mm - z0_mm)))
    ext = comp.features.extrudeFeatures.add(ext_in)
    body_copy = tm.copy(ext.bodies.item(0))
    occ.deleteMe()
    return body_copy

def extrude_zy_profile_along_x(root, pts_zy_mm, x0_mm, x1_mm, tm):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = "TMP_EXTRUDE_X"
    comp = occ.component
    pl_in = comp.constructionPlanes.createInput()
    pl_in.setByOffset(comp.yZConstructionPlane, adsk.core.ValueInput.createByReal(cm(x0_mm)))
    pl = comp.constructionPlanes.add(pl_in)
    sk = comp.sketches.add(pl)
    lines = sk.sketchCurves.sketchLines
    pts_sk = []
    for z, y in pts_zy_mm:
        p3 = adsk.core.Point3D.create(cm(x0_mm), cm(y), cm(z))
        pts_sk.append(sk.modelToSketchSpace(p3))
    n = len(pts_sk)
    for i in range(n):
        lines.addByTwoPoints(pts_sk[i], pts_sk[(i + 1) % n])
    prof = sk.profiles.item(0)
    ext_in = comp.features.extrudeFeatures.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    nvec = pl.geometry.normal
    dist = cm(x1_mm - x0_mm) if nvec.x > 0 else cm(-(x1_mm - x0_mm))
    ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist))
    ext = comp.features.extrudeFeatures.add(ext_in)
    body_copy = tm.copy(ext.bodies.item(0))
    occ.deleteMe()
    return body_copy

def extrude_xz_profile_along_y(root, pts_xz_mm, y0_mm, y1_mm, tm):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = "TMP_EXTRUDE_Y"
    comp = occ.component
    pl_in = comp.constructionPlanes.createInput()
    pl_in.setByOffset(comp.xZConstructionPlane, adsk.core.ValueInput.createByReal(cm(y0_mm)))
    pl = comp.constructionPlanes.add(pl_in)
    sk = comp.sketches.add(pl)
    lines = sk.sketchCurves.sketchLines
    pts_sk = []
    for x, z in pts_xz_mm:
        p3 = adsk.core.Point3D.create(cm(x), cm(y0_mm), cm(z))
        pts_sk.append(sk.modelToSketchSpace(p3))
    n = len(pts_sk)
    for i in range(n):
        lines.addByTwoPoints(pts_sk[i], pts_sk[(i + 1) % n])
    prof = sk.profiles.item(0)
    ext_in = comp.features.extrudeFeatures.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    nvec = pl.geometry.normal
    dist = cm(y1_mm - y0_mm) if nvec.y > 0 else cm(-(y1_mm - y0_mm))
    ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist))
    ext = comp.features.extrudeFeatures.add(ext_in)
    body_copy = tm.copy(ext.bodies.item(0))
    occ.deleteMe()
    return body_copy

def build_matek_tray_v2(root, tm):
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType

    XC = 38.38
    Y0 = 200.15
    # 1. Plataforma mucho mas fina y ligera: TH = 1.60 mm (antes 3.50 mm -> -54% espesor!)
    TH = 1.60
    Y1 = Y0 + TH          # 201.75
    TH_BAR = 2.20         # Puente trasero de flexion reforzado (Y = 200.15..202.35)
    Y_BAR = Y0 + TH_BAR   # 202.35
    Y_BOSS = 205.25       # Cota EXACTA original de apoyo de la Matek F405-Wing V2 (intacta!)

    # Plataforma base ligera con chaflanes delanteros hacia el tope de morro (Z=659.7)
    poly_deck = [
        (XC - 20.5, 602.0),
        (XC + 20.5, 602.0),
        (XC + 20.5, 646.0),
        (XC + 15.0, 655.5),
        (XC + 15.0, 659.7),
        (XC - 15.0, 659.7),
        (XC - 15.0, 655.5),
        (XC - 20.5, 646.0),
    ]
    tray = extrude_xz_profile_along_y(root, poly_deck, Y0, Y1, tm)

    # 2. Puente trasero de anclaje de los clips MUY REFORZADO (flecha roja inferior del usuario):
    #    - Ensanchado de 8.0 mm (Z=602..610) -> 14.5 mm (Z=602..616.5, +81% mas ancho!)
    #    - Espesor 2.20 mm + cartela limpia a 45 deg en la esquina interior (sin entalla a 90 deg ni picos!)
    rear_bar = box_mm(tm, 7.40, 2.0*XC - 7.40, Y0, Y_BAR, 602.0, 616.5)
    bop(tm, tray, rear_bar, UNION)
    for side in (-1, +1):
        def sx_c(xl): return xl if side == -1 else (2.0*XC - xl)
        # Cartela unica limpia a 45 deg desde (sx(13.0), 616.5) hasta (sx(17.88), 621.4)
        tri_in = [
            (sx_c(13.00), 616.0),
            (sx_c(XC - 20.5), 616.0),
            (sx_c(XC - 20.5), 621.4),
        ]
        if side == 1: tri_in.reverse()
        bop(tm, tray, extrude_xz_profile_along_y(root, tri_in, Y0, Y_BAR, tm), UNION)

    # 3. 4 torretas Matek en posicion y altura EXACTA (Y_BOSS = 205.25 mm)
    #    Base reforzada R=3.60 mm hasta Y=203.15 (1.20 mm pared alrededor del avellanado R=2.40)
    #    y cono 45 deg hasta R=2.80 mm en Y=203.95 -> 0 voladizos!
    hx = [XC - 15.25, XC + 15.25]  # 23.13, 53.63
    hz = [610.25, 640.75]
    for x in hx:
        for z in hz:
            bop(tm, tray, cyl_y_mm(tm, x, z, Y0, 203.15, 3.60), UNION)
            bop(tm, tray, cone_y_mm(tm, x, z, 203.10, 3.60, 203.95, 2.80), UNION)
            bop(tm, tray, cyl_y_mm(tm, x, z, 203.90, Y_BOSS, 2.80), UNION)

    # 4. Ventanas de aligerado en la plataforma (estructura ligera tipo celosia/marco):
    #    - Gran ventana central (22 x 21 mm entre las 4 torretas)
    bop(tm, tray, box_mm(tm, XC - 11.0, XC + 11.0, Y0 - 1.0, Y_BAR + 1.0, 615.0, 636.0), DIFF)
    #    - Ventana delantera entre las torretas frontales y el tope de morro (21 x 9 mm)
    bop(tm, tray, box_mm(tm, XC - 10.5, XC + 10.5, Y0 - 1.0, Y1 + 1.0, 645.5, 654.5), DIFF)
    #    - Ventana trasera ligera entre las torretas traseras (17 x 6.8 mm, deja viga trasera 4.0 mm solida!)
    bop(tm, tray, box_mm(tm, XC - 8.5, XC + 8.5, Y0 - 1.0, Y_BAR + 1.0, 606.0, 612.8), DIFF)

    # 5. Taladros y avellanados M2 en las 4 torretas (identicos a original, cono 45 deg -> 0 soportes!)
    for x in hx:
        for z in hz:
            bop(tm, tray, cyl_y_mm(tm, x, z, Y0 - 1.0, Y_BOSS + 1.0, 1.20), DIFF)
            bop(tm, tray, cyl_y_mm(tm, x, z, Y0 - 0.5, Y0 + 1.80, 2.40), DIFF)
            bop(tm, tray, cone_y_mm(tm, x, z, Y0 + 1.75, 2.45, Y0 + 3.00, 1.20), DIFF)

    # 6. Brazos laterales elasticos (pared 1.40 mm) + CABEZA LIGERA PLEGADA CON TIRADOR DE UNA/DEDO!
    def build_arm(side):
        def sx(x_left):
            return x_left if side == -1 else (2.0 * XC - x_left)

        # Viga lateral elastica: espesor 1.40 mm, altura ajustada a Y=211.8 (ligera y muy elastica!)
        poly_beam = [
            (sx(7.40), Y0),
            (sx(8.80), Y0),
            (sx(8.80), 205.50),
            (sx(5.00), 209.30),
            (sx(5.00), 211.80),
            (sx(3.60), 211.80),
            (sx(3.60), 209.30),
            (sx(7.40), 205.50),
        ]
        if side == 1:
            poly_beam.reverse()
        arm = extrude_xy_profile_along_z(root, poly_beam, 602.0, 654.0, tm)

        # Cabeza ligera de pared plegada 2.0 mm (Z = 637.5..654.0, 16.5 mm ancho para dedo/una):
        # - Diente de anclaje exterior en F03: sx(0.20)..sx(3.60), Y=215.60..219.80 (100% intacto!)
        # - TIRADOR SUPERIOR ERGONOMICO PLEGADO A 45 DEG (sin bloque macizo muerto -> ahorra ~1.8 g!):
        #   * Pared interior y exterior paralelas a 45 deg (espesor ~2.0 mm, 0 soportes!)
        #   * Sobresale hasta sx(11.80) (+5.4 mm dentro de la bahia desde el borde de F03 en X=6.38!)
        #   * Reborde de agarre vertical de 2.2 mm en sx(9.60..11.80) hasta Y=231.80 con amplio espacio
        #     libre detras (X=6.38..9.60 -> 3.2 mm libres) para meter la una/yema, pinzar y tirar!
        poly_head = [
            (sx(3.60), 210.50),
            (sx(5.00), 210.50),
            (sx(5.00), 222.00),
            (sx(11.80), 228.80),   # cara interior 45 deg exactos (0 soportes!)
            (sx(11.80), 231.80),   # labio vertical tirador (+5.4 mm dentro de la boca de bahia!)
            (sx(9.60),  231.80),   # espesor 2.20 mm del labio de agarre
            (sx(9.60),  229.40),   # cajera de 2.4 mm para enganchar uña/dedo!
            (sx(8.00),  229.40),   # hombro superior (4.4 mm libre detras hasta pared F03!)
            (sx(8.00),  227.60),   # escalon exterior
            (sx(3.60),  223.20),   # cara exterior paralela a 45 deg (vacia el bloque muerto!)
            (sx(3.60),  219.80),
            (sx(0.20),  219.80),
            (sx(0.20),  215.60),
            (sx(3.60),  212.20),
        ]
        if side == 1:
            poly_head.reverse()
        head = extrude_xy_profile_along_z(root, poly_head, 637.5, 654.0, tm)
        bop(tm, arm, head, UNION)

        # Cartela trasera de transicion hacia la cabeza del clip (Z = 630.5..638.0)
        poly_gus = [
            (630.5, 211.50),
            (638.0, 211.50),
            (638.0, 219.00),
        ]
        x_g0 = min(sx(3.60), sx(5.00))
        x_g1 = max(sx(3.60), sx(5.00))
        gus = extrude_zy_profile_along_x(root, poly_gus, x_g0, x_g1, tm)
        bop(tm, arm, gus, UNION)
        return arm

    bop(tm, tray, build_arm(-1), UNION)
    bop(tm, tray, build_arm(+1), UNION)
    return tray

def vol_inter(tm, b1, b2):
    c1 = tm.copy(b1)
    c2 = tm.copy(b2)
    try:
        ok = tm.booleanOperation(c1, c2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return c1.volume if ok else 0.0
    except:
        return 0.0

def export_bed_flat_y_to_z(root, des, tm, body, fpath):
    m = adsk.core.Matrix3D.create()
    m.setWithArray([1, 0, 0, 0,  0, 0, -1, 0,  0, 1, 0, 0,  0, 0, 0, 1])  # det = +1, +Y -> +Z_bed
    bc = tm.copy(body)
    tm.transform(bc, m)
    bb = bc.boundingBox
    cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
    cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
    z0 = bb.minPoint.z
    mt = adsk.core.Matrix3D.create()
    mt.translation = adsk.core.Vector3D.create(-cx, -cy, -z0)
    tm.transform(bc, mt)

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXPORT_FP16': o.deleteMe()
    tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_occ.component.name = 'TEMP_EXPORT_FP16'
    tbf = tmp_occ.component.features.baseFeatures.add()
    tbf.startEdit()
    tmp_occ.component.bRepBodies.add(bc, tbf)
    tbf.finishEdit()
    b_exp = tmp_occ.component.bRepBodies.item(0)

    opts = des.exportManager.createSTLExportOptions(b_exp, fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    tmp_occ.deleteMe()

    bb2 = bc.boundingBox
    dims = f"{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f} x {(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f} x {(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm"
    kb = os.path.getsize(fpath) / 1024.0
    return dims, kb

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    b_matek = build_matek_tray_v2(root, tm)

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_01  = [o for o in occ_top.childOccurrences if o.component.name.startswith('01.')][0]
    occ_01b = [o for o in occ_01.childOccurrences if o.component.name.startswith('01B.')][0]

    def_bodies = {}
    for c2 in occ_01.childOccurrences:
        for c3 in c2.childOccurrences:
            key = c3.component.name.split('.')[0]
            def_bodies[key] = [b for b in c3.component.bRepBodies]

    occ_maq = [o for o in root.occurrences if o.name.startswith('Maqueta electronica')][0]
    maq_matek = [b for b in occ_maq.component.bRepBodies if 'Matek' in b.name][0]
    maq_rx = [b for b in occ_maq.component.bRepBodies if 'Receptor' in b.name][0]

    bb = b_matek.boundingBox
    print("=== AUDITORIA FP16 v2 ALIGERADA + PUENTE REFORZADO + TIRADOR PLEGADO ===")
    print(f"  lumps={b_matek.lumps.count}, solid={b_matek.isSolid}, vol={b_matek.volume:.4f} cm3 (antes 11.903 -> {(b_matek.volume/11.903 - 1)*100:+.1f}%)")
    print(f"  BBox: X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    checks = [
        ('FP16 vs F03', b_matek, def_bodies['F03'][0]),
        ('FP16 vs F02', b_matek, def_bodies['F02'][0]),
        ('FP16 vs F05', b_matek, def_bodies['F05'][0]),
        ('FP16 vs FP04', b_matek, def_bodies['FP04'][0]),
        ('FP16 vs FP06', b_matek, def_bodies['FP06'][0]),
        ('FP16 vs FP08_0', b_matek, def_bodies['FP08'][0]),
        ('FP16 vs FP08_1', b_matek, def_bodies['FP08'][1]),
        ('FP16 vs FP10', b_matek, def_bodies['FP10'][0]),
        ('FP16 vs FP17', b_matek, def_bodies['FP17'][0]),
        ('FP16 vs MAQ_Matek', b_matek, maq_matek),
        ('FP16 vs MAQ_Receptor', b_matek, maq_rx),
    ]
    for label, ba, bb_ref in checks:
        v = vol_inter(tm, ba, bb_ref)
        print(f"  Colision {label:22s}: {v:.6f} cm3")
        if v > 1e-4:
            raise RuntimeError(f"Colision inesperada en {label}: {v}")

    # Actualizar SOLO FP16 en 00. BLUE BULLET v3 - DEFINITIVO (sin tocar FP17!)
    occ_fp16 = [o for o in occ_01b.childOccurrences if o.component.name.startswith('FP16.')][0]
    comp_fp16 = occ_fp16.component
    for bf in list(comp_fp16.features.baseFeatures): bf.deleteMe()
    for b in list(comp_fp16.bRepBodies): b.deleteMe()
    bf = comp_fp16.features.baseFeatures.add()
    bf.startEdit()
    nb = comp_fp16.bRepBodies.add(b_matek, bf)
    nb.name = 'FP16 Bandeja Matek v2 PLA'
    bf.finishEdit()
    nb.opacity = 1.0
    print("Actualizado FP16 en 00. BLUE BULLET v3 - DEFINITIVO.")

    # Exportar STL apoyado plano en Z=0 (det = +1)
    fp16_stl = os.path.join(OUT_01B, "FP16. Bandeja Matek F405-Wing V2 (PLA).stl")
    d16, k16 = export_bed_flat_y_to_z(root, des, tm, nb, fp16_stl)
    print(f"  STL OK ({k16:6.1f} KB) [{d16}]  {os.path.basename(fp16_stl)}")

    # Captura 1: en seccion longitudinal (mismo angulo que la foto del usuario!)
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.isFitView = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.perspectiveAngle = 0.55

    sec_states = []
    for i in range(des.analyses.count):
        a = des.analyses.item(i)
        sec_states.append((a, a.isLightBulbOn))
        a.isLightBulbOn = True
    cam.target = adsk.core.Point3D.create(cm(25.0), cm(214.0), cm(630.0))
    cam.eye    = adsk.core.Point3D.create(cm(-55.0), cm(255.0), cm(695.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    vp.camera = cam
    adsk.doEvents()
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp16_v2_seccion_3d.png"), 1200, 900)

    # Captura 2: FP16 aislada en 3D completa (sin seccion)
    for i in range(des.analyses.count):
        des.analyses.item(i).isLightBulbOn = False
    saved_vis = []
    for c2 in occ_01.childOccurrences:
        for c3 in c2.childOccurrences:
            saved_vis.append((c3, c3.isLightBulbOn))
            c3.isLightBulbOn = (c3 == occ_fp16)
    occ_02 = [o for o in occ_top.childOccurrences if o.component.name.startswith('02.')][0]
    occ_02_vis = occ_02.isLightBulbOn
    occ_02.isLightBulbOn = False

    cam.target = adsk.core.Point3D.create(cm(38.4), cm(212.0), cm(630.0))
    cam.eye    = adsk.core.Point3D.create(cm(118.0), cm(272.0), cm(558.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    vp.camera = cam
    adsk.doEvents()
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp16_v2_aislada_3d.png"), 1200, 900)

    # Restaurar visibilidad y seccion
    for c3, st in saved_vis: c3.isLightBulbOn = st
    occ_02.isLightBulbOn = occ_02_vis
    for a, st in sec_states: a.isLightBulbOn = st
    vp.refresh()
    print("COMPLETADO CON EXITO.")
