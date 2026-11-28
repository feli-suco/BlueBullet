import adsk.core, adsk.fusion, math, os

OUT_02B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)"
ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"

def cm(v): return v / 10.0

def bop(tm, target, tool, op):
    ok = tm.booleanOperation(target, tool, op)
    if not ok:
        raise RuntimeError(f"Boolean failed (op={op})")
    return target

def semi_pt_n(tm, pt_cm, n_vec, lejos=50.0):
    """Everything BEHIND the plane (opposite to n_vec), coords in cm."""
    nv = n_vec.copy(); nv.normalize()
    ref = adsk.core.Vector3D.create(0, 0, 1) if abs(nv.z) < 0.9 else adsk.core.Vector3D.create(1, 0, 0)
    a = nv.crossProduct(ref); a.normalize()
    c = adsk.core.Point3D.create(pt_cm.x - nv.x*lejos, pt_cm.y - nv.y*lejos, pt_cm.z - nv.z*lejos)
    return tm.createBox(adsk.core.OrientedBoundingBox3D.create(c, nv, a, 2*lejos, 100.0, 100.0))

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
    XC = 38.38

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_02  = [o for o in occ_top.childOccurrences if o.component.name.startswith('02.')][0]
    occ_02b = [o for o in occ_02.childOccurrences if o.component.name.startswith('02B.')][0]

    bodies = {}
    for sub in occ_02.childOccurrences:
        for leaf in sub.childOccurrences:
            key = leaf.component.name.split('.')[0]
            for b in leaf.component.bRepBodies:
                if (b.boundingBox.minPoint.x + b.boundingBox.maxPoint.x) * 5.0 < XC:
                    bodies[key] = b

    ap02, a02, a04, a05 = bodies['AP02'], bodies['A02'], bodies['A04'], bodies['A05']
    vol_orig = ap02.volume

    # 1. Exact hinge axis & outer top/bottom planes directly from AP02 faces!
    ax_p = adsk.core.Point3D.create(-43.860, 21.998, 27.404)
    ax_v = adsk.core.Vector3D.create(0.9357, -0.0030, 0.3529)
    ax_v.normalize()
    w = ax_v.crossProduct(adsk.core.Vector3D.create(0, 1, 0)); w.normalize()  # forward into wing (+Z)
    v = w.crossProduct(ax_v); v.normalize()  # up (+Y)

    top_plane = None  # (pt_cm, n_out)
    bot_plane = None
    for f in ap02.faces:
        if f.geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType and f.area > 0.18:
            _, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
            if n.y > 0.9:
                top_plane = (f.pointOnFace, n)
            elif n.y < -0.9:
                bot_plane = (f.pointOnFace, n)
    if top_plane is None or bot_plane is None:
        raise RuntimeError("No se encontraron las caras exteriores superior/inferior de AP02")

    def pt_uvw(du, dv, dw):
        return adsk.core.Point3D.create(
            ax_p.x + (du*ax_v.x + dv*v.x + dw*w.x)/10.0,
            ax_p.y + (du*ax_v.y + dv*v.y + dw*w.y)/10.0,
            ax_p.z + (du*ax_v.z + dv*v.z + dw*w.z)/10.0
        )

    # 2. Build clean full-width reinforcement solid filling the entire hourglass neck & triangles
    #    from w = 0.0 mm (tangent vertical center of barrel R=2.25 -> clean tangential blend, zero overhang on rear!)
    #    to w = +3.6 mm (well into the tabs), across exact full width X = [-441.00, -436.20],
    #    strictly bounded by AP02's own outer top & bottom skin planes!
    reinf = tm.createBox(adsk.core.OrientedBoundingBox3D.create(
        pt_uvw(0.0, 0.0, 1.80), ax_v, v, 0.90, 0.95, 0.36  # w from 0.0 to +3.6 mm
    ))
    # Clip strictly to X = [-441.00, -436.20] (exact 4.80 mm flat side faces!)
    bx_x = tm.createBox(adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(-43.86, 22.0, 27.6),
        adsk.core.Vector3D.create(1,0,0), adsk.core.Vector3D.create(0,1,0),
        0.48, 2.0, 2.0
    ))
    bop(tm, reinf, bx_x, INTER)
    # Clip strictly inside top & bottom aerodynamic faces of AP02 (so it NEVER stands proud of wing skin!)
    bop(tm, reinf, semi_pt_n(tm, top_plane[0], top_plane[1]), INTER)
    bop(tm, reinf, semi_pt_n(tm, bot_plane[0], bot_plane[1]), INTER)

    # Smooth 45 deg tangent chamfer on the rear upper & lower corners (w=0..1.4, |v|>2.25) so the neck blends
    # cleanly from the R=2.25 barrel up to the outer tab faces (aesthetic + even cleaner elevon clearance!)
    # Plane from (w=0, v=+2.25) up-forward at 45 deg -> normal (-w + v) pointing back-up!
    n_rear_top = adsk.core.Vector3D.create(-w.x + v.x, -w.y + v.y, -w.z + v.z); n_rear_top.normalize()
    n_rear_bot = adsk.core.Vector3D.create(-w.x - v.x, -w.y - v.y, -w.z - v.z); n_rear_bot.normalize()
    bop(tm, reinf, semi_pt_n(tm, pt_uvw(0, +2.25, 0.0), n_rear_top), INTER)
    bop(tm, reinf, semi_pt_n(tm, pt_uvw(0, -2.25, 0.0), n_rear_bot), INTER)

    # Subtract A02 with 0.15 mm clearance in -w and +-v so the exact proven fit on A02 is 100% preserved!
    a02_crop = tm.copy(a02)
    bop(tm, a02_crop, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(-43.86, 22.0, 27.8),
        adsk.core.Vector3D.create(1,0,0), adsk.core.Vector3D.create(0,1,0),
        1.2, 1.5, 1.5
    )), INTER)
    for (dv_s, dw_s) in [(0,0), (0,-0.15), (0.15,0), (-0.15,0), (0.15,-0.15), (-0.15,-0.15)]:
        c_sh = tm.copy(a02_crop)
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(
            (dv_s*v.x + dw_s*w.x)/10.0, (dv_s*v.y + dw_s*w.y)/10.0, (dv_s*v.z + dw_s*w.z)/10.0
        )
        tm.transform(c_sh, m)
        bop(tm, reinf, c_sh, DIFF)

    # Subtract pin bore D = 2.50 mm (R = 1.25 mm)
    bore = tm.createCylinderOrCone(pt_uvw(-5.0, 0, 0), 0.125, pt_uvw(+5.0, 0, 0), 0.125)
    bop(tm, reinf, bore, DIFF)

    # Union with original AP02 -> keeps exact tabs, exact barrel, and adds solid full-width neck!
    ap02_der = tm.copy(ap02)
    bop(tm, ap02_der, reinf, UNION)
    # Re-ensure clean bore & exact X flat faces
    bop(tm, ap02_der, bore, DIFF)
    bop(tm, ap02_der, bx_x, INTER)

    # 3. Mirror across XC = 38.38 mm for IZQ (X > 38.38 = babor en vuelo!)
    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * cm(XC),
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    ap02_izq = tm.copy(ap02_der)
    tm.transform(ap02_izq, m_refl)

    # 4. Full collision audit (static + elevon deflected +-25 deg and +-35 deg!)
    def iv(a, b):
        c = tm.copy(a)
        ok = tm.booleanOperation(c, tm.copy(b), INTER)
        return c.volume if ok else 0.0

    print(f"AP02 REFORZADO: solid={ap02_der.isSolid}, lumps={ap02_der.lumps.count}, "
          f"vol={vol_orig:.4f} -> {ap02_der.volume:.4f} cm3 (+{(ap02_der.volume/vol_orig - 1)*100:.1f}%)")
    v_a02 = iv(ap02_der, a02_crop)
    print(f"  Collision vs A02 (0 deg)   : {v_a02:.6f} cm3")
    if v_a02 > 1e-5:
        raise RuntimeError(f"Colision con A02: {v_a02}")
    for ang in (0.0, 25.0, -25.0, 35.0, -35.0):
        mr = adsk.core.Matrix3D.create()
        mr.setToRotation(math.radians(ang), ax_v, ax_p)
        c4 = tm.copy(a04); tm.transform(c4, mr)
        c5 = tm.copy(a05); tm.transform(c5, mr)
        v4, v5 = iv(ap02_der, c4), iv(ap02_der, c5)
        print(f"  Elevon {ang:+5.1f} deg -> vs A04: {v4:.6f} cm3 | vs A05: {v5:.6f} cm3")
        if v4 > 1e-5 or v5 > 1e-5:
            raise RuntimeError(f"Colision con elevon en {ang} deg: v4={v4}, v5={v5}")

    # 5. Update AP02 in 00. BLUE BULLET v3 - DEFINITIVO -> 02B
    for o in list(occ_02b.childOccurrences):
        if o.component.name.startswith('AP02.'):
            o.deleteMe()
    nc = occ_02b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'AP02. Clips centrales elevon izq y der (2x PLA)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    b_izq = nc.component.bRepBodies.add(tm.copy(ap02_izq), bf)
    b_izq.name = 'AP02 Clip central elevon IZQ PLA (cuello reforzado)'
    b_der = nc.component.bRepBodies.add(tm.copy(ap02_der), bf)
    b_der.name = 'AP02 Clip central elevon DER PLA (cuello reforzado)'
    bf.finishEdit()
    b_izq.opacity = 1.0
    b_der.opacity = 1.0
    nc.component.opacity = 1.0

    # 6. Export both STLs flat on their side face (X -> +Z_bed for IZQ, -X -> +Z_bed for DER, det=+1, height=4.80 mm!)
    def export_side(body, flip_x, fpath):
        m = adsk.core.Matrix3D.create()
        if flip_x:
            # mat_x_to_z_neg (det = +1)
            m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        else:
            # mat_x_to_z_pos (det = +1)
            m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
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
        to.component.name = 'TEMP_EXP_AP02'
        bf2 = to.component.features.baseFeatures.add()
        bf2.startEdit()
        to.component.bRepBodies.add(bc, bf2)
        bf2.finishEdit()
        opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        des.exportManager.execute(opts)
        to.deleteMe()
        bb2 = bc.boundingBox
        dims = f"{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f} x {(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f} x {(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm"
        print(f"EXPORTED: {os.path.basename(fpath)} | {os.path.getsize(fpath)/1024:.1f} KB | {dims}")

    export_side(b_izq, False, os.path.join(OUT_02B, "AP02. Clips centrales elevon izq y der (2x PLA) - IZQ.stl"))
    export_side(b_der, True,  os.path.join(OUT_02B, "AP02. Clips centrales elevon izq y der (2x PLA) - DER.stl"))

    # 7. Take close-up render of reinforced AP02 seated between A02, A04 & A05 (matching user's angle!)
    occ_01 = [o for o in occ_top.childOccurrences if o.component.name.startswith('01.')][0]
    occ_01.isLightBulbOn = False
    for sub in occ_02.childOccurrences:
        for leaf in sub.childOccurrences:
            k = leaf.component.name.split('.')[0]
            leaf.isLightBulbOn = k in ('A02', 'A04', 'A05', 'AP02')
    orig_vis = root.isOriginFolderLightBulbOn
    root.isOriginFolderLightBulbOn = False

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye = adsk.core.Point3D.create(cm(-448.0), cm(255.0), cm(260.0))
    cam.target = adsk.core.Point3D.create(cm(-438.6), cm(220.0), cm(276.0))
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    cam.viewExtents = cm(22.0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "ap02_reforzado_encaje.png"), 1280, 900)

    # Restore everything visible
    occ_01.isLightBulbOn = True
    for sub in occ_02.childOccurrences:
        for leaf in sub.childOccurrences:
            leaf.isLightBulbOn = True
    root.isOriginFolderLightBulbOn = orig_vis
    vp.refresh()
    print("Render ap02_reforzado_encaje.png guardado OK.")
