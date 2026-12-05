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
    def cross(a, b):
        return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    def dot(a, b):
        return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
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
        u = unit(cross(n, ref))
        c = (pt[0]+n[0]*sz/2, pt[1]+n[1]*sz/2, pt[2]+n[2]*sz/2)
        return obox(c, n, u, sz, sz, sz)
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

    # Cuerpos existentes de A04 y A02 (NO se modifica A04; AP04 encaja exacto en el rebaje actual de A04!)
    a04_der = [b for b in occ_a04.component.bRepBodies if b.boundingBox.minPoint.x < 0][0]
    a04_izq = [b for b in occ_a04.component.bRepBodies if b.boundingBox.minPoint.x > 0][0]
    a02_der = [b for b in occ_a02.component.bRepBodies if b.boundingBox.minPoint.x < 0][0]

    # =========================================================================
    # PARAMETROS DEFINITIVOS AP04 v2 (ENCAJE EXACTO EN A04 + BASE GRUESA + ALETA REFORZADA)
    # =========================================================================
    # Geometria exacta del rebaje existente en A04 (reconstruir_elevones_v3.py L328-341):
    X_HORN    = -360.30    # Plano exacto del brazo del MG90S (lado DER: X < XC)
    W_BASE_X  = 6.00       # Ancho nominal del rebaje en su referencia
    Z_BASE_0  = 286.00     # Cola base (rebaje en A04: 285.85 -> 0.15 mm holgura exacta)
    Z_BASE_1  = 301.00     # Frente base (rebaje en A04: 301.15 -> 0.15 mm holgura exacta)
    PROF_BASE = 1.20       # Profundidad del rebaje en A04
    HOLG_REB  = 0.15       # Holgura uniforme en las 4 paredes del rebaje de A04
    HOLG_FONDO = 0.05      # Holgura en el fondo del rebaje para capa de CA

    # Refuerzos estructurales AP04 v2:
    THK_BASE  = 2.40       # Espesor total base (1.15 mm empotrado en A04 + 1.25 mm zocalo exterior!)
    H_GUSSET  = 3.40       # Altura cartelas laterales a 45 deg desde la base (cubre todo el ancho -> 0 escalon!)
    THK_FIN   = 2.00       # Espesor total exacto de la aleta PLA (2.00 mm con isFullLength=True!)
    Z_HOLE    = 303.60     # Centro exacto del agujero SIN TOCAR (varilla horizontal 46.4 mm, 1:1!)
    Y_HOLE    = 205.00     # Brazo 14.8 mm SIN TOCAR
    R_HOLE    = 0.80       # O 1.60 mm
    R_TIP     = 3.50       # Radio punta subido de 2.60 -> 3.50 mm (7.0 mm ancho, 2.70 mm pared alrededor!)

    # Plano del intrados y normal hacia adentro (+Y) de A04 en X = -360.30, Z = 286..301:
    y_bot_301 = 216.68
    y_bot_286 = 218.02
    ny = unit((0.0, 301.0 - 286.0, -(y_bot_301 - y_bot_286)))  # (0, +0.9960, +0.0890)
    y_mid_surf = (y_bot_301 + y_bot_286) / 2.0                 # 217.35
    z_mid_base = (Z_BASE_0 + Z_BASE_1) / 2.0                   # 293.50

    # Planos exactos de la base de AP04:
    # - Cara superior (apoya en cama Z_bed=0 y contra el fondo del rebaje de A04):
    PROF_PAT = PROF_BASE - HOLG_FONDO  # 1.15 mm
    p_top_pat = (X_HORN, y_mid_surf + ny[1]*PROF_PAT, z_mid_base + ny[2]*PROF_PAT)
    # - Cara inferior de la base gruesa (THK_BASE = 2.50 mm hacia -ny desde p_top_pat):
    p_bot_pat = (X_HORN, p_top_pat[1] - ny[1]*THK_BASE, p_top_pat[2] - ny[2]*THK_BASE)

    # Planos laterales a 45 deg EXACTOS del rebaje de A04, desplazados HOLG_REB=0.15 mm perpendicular hacia dentro:
    # En A04: x0_r = -363.45, x1_r = -357.15 en y_ref = y_mid_surf + PROF_BASE = 218.55
    x0_r = X_HORN - W_BASE_X/2.0 - HOLG_REB  # -363.45
    x1_r = X_HORN + W_BASE_X/2.0 + HOLG_REB  # -357.15
    dx_45 = HOLG_REB * math.sqrt(2.0)        # 0.2121 mm horizontal = 0.150 mm perpendicular exactos!
    x0_p = x0_r + dx_45                      # -363.2379
    x1_p = x1_r - dx_45                      # -357.3621
    y_ref_45 = y_mid_surf + PROF_BASE        # 218.55

    # Limites verticales exteriores de A04 (-365.15 y -355.45) con 0.15 mm de holgura:
    x_clip_L = (x0_r - PROF_BASE - 0.5) + HOLG_REB  # -365.00
    x_clip_R = (x1_r + PROF_BASE + 0.5) - HOLG_REB  # -355.60

    # Planos verticales respecto a la cama (perpendiculares a ny) que pasan por la salida del bisel 45 deg en la piel:
    # En la piel y_surf(z) = y_mid_surf - (ny[2]/ny[1])*(z - z_mid_base):
    def y_surf(z):
        return y_mid_surf - (ny[2]/ny[1])*(z - z_mid_base)
    pL_286 = (x0_p - (y_ref_45 - y_surf(Z_BASE_0)), y_surf(Z_BASE_0), Z_BASE_0)
    pL_301 = (x0_p - (y_ref_45 - y_surf(Z_BASE_1)), y_surf(Z_BASE_1), Z_BASE_1)
    pR_286 = (x1_p + (y_ref_45 - y_surf(Z_BASE_0)), y_surf(Z_BASE_0), Z_BASE_0)
    pR_301 = (x1_p + (y_ref_45 - y_surf(Z_BASE_1)), y_surf(Z_BASE_1), Z_BASE_1)

    vL = (pL_301[0]-pL_286[0], pL_301[1]-pL_286[1], pL_301[2]-pL_286[2])
    vR = (pR_301[0]-pR_286[0], pR_301[1]-pR_286[1], pR_301[2]-pR_286[2])
    n_vert_L = unit(cross(vL, ny))   # apunta hacia fuera (-X), perpendicular a ny (0 deg overhang!)
    n_vert_R = unit(cross(ny, vR))   # apunta hacia fuera (+X), perpendicular a ny (0 deg overhang!)

    # =========================================================================
    # 1. CONSTRUIR BASE TRAPEZOIDAL EXACTA + ZOCALO GRUESO (2.50 mm)
    # =========================================================================
    base_pat = box(x_clip_L, x_clip_R, 210.0, 224.0, Z_BASE_0, Z_BASE_1)
    # Cara superior 100% plana (en Z_bed=0, entra en fondo del rebaje de A04)
    tm.booleanOperation(base_pat, semi(p_top_pat, ny), DIFF)
    # Cara inferior plana paralela a THK_BASE = 2.50 mm (sobresale 1.35 mm por debajo de la piel)
    tm.booleanOperation(base_pat, semi(p_bot_pat, (-ny[0], -ny[1], -ny[2])), DIFF)
    # Biseles a 45 deg exactos dentro del rebaje de A04 (0.15 mm holgura uniforme en todo el bisel!)
    tm.booleanOperation(base_pat, semi((x0_p, y_ref_45, z_mid_base), (-K, K, 0.0)), DIFF)
    tm.booleanOperation(base_pat, semi((x1_p, y_ref_45, z_mid_base), ( K, K, 0.0)), DIFF)
    # Paredes verticales limpias fuera de la piel (de Z_bed=1.20 a 2.50 mm, 0 voladizo extra!)
    tm.booleanOperation(base_pat, semi(pL_286, n_vert_L), DIFF)
    tm.booleanOperation(base_pat, semi(pR_286, n_vert_R), DIFF)

    # =========================================================================
    # 2. CONSTRUIR ALETA REFORZADA (THK_FIN=3.00, R_TIP=3.50) + CARTELAS 45 DEG
    # =========================================================================
    for o in list(root.occurrences):
        if o.component.name in ('TEMP_AP04_FIN', 'PREVIEW_PATILLA_SERVO'): o.deleteMe()
    tmp_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_f.component.name = 'TEMP_AP04_FIN'
    fc = tmp_f.component

    pi = fc.constructionPlanes.createInput()
    pi.setByOffset(fc.yZConstructionPlane, adsk.core.ValueInput.createByReal(X_HORN / 10.0))
    pl_x = fc.constructionPlanes.add(pi)
    sk = fc.sketches.add(pl_x)

    # Calcular tangentes geometricas exactas desde los extremos de la cara inferior de la base al circulo R_TIP!
    # Punto delantero en la cara inferior de la base (Z = Z_BASE_1 = 301.0):
    # Plano inferior: (P - p_bot_pat) . ny = 0 -> y = p_bot_pat[1] - (ny[2]/ny[1])*(z - p_bot_pat[2])
    def y_bot_plane(z):
        return p_bot_pat[1] - (ny[2]/ny[1])*(z - p_bot_pat[2])

    yf_b = y_bot_plane(Z_BASE_1)   # ~215.32
    yr_b = y_bot_plane(Z_BASE_0)   # ~216.66

    # Tangente delantera desde (yf_b, Z_BASE_1) al circulo (Y_HOLE, Z_HOLE, R_TIP) por el lado +Z:
    # En coordenadas (u=Z-Z_HOLE, v=Y-Y_HOLE): punto Q = (Z_BASE_1 - Z_HOLE, yf_b - Y_HOLE)
    def tangent_angle(py, pz, side):
        # side = +1 para lado +Z (frente), -1 para lado -Z (espalda)
        u = pz - Z_HOLE
        v = py - Y_HOLE
        d = math.hypot(u, v)
        phi = math.atan2(v, u)          # angulo del vector centro -> Q
        alpha = math.acos(R_TIP / d)    # angulo entre centro->Q y centro->T
        return phi - side * alpha

    # Comprobar angulo de tangente delantera y trasera:
    ang_front = tangent_angle(yf_b, Z_BASE_1, +1)  # ~ -0.35 rad (lado +Z, ligeramente -Y)
    ang_back  = tangent_angle(yr_b, Z_BASE_0, -1)  # ~ -2.35 rad (lado -Z, -Y)
    # Asegurar que recorremos el arco por el lado -Y (punta inferior de la aleta):
    while ang_front > 0.5: ang_front -= 2*math.pi
    while ang_back > ang_front: ang_back -= 2*math.pi

    # Perfil con arco circular REAL (cero facetas!) y tangentes exactas desde la base gruesa:
    tz_f = Z_HOLE + R_TIP * math.cos(ang_front)
    ty_f = Y_HOLE + R_TIP * math.sin(ang_front)
    tz_b = Z_HOLE + R_TIP * math.cos(ang_back)
    ty_b = Y_HOLE + R_TIP * math.sin(ang_back)
    ang_mid = 0.5 * (ang_front + ang_back)
    tz_m = Z_HOLE + R_TIP * math.cos(ang_mid)
    ty_m = Y_HOLE + R_TIP * math.sin(ang_mid)

    q_top_r = sk.modelToSketchSpace(P(X_HORN, y_bot_plane(Z_BASE_0) + 3.0, Z_BASE_0))
    q_top_f = sk.modelToSketchSpace(P(X_HORN, y_bot_plane(Z_BASE_1) + 3.0, Z_BASE_1))
    q_bot_f = sk.modelToSketchSpace(P(X_HORN, yf_b, Z_BASE_1))
    q_tan_f = sk.modelToSketchSpace(P(X_HORN, ty_f, tz_f))
    q_mid_a = sk.modelToSketchSpace(P(X_HORN, ty_m, tz_m))
    q_tan_b = sk.modelToSketchSpace(P(X_HORN, ty_b, tz_b))
    q_bot_r = sk.modelToSketchSpace(P(X_HORN, yr_b, Z_BASE_0))

    lines = sk.sketchCurves.sketchLines
    arcs  = sk.sketchCurves.sketchArcs
    lines.addByTwoPoints(q_top_r, q_top_f)
    lines.addByTwoPoints(q_top_f, q_bot_f)
    lines.addByTwoPoints(q_bot_f, q_tan_f)
    arcs.addByThreePoints(q_tan_f, q_mid_a, q_tan_b)
    lines.addByTwoPoints(q_tan_b, q_bot_r)
    lines.addByTwoPoints(q_bot_r, q_top_r)

    # Extrusion de la aleta (THK_FIN = 2.00 mm TOTAL con isFullLength=True!)
    ext_in = fc.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext_in.setSymmetricExtent(adsk.core.ValueInput.createByReal(THK_FIN / 10.0), True)
    ext_f = fc.features.extrudeFeatures.add(ext_in)
    aleta = tm.copy(ext_f.bodies.item(0))

    # Extrusion ancha del mismo perfil para tallar las cartelas laterales a 45 deg en la raiz!
    ext_in2 = fc.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext_in2.setSymmetricExtent(adsk.core.ValueInput.createByReal(6.0 / 10.0), True)
    ext_f2 = fc.features.extrudeFeatures.add(ext_in2)
    gusset = tm.copy(ext_f2.bodies.item(0))
    tmp_f.deleteMe()

    # Tallar cartelas laterales a 45 deg (desde todo el ancho de la base en Z_bed=THK_BASE hasta THK_FIN en Z_bed=THK_BASE+H_GUSSET!)
    # Sin recorte vertical en Z_BASE_1 -> sigue suavemente la rampa delantera de 38.4 deg sin escalon ni muesca!
    h_gus_top = THK_BASE + H_GUSSET
    p_gus_L = (X_HORN - THK_FIN/2.0, p_top_pat[1] - ny[1]*h_gus_top, p_top_pat[2] - ny[2]*h_gus_top)
    p_gus_R = (X_HORN + THK_FIN/2.0, p_top_pat[1] - ny[1]*h_gus_top, p_top_pat[2] - ny[2]*h_gus_top)
    # Normales exteriores a 45 deg (estrechandose hacia -ny -> 0 deg overhang al imprimir en Z_bed=0!):
    n_gus_L = unit((-1.0, -ny[1], -ny[2]))
    n_gus_R = unit(( 1.0, -ny[1], -ny[2]))
    tm.booleanOperation(gusset, semi(p_gus_L, n_gus_L), DIFF)
    tm.booleanOperation(gusset, semi(p_gus_R, n_gus_R), DIFF)
    # Acotar cartela estrictamente por debajo de la piel (nunca toca A04) y dentro del ancho lateral de la base:
    p_gus_floor = (X_HORN, p_top_pat[1] - ny[1]*(THK_BASE - 0.50), p_top_pat[2] - ny[2]*(THK_BASE - 0.50))
    tm.booleanOperation(gusset, semi(p_gus_floor, ny), DIFF)
    tm.booleanOperation(gusset, semi(pL_286, n_vert_L), DIFF)
    tm.booleanOperation(gusset, semi(pR_286, n_vert_R), DIFF)
    tm.booleanOperation(gusset, box(x_clip_L, x_clip_R, 195.0, 224.0, Z_BASE_0, Z_BASE_1 + 10.0), INTER)

    # Unir base + cartelas + aleta
    pat_der = tm.copy(base_pat)
    tm.booleanOperation(pat_der, gusset, UNION)
    tm.booleanOperation(pat_der, aleta, UNION)
    # Garantizar cara superior 100% plana en p_top_pat (cama Z_bed = 0!)
    tm.booleanOperation(pat_der, semi(p_top_pat, ny), DIFF)
    # Taladrar agujero central O 1.60 mm (R = 0.80 mm)
    tm.booleanOperation(pat_der, cil((X_HORN - 6.0, Y_HOLE, Z_HOLE), (X_HORN + 6.0, Y_HOLE, Z_HOLE), R_HOLE), DIFF)

    # Lado IZQ por simetria exacta respecto a XC = 38.38 (convencion aeronautica: DER = X < XC, IZQ = X > XC)
    pat_izq = mirror_x(pat_der)

    # Comprobar angulo de voladizo delantero en sistema cama:
    ez_bed = (-ny[0], -ny[1], -ny[2])
    ey_bed = unit(cross(ez_bed, (1.0, 0.0, 0.0)))
    tz_f = Z_HOLE + R_TIP * math.cos(ang_front)
    ty_f = Y_HOLE + R_TIP * math.sin(ang_front)
    dv_f = (0.0, ty_f - yf_b, tz_f - Z_BASE_1)
    ov_front_deg = math.degrees(math.atan2(dot(dv_f, ey_bed), dot(dv_f, ez_bed)))

    # =========================================================================
    # 3. AUDITORIA DE COLISIONES, VOLUMEN Y LUMPS
    # =========================================================================
    print("=== AUDITORIA AP04 v2 REFORZADA (ENCAJE EXACTO EN A04 ACTUAL) ===")
    print(f"  Voladizo rampa delantera (en cama Z=0): {ov_front_deg:.2f} deg (limite <= 45 deg)")
    print(f"  AP04_DER (X < XC): lumps={pat_der.lumps.count}, vol={pat_der.volume:.4f} cm3 (~{pat_der.volume*1.24:.2f} g PLA)")
    print(f"  AP04_IZQ (X > XC): lumps={pat_izq.lumps.count}, vol={pat_izq.volume:.4f} cm3 (~{pat_izq.volume*1.24:.2f} g PLA)")
    print(f"  Colision AP04_DER vs A04_DER: {vol_inter(pat_der, a04_der):.6f} cm3")
    print(f"  Colision AP04_IZQ vs A04_IZQ: {vol_inter(pat_izq, a04_izq):.6f} cm3")
    print(f"  Colision AP04_DER vs A02_DER: {vol_inter(pat_der, a02_der):.6f} cm3")

    # =========================================================================
    # 4. ACTUALIZAR AP04 EN 00. BLUE BULLET v3 - DEFINITIVO (SIN TOCAR A04!)
    # =========================================================================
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
    bpd = comp_ap04.bRepBodies.add(pat_der, bfp); bpd.name = 'AP04 Patilla elevon DER PLA'; bpd.opacity = 1.0
    bpi = comp_ap04.bRepBodies.add(pat_izq, bfp); bpi.name = 'AP04 Patilla elevon IZQ PLA'; bpi.opacity = 1.0
    bfp.finishEdit()
    print("Actualizado AP04 (DER e IZQ) en 00. BLUE BULLET v3 - DEFINITIVO.")

    # =========================================================================
    # 5. EXPORTAR STLs AP04 APOYADOS PLANOS SOBRE SU BASE EN Z=0 (det = +1!)
    # =========================================================================
    def mat_base_patilla():
        ez = (-ny[0], -ny[1], -ny[2])
        ex = (1.0, 0.0, 0.0)
        ey = unit(cross(ez, ex))
        det = ex[0]*(ey[1]*ez[2]-ey[2]*ez[1]) + ex[1]*(ey[2]*ez[0]-ey[0]*ez[2]) + ex[2]*(ey[0]*ez[1]-ey[1]*ez[0])
        assert abs(det - 1.0) < 1e-6, f"det={det}"
        m = adsk.core.Matrix3D.create()
        m.setWithArray([ex[0],ex[1],ex[2],0, ey[0],ey[1],ey[2],0, ez[0],ez[1],ez[2],0, 0,0,0,1])
        return m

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

    export_stl(pat_der, mat_base_patilla(), OUT_02B, "AP04. Patillas elevon izq y der (2x PLA) - DER.stl")
    export_stl(pat_izq, mat_base_patilla(), OUT_02B, "AP04. Patillas elevon izq y der (2x PLA) - IZQ.stl")

    # =========================================================================
    # 6. CAPTURAS 3D DE VERIFICACION (CON SECCION DESACTIVADA TEMPORALMENTE)
    # =========================================================================
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    sec_states = []
    for i in range(des.analyses.count):
        a = des.analyses.item(i)
        sec_states.append((a, a.isLightBulbOn))
        a.isLightBulbOn = False
    old_op = a04_der.opacity
    a04_der.opacity = 1.0
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.isFitView = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.perspectiveAngle = 0.55
    # Vista 1: mismo angulo que la foto del usuario (desde abajo-atras-izq)
    cam.target = P(X_HORN, 212.0, 295.0)
    cam.eye    = P(X_HORN - 26.0, 186.0, 268.0)
    cam.upVector = V(0, -1, 0)
    vp.camera = cam
    adsk.doEvents()
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "ap04_v2_encaje_3d.png"), 1200, 900)
    # Vista 2: 3/4 delantera-abajo para ver espesor base + cartelas continuas + punta cilindrica
    cam.target = P(X_HORN, 211.0, 296.5)
    cam.eye    = P(X_HORN + 28.0, 192.0, 322.0)
    cam.upVector = V(0, -1, 0)
    vp.camera = cam
    adsk.doEvents()
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "ap04_v2_perfil_3d.png"), 1200, 900)
    a04_der.opacity = old_op
    for a, st in sec_states:
        a.isLightBulbOn = st
    vp.refresh()
    print("COMPLETADO CON EXITO.")
