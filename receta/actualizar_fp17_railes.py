import adsk.core, adsk.fusion, os

OUT_01B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)"
ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
DOC_IMG = r"C:\Users\felip\Documents\Blue Bullet\docs\imagenes"

def cm(v): return v / 10.0

def bop(tm, target, tool, op):
    ok = tm.booleanOperation(target, tool, op)
    if not ok:
        raise RuntimeError(f"Boolean failed (op={op})")
    return target

def box_mm(tm, x0, x1, y0, y1, z0, z1):
    cx, cy, cz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
    return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(cm(cx), cm(cy), cm(cz)),
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        cm(abs(x1 - x0)), cm(abs(y1 - y0)), cm(abs(z1 - z0))
    ))

def extrude_zy_profile_along_x(root, pts_zy_mm, x0_mm, x1_mm, tm):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = "TMP_EXT_X"
    comp = occ.component
    pl_in = comp.constructionPlanes.createInput()
    pl_in.setByOffset(comp.yZConstructionPlane, adsk.core.ValueInput.createByReal(cm(x0_mm)))
    pl = comp.constructionPlanes.add(pl_in)
    sk = comp.sketches.add(pl)
    lines = sk.sketchCurves.sketchLines
    pts_sk = [sk.modelToSketchSpace(adsk.core.Point3D.create(cm(x0_mm), cm(y), cm(z))) for z, y in pts_zy_mm]
    n = len(pts_sk)
    for i in range(n):
        lines.addByTwoPoints(pts_sk[i], pts_sk[(i + 1) % n])
    prof = sk.profiles.item(0)
    ext_in = comp.features.extrudeFeatures.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    nvec = pl.geometry.normal
    dist = cm(x1_mm - x0_mm) if nvec.x > 0 else cm(-(x1_mm - x0_mm))
    ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist))
    ext = comp.features.extrudeFeatures.add(ext_in)
    bc = tm.copy(ext.bodies.item(0))
    occ.deleteMe()
    return bc

