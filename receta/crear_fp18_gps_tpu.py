import adsk.core, adsk.fusion, os, math

ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
OUT_01B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)"

def cm(v): return v / 10.0

def bop(tm, target, tool, op):
    ok = tm.booleanOperation(target, tool, op)
    if not ok:
        raise RuntimeError(f"Boolean failed (op={op})")
    return target

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    # 1. Copy original TPU GPS mount from Maqueta CAD Fuselaje v3:1
    occ_cad = [o for o in root.occurrences if o.name == 'Maqueta CAD Fuselaje v3:1'][0]
    b_src = [b for b in occ_cad.component.bRepBodies if 'Soporte GPS TPU' in b.name][0]
    b_gps = [b for b in occ_cad.component.bRepBodies if 'Modulo GPS' in b.name][0]

    tpu = tm.copy(b_src)

    # Normal to the flat underside/topside of the mounting lugs:
    # From inspection: n_up = (0.0, +0.98882, -0.14910)
    ny, nz = 0.98882, -0.14910
    k = math.hypot(ny, nz)
    ny, nz = ny / k, nz / k

    # Find exact signed distance along n_up for the bottom & top planes of the 2 mounting lugs
    # Bottom plane passes through (25.38, 241.55, 417.74)? Let's measure from the largest bottom lug face!
    bot_d = None
    top_d = None
    for f in b_src.faces:
        if f.geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType:
            _, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
            p = f.pointOnFace
            d = p.y * 10.0 * ny + p.z * 10.0 * nz
            if f.area > 1.5 and n.y < -0.95 and (p.x * 10.0 < 30.0):
                bot_d = d
            if f.area > 0.9 and f.area < 1.3 and n.y > 0.95 and (p.x * 10.0 < 30.0):
                top_d = d
    print(f"Lug planes along n_up: bot_d={bot_d:.3f} mm, top_d={top_d:.3f} mm, thickness={top_d - bot_d:.3f} mm")

    # 4 exact hole axes from inspection:
    # (25.38, 241.55, 417.74), (51.38, 241.55, 417.74), (25.38, 245.21, 441.96), (51.38, 245.21, 441.96)
    holes = [
        (25.38, 241.55, 417.74),
        (51.38, 241.55, 417.74),
        (25.38, 245.21, 441.96),
        (51.38, 245.21, 441.96),
    ]

    # Plug old D=3.0 mm holes flush between bot_d and top_d (R=1.70 mm so it merges cleanly inside R=2.80 lug),
    # then drill clean D=2.20 mm (R=1.10 mm) M2 through-holes!
    for x, y, z in holes:
        d0 = y * ny + z * nz
        # Point on bottom face and top face along axis n_up
        p_bot = (x, y + (bot_d - d0) * ny, z + (bot_d - d0) * nz)
        p_top = (x, y + (top_d - d0) * ny, z + (top_d - d0) * nz)
        plug = tm.createCylinderOrCone(
            adsk.core.Point3D.create(cm(p_bot[0]), cm(p_bot[1]), cm(p_bot[2])), cm(1.75),
            adsk.core.Point3D.create(cm(p_top[0]), cm(p_top[1]), cm(p_top[2])), cm(1.75)
        )
        bop(tm, tpu, plug, adsk.fusion.BooleanTypes.UnionBooleanType)

    for x, y, z in holes:
        d0 = y * ny + z * nz
        p_lo = (x, y + (bot_d - 2.0 - d0) * ny, z + (bot_d - 2.0 - d0) * nz)
        p_hi = (x, y + (top_d + 2.0 - d0) * ny, z + (top_d + 2.0 - d0) * nz)
        hole_m2 = tm.createCylinderOrCone(
            adsk.core.Point3D.create(cm(p_lo[0]), cm(p_lo[1]), cm(p_lo[2])), cm(1.10),  # D = 2.20 mm for M2
            adsk.core.Point3D.create(cm(p_hi[0]), cm(p_hi[1]), cm(p_hi[2])), cm(1.10)
        )
        bop(tm, tpu, hole_m2, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    # Audit collisions vs F01 and GPS module
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_01  = [o for o in occ_top.childOccurrences if o.component.name.startswith('01.')][0]
    occ_01a = [o for o in occ_01.childOccurrences if o.component.name.startswith('01A.')][0]
    occ_01b = [o for o in occ_01.childOccurrences if o.component.name.startswith('01B.')][0]
    b_f01   = [c for c in occ_01a.childOccurrences if c.component.name.startswith('F01.')][0].component.bRepBodies.item(0)

    def inter_v(a, b):
        c = tm.copy(a)
        ok = tm.booleanOperation(c, tm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return c.volume if ok else 0.0

    v_f01 = inter_v(tpu, b_f01)
    v_gps = inter_v(tpu, b_gps)
    print(f"FP18 TPU: solid={tpu.isSolid}, lumps={tpu.lumps.count}, vol={tpu.volume:.4f} cm3 (~{tpu.volume*1.21:.1f} g TPU)")
    print(f"  COLISION FP18 vs F01: {v_f01:.6f} cm3")
    print(f"  COLISION FP18 vs GPS: {v_gps:.6f} cm3")

    # Add/replace FP18 in 01B
    for o in list(occ_01b.childOccurrences):
        if o.component.name.startswith('FP18.'):
            o.deleteMe()
    nc = occ_01b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'FP18. Soporte GPS GEP-M10-DQ (TPU)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    nb = nc.component.bRepBodies.add(tm.copy(tpu), bf)
    nb.name = 'FP18 Soporte GPS M2 TPU'
    bf.finishEdit()
    nb.opacity = 1.0
    nc.component.opacity = 1.0

    # Export STL flat on its mounting lug plane (ez = (0, ny, nz), ex = (1, 0, 0), ey = ez x ex = (0, nz, -ny), det=+1!)
    # Check det: ex=(1,0,0), ey=(0,nz,-ny), ez=(0,ny,nz) -> ey x ez = (nz^2 + ny^2, 0, 0) = (+1, 0, 0) = ex -> det = +1!
    m = adsk.core.Matrix3D.create()
    m.setWithArray([
        1.0,  0.0,  0.0, 0.0,
        0.0,   nz,  -ny, 0.0,
        0.0,   ny,   nz, 0.0,
        0.0,  0.0,  0.0, 1.0
    ])
    bc = tm.copy(tpu)
    tm.transform(bc, m)
    bb = bc.boundingBox
    cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
    cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
    z0 = bb.minPoint.z
    mt = adsk.core.Matrix3D.create()
    mt.translation = adsk.core.Vector3D.create(-cx, -cy, -z0)
    tm.transform(bc, mt)

    fp_stl = os.path.join(OUT_01B, "FP18. Soporte GPS GEP-M10-DQ (TPU).stl")
    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_FP18'
    bf2 = to.component.features.baseFeatures.add()
    bf2.startEdit()
    to.component.bRepBodies.add(bc, bf2)
    bf2.finishEdit()
    opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fp_stl)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    to.deleteMe()

    bb2 = bc.boundingBox
    dims = f"{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f} x {(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f} x {(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm"
    print(f"EXPORTED FP18: {fp_stl} | {os.path.getsize(fp_stl)/1024:.1f} KB | {dims}")

    # Render close-up of F01 + FP18 on top of F01 (make F01 slightly translucent for 1 photo to show M2 pockets + ribs!)
    occ_02 = [o for o in occ_top.childOccurrences if o.component.name.startswith('02.')][0]
    occ_02.isLightBulbOn = False
    for c2 in occ_01.childOccurrences:
        for c3 in c2.childOccurrences:
            c3.isLightBulbOn = c3.component.name.startswith(('F01.', 'FP18.'))
    b_f01.opacity = 0.55

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye = adsk.core.Point3D.create(cm(95.0), cm(300.0), cm(365.0))
    cam.target = adsk.core.Point3D.create(cm(38.4), cm(240.0), cm(425.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    cam.viewExtents = cm(70.0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "f01_fp18_gps_encaje.png"), 1280, 900)

    # Restore full aircraft visible & 100% opacity
    b_f01.opacity = 1.0
    occ_02.isLightBulbOn = True
    for c2 in occ_01.childOccurrences:
        for c3 in c2.childOccurrences:
            c3.isLightBulbOn = True
    vp.refresh()
    print("Render y restauracion OK.")
