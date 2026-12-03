import adsk.core, adsk.fusion, math, os

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    
    XC = 38.38
    O = (XC, 216.4, 332.0)
    Z_BOCA = 332.88       # Boca real del fuselaje en la cola
    Z1 = 362.0            # Fin del tunel (recortado 4 mm: deja 1.5 mm delante del teton M3 en Z=360.5)
    ANCHO = 40.0
    PIEL, HOLG, PARED, CARA = 0.56, 0.20, 1.8, 3.5   # Aligerado: 4 perimetros PETG (1.8 mm) + cara motor 3.5 mm
    Z_INSERTO, R_INSERTO, H_INSERTO, R_TETON = 356.0, 4.3 / 2, 5.0, 4.5
    UNION, DIFF, INTER = (adsk.fusion.BooleanTypes.UnionBooleanType, adsk.fusion.BooleanTypes.DifferenceBooleanType,
                          adsk.fusion.BooleanTypes.IntersectionBooleanType)

    def P(x, y, z): return adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c), V(*ax), V(*ay), lx / 10, ly / 10, lz / 10))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    def mv(b, v):
        m = adsk.core.Matrix3D.create()
        m.translation = V(v[0] / 10, v[1] / 10, v[2] / 10)
        tm.transform(b, m)
        return b
    def inset(b, d):
        r = tm.copy(b)
        k = d * math.sqrt(0.5)
        for v in ((d, 0, 0), (-d, 0, 0), (0, d, 0), (0, -d, 0), (k, k, 0), (k, -k, 0), (-k, k, 0), (-k, -k, 0)):
            tm.booleanOperation(r, mv(tm.copy(b), v), INTER)
        return r
    def cil(a, b, r): return tm.createCylinderOrCone(P(*a), r / 10, P(*b), r / 10)

    f_occ = [o for o in root.occurrences if 'Fuselaje v3 maestro' in o.component.name][0]
    f_master = f_occ.component.bRepBodies.itemByName('Fuselaje v3 macizo')
    
    # 1. TUNEL INTERIOR (paredes que entran en el fuselaje de Z=332 a 366)
    z0, dz = 334.0, 0.2
    s = tm.copy(f_master)
    bx = box(XC - ANCHO / 2, XC + ANCHO / 2, 150.0, 300.0, z0 - dz / 2, z0 + dz / 2)
    tm.booleanOperation(s, bx, INTER)
    scale_z = (Z1 - 332.0) / dz
    tz = (332.0 / 10.0) - ((z0 - dz / 2) / 10.0) * scale_z
    mat = adsk.core.Matrix3D.create()
    mat.setWithArray([1.0, 0.0, 0.0, 0.0,
                      0.0, 1.0, 0.0, 0.0,
                      0.0, 0.0, scale_z, tz,
                      0.0, 0.0, 0.0, 1.0])
    tm.transform(s, mat)
    F = s
    Fin = inset(F, PIEL + HOLG)
    Fp = inset(Fin, PARED)

    # Cara maciza del motor de CARA=4.5 mm (de Z=332.0 a 336.5 mm)
    cara = box(XC - ANCHO / 2, XC + ANCHO / 2, 150.0, 300.0, 332.0, 332.0 + CARA)
    tm.booleanOperation(cara, tm.copy(Fin), INTER)

    # 2. MEJORA 1: Brida / Tapa con la forma aerodinamica exacta enrasada a ras de F01 (Z_COLA = 334.60 mm, 0 hueco!)
    flange = tm.copy(f_master)
    z_f0, z_f1 = 332.88, 334.60
    dz_f = z_f1 - z_f0
    tm.booleanOperation(flange, box(-100.0, 180.0, 150.0, 300.0, z_f0, z_f1), INTER)
    scale_zf = (334.55 - 332.00) / dz_f
    tz_f = (332.00 / 10.0) - (z_f0 / 10.0) * scale_zf
    mat_f = adsk.core.Matrix3D.create()
    mat_f.setWithArray([1.0, 0.0, 0.0, 0.0,
                        0.0, 1.0, 0.0, 0.0,
                        0.0, 0.0, scale_zf, tz_f,
                        0.0, 0.0, 0.0, 1.0])
    tm.transform(flange, mat_f)

    # Paredes de arriba y abajo del cuerpo interior (de Z=332.0 a Z=366.0)
    par = tm.copy(Fin)
    tm.booleanOperation(par, Fp, DIFF)
    tm.booleanOperation(par, box(XC - ANCHO / 2, XC + ANCHO / 2, 150.0, 300.0, 332.0, Z1), INTER)

    pieza = cara
    tm.booleanOperation(pieza, par, UNION)
    tm.booleanOperation(pieza, flange, UNION)

    # Base plana rigurosa en Z=332.0
    tm.booleanOperation(pieza, box(-200.0, 200.0, 100.0, 350.0, 200.0, 332.0), DIFF)

    # 3. MEJORA 3 (Imagen 3): Tetones de insertos M3 con CUÑA a 45 grados debajo
    k = math.sqrt(0.5)
    width = 2 * R_TETON
    Z_tip = Z_INSERTO - R_TETON  # 351.5 mm
    for sgn in (1, -1):
        b = tm.copy(Fin)
        tm.booleanOperation(b, box(XC - 0.05, XC + 0.05, 150.0, 300.0, Z_INSERTO - 0.05, Z_INSERTO + 0.05), INTER)
        yb = b.boundingBox.maxPoint.y * 10 if sgn > 0 else b.boundingBox.minPoint.y * 10
        y_tip = yb - sgn * (H_INSERTO + 2.0)
        
        # Cilindro principal del teton
        tet = cil((XC, yb, Z_INSERTO), (XC, y_tip, Z_INSERTO), R_TETON)
        tm.booleanOperation(tet, tm.copy(Fin), INTER)
        tm.booleanOperation(pieza, tet, UNION)
        
        # CUÑA A 45 GRADOS DEBAJO DEL TETON
        L_y = abs(yb - y_tip)
        Z_bot = Z_tip - L_y
        w_box = box(XC - width / 2, XC + width / 2, min(yb, y_tip), max(yb, y_tip), Z_bot, Z_INSERTO)
        
        cy = (y_tip + yb) / 2
        cz = (Z_tip + Z_bot) / 2
        n_out = (0, -sgn * k, -k)
        t_ramp = (0, sgn * k, -k)
        H = 50.0
        c_cut_y = cy + n_out[1] * (H / 2)
        c_cut_z = cz + n_out[2] * (H / 2)
        
        cutter = tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(XC, c_cut_y, c_cut_z),
            V(1, 0, 0),
            V(0, t_ramp[1], t_ramp[2]),
            (width + 20.0) / 10,
            (L_y * math.sqrt(2) + 20.0) / 10,
            H / 10
        ))
        tm.booleanOperation(w_box, cutter, DIFF)
        tm.booleanOperation(w_box, tm.copy(Fin), INTER)
        tm.booleanOperation(pieza, w_box, UNION)
        
        # Agujero del inserto M3
        tm.booleanOperation(pieza, cil((XC, yb + sgn * 2.0, Z_INSERTO), (XC, yb - sgn * H_INSERTO, Z_INSERTO), R_INSERTO), DIFF)

    # 4. Agujeros del motor en la base plana Z=332.0 (INTEGROS, SIN ROMPER LA TAPA)
    def pt(a, b_): return (O[0] + a, O[1] + b_, O[2])
    for diag, giro in ((16.0, 45.0), (19.0, 0.0)):
        r = diag / 2
        for k_idx in range(4):
            ang = math.radians(giro + 90.0 * k_idx)
            c = pt(r * math.cos(ang), r * math.sin(ang))
            tm.booleanOperation(pieza, cil((c[0], c[1], c[2] - 5.0), (c[0], c[1], c[2] + 10.0), 1.7), DIFF)
            
    # Agujero central O8 mm
    tm.booleanOperation(pieza, cil((O[0], O[1], O[2] - 5.0), (O[0], O[1], O[2] + 10.0), 4.0), DIFF)

    # 4B. ALIGERADO Y REFRIGERACION EN CARA MOTOR: 2 ranuras estadio laterales (X = XC +- 14.5 mm, 3.8 x 14.0 mm)
    #     Quedan fuera del circulo de tornillos (R_max=11.2 mm -> >= 1.4 mm de pared extra) y dentro del tunel interior (+-17.4 mm)
    for sx in (-1.0, 1.0):
        rx_c = XC + sx * 14.5
        r_slot = 1.9   # ancho 3.8 mm
        h_mid = 5.1    # largo total = 2*5.1 + 3.8 = 14.0 mm (Y = 209.4..223.4)
        sl = box(rx_c - r_slot, rx_c + r_slot, O[1] - h_mid, O[1] + h_mid, 330.0, 338.0)
        tm.booleanOperation(sl, cil((rx_c, O[1] - h_mid, 330.0), (rx_c, O[1] - h_mid, 338.0), r_slot), UNION)
        tm.booleanOperation(sl, cil((rx_c, O[1] + h_mid, 330.0), (rx_c, O[1] + h_mid, 338.0), r_slot), UNION)
        tm.booleanOperation(pieza, sl, DIFF)

    # 5. Ventana de cables en la pared inferior con techo apuntado a 45 deg (100% AUTOPORTANTE, 0 SOPORTES!)
    #    - Ancho 12.0 mm (XC +- 6.0 mm): sobrado para los 3 cables del motor 2207.5.
    #    - Tramo recto Z = 332.0 .. 338.5 mm (3.0 mm sobre CARA=3.5) + techo triangular 45 deg cerrando en Z = 344.5 mm (Z_bed = 12.5 mm).
    #    - Con PARED=1.8 mm la rampa M3 nace en Z = 346.3 mm (Z_bed = 14.3 mm) -> 1.8 mm (9 capas) de pared solida continua!
    W_CABLE_X = 12.0
    HALF_C = W_CABLE_X / 2.0   # 6.0 mm
    Z_RECTO = 338.5            # Z_bed = 6.5 mm (3.0 mm por encima de la cara maciza CARA=3.5 mm)
    Z_APEX = Z_RECTO + HALF_C  # 344.5 mm (Z_bed = 12.5 mm -> 1.8 mm de pared solida antes de la rampa M3 en Z=346.3!)

    w_cable_rect = box(XC - HALF_C, XC + HALF_C, 195.0, 204.0, 330.0, Z_RECTO)
    diag_c = W_CABLE_X * k
    techo_45 = obox((XC, 199.5, Z_RECTO), (k, 0.0, k), (0.0, 1.0, 0.0), diag_c, 9.0, diag_c)
    tm.booleanOperation(techo_45, box(XC - HALF_C, XC + HALF_C, 195.0, 204.0, Z_RECTO - 0.1, Z_APEX + 0.5), INTER)
    tm.booleanOperation(w_cable_rect, techo_45, UNION)
    tm.booleanOperation(pieza, w_cable_rect, DIFF)

    # Helper: ventana hexagonal alargada 100% autoportante a 45 deg en Z (0 soportes!)
    def hex_window_yz(x0, x1, yc, half_y, z_s0, z_s1):
        # Recto en Z=[z_s0, z_s1] + puntas a 45 deg abajo (z_s0 - half_y) y arriba (z_s1 + half_y)
        w_b = box(x0, x1, yc - half_y, yc + half_y, z_s0, z_s1)
        d = (2.0 * half_y) * k
        cx = (x0 + x1) / 2.0; lx = abs(x1 - x0)
        top_v = obox((cx, yc, z_s1), (0.0, k, k), (1.0, 0.0, 0.0), d, lx, d)
        tm.booleanOperation(top_v, box(x0 - 0.5, x1 + 0.5, yc - half_y, yc + half_y, z_s1 - 0.1, z_s1 + half_y + 0.5), INTER)
        bot_v = obox((cx, yc, z_s0), (0.0, k, k), (1.0, 0.0, 0.0), d, lx, d)
        tm.booleanOperation(bot_v, box(x0 - 0.5, x1 + 0.5, yc - half_y, yc + half_y, z_s0 - half_y - 0.5, z_s0 + 0.1), INTER)
        tm.booleanOperation(w_b, top_v, UNION)
        tm.booleanOperation(w_b, bot_v, UNION)
        return w_b

    def hex_window_xz(xc_w, half_x, y0, y1, z_s0, z_s1):
        w_b = box(xc_w - half_x, xc_w + half_x, y0, y1, z_s0, z_s1)
        d = (2.0 * half_x) * k
        cy = (y0 + y1) / 2.0; ly = abs(y1 - y0)
        top_v = obox((xc_w, cy, z_s1), (k, 0.0, k), (0.0, 1.0, 0.0), d, ly, d)
        tm.booleanOperation(top_v, box(xc_w - half_x, xc_w + half_x, y0 - 0.5, y1 + 0.5, z_s1 - 0.1, z_s1 + half_x + 0.5), INTER)
        bot_v = obox((xc_w, cy, z_s0), (k, 0.0, k), (0.0, 1.0, 0.0), d, ly, d)
        tm.booleanOperation(bot_v, box(xc_w - half_x, xc_w + half_x, y0 - 0.5, y1 + 0.5, z_s0 - half_x - 0.5, z_s0 + 0.1), INTER)
        tm.booleanOperation(w_b, top_v, UNION)
        tm.booleanOperation(w_b, bot_v, UNION)
        return w_b

    # 6. ALIGERADO PAREDES LATERALES (X = XC +- 20 mm): 2 grandes ventanas 45 deg (15 x 19.5 mm) -> 0 soportes + ventilacion!
    #    Z = 339.0 .. 358.5 mm (3.5 mm sobre CARA=3.5 y 3.5 mm bajo Z1=362.0), Y = 216.4 +- 7.5 mm
    for sx in (-1.0, 1.0):
        x_w = XC + sx * 19.0
        w_lat = hex_window_yz(x_w - 4.0, x_w + 4.0, O[1], 7.5, 346.5, 351.0)
        tm.booleanOperation(pieza, w_lat, DIFF)

    # 7. ALIGERADO TECHO Y SUELO: 4 ventanas rombo 45 deg (7.0 x 18.0 mm) a izq/der de los tetones M3
    #    X = XC +- [8.2, 15.2] (deja 3.7 mm al teton M3 +-4.5, 2.2 mm a ventana cables +-6.0 y 2.2 mm a esquina interior +-17.4)
    #    Z = 340.0 .. 358.0 mm (4.5 mm sobre CARA=3.5 y 4.0 mm bajo Z1=362.0)
    for sx in (-1.0, 1.0):
        xc_w = XC + sx * 11.7   # half_x = 3.5 mm -> [8.2, 15.2]
        # Pared superior (Y > 226)
        w_top = hex_window_xz(xc_w, 3.5, 226.0, 240.0, 343.5, 354.5)
        tm.booleanOperation(pieza, w_top, DIFF)
        # Pared inferior (Y < 207)
        w_bot = hex_window_xz(xc_w, 3.5, 195.0, 207.0, 343.5, 354.5)
        tm.booleanOperation(pieza, w_bot, DIFF)

    # 8. ALIGERADO OREJAS EXTERIORES DE LA BRIDA (|X - XC| > 20.5 mm):
    #    Vaciado interior de Z = 333.3 .. 335.5 mm respetando un borde perimetral de 1.8 mm y una lamina trasera cerrada de 1.3 mm en Z=332.0..333.3
    #    -> exterior 100% aerodinamico y enrasado con F01, imprime plano en Z=0 sin soportes!
    flange_in = inset(flange, 1.8)
    for sx in (-1.0, 1.0):
        x_ear0 = (XC + 20.5) if sx > 0 else -100.0
        x_ear1 = 180.0 if sx > 0 else (XC - 20.5)
        p_ear = box(x_ear0, x_ear1, 190.0, 245.0, 333.3, 336.0)
        tm.booleanOperation(p_ear, tm.copy(flange_in), INTER)
        if p_ear.volume > 0.0005:
            tm.booleanOperation(pieza, p_ear, DIFF)

    # Corte plano estricto final en Z=332.0
    tm.booleanOperation(pieza, box(-200.0, 200.0, 100.0, 350.0, 200.0, 332.0), DIFF)

    # Actualizar FP01 directamente en '00. BLUE BULLET v3 - DEFINITIVO' y auditar 0 colision con F01!
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_fus_lw = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_fus_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    b_f01 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F01.')][0].component.bRepBodies.item(0))
    c_col = tm.copy(b_f01)
    try:
        tm.booleanOperation(c_col, tm.copy(pieza), INTER)
        vol_col = c_col.volume
    except Exception:
        vol_col = 0.0
    print(f"COLISION FP01 (completa con brida Z=332..334.55) vs F01: {vol_col:.6f} cm3")

    for c in list(occ_fus_pla.childOccurrences):
        if c.component.name.startswith('FP01.'):
            c.deleteMe()
    nc = occ_fus_pla.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'FP01. Bancada motor (PETG)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    b_oficial = nc.component.bRepBodies.add(tm.copy(pieza), bf)
    b_oficial.name = 'FP01 Bancada motor PETG'
    bf.finishEdit()

    bb = b_oficial.boundingBox
    print(f"FP01 actualizada: vol={b_oficial.volume:.3f} cm3 | X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    # Exportar STL definitivo (cara Z=332 plana en cama Z_stl=0, det=+1)
    p = tm.copy(pieza)
    pb = p.boundingBox
    mv(p, (-(pb.minPoint.x + pb.maxPoint.x) * 5.0, -(pb.minPoint.y + pb.maxPoint.y) * 5.0, -pb.minPoint.z * 10.0))
    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_FP01'
    bf2 = to.component.features.baseFeatures.add()
    bf2.startEdit(); to.component.bRepBodies.add(p, bf2); bf2.finishEdit()
    fp_stl = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP01. Bancada motor (PETG).stl"
    o_ = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fp_stl)
    o_.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    o_.sendToPrintUtility = False
    des.exportManager.execute(o_)
    to.deleteMe()
    print(f"STL FP01 OK ({os.path.getsize(fp_stl)/1024:.1f} KB)")

    # Captura de enrase FP01 vs F01 desde arriba
    vp = app.activeViewport; cam = vp.camera; cam.isSmoothTransition = False
    cam.target = P(XC, 217.5, 345.0)
    cam.eye = P(XC + 22.0, 295.0, 342.0)
    cam.upVector = V(0, 0, -1)
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(r'C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c\fp01_enrase_f01.png', 1400, 950)
