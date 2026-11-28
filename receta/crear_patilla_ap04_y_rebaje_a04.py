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
    K = math.sqrt(0.5)

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0, y1, z0, z1):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def cil(p1, p2, r):
        return tm.createCylinderOrCone(P(*p1), r/10.0, P(*p2), r/10.0)
    def semi(pt, nrm, sz=300.0):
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

    occ_top  = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a  = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b  = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_a02  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0]
    occ_a04  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A04.')][0]
    occ_a05  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A05.')][0]
    H_ala    = tm.copy([o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0].component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)'))

    # =========================================================================
    # PARAMETROS DEFINITIVOS DE AP04 (PATILLA ELEVON) Y REBAJE EN A04
    # =========================================================================
    X_HORN    = -360.30    # Plano exacto del brazo del MG90S
    W_BASE_X  = 6.00       # Ancho base empotrada (X = -363.30 .. -357.30)
    Z_BASE_0  = 286.00     # Cola base
    Z_BASE_1  = 301.00     # Frente base
    PROF_BASE = 1.20       # Profundidad rebaje y espesor base
    HOLG_REB  = 0.15       # Holgura de encaje en el rebaje de A04
    THK_FIN   = 2.20       # Espesor aleta (PLA rigido)
    Z_HOLE    = 303.60     # Unico agujero central (varilla 100% horizontal y plana!)
    Y_HOLE    = 205.00     # Brazo 14.8 mm -> relacion 1:1 paralela al MG90S!
    R_HOLE    = 0.80       # O 1.60 mm
    R_TIP     = 2.60       # Radio redondeado en la punta alrededor del agujero (1.80 mm de pared solida!)

    # Plano exacto del intrados de A04 en X = -360.30 entre Z = 286 y Z = 301:
    y_bot_301 = 216.68
    y_bot_286 = 218.02
    tz = unit((0.0, y_bot_301 - y_bot_286, 301.0 - 286.0))     # (0, -0.0890, +0.9960)
    ny = unit((0.0, 301.0 - 286.0, -(y_bot_301 - y_bot_286)))  # (0, +0.9960, +0.0890) apunta hacia +Y (adentro de A04)
    y_mid_surf = (y_bot_301 + y_bot_286) / 2.0
    z_mid_base = (Z_BASE_0 + Z_BASE_1) / 2.0

    # =========================================================================
    # 1. REBAJE BISELADO A 45 DEG EN A04 (IZQ Y DER) — 100% IMPRIMIBLE EN MODO ESPIRAL
    # =========================================================================
    x0_r = X_HORN - W_BASE_X/2.0 - HOLG_REB
    x1_r = X_HORN + W_BASE_X/2.0 + HOLG_REB
    z0_r = Z_BASE_0 - HOLG_REB
    z1_r = Z_BASE_1 + HOLG_REB

    # Fondo plano exacto del rebaje (paralelo al intrados a PROF_BASE = 1.20 mm hacia adentro) -> coincide 1:1 con la base plana de AP04!
    # Un punto (x, y, z) esta dentro del rebaje si esta POR DEBAJO del plano fondo_rebaje:
    #   (P - P_fondo) . ny <= 0, donde P_fondo = (X_HORN, y_mid_surf + ny[1]*PROF_BASE, z_mid_base + ny[2]*PROF_BASE)
    p_fondo_r = (X_HORN, y_mid_surf + ny[1]*PROF_BASE, z_mid_base + ny[2]*PROF_BASE)
    rebaje = box(x0_r - PROF_BASE - 0.5, x1_r + PROF_BASE + 0.5, 205.0, 226.0, z0_r, z1_r)
    tm.booleanOperation(rebaje, semi(p_fondo_r, ny), DIFF)
    # Biseles a 45 deg en X_min y X_max para 0 voladizos al imprimir A04 en Modo Espiral (sube en +X)!
    tm.booleanOperation(rebaje, semi((x0_r, y_mid_surf + PROF_BASE, z_mid_base), (-K, K, 0.0)), DIFF)
    tm.booleanOperation(rebaje, semi((x1_r, y_mid_surf + PROF_BASE, z_mid_base), ( K, K, 0.0)), DIFF)

    a04_orig_izq = tm.copy(occ_a04.component.bRepBodies.item(0))
    a04_new_izq  = tm.copy(a04_orig_izq)
    tm.booleanOperation(a04_new_izq, tm.copy(rebaje), DIFF)
    a04_new_der  = mirror_x(a04_new_izq)

    # =========================================================================
    # 2. CONSTRUIR PATILLA DEFINITIVA AP04 (IZQ Y DER) — 1 SOLO AGUJERO CENTRAL + BASE 100% PLANA
    # =========================================================================
    # Base plana de 6.0 x 15.0 x 1.15 mm (0.05 mm de holgura en el fondo del rebaje para 0 colision y capa de CA!)
    PROF_PAT = PROF_BASE - 0.05  # 1.15 mm
    p_top_pat = (X_HORN, y_mid_surf + ny[1]*PROF_PAT, z_mid_base + ny[2]*PROF_PAT)
    c_base = (X_HORN, y_mid_surf + ny[1]*(PROF_PAT/2.0), z_mid_base + ny[2]*(PROF_PAT/2.0))
    base_pat = obox(c_base, (1, 0, 0), ny, W_BASE_X, PROF_PAT, Z_BASE_1 - Z_BASE_0)
    # Mismos biseles a 45 deg en X que el rebaje (con 0.15 mm menos de ancho -> entra suave y autocentrada!)
    tm.booleanOperation(base_pat, semi((X_HORN - W_BASE_X/2.0, y_mid_surf + PROF_PAT, z_mid_base), (-K, K, 0.0)), DIFF)
    tm.booleanOperation(base_pat, semi((X_HORN + W_BASE_X/2.0, y_mid_surf + PROF_PAT, z_mid_base), ( K, K, 0.0)), DIFF)

    # Aleta compacta con UN SOLO AGUJERO en (Y_HOLE=205.0, Z_HOLE=303.6) y punta semicircular R_TIP = 2.60 mm!
    # Angulo delantero desde la base Z=301.0 hasta Z=306.2 (Z_HOLE + R_TIP) en 5.2 mm de altura -> <= 45 deg (0 soportes!)
    for o in list(root.occurrences):
        if o.component.name in ('TEMP_AP04_FIN', 'PREVIEW_PATILLA_SERVO'): o.deleteMe()
    tmp_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_f.component.name = 'TEMP_AP04_FIN'
    fc = tmp_f.component

    pi = fc.constructionPlanes.createInput()
    pi.setByOffset(fc.yZConstructionPlane, adsk.core.ValueInput.createByReal(X_HORN / 10.0))
    pl_x = fc.constructionPlanes.add(pi)
    sk = fc.sketches.add(pl_x)
    # Perfil compacto y elegante de la aleta:
    # - Punta inferior redondeada alrededor de (Y_HOLE=205.0, Z_HOLE=303.6) con radio R_TIP=2.60 mm
    #   (construida con 7 puntos del arco semicircular desde Z=306.2, Y=205.0 hasta Z=301.6, Y=203.3!)
    pts_3d = [
        P(X_HORN, 218.8, Z_BASE_0),         # anclaje trasero dentro base (luego se corta plano con p_top_pat!)
        P(X_HORN, 217.5, Z_BASE_1),         # anclaje delantero dentro base
        P(X_HORN, 211.5, Z_HOLE + R_TIP),   # rampa delantera a ~45 deg desde base hasta frente del agujero (0 soportes!)
    ]
    # Arco semicircular inferior centrado en (Y_HOLE, Z_HOLE) de angulo 0 deg (+Z) hasta -140 deg (hacia atras-arriba)
    for ang_deg in (0, -25, -50, -75, -100, -125, -145):
        a = math.radians(ang_deg)
        yy = Y_HOLE + R_TIP * math.sin(a)
        zz = Z_HOLE + R_TIP * math.cos(a)
        pts_3d.append(P(X_HORN, yy, zz))
    pts_3d.append(P(X_HORN, y_bot_286 - 0.1, Z_BASE_0))  # espalda aerodinamica recta hasta la cola de la base!

    pts2 = [sk.modelToSketchSpace(q) for q in pts_3d]
    lines = sk.sketchCurves.sketchLines
    for i in range(len(pts2)):
        lines.addByTwoPoints(pts2[i], pts2[(i+1)%len(pts2)])

    ext_in = fc.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext_in.setSymmetricExtent(adsk.core.ValueInput.createByReal((THK_FIN / 2.0) / 10.0), True)
    ext_f = fc.features.extrudeFeatures.add(ext_in)
    aleta = tm.copy(ext_f.bodies.item(0))
    tmp_f.deleteMe()

    pat_izq = tm.copy(base_pat)
    tm.booleanOperation(pat_izq, aleta, UNION)
    # Recortar cara superior 100% PLANA a ras de p_top_pat (0 sobresaliente atras, apoya plana en cama Z=0!)
    tm.booleanOperation(pat_izq, semi(p_top_pat, ny), DIFF)
    # Taladrar el UNICO agujero central O 1.60 mm (R = 0.80 mm)
    tm.booleanOperation(pat_izq, cil((X_HORN - 5.0, Y_HOLE, Z_HOLE), (X_HORN + 5.0, Y_HOLE, Z_HOLE), R_HOLE), DIFF)
    pat_der = mirror_x(pat_izq)

    # =========================================================================
    # 3. AUDITORIA DE COLISIONES Y LUMPS
    # =========================================================================
    b_a02 = occ_a02.component.bRepBodies.item(0)
    b_a05 = occ_a05.component.bRepBodies.item(0)
    print("=== AUDITORIA AP04 DEFINITIVA Y A04 CON REBAJE ===")
    print(f"  AP04_IZQ: lumps={pat_izq.lumps.count}, vol={pat_izq.volume:.4f} cm3")
    print(f"  A04_IZQ:  lumps={a04_new_izq.lumps.count}, vol={a04_new_izq.volume:.4f} cm3")
    print(f"  Colision AP04_IZQ vs A04_IZQ (con rebaje): {vol_inter(pat_izq, a04_new_izq):.6f} cm3")
    print(f"  Colision AP04_DER vs A04_DER (con rebaje): {vol_inter(pat_der, a04_new_der):.6f} cm3")
    print(f"  Colision AP04_IZQ vs A02_IZQ (ala):        {vol_inter(pat_izq, b_a02):.6f} cm3")
    print(f"  Colision A04_IZQ  vs A05_IZQ:              {vol_inter(a04_new_izq, b_a05):.6f} cm3")

    # =========================================================================
    # 4. ACTUALIZAR A04 Y CREAR/ACTUALIZAR AP04 EN 00. BLUE BULLET v3 - DEFINITIVO
    # =========================================================================
    comp_a04 = occ_a04.component
    for bf in list(comp_a04.features.baseFeatures): bf.deleteMe()
    for b in list(comp_a04.bRepBodies): b.deleteMe()
    bf4 = comp_a04.features.baseFeatures.add()
    bf4.startEdit()
    b4l = comp_a04.bRepBodies.add(a04_new_izq, bf4); b4l.name = 'A04 Elevon mitad A IZQ (TE 1.15 + rebaje patilla)'; b4l.opacity = 0.40
    b4r = comp_a04.bRepBodies.add(a04_new_der, bf4); b4r.name = 'A04 Elevon mitad A DER (TE 1.15 + rebaje patilla)'; b4r.opacity = 0.40
    bf4.finishEdit()

    # Crear o actualizar AP04 dentro de 02B. Piezas Auxiliares Alas (PLA)
    occ_ap04 = None
    for c3 in occ_02b.childOccurrences:
        if c3.component.name.startswith('AP04.'):
            occ_ap04 = c3
            break
    if occ_ap04 is None:
        occ_ap04 = occ_02b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ_ap04.component.name = 'AP04. Patillas elevon izq y der (2x PLA)'
    comp_ap04 = occ_ap04.component
    for bf in list(comp_ap04.features.baseFeatures): bf.deleteMe()
    for b in list(comp_ap04.bRepBodies): b.deleteMe()
    bfp = comp_ap04.features.baseFeatures.add()
    bfp.startEdit()
    bpl = comp_ap04.bRepBodies.add(pat_izq, bfp); bpl.name = 'AP04 Patilla elevon IZQ PLA'; bpl.opacity = 0.40
    bpr = comp_ap04.bRepBodies.add(pat_der, bfp); bpr.name = 'AP04 Patilla elevon DER PLA'; bpr.opacity = 0.40
    bfp.finishEdit()
    print("Actualizados A04 y AP04 en 00. BLUE BULLET v3 - DEFINITIVO.")

    # =========================================================================
    # 5. EXPORTAR STLs (A04 DE PIE EN Z=0 Y AP04 APOYADA PLANA SOBRE SU BASE EN Z=0, 0 SOPORTES!)
    # =========================================================================
    def mat_x_to_z_pos():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_neg():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_base_patilla():
        # Cara superior plana de la base tiene normal ny = (0, +0.996, +0.089).
        # Queremos esa cara en Z_bed = 0 y la aleta subiendo hacia +Z_bed = -ny = (0, -0.996, -0.089)!
        # ex = (1, 0, 0), ez = -ny -> ey = ez x ex = (0, -0.089, +0.996) -> det = +1 exacto!
        ez = (-ny[0], -ny[1], -ny[2])
        ex = (1.0, 0.0, 0.0)
        ey = unit((ez[1]*ex[2]-ez[2]*ex[1], ez[2]*ex[0]-ez[0]*ex[2], ez[0]*ex[1]-ez[1]*ex[0]))
        det = ex[0]*(ey[1]*ez[2]-ey[2]*ez[1]) + ex[1]*(ey[2]*ez[0]-ey[0]*ez[2]) + ex[2]*(ey[0]*ez[1]-ey[1]*ez[0])
        assert abs(det - 1.0) < 1e-6, f"det={det}"
        m = adsk.core.Matrix3D.create()
        m.setWithArray([ex[0],ex[1],ex[2],0, ey[0],ey[1],ey[2],0, ez[0],ez[1],ez[2],0, 0,0,0,1])
        return m

    OUT_02A = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    OUT_02B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)"
    exp_mgr = des.exportManager

    def export_stl(tb_orig, mat_rot, out_dir, fname):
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
            if o.component.name == 'TEMP_EXPORT_AP04': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_EXPORT_AP04'
        tc = tmp_e.component
        bf2 = tc.features.baseFeatures.add()
        bf2.startEdit()
        tc.bRepBodies.add(b_copy, bf2)
        bf2.finishEdit()
        fpath = os.path.join(out_dir, fname)
        opts = exp_mgr.createSTLExportOptions(tc.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_e.deleteMe()
        bb2 = b_copy.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"  STL OK ({kb:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    export_stl(a04_new_izq, mat_x_to_z_pos(), OUT_02A, "A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a04_new_der, mat_x_to_z_neg(), OUT_02A, "A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - DER.stl")
    export_stl(pat_izq, mat_base_patilla(), OUT_02B, "AP04. Patillas elevon izq y der (2x PLA) - IZQ.stl")
    export_stl(pat_der, mat_base_patilla(), OUT_02B, "AP04. Patillas elevon izq y der (2x PLA) - DER.stl")

    # =========================================================================
    # 6. CAPTURA FINAL DE VERIFICACION (AP04 ENCAJADA EN A04 + MG90S)
    # =========================================================================
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    bpl.opacity = 1.0
    cam.target = P(X_HORN, 212.0, 297.0)
    cam.eye    = P(X_HORN - 48.0, 190.0, 278.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "ap04_definitiva_encaje.png"), 1200, 900)
    bpl.opacity = 0.40
    vp.fit()
    vp.refresh()
    print("COMPLETADO CON EXITO.")
