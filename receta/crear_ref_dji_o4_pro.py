import adsk.core, adsk.fusion, math, os

ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    XC = 38.38
    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0), (1,0,0), (0,1,0), abs(x1-x0), abs(y1-y0), abs(z1-z0))
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r/10.0, P(*b), r/10.0)
    def cone(a, ra, b, rb):
        return tm.createCylinderOrCone(P(*a), ra/10.0, P(*b), rb/10.0)
    def vol_inter(a, b):
        c = tm.copy(a)
        try:
            ok = tm.booleanOperation(c, tm.copy(b), INTER)
            return c.volume if ok else 0.0
        except:
            return 0.0

    # Helper: rectangular FOV pyramid from entrance pupil (x0, y0, z0) with half-aperture (rx0, ry0)
    # extending +L along Z with horizontal half-angle ah_deg and vertical half-angle av_deg!
    def fov_pyramid(x0, y0, z0, rx0, ry0, L, ah_deg, av_deg):
        rx1 = rx0 + L * math.tan(math.radians(ah_deg))
        ry1 = ry0 + L * math.tan(math.radians(av_deg))
        # Build via loft between two planar sketches in a temp component
        for o in list(root.occurrences):
            if o.component.name == 'TMP_FOV_LOFT': o.deleteMe()
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = 'TMP_FOV_LOFT'
        c = occ.component
        def add_rect(z_mm, rx, ry):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, adsk.core.ValueInput.createByReal(z_mm/10.0))
            pl = c.constructionPlanes.add(pi)
            sk = c.sketches.add(pl)
            sk.sketchCurves.sketchLines.addTwoPointRectangle(
                adsk.core.Point3D.create((x0-rx)/10.0, (y0-ry)/10.0, 0),
                adsk.core.Point3D.create((x0+rx)/10.0, (y0+ry)/10.0, 0))
            return sk.profiles.item(0)
        p0 = add_rect(z0, rx0, ry0)
        p1 = add_rect(z0 + L, rx1, ry1)
        li = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        li.loftSections.add(p0)
        li.loftSections.add(p1)
        lf = c.features.loftFeatures.add(li)
        body = tm.copy(lf.bodies.item(0))
        occ.deleteMe()
        return body

    # =========================================================================
    # 1. CONSTRUIR MAQUETA EXACTA DJI O4 AIR UNIT PRO (COTAS OFICIALES DJI)
    # =========================================================================
    # A) Modulo de transmision O4 Air Unit Pro: 33.5 x 33.5 x 13.0 mm
    #    Centrado sobre los 4 taladros M2 25.5x25.5 mm de FP10 (X=38.38, Z=691.50), apoyado en Y=203.20!
    au_cx, au_cz = XC, 691.50
    au_y0 = 203.20
    au_main = box(au_cx - 16.75, au_cx + 16.75, au_y0, au_y0 + 13.00, au_cz - 16.75, au_cz + 16.75)
    # 2 conectores de antena traseros U.FL / salientes coaxiales (lado trasero Z=674.75)
    for dx_a in (-9.0, 9.0):
        tm.booleanOperation(au_main, cil((au_cx + dx_a, au_y0 + 6.5, au_cz - 16.75), (au_cx + dx_a, au_y0 + 6.5, au_cz - 19.5), 1.6), UNION)

    # B) Modulo de camara DJI O4 Air Unit Pro: 20.00 (W) x 23.30 (H) x 25.55 (L) mm
    #    Centrada en los nuevos taladros M2 a 16 mm de FP10 v2: pivote (Y=208.25, Z=727.50) y ranura (Y=224.25, Z=727.50) -> eje optico Y=216.25!
    #    Distancia trasera desde tornillos M2 (~9.0 mm -> Z=718.50) hasta frontal del barril de lente (Z=744.05 -> L=25.55 mm exactos!)
    cam_yc = 216.25
    cam_z_m2 = 727.50
    cam_z0 = cam_z_m2 - 9.00          # 717.00 (trasera cuerpo camara)
    cam_z_body1 = cam_z_m2 + 6.00     # 732.00 (frente cuerpo 20x23.3 mm, L_body = 15.0 mm)
    cam_z_lens1 = cam_z0 + 25.55      # 742.55 (frente real de la lente O4 Pro, L_total = 25.55 mm!)

    # Cuerpo principal 20.0 x 23.3 mm
    cam_body = box(XC - 10.00, XC + 10.00, cam_yc - 11.65, cam_yc + 11.65, cam_z0, cam_z_body1)
    # Barril de lente exterior tipo Avata 2 (aprox 18.5 x 18.5 mm / O18.5 mm base -> O16.5 mm frente hasta Z=742.55)
    lens_base = cone((XC, cam_yc, cam_z_body1 - 0.5), 9.4, (XC, cam_yc, cam_z_lens1), 8.2)
    tm.booleanOperation(cam_body, lens_base, UNION)
    # Vidrio frontal simbolico (O10 mm)
    lens_glass = cil((XC, cam_yc, cam_z_lens1 - 0.1), (XC, cam_yc, cam_z_lens1 + 0.3), 5.0)
    tm.booleanOperation(cam_body, lens_glass, UNION)

    # C) Conos de vision (FOV) desde pupila de entrada (Z = cam_z_lens1 - 2.0 = 740.55, radio pupila r=4.5 mm):
    #    - 16:9 Ultra-Wide (155 deg diagonal -> 144 deg H x 96 deg V -> semiangulos 72.0 H x 48.0 V)
    #    - 4:3  Ultra-Wide (155 deg diagonal -> 137 deg H x 113 deg V -> semiangulos 68.5 H x 56.5 V)
    #    - 16:9 Wide/RockSteady (~128 deg H x 80 deg V -> semiangulos 64.0 H x 40.0 V)
    z_pupil = cam_z_lens1 - 2.0  # 740.55 mm
    r_pup = 4.2
    fov_169_uw = fov_pyramid(XC, cam_yc, z_pupil, r_pup, r_pup, 45.0, 72.0, 48.0)
    fov_43_uw  = fov_pyramid(XC, cam_yc, z_pupil, r_pup, r_pup, 45.0, 68.5, 56.5)
    fov_169_w  = fov_pyramid(XC, cam_yc, z_pupil, r_pup, r_pup, 45.0, 64.0, 40.0)

    # =========================================================================
    # 2. AUDITORIA DE COLISIONES FISICAS Y OBSTRUCCION DE FOV (VIGNETTING!)
    # =========================================================================
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01.' in c.component.name][0]
    occ_01a = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_01b = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    def get_b(prefix):
        for par in (occ_01a, occ_01b):
            for c in par.childOccurrences:
                if c.component.name.startswith(prefix):
                    return c, c.component.bRepBodies.item(0)
        raise RuntimeError(prefix)

    occ_f03,  b_f03  = get_b('F03.')
    occ_f04,  b_f04  = get_b('F04.')
    occ_fp10, b_fp10 = get_b('FP10.')
    occ_fp11, b_fp11 = get_b('FP11.')
    occ_fp13, b_fp13 = get_b('FP13.')
    occ_fp15, b_fp15 = get_b('FP15.')

    print("=== AUDITORIA ENCAJE FISICO DJI O4 AIR UNIT PRO ===")
    for lbl, ba, bb in [
        ('O4 Air Unit vs FP10',      au_main,  b_fp10),
        ('O4 Air Unit vs F03',       au_main,  b_f03),
        ('O4 Air Unit vs FP11',      au_main,  b_fp11),
        ('O4 Camara (0 deg) vs FP10',cam_body, b_fp10),
        ('O4 Camara (0 deg) vs FP13',cam_body, b_fp13),
        ('O4 Camara (0 deg) vs FP11',cam_body, b_fp11),
        ('O4 Camara (0 deg) vs FP15',cam_body, b_fp15),
    ]:
        print(f"  {lbl:28s}: {vol_inter(ba, bb):.6f} cm3")

    print("=== AUDITORIA OBSTRUCCION FOV (VIGNETTING CONTRA FP13 Y FP10) ===")
    for lbl, fov in [
        ('FOV 155 UW 16:9 (144H x 96V)', fov_169_uw),
        ('FOV 155 UW 4:3 (137H x 113V)', fov_43_uw),
        ('FOV Wide 16:9  (128H x 80V)',  fov_169_w),
    ]:
        v13 = vol_inter(fov, b_fp13)
        v10 = vol_inter(fov, b_fp10)
        print(f"  {lbl:30s} -> vs FP13={v13:.5f} cm3 | vs FP10={v10:.5f} cm3")

    # Calcular el angulo maximo libre exacto en H (X) y V (Y) desde la pupila (XC, 216.25, 740.55) frente a FP13 (Z_max=744.8)!
    # Escaneando en X e Y el plano Z=744.80 (borde delantero exterior de FP13) y Z=743.60!
    dz_front = 744.80 - z_pupil  # 4.25 mm
    print(f"  Pupila optica en Z={z_pupil:.2f} mm, lente frontal Z={cam_z_lens1:.2f} mm, borde delantero FP13 Z=744.80 mm (dz={dz_front:.2f} mm)")

    # =========================================================================
    # 3. INSERTAR COMPONENTE DE REFERENCIA VISIBLE EN FUSION 360 (NO SE IMPRIME)
    # =========================================================================
    REF_NAME = 'REF. DJI O4 Air Unit Pro + FOV (no se imprime)'
    for o in list(root.occurrences):
        if o.component.name == REF_NAME:
            o.deleteMe()
    occ_ref = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ_ref.component.name = REF_NAME
    comp_r = occ_ref.component
    bf = comp_r.features.baseFeatures.add()
    bf.startEdit()
    b_au  = comp_r.bRepBodies.add(au_main, bf);    b_au.name  = 'DJI O4 Air Unit Pro (33.5x33.5x13)'
    b_cam = comp_r.bRepBodies.add(cam_body, bf);   b_cam.name = 'DJI O4 Pro Camara (20x23.3x25.55)'
    b_f1  = comp_r.bRepBodies.add(fov_169_uw, bf); b_f1.name  = 'Cono FOV 155 Ultra-Wide 16:9 (144x96 deg)'
    b_f2  = comp_r.bRepBodies.add(fov_43_uw, bf);  b_f2.name  = 'Cono FOV 155 Ultra-Wide 4:3 (137x113 deg)'
    bf.finishEdit()

    b_au.opacity  = 1.0
    b_cam.opacity = 1.0
    b_f1.opacity  = 0.22
    b_f2.opacity  = 0.15
    b_f2.isLightBulbOn = False  # Dejar 16:9 UW encendido por defecto (el usuario puede activar 4:3 si quiere!)

    # =========================================================================
    # 4. CAPTURAS 3D DE ENCAJE Y ANGULO DE VISION (LATERAL SECCION + FRONTAL + PLANTA)
    # =========================================================================
    sec_states = [(des.analyses.item(i), des.analyses.item(i).isLightBulbOn) for i in range(des.analyses.count)]
    f04_vis = occ_f04.isLightBulbOn
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.isFitView = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.perspectiveAngle = 0.55

    # Vista 1: Seccion lateral (mismo angulo que el usuario!) con O4 Pro + Cono FOV 155 16:9
    for a, _ in sec_states: a.isLightBulbOn = True
    occ_f04.isLightBulbOn = False
    cam.target = P(38.0, 216.0, 725.0)
    cam.eye    = P(-58.0, 248.0, 738.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    adsk.doEvents(); vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "dji_o4_pro_seccion_fov.png"), 1200, 900)

    # Vista 2: Frontal-3/4 mirando a la camara a traves de FP13 (sin seccion, sin cono para ver encaje exacto de la lente!)
    for a, _ in sec_states: a.isLightBulbOn = False
    b_f1.isLightBulbOn = False
    occ_f04.isLightBulbOn = True
    b_f04.opacity = 0.35
    cam.target = P(38.38, 216.0, 738.0)
    cam.eye    = P(15.0,  228.0, 795.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    adsk.doEvents(); vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "dji_o4_pro_frontal_lente.png"), 1200, 900)

    # Vista 3: Planta superior con cono FOV 16:9 UW encendido (para ver claridad horizontal contra los bordes de FP13!)
    b_f1.isLightBulbOn = True
    occ_f04.isLightBulbOn = False
    cam.target = P(38.38, 216.0, 735.0)
    cam.eye    = P(38.38, 320.0, 735.0)
    cam.upVector = V(0, 0, 1)
    vp.camera = cam
    adsk.doEvents(); vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "dji_o4_pro_planta_fov.png"), 1200, 900)

    # Restaurar opacidades y seccion (dejando REF DJI O4 Pro visible en el modelo para el usuario!)
    b_f04.opacity = 1.0
    occ_f04.isLightBulbOn = f04_vis
    for a, st in sec_states: a.isLightBulbOn = st
    vp.refresh()
    print("COMPLETADO.")
