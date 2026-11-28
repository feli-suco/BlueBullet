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
        cm(x1 - x0), cm(y1 - y0), cm(z1 - z0)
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

def build_matek_tray(root, tm):
    XC = 38.38
    Y0 = 200.15
    TH = 3.50
    Y1 = Y0 + TH        # 203.65
    Y_BOSS = Y1 + 1.60  # 205.25

    tray = box_mm(tm, XC - 21.0, XC + 21.0, Y0, Y1, 602.0, 656.0)
    nose_stop = box_mm(tm, XC - 15.0, XC + 15.0, Y0, Y1, 655.5, 659.7)
    bop(tm, tray, nose_stop, adsk.fusion.BooleanTypes.UnionBooleanType)
    rear_bar = box_mm(tm, 7.40, 69.36, Y0, Y1, 602.0, 610.0)
    bop(tm, tray, rear_bar, adsk.fusion.BooleanTypes.UnionBooleanType)

    hx = [XC - 15.25, XC + 15.25]  # 23.13, 53.63
    hz = [610.25, 640.75]
    for x in hx:
        for z in hz:
            boss = cyl_y_mm(tm, x, z, Y1 - 0.5, Y_BOSS, 2.80)
            bop(tm, tray, boss, adsk.fusion.BooleanTypes.UnionBooleanType)

    cut_c = box_mm(tm, XC - 9.5, XC + 9.5, Y0 - 1.0, Y1 + 1.0, 616.5, 634.5)
    bop(tm, tray, cut_c, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    for x in hx:
        for z in hz:
            h_thru = cyl_y_mm(tm, x, z, Y0 - 1.0, Y_BOSS + 1.0, 1.20)
            bop(tm, tray, h_thru, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            h_cb = cyl_y_mm(tm, x, z, Y0 - 0.5, Y0 + 1.80, 2.40)
            bop(tm, tray, h_cb, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            h_cone = cone_y_mm(tm, x, z, Y0 + 1.75, 2.45, Y0 + 3.00, 1.20)
            bop(tm, tray, h_cone, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def build_arm(side):
        def sx(x_left):
            return x_left if side == -1 else (76.80 - x_left)

        poly_beam = [
            (sx(7.40), Y0),
            (sx(9.00), Y0),
            (sx(9.00), 205.50),
            (sx(5.20), 209.30),
            (sx(5.20), 214.00),
            (sx(3.60), 214.00),
            (sx(3.60), 209.30),
            (sx(7.40), 205.50),
        ]
        if side == 1:
            poly_beam.reverse()
        arm = extrude_xy_profile_along_z(root, poly_beam, 602.0, 654.0, tm)

        poly_head = [
            (sx(3.60), 211.50),
            (sx(5.20), 211.50),
            (sx(5.20), 222.50),
            (sx(7.00), 224.30),
            (sx(7.00), 228.50),
            (sx(3.60), 228.50),
            (sx(3.60), 219.80),
            (sx(0.20), 219.80),
            (sx(0.20), 215.60),
            (sx(3.60), 212.20),
        ]
        if side == 1:
            poly_head.reverse()
        head = extrude_xy_profile_along_z(root, poly_head, 635.0, 654.0, tm)
        bop(tm, arm, head, adsk.fusion.BooleanTypes.UnionBooleanType)

        poly_gus = [
            (628.0, 213.50),
            (635.5, 213.50),
            (635.5, 221.00),
        ]
        x_g0 = min(sx(3.60), sx(5.20))
        x_g1 = max(sx(3.60), sx(5.20))
        gus = extrude_zy_profile_along_x(root, poly_gus, x_g0, x_g1, tm)
        bop(tm, arm, gus, adsk.fusion.BooleanTypes.UnionBooleanType)
        return arm

    bop(tm, tray, build_arm(-1), adsk.fusion.BooleanTypes.UnionBooleanType)
    bop(tm, tray, build_arm(+1), adsk.fusion.BooleanTypes.UnionBooleanType)
    return tray

def build_battery_tray(root, tm):
    XC = 38.38
    Y0 = 200.15
    Y_DECK = 204.35
    Y_WALL = 211.35

    X_OUT_L = XC - 23.00  # 15.38
    X_OUT_R = XC + 23.00  # 61.38
    X_IN_L  = XC - 20.80  # 17.58
    X_IN_R  = XC + 20.80  # 59.18

    Z0 = 480.0
    Z1 = 598.0

    btray = box_mm(tm, X_OUT_L, X_OUT_R, Y0, Y_DECK, Z0, Z1)
    wall_l = box_mm(tm, X_OUT_L, X_IN_L, Y_DECK - 0.5, Y_WALL, Z0, Z1)
    wall_r = box_mm(tm, X_IN_R, X_OUT_R, Y_DECK - 0.5, Y_WALL, Z0, Z1)
    bop(tm, btray, wall_l, adsk.fusion.BooleanTypes.UnionBooleanType)
    bop(tm, btray, wall_r, adsk.fusion.BooleanTypes.UnionBooleanType)

    wall_f = box_mm(tm, X_OUT_L, X_OUT_R, Y_DECK - 0.5, Y_WALL, Z1 - 2.60, Z1)
    bop(tm, btray, wall_f, adsk.fusion.BooleanTypes.UnionBooleanType)

    strap_zones = [(510.0, 532.0), (558.0, 580.0)]
    for zs0, zs1 in strap_zones:
        poly_tun = [
            (zs0, Y0 - 0.5),
            (zs1, Y0 - 0.5),
            (zs1, Y0 + 0.40),
            (zs1 - 2.00, Y0 + 2.40),
            (zs0 + 2.00, Y0 + 2.40),
            (zs0, Y0 + 0.40),
        ]
        tun = extrude_zy_profile_along_x(root, poly_tun, X_OUT_L - 1.0, X_OUT_R + 1.0, tm)
        bop(tm, btray, tun, adsk.fusion.BooleanTypes.DifferenceBooleanType)

        poly_notch = [
            (zs0 - 2.0, Y_WALL + 1.0),
            (zs1 + 2.0, Y_WALL + 1.0),
            (zs1, Y_DECK + 0.80),
            (zs0, Y_DECK + 0.80),
        ]
        n_l = extrude_zy_profile_along_x(root, poly_notch, X_OUT_L - 1.0, X_IN_L + 0.5, tm)
        n_r = extrude_zy_profile_along_x(root, poly_notch, X_IN_R - 0.5, X_OUT_R + 1.0, tm)
        bop(tm, btray, n_l, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        bop(tm, btray, n_r, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    # 5 weight-saving cutouts matching user's red marks!
    # Crucially, cutouts 2 & 4 (over the two velcro tunnels) match the exact top of the 45 deg tunnel bevels
    # (Z=512..530 and Z=560..578) so zero perimeters hang in air: the two 10 mm side strips bridge straight along Z!
    cutouts = [
        (486.0, 504.0),  # 1: rear floor
        (512.0, 530.0),  # 2: over rear velcro tunnel (exact bevel-to-bevel, 0 overhangs!)
        (538.0, 552.0),  # 3: center floor
        (560.0, 578.0),  # 4: over front velcro tunnel (exact bevel-to-bevel, 0 overhangs!)
        (583.0, 592.0),  # 5: front floor (leaves 3.4 mm solid before front crash stop)
    ]
    for zc0, zc1 in cutouts:
        cut = box_mm(tm, XC - 13.0, XC + 13.0, Y0 - 1.0, Y_DECK + 1.0, zc0, zc1)
        bop(tm, btray, cut, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    return btray

def vol_inter(tm, b1, b2):
    c1 = tm.copy(b1)
    c2 = tm.copy(b2)
    ok = tm.booleanOperation(c1, c2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return c1.volume if ok else 0.0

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

    tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_occ.component.name = 'TEMP_EXPORT_BANDEJA'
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

    # 1. Remove temporary PREVIEW_BANDEJAS
    for o in list(root.occurrences):
        if o.component.name == 'PREVIEW_BANDEJAS':
            o.deleteMe()

    # 2. Build both definitive solids
    b_matek = build_matek_tray(root, tm)
    b_bat   = build_battery_tray(root, tm)

    # 3. Locate 00. BLUE BULLET v3 - DEFINITIVO -> 01. FUSELAJE -> 01B
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_01  = [o for o in occ_top.childOccurrences if o.component.name.startswith('01.')][0]
    occ_01b = [o for o in occ_01.childOccurrences if o.component.name.startswith('01B.')][0]

    def_bodies = {}
    def_occs = {}
    for c2 in occ_01.childOccurrences:
        for c3 in c2.childOccurrences:
            key = c3.component.name.split('.')[0]
            def_occs[key] = c3
            def_bodies[key] = [b for b in c3.component.bRepBodies]

    occ_maq = [o for o in root.occurrences if o.name.startswith('Maqueta electronica')][0]
    maq_matek = [b for b in occ_maq.component.bRepBodies if 'Matek' in b.name][0]
    maq_bat   = [b for b in occ_maq.component.bRepBodies if 'Bateria' in b.name][0]

    # 4. Audit volumes & collisions
    print("=== VOLUMENES Y SOLIDOS DEFINITIVOS ===")
    for nm, b in [('FP16_Matek', b_matek), ('FP17_Bateria', b_bat)]:
        bb = b.boundingBox
        print(f"  {nm}: solid={b.isSolid}, vol={b.volume:.4f} cm3 (~{b.volume*1.24:.1f} g PLA), "
              f"X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}], "
              f"Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}], "
              f"Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    print("=== AUDITORIA COLISIONES (cm3) ===")
    checks = [
        ('FP16 vs F03', b_matek, def_bodies['F03'][0]),
        ('FP16 vs F02', b_matek, def_bodies['F02'][0]),
        ('FP16 vs FP08_IZQ', b_matek, def_bodies['FP08'][0]),
        ('FP16 vs FP08_DER', b_matek, def_bodies['FP08'][1]),
        ('FP16 vs FP04', b_matek, def_bodies['FP04'][0]),
        ('FP16 vs FP06', b_matek, def_bodies['FP06'][0]),
        ('FP16 vs FP10', b_matek, def_bodies['FP10'][0]),
        ('FP16 vs F05', b_matek, def_bodies['F05'][0]),
        ('FP16 vs MAQ_Matek', b_matek, maq_matek),
        ('FP17 vs F02', b_bat, def_bodies['F02'][0]),
        ('FP17 vs F03', b_bat, def_bodies['F03'][0]),
        ('FP17 vs F01', b_bat, def_bodies['F01'][0]),
        ('FP17 vs F05', b_bat, def_bodies['F05'][0]),
        ('FP17 vs FP16', b_bat, b_matek),
        ('FP17 vs MAQ_Bateria', b_bat, maq_bat),
    ]
    for label, ba, bb_ref in checks:
        v = vol_inter(tm, ba, bb_ref)
        print(f"  {label:20s}: {v:.6f} cm3")
        if v > 1e-4:
            raise RuntimeError(f"Colision inesperada en {label}: {v}")

    # 5. Insert into 01B (replace if already present)
    for o in list(occ_01b.childOccurrences):
        if o.component.name.startswith(('FP16.', 'FP17.')):
            o.deleteMe()

    def add_comp_01b(comp_name, body_name, brep):
        occ = occ_01b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        comp = occ.component
        comp.name = comp_name
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        nb = comp.bRepBodies.add(brep, bf)
        nb.name = body_name
        bf.finishEdit()
        nb.opacity = 1.0
        comp.opacity = 1.0
        return occ, nb

    occ_fp16, b_fp16 = add_comp_01b('FP16. Bandeja Matek F405-Wing V2 (PLA)', 'FP16 Bandeja Matek PLA', b_matek)
    occ_fp17, b_fp17 = add_comp_01b('FP17. Bandeja bateria (PLA)', 'FP17 Bandeja bateria PLA', b_bat)

    # 6. Export STLs bed-flat at Z=0
    fp16_stl = os.path.join(OUT_01B, "FP16. Bandeja Matek F405-Wing V2 (PLA).stl")
    fp17_stl = os.path.join(OUT_01B, "FP17. Bandeja bateria (PLA).stl")
    d16, k16 = export_bed_flat_y_to_z(root, des, tm, b_fp16, fp16_stl)
    d17, k17 = export_bed_flat_y_to_z(root, des, tm, b_fp17, fp17_stl)
    print(f"EXPORTED FP16: {fp16_stl} | {k16:.1f} KB | {d16}")
    print(f"EXPORTED FP17: {fp17_stl} | {k17:.1f} KB | {d17}")

    # 7. Take clean render of both final pieces isolated, then restore full aircraft visibility (F05 ON, 100% opacity)
    saved_vis_01 = []
    for c2 in occ_01.childOccurrences:
        for c3 in c2.childOccurrences:
            saved_vis_01.append((c3, c3.isLightBulbOn))
            if c3 not in (occ_fp16, occ_fp17):
                c3.isLightBulbOn = False
    occ_02 = [o for o in occ_top.childOccurrences if o.component.name.startswith('02.')][0]
    occ_02_vis = occ_02.isLightBulbOn
    occ_02.isLightBulbOn = False

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye = adsk.core.Point3D.create(cm(220.0), cm(370.0), cm(440.0))
    cam.target = adsk.core.Point3D.create(cm(38.4), cm(208.0), cm(565.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    cam.viewExtents = cm(210.0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp16_fp17_definitivas.png"), 1280, 900)

    # Restore everything visible & 100% opacity (including F05 ON!)
    for c3, vis in saved_vis_01:
        c3.isLightBulbOn = True
    occ_02.isLightBulbOn = occ_02_vis
    occ_fp16.isLightBulbOn = True
    occ_fp17.isLightBulbOn = True
    vp.refresh()
    print("Sincronizacion definitiva completada.")