def build_battery_tray_rails(root, tm):
    """
    FP17 v2 (Opcion A): Bandeja bateria apoyada de rail a rail sobre F02+F03 (Y = 205.10 mm)
    - 100% plana por debajo en Y = 205.10 mm (Z_bed = 0 -> 0 puentes, 0 soportes!)
    - Ancho total X = 3.30 .. 73.50 mm (70.20 mm, holgura 0.40 mm a las paredes 2.90/73.90)
    - 5.10 mm completamente libres debajo (Y = 200..205.1) para velcros de 20 mm y cables gordos!
    - 2 pestanas laterales exteriores pegadas contra paredes de F02/F03 (1.40 mm x 5.0 mm alto)
      para gran superficie de pegado con CA y rigidez en U puenteando F02-F03.
    - Cuna bateria (41.6 mm interior para LiPo 40.5 mm) ligeramente desplazada 1.8 mm a la derecha
      (XC_bat = 36.60 mm -> X_in = 15.80..57.40, X_out = 13.80..59.40) para dejar a la izquierda
      un carril limpio de 12.7 mm (X = 59.40..72.10) donde entra el ESC de 12 mm de pie!
    - 2 parejas de ranuras verticales pasantes (22 x 3.0 mm) para straps de velcro de 20 mm
      + 5 aberturas pasantes de aligerado + tope delantero anti-impacto protegiendo la Matek.
    """
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType

    X_RAIL_L = 3.30
    X_RAIL_R = 73.50
    W_RIM    = 1.40          # pestanas laterales exteriores contra paredes F02/F03

    XC_BAT   = 35.00         # 3.4 mm a la derecha -> equilibra lateralmente el ESC de 40g y deja X=58.2..70.2 (12 mm) libres bajo el labio X=70.4!
    X_BAT_IL = XC_BAT - 20.80  # 14.20  (interior 41.60 mm para LiPo de 40.5 mm)
    X_BAT_IR = XC_BAT + 20.80  # 55.80
    X_BAT_OL = X_BAT_IL - 2.00 # 12.20
    X_BAT_OR = X_BAT_IR + 2.00 # 57.80  -> pasillo ESC: 57.80..70.40 (bajo labio) / 72.10 (base)!

    Y0     = 205.10          # apoya sobre repisa horizontal Y=205.00 (+0.10 mm holgura)
    Y_DECK = 207.60          # placa maciza de 2.50 mm (100% plana en cama, 0 soportes!)
    Y_RIM  = 212.60          # pestanas exteriores de pegado (5.0 mm sobre placa)
    Y_WALL = 214.10          # rebordes laterales de contencion bateria + tope delantero (6.5 mm sobre placa)

    Z0 = 480.0
    Z1 = 598.0

    # 1. Flat full-width deck spanning rail to rail
    tray = box_mm(tm, X_RAIL_L, X_RAIL_R, Y0, Y_DECK, Z0, Z1)

    # 2. Outer glue flanges along both bay walls (X=3.3..4.7 and 72.1..73.5) -> huge CA bonding area + U-beam rigidity
    rim_l = box_mm(tm, X_RAIL_L, X_RAIL_L + W_RIM, Y_DECK - 0.5, Y_RIM, Z0, Z1)
    rim_r = box_mm(tm, X_RAIL_R - W_RIM, X_RAIL_R, Y_DECK - 0.5, Y_RIM, Z0, Z1)
    bop(tm, tray, rim_l, UNION)
    bop(tm, tray, rim_r, UNION)

    # 3. Battery containment side walls & front crash stop
    w_bl = box_mm(tm, X_BAT_OL, X_BAT_IL, Y_DECK - 0.5, Y_WALL, Z0, Z1)
    w_br = box_mm(tm, X_BAT_IR, X_BAT_OR, Y_DECK - 0.5, Y_WALL, Z0, Z1)
    w_bf = box_mm(tm, X_BAT_OL, X_BAT_OR, Y_DECK - 0.5, Y_WALL, Z1 - 2.60, Z1)
    bop(tm, tray, w_bl, UNION)
    bop(tm, tray, w_br, UNION)
    bop(tm, tray, w_bf, UNION)

    # 4. Two velcro strap zones (Z=510..532 and Z=558..580):
    #    - Notch battery side walls flush down to Y_DECK + 0.6 mm (with 45 deg bevels)
    #    - Cut vertical pass-through slots (22 x 3.2 mm) right alongside the battery so 20 mm straps loop cleanly underneath!
    strap_zones = [(510.0, 532.0), (558.0, 580.0)]
    for zs0, zs1 in strap_zones:
        poly_notch = [
            (zs0 - 2.0, Y_WALL + 1.0),
            (zs1 + 2.0, Y_WALL + 1.0),
            (zs1, Y_DECK + 0.50),
            (zs0, Y_DECK + 0.50),
        ]
        n_l = extrude_zy_profile_along_x(root, poly_notch, X_BAT_OL - 0.5, X_BAT_IL + 0.5, tm)
        n_r = extrude_zy_profile_along_x(root, poly_notch, X_BAT_IR - 0.5, X_BAT_OR + 0.5, tm)
        bop(tm, tray, n_l, DIFF)
        bop(tm, tray, n_r, DIFF)

        # Vertical pass-through slots for 20 mm velcro straps right outside battery walls:
        slot_l = box_mm(tm, 8.20, 11.40, Y0 - 1.0, Y_DECK + 1.5, zs0, zs1)
        slot_r = box_mm(tm, X_BAT_IR + 0.10, X_BAT_OR + 1.30, Y0 - 1.0, Y_DECK + 1.5, zs0, zs1)
        bop(tm, tray, slot_l, DIFF)
        bop(tm, tray, slot_r, DIFF)

    # 5. Five central weight-saving & ventilation cutouts under the battery (matching user's 5 red marks!)
    cutouts_bat = [
        (486.0, 504.0),
        (512.0, 530.0),
        (538.0, 552.0),
        (560.0, 578.0),
        (583.0, 592.0),
    ]
    for zc0, zc1 in cutouts_bat:
        cut = box_mm(tm, XC_BAT - 13.0, XC_BAT + 13.0, Y0 - 1.0, Y_DECK + 1.0, zc0, zc1)
        bop(tm, tray, cut, DIFF)

    # 6. Lightening / cooling slots in the ESC lane (X = 61.5..69.0) and opposite cable lane (X = 6.5..10.5)
    for zc0, zc1 in [(486.0, 505.0), (514.0, 534.0), (542.0, 562.0), (570.0, 590.0)]:
        bop(tm, tray, box_mm(tm, 61.5, 69.0, Y0 - 1.0, Y_DECK + 1.0, zc0, zc1), DIFF)
    for zc0, zc1 in [(486.0, 504.0), (538.0, 552.0), (584.0, 593.0)]:
        bop(tm, tray, box_mm(tm, 6.5, 10.5, Y0 - 1.0, Y_DECK + 1.0, zc0, zc1), DIFF)

    return tray

