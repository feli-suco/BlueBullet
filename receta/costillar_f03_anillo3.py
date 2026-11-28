import adsk.core, adsk.fusion, os, sys, math

sys.path.insert(0, "C:/Users/felip/Documents/Blue Bullet")
import validador_fuselaje as vf

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    D = "C:/Users/felip/Documents/Blue Bullet/receta"
    XC = 38.38
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 143.51
    c2 = 555.0
    c_hembra_a2 = 560.5
    c3 = 660.0
    c3_macho = 666.5
    MACHO_IN = 0.60
    z_ramp_front = c3 + 1.20
    RAJA = 0.08
    LIG = 0.85
    PASO_PANZA = 20.0
    PASO_TOCON = 20.0
    K = math.sqrt(0.5)

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx / 10.0, ly / 10.0, lz / 10.0
        ))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (1, 0, 0), (0, 1, 0), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    def cone(a, ra, b, rb):
        return tm.createCylinderOrCone(P(*a), ra / 10.0, P(*b), rb / 10.0)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx / 10.0, dy / 10.0, dz / 10.0)
        tm.transform(b, m)
        return b
    def semi(punto, n, L=400.0):
        k = math.sqrt(sum(q * q for q in n))
        n = tuple(q / k for q in n)
        a = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0])
        ku = math.sqrt(sum(q * q for q in u))
        u = tuple(q / ku for q in u)
        return obox(tuple(punto[i] + n[i] * L / 2.0 for i in range(3)), n, u, L, L, L)
    def b_op(target, tool, op):
        for j in (0.0, 0.0011, -0.0017, 0.0029):
            try:
                t_copy = tm.copy(tool)
                if j: mv(t_copy, j, j, j)
                r = tm.copy(target)
                tm.booleanOperation(r, t_copy, op)
                return r
            except Exception:
                pass
        tm.booleanOperation(target, tool, op)
        return target
    def inset_fast(b, d):
        r = tm.copy(b); k = d * 0.7071
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (k, k), (-k, k), (k, -k), (-k, -k)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r
    def inset_x(b, dx):
        r = tm.copy(b)
        tm.booleanOperation(r, mv(tm.copy(b), dx, 0, 0), INTER)
        tm.booleanOperation(r, mv(tm.copy(b), -dx, 0, 0), INTER)
        return r
    def extrude_y_slice(F, y_pos, x0, x1, z0, z1, dy_box=120.0):
        c = tm.copy(F)
        tm.booleanOperation(c, box(x0, x1, y_pos - 0.25, y_pos + 0.25, z0, z1), INTER)
        m = adsk.core.Matrix3D.create()
        scale_y = dy_box / 0.5
        tz = (y_pos / 10.0) - (y_pos / 10.0) * scale_y
        m.setWithArray([1.0, 0.0, 0.0, 0.0, 0.0, scale_y, 0.0, tz, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0])
        tm.transform(c, m)
        return c

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    print("1. Construyendo envolvente exterior a3_ext (cuello macho Loft 1.20 mm)...")
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_orig = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    tm.booleanOperation(F_orig, box(X_RAIZ_IZQ - 2.0, X_RAIZ_DER + 2.0, 150.0, 300.0, c2 - 2.0, c3_macho + 3.0), INTER)

    b_main = tm.copy(F_orig)
    tm.booleanOperation(b_main, box(-100.0, 180.0, 150.0, 300.0, c2 - 1.0, c3), INTER)
    lo_macho = tm.copy(F_orig)
    tm.booleanOperation(lo_macho, box(-100.0, 180.0, 150.0, 300.0, c3 - 1.0, c3_macho + 2.5), INTER)
    b_macho_in = inset_fast(lo_macho, MACHO_IN)
    tm.booleanOperation(b_macho_in, box(-100.0, 180.0, 150.0, 300.0, z_ramp_front, c3_macho + 2.0), INTER)

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_F03': o.deleteMe()
    temp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    temp_occ.component.name = 'TEMP_LOFT_F03'
    t_comp = temp_occ.component
    bf_t = t_comp.features.baseFeatures.add()
    bf_t.startEdit()
    tb1 = t_comp.bRepBodies.add(b_main, bf_t)
    tb2 = t_comp.bRepBodies.add(b_macho_in, bf_t)
    bf_t.finishEdit()
    f1 = [f for f in tb1.faces if abs(f.boundingBox.minPoint.z*10 - c3) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - c3) < 0.05][0]
    f2 = [f for f in tb2.faces if abs(f.boundingBox.minPoint.z*10 - z_ramp_front) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z_ramp_front) < 0.05][0]
    lf = t_comp.features.loftFeatures
    li = lf.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    li.loftSections.add(f1); li.loftSections.add(f2)
    lf.add(li)
    a3_ext = tm.copy(t_comp.bRepBodies.item(0))
    temp_occ.deleteMe()
    a3_base = tm.copy(a3_ext)
    tm.booleanOperation(a3_base, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, c2, c3_macho), INTER)
    a3_ext_clip = tm.copy(a3_base)

    print("2. Vaciando bahia, railes y tope delantero del Trineo FPV...")
    x_tapa0, x_tapa1 = XC - 38.0, XC + 38.0
    y_corte_tapa, y_escalon_tapa = 236.5, 234.0
    prisma_tapa = extrude_y_slice(F_orig, y_corte_tapa, x_tapa0, x_tapa1, c2 - 2.0, c3_macho + 2.0)
    p_tapa_x25 = inset_x(prisma_tapa, 2.5)
    p_tapa_x60 = inset_x(prisma_tapa, 6.0)
    tm.booleanOperation(a3_base, box(x_tapa0, x_tapa1, y_escalon_tapa, 270.0, c2 - 1.0, c3_macho + 2.0), DIFF)

    f_centro = tm.copy(F_orig)
    tm.booleanOperation(f_centro, box(XC - 43.0, XC + 43.0, 150.0, 270.0, c2 - 2.0, c3_macho + 2.0), INTER)
    f_centro_in25 = inset_fast(f_centro, 2.5)

    hueco_bahia = tm.copy(p_tapa_x25)
    tm.booleanOperation(hueco_bahia, box(x_tapa0, x_tapa1, 200.0, y_corte_tapa + 0.5, c2 - 1.0, c3_macho + 2.0), INTER)
    tm.booleanOperation(hueco_bahia, f_centro_in25, INTER)
    mensula_apoyo = tm.copy(p_tapa_x25)
    tm.booleanOperation(mensula_apoyo, tm.copy(p_tapa_x60), DIFF)
    tm.booleanOperation(mensula_apoyo, box(x_tapa0, x_tapa1, 230.5, y_escalon_tapa, c2 - 1.0, c3_macho + 2.0), INTER)
    tm.booleanOperation(hueco_bahia, mensula_apoyo, DIFF)

    bb_hb = hueco_bahia.boundingBox
    xw_min, xw_max = bb_hb.minPoint.x * 10.0, bb_hb.maxPoint.x * 10.0
    W_RAIL, H_RAIL = 4.0, 5.0
    rail_izq = box(xw_min - 1.0, xw_min + W_RAIL, 199.0, 200.0 + H_RAIL, c2 - 2.0, c3_macho + 2.0)
    rail_der = box(xw_max - W_RAIL, xw_max + 1.0, 199.0, 200.0 + H_RAIL, c2 - 2.0, c3_macho + 2.0)
    tm.booleanOperation(rail_izq, obox((xw_min + W_RAIL, 200.0 + H_RAIL, 600.0), (K, -K, 0), (K, K, 0), 4.0, 4.0, 300.0), DIFF)
    tm.booleanOperation(rail_der, obox((xw_max - W_RAIL, 200.0 + H_RAIL, 600.0), (-K, -K, 0), (-K, K, 0), 4.0, 4.0, 300.0), DIFF)
    tm.booleanOperation(hueco_bahia, rail_izq, DIFF)
    tm.booleanOperation(hueco_bahia, rail_der, DIFF)
    tope_trineo_a3 = box(xw_min - 2.0, xw_max + 2.0, 199.0, 203.2, 660.0, c3_macho + 2.0)
    tm.booleanOperation(tope_trineo_a3, semi((XC, 203.2, 663.5), (0.0, K, -K)), DIFF)
    tm.booleanOperation(hueco_bahia, tope_trineo_a3, DIFF)
    tm.booleanOperation(a3_base, hueco_bahia, DIFF)

    print("3. Creando cajeados oblicuos en 'U' para FP08 (Soporte M3) sin escalon plano...")
    y_pc, z_pc = 216.0, 663.8
    p_surf = (-29.26, y_pc, z_pc)
    n_m3 = (-0.900, 0.0, 0.436)
    ax_m3_in = (-n_m3[0], -n_m3[1], -n_m3[2])
    def pt_m3(t): return (p_surf[0] + ax_m3_in[0]*t, p_surf[1] + ax_m3_in[1]*t, p_surf[2] + ax_m3_in[2]*t)

    w_y_caja = 8.4
    y_p0, y_p1 = y_pc - w_y_caja / 2.0, y_pc + w_y_caja / 2.0
    x_bay_wall = xw_min + 3.0
    h_oblicuo = obox(pt_m3(10.5), ax_m3_in, (0, 1, 0), 7.4, w_y_caja, 9.4)
    bb_ho = h_oblicuo.boundingBox
    x_ho_min = bb_ho.minPoint.x * 10.0
    z_ho_min = bb_ho.minPoint.z * 10.0
    canal_bahia = box(x_ho_min + 1.5, x_bay_wall, y_p0, y_p1, z_ho_min - 38.0, c3_macho + 1.0)
    tm.booleanOperation(canal_bahia, semi((pt_m3(10.5)[0], y_pc, z_ho_min), (-K, 0.0, -K)), DIFF)
    h_caja = tm.copy(h_oblicuo)
    tm.booleanOperation(h_caja, canal_bahia, UNION)
    a3_in90 = inset_fast(a3_ext, 0.90)
    tm.booleanOperation(h_caja, a3_in90, INTER)
    tm.booleanOperation(a3_base, h_caja, DIFF)
    tm.booleanOperation(a3_base, mirror_x(h_caja), DIFF)

    # Rebaje guia exterior (prof. 0.30 mm, NO pasante) en la piel del cuello macho (Y=211.6..220.4, Z=661.2..666.5)
    # Marca exacta para recortar con cuter la ventana de 1 pared LW-PLA por donde entra FP09 hasta hacer tope con FP08!
    a3_in30 = inset_fast(a3_ext, 0.30)
    guia_m3_izq = box(-45.0, -18.0, y_p0 - 0.2, y_p1 + 0.2, c3 + 1.2, c3_macho + 1.0)
    tm.booleanOperation(guia_m3_izq, a3_in30, DIFF)
    tm.booleanOperation(a3_base, guia_m3_izq, DIFF)
    tm.booleanOperation(a3_base, mirror_x(guia_m3_izq), DIFF)

    print("4. Creando cajeados sujeta-alas (Z=600.0, Y=219.46) y marcas conicas NO pasantes (45 deg)...")
    yc_ala = 219.46
    for sgn in (-1, 1):
        xr = X_RAIZ_IZQ if sgn < 0 else X_RAIZ_DER
        wr = 7.5
        xf = xr - sgn * wr
        x_out = xr + sgn * 2.0
        x_min_c, x_max_c = min(x_out, xf), max(x_out, xf)
        h_ala = box(x_min_c, x_max_c, yc_ala - 4.8, yc_ala + 4.8, 594.7, 605.3)
        for zc in (594.7, 605.3):
            rampa_ala = obox((xr, yc_ala, zc), (K, 0, K), (0, 1, 0), wr * math.sqrt(2.0), 9.6, wr * math.sqrt(2.0))
            tm.booleanOperation(h_ala, rampa_ala, UNION)
        tm.booleanOperation(h_ala, box(x_min_c, x_max_c, yc_ala - 4.8, yc_ala + 4.8, 585.0, 615.0), INTER)
        tm.booleanOperation(a3_base, h_ala, DIFF)
        xt = -63.70 if sgn < 0 else (2.0 * XC - (-63.70))
        tm.booleanOperation(a3_base, cone((xt, 206.35, 600.0), 2.0, (xt, 208.35, 600.0), 0.05), DIFF)

    print("5. Generando costillas cruzadas +-45 deg en la PANZA (suelo bahia completo)...")
    x_p0, x_p1 = xw_min + W_RAIL + 0.5, xw_max - W_RAIL - 0.5
    z_cost_min, z_cost_max = c_hembra_a2, c3_macho
    z_mid_p = (z_cost_min + z_cost_max) / 2.0

    suelo_panza = inset_fast(a3_ext, LIG)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_ext), 0, LIG, 0), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_ext), 0, LIG * K, -LIG * K), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_ext), 0, LIG * K, +LIG * K), INTER)

    reg_panza = box(x_p0, x_p1, 170.0, 206.0, z_cost_min, z_cost_max)
    tm.booleanOperation(reg_panza, suelo_panza, INTER)
    tm.booleanOperation(reg_panza, semi((x_p0, 200.0, 600.0), (-K, -K, 0.0)), DIFF)
    tm.booleanOperation(reg_panza, semi((x_p1, 200.0, 600.0), (K, -K, 0.0)), DIFF)
    tm.booleanOperation(reg_panza, semi((XC, 200.0, z_cost_min), (0.0, -K, -K)), DIFF)

    semi_p = K * (35.0 + (z_cost_max - z_cost_min) / 2.0)
    n_p = int(semi_p / PASO_PANZA) + 2
    n_panza = 0
    for nrm in ((K, 0.0, K), (K, 0.0, -K)):
        for kk in range(-n_p, n_p + 1):
            off = PASO_PANZA * kk
            p0 = (XC + nrm[0] * off, 195.0, z_mid_p + nrm[2] * off)
            s = obox(p0, nrm, (0, 1, 0), RAJA, 80.0, 800.0)
            tm.booleanOperation(s, tm.copy(reg_panza), INTER)
            if s.volume > 0.002:
                tm.booleanOperation(a3_base, s, DIFF)
                n_panza += 1
    print(f"   Costillas panza: {n_panza} ranuras")

    print("6. Generando costillas CRUZADAS +-45 deg DE ALTURA COMPLETA en TODO el fuselaje (mejillas + tocones, igual que Anillo 2)...")
    # Abiertas por el INTRADOS (piel inferior) y subiendo a altura completa hasta techo_ext (extradós - LIG),
    # SIN cunas gigantes que recorten las mejillas superiores y SIN borrar la mitad inferior del fuselaje!
    # - En X interior (lado bahia): llegan hasta X = xw_min - 0.30 (+2.58) en Y=200..234 y X = x_tapa0 - 0.30 (+0.08) en Y>=234,
    #   de modo que las costillas Familia A apoyan directamente (a 0.30 mm <= 0.44 mm) en la pared de la bahia -> 0 voladizos y 100% cobertura!
    # - En la zona del cajeado M3 (Y=211.8..220.2): las costillas inferiores pasan POR DEBAJO (Y <= 210.8) y las costillas superiores
    #   nacen desde el techo del cajeado M3 (Y = 220.2) hacia arriba hasta el extradós -> 0 huecos vacios en toda la mitad delantera!
    LIG_T = 0.85
    a3_izq = tm.copy(a3_ext)
    tm.booleanOperation(a3_izq, box(X_RAIZ_IZQ - 2.0, XC, 140.0, 300.0, c2 - 1.0, c3_macho + 2.0), INTER)
    a3_open_bot = tm.copy(a3_izq)
    for dy in (-3.0, -7.0, -14.0, -24.0):
        tm.booleanOperation(a3_open_bot, mv(tm.copy(a3_izq), 0, dy, 0), UNION)

    techo_ext = mv(tm.copy(a3_open_bot), 0, -LIG_T, 0)
    techo_ext = b_op(techo_ext, mv(tm.copy(a3_open_bot), +1.35, -LIG_T, 0), INTER)
    techo_ext = b_op(techo_ext, mv(tm.copy(a3_open_bot), 0, -LIG_T, -1.10), INTER)

    # Limite interior en X siguiendo EXACTAMENTE la pared de la bahia (0.30 mm de pared -> apoyo directo para Familia A!)
    #  * Y < 200: bisel corto de 12 mm desde (xw_min - 0.30, 200) hacia abajo
    #  * Y = 200..230.5: x <= xw_min - 0.30 (+2.58)  [pero X = 2.58 < 2.88, y con pared real 0.85 en el escalon]
    #  Nota: si x_lim esta a 0.90 mm de la pared de la bahia (no 0.30) respetamos piel_mal >= 0.65 mm;
    #  entonces para Familia B (X+Z=const, entra hacia +X) llega hasta X = xw_min - 0.90 (+1.98) SIN NINGUNA cuna (cierra limpia!).
    #  Y para Familia A (X-Z=const, sale hacia -X) nace en la cama (Z=666.5) hasta X = +1.98 SIN cuna, y en Z < 666.5 con apoyo desde bahia!
    x_lim_in = xw_min - 1.25  # +1.63 mm (1.25 mm de pared maciza limpia en pared bahia)
    x_lim_top = x_tapa0 - 1.35 # -0.97 mm (1.35 mm de pared maciza limpia en escalon tapa X=0.38 -> 0 marcas!)
    x_lim_root = X_RAIZ_IZQ + 1.2 # -65.55 mm (cubre hasta 1.2 mm de la raiz del ala!)

    # Region base FULL-HEIGHT (desde el intrados hasta el extrados - 0.85 mm, desde X=-65.55 hasta X=+1.63, de Z=560.5 a Z=666.5!)
    reg_full = tm.copy(techo_ext)
    tm.booleanOperation(reg_full, box(x_lim_root, x_lim_in, 140.0, 270.0, z_cost_min, z_cost_max), INTER)
    # Recortar escalon superior de la tapa (X > x_lim_top en Y > 230.0)
    tm.booleanOperation(reg_full, box(x_lim_top, x_lim_in + 2.0, 230.0, 270.0, c2 - 2.0, c3_macho + 2.0), DIFF)
    # Proteger SOLO la caja real del ala (X < -58.5, Y > 213.8, Z = 593..607) -> debajo de Y=213.8 siguen pasando las costillas!
    h_ala_prot = box(X_RAIZ_IZQ - 2.0, -58.2, 213.6, 270.0, 587.0, 613.0)
    tm.booleanOperation(reg_full, h_ala_prot, DIFF)
    # Proteger el volumen del cajeado M3 con ligamento robusto >= 1.8 mm en TODAS las direcciones (incluidas diagonales XZ!)
    # para que ninguna costilla inferior pueda rasgar el suelo (Y=211.8) ni la rampa 45 deg de h_caja y partir el lazo!
    h_m3_prot = box(x_ho_min - 1.8, x_bay_wall + 2.0, y_p0 - 1.8, 270.0, z_ho_min - 38.0, c3_macho + 2.0)
    tm.booleanOperation(h_m3_prot, semi((pt_m3(10.5)[0] - 1.8, y_pc, z_ho_min - 2.2), (-K, 0.0, -K)), DIFF)
    tm.booleanOperation(reg_full, h_m3_prot, DIFF)

    # Region especial para COSTILLAS SUPERIORES ENCIMA DEL CAJEADO M3 (solo 2 primitivas limpias, 100% dentro del techo abierto de h_caja!)
    reg_sobre_m3 = tm.copy(techo_ext)
    tm.booleanOperation(reg_sobre_m3, box(x_ho_min + 3.0, x_lim_top, y_p1 - 0.6, 270.0, z_ho_min - 32.0, z_cost_max), INTER)
    tm.booleanOperation(reg_sobre_m3, semi((pt_m3(10.5)[0] + 1.8, y_pc, z_ho_min + 1.8), (-K, 0.0, -K)), DIFF)

    z_mid_t = (z_cost_min + z_cost_max) / 2.0
    semi_t = K * (100.0 + (z_cost_max - z_cost_min) / 2.0)
    n_t = int(semi_t / PASO_TOCON) + 2
    n_tocon = 0

    # Familia B (nrm = (K, 0, K) -> X + Z = const, se mueve hacia +X al subir la impresion):
    # Nace en la cama (Z=666.5) o en el borde de ataque/raiz y cierra limpiamente al llegar a la bahia!
    # Cobertura 100% de altura completa en TODA la pieza!
    for kk in range(-n_t, n_t + 1):
        off = PASO_TOCON * kk
        p0 = (XC + K * off, 220.0, z_mid_t + K * off)
        s_izq = obox(p0, (K, 0.0, K), (0, 1, 0), RAJA, 160.0, 800.0)
        tm.booleanOperation(s_izq, tm.copy(reg_full), INTER)
        if s_izq.volume > 0.002:
            tm.booleanOperation(a3_base, s_izq, DIFF)
            tm.booleanOperation(a3_base, mirror_x(s_izq), DIFF)
            n_tocon += 2

    # Familia A (nrm = (K, 0, -K) -> X - Z = const, se mueve hacia -X al subir la impresion):
    # Todas las que nacen en la cama (Z=666.5, X <= +1.88 -> X - Z <= -664.6) arrancan a ALTURA COMPLETA desde la cama (0 voladizos)!
    # Las que nacen arriba en Z < 666.5 usan rampa 45 deg corta solo donde hace falta en X=x_lim_in.
    for kk in range(-n_t, n_t + 1):
        off = PASO_TOCON * kk
        px = XC + K * off
        pz = z_mid_t - K * off
        s_izq = obox((px, 220.0, pz), (K, 0.0, -K), (0, 1, 0), RAJA, 160.0, 800.0)
        tm.booleanOperation(s_izq, tm.copy(reg_full), INTER)
        if s_izq.volume > 0.002:
            tm.booleanOperation(a3_base, s_izq, DIFF)
            tm.booleanOperation(a3_base, mirror_x(s_izq), DIFF)
            n_tocon += 2

    # Costillas encima del cajeado M3 (conectadas al techo de h_caja, nacen en la cama Z=666.5)
    for nrm in ((K, 0.0, K), (K, 0.0, -K)):
        for kk in range(-n_t, n_t + 1):
            off = PASO_TOCON * kk
            p0 = (XC + nrm[0] * off, 232.0, z_mid_t + nrm[2] * off)
            s_top = obox(p0, nrm, (0, 1, 0), RAJA, 60.0, 800.0)
            tm.booleanOperation(s_top, tm.copy(reg_sobre_m3), INTER)
            if s_top.volume > 0.001:
                tm.booleanOperation(a3_base, s_top, DIFF)
                tm.booleanOperation(a3_base, mirror_x(s_top), DIFF)
                n_tocon += 2

    print(f"   Costillas laterales altura completa (todo el fuselaje): {n_tocon} ranuras simetricas")

    tm.booleanOperation(a3_base, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, c2, c3_macho), INTER)
    print(f"7. F03 costillado: vol={a3_base.volume:.3f} cm3, lumps={a3_base.lumps.count}")
    if a3_base.lumps.count != 1:
        raise AssertionError(f"ERROR: lumps={a3_base.lumps.count}")

    if _context != "SKIP_SLOW_VAL":
        print("8. Validando F03 en modo espiral...")
        p_log = os.path.join(D, "val_f03_anillo3_final.txt")
        res = vf.validar_cuerpo(a3_base, c3_macho, c2, log_path=p_log, first_skip=0.0, body_ext=a3_ext_clip)
        print(f"   VALIDACION F03: capas={res['capas']}, lazos_mal={len(res['lazos_mal'])}, apoyo_mal={len(res['apoyo_mal'])}, piel_mal={len(res['piel_mal'])}")

    # Guardar y exportar temporalmente para inspeccionar en OrcaSlicer incluso si hay algun aviso menor de apoyo
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus_lw = [c for c in [x for x in occ_top.childOccurrences if '01. FUSELAJE' in x.component.name][0].childOccurrences if '01A.' in c.component.name][0]
    for c in list(occ_fus_lw.childOccurrences):
        if c.component.name.startswith('F03.'):
            c.deleteMe()
    new_f03 = occ_fus_lw.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    new_f03.component.name = 'F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado)'
    bf = new_f03.component.features.baseFeatures.add()
    bf.startEdit()
    nb = new_f03.component.bRepBodies.add(tm.copy(a3_base), bf)
    nb.name = 'F03 Anillo 3 Costillado LW-PLA'
    bf.finishEdit()

    b_exp_c = tm.copy(a3_base)
    m_flip = adsk.core.Matrix3D.create()
    m_flip.setWithArray([1, 0, 0, 0,  0, -1, 0, 0,  0, 0, -1, 0,  0, 0, 0, 1])
    tm.transform(b_exp_c, m_flip)
    bb = b_exp_c.boundingBox
    mt = adsk.core.Matrix3D.create()
    mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
    tm.transform(b_exp_c, mt)
    tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_occ.component.name = 'TEMP_EXP_F03'
    bf2 = tmp_occ.component.features.baseFeatures.add()
    bf2.startEdit(); tmp_occ.component.bRepBodies.add(b_exp_c, bf2); bf2.finishEdit()
    fpath = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01A. Estructura Fuselaje (LW-PLA)\F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado).stl"
    opts = des.exportManager.createSTLExportOptions(tmp_occ.component.bRepBodies.item(0), fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    tmp_occ.deleteMe()
    print(f"F03 EXPORTADO ({os.path.getsize(fpath)/1024:.1f} KB)!")

if __name__ == '__main__':
    run(None)