def vol_inter(tm, b1, b2):
    c1 = tm.copy(b1); c2 = tm.copy(b2)
    ok = tm.booleanOperation(c1, c2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return c1.volume if ok else 0.0

def export_bed_flat_y_to_z(root, des, tm, body, fpath):
    m = adsk.core.Matrix3D.create()
    m.setWithArray([1, 0, 0, 0,  0, 0, -1, 0,  0, 1, 0, 0,  0, 0, 0, 1])  # det=+1, +Y -> +Z_bed
    bc = tm.copy(body)
    tm.transform(bc, m)
    bb = bc.boundingBox
    cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
    cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
    z0 = bb.minPoint.z
    mt = adsk.core.Matrix3D.create()
    mt.translation = adsk.core.Vector3D.create(-cx, -cy, -z0)
    tm.transform(bc, mt)

    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_FP17'
    tbf = to.component.features.baseFeatures.add()
    tbf.startEdit()
    to.component.bRepBodies.add(bc, tbf)
    tbf.finishEdit()
    opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    to.deleteMe()
    bb2 = bc.boundingBox
    return f"{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f} x {(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f} x {(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm", os.path.getsize(fpath)/1024.0

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    b_fp17 = build_battery_tray_rails(root, tm)

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_01  = [o for o in occ_top.childOccurrences if o.component.name.startswith('01.')][0]
    occ_01b = [o for o in occ_01.childOccurrences if o.component.name.startswith('01B.')][0]
    occ_02  = [o for o in occ_top.childOccurrences if o.component.name.startswith('02.')][0]

    def_bodies = {}
    leaves = {}
    for grp in (occ_01, occ_02):
        for sub in grp.childOccurrences:
            for leaf in sub.childOccurrences:
                k = leaf.component.name.split('.')[0]
                leaves[k] = leaf
                def_bodies[k] = [b for b in leaf.component.bRepBodies]

    # Test real battery (77x40.5x34.5) & ESC (73x28x12) seated on the new rail tray (Y=207.65) against F05 tapa!
    bat_test = box_mm(tm, 35.00 - 20.25, 35.00 + 20.25, 207.65, 207.65 + 34.50, 518.0, 595.0)
    esc_test = box_mm(tm, 58.10, 58.10 + 12.00, 207.65, 207.65 + 28.00, 500.0, 573.0)

    bb = b_fp17.boundingBox
    print(f"FP17 v2 (railes): solid={b_fp17.isSolid}, lumps={b_fp17.lumps.count}, vol={b_fp17.volume:.4f} cm3 (~{b_fp17.volume*1.24:.1f} g macizo)")
    print(f"  BB: X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}], Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}], Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    checks = [
        ('FP17 vs F01', b_fp17, def_bodies['F01'][0]),
        ('FP17 vs F02', b_fp17, def_bodies['F02'][0]),
        ('FP17 vs F03', b_fp17, def_bodies['F03'][0]),
        ('FP17 vs F05 (tapa)', b_fp17, def_bodies['F05'][0]),
        ('FP17 vs FP16 (Matek)', b_fp17, def_bodies['FP16'][0]),
        ('FP17 vs Battery', b_fp17, bat_test),
        ('FP17 vs ESC', b_fp17, esc_test),
        ('Battery(Y=207.65) vs F05', bat_test, def_bodies['F05'][0]),
        ('ESC(Y=207.65) vs F05', esc_test, def_bodies['F05'][0]),
        ('ESC(Y=207.65) vs F02', esc_test, def_bodies['F02'][0]),
        ('ESC(Y=207.65) vs F03', esc_test, def_bodies['F03'][0]),
    ]
    for lbl, ba, b_ref in checks:
        v = vol_inter(tm, ba, b_ref)
        print(f"  {lbl:25s}: {v:.6f} cm3")
        if v > 1e-4:
            raise RuntimeError(f"Colision inesperada en {lbl}: {v}")

    # Replace FP17 in 01B
    for o in list(occ_01b.childOccurrences):
        if o.component.name.startswith('FP17.'):
            o.deleteMe()
    nc = occ_01b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'FP17. Bandeja bateria (PLA)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    nb = nc.component.bRepBodies.add(tm.copy(b_fp17), bf)
    nb.name = 'FP17 Bandeja bateria railes PLA'
    bf.finishEdit()
    nb.opacity = 1.0
    nc.component.opacity = 1.0
    leaves['FP17'] = nc

    # Export STL flat on Z=0
    fp_stl = os.path.join(OUT_01B, "FP17. Bandeja bateria (PLA).stl")
    dims, kb = export_bed_flat_y_to_z(root, des, tm, nb, fp_stl)
    print(f"EXPORTED FP17: {fp_stl} | {kb:.1f} KB | {dims}")

    # Render updated bay view (save both to artifacts and docs/imagenes/04_bahia_electronica_bandejas.png!)
    orig_vis = root.isOriginFolderLightBulbOn
    root.isOriginFolderLightBulbOn = False
    occ_02.isLightBulbOn = False
    for k, occ in leaves.items():
        if k.startswith(('F0', 'FP')):
            vis = k in ('F02', 'F03', 'FP16', 'FP17', 'FP08')
            occ.isLightBulbOn = vis
            op = 0.42 if k in ('F02', 'F03') else 1.0
            for b in occ.component.bRepBodies:
                b.opacity = op

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye = adsk.core.Point3D.create(cm(195.0), cm(405.0), cm(445.0))
    cam.target = adsk.core.Point3D.create(cm(38.4), cm(212.0), cm(565.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    cam.viewExtents = cm(215.0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp17_railes_encaje.png"), 1280, 900)
    vp.saveAsImageFile(os.path.join(DOC_IMG, "04_bahia_electronica_bandejas.png"), 1280, 900)

    # Front cross-section view looking into F02+F03 from Z=440 showing the 5.1 mm cable/velcro tunnel underneath!
    cam.eye = adsk.core.Point3D.create(cm(38.4), cm(215.0), cm(390.0))
    cam.target = adsk.core.Point3D.create(cm(38.4), cm(210.0), cm(540.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    cam.viewExtents = cm(95.0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp17_railes_tunel_inferior.png"), 1280, 900)

    # Restore everything visible & 100% opacity
    occ_02.isLightBulbOn = True
    for k, occ in leaves.items():
        occ.isLightBulbOn = True
        for b in occ.component.bRepBodies:
            b.opacity = 1.0
    root.isOriginFolderLightBulbOn = orig_vis
    vp.refresh()
    print("Renders y restauracion OK.")
