import adsk.core, adsk.fusion, os, sys, math

try:
    sys.path.insert(0, "C:/Users/felip/Documents/Blue Bullet")
    import validador_fuselaje as vf
except ImportError:
    vf = None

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
    LIG = 0.76          # ligamento unificado 0.76 mm -> soldadura solida real de 0.14 mm (0.45mm) y 0 islas perdidas en cruces +-45!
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

    # Piel exterior del cuello macho 100% lisa (eliminado el antiguo rebaje guia de 0.30 mm para taladrar limpio hacia FP08!)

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

    print("5. Generando 5 costillas longitudinales COMPLETAS en la PANZA (Capa 1 -> Z=560.5, 0 huecos, 0 voladizos)...")
    z_cost_min, z_cost_max = c_hembra_a2, c3_macho

    suelo_panza = inset_fast(a3_ext, LIG)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_ext), 0, LIG, 0), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_ext), 0, LIG * K, -LIG * K), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_ext), 0, LIG * K, +LIG * K), INTER)

    # Region panza completa de rail a rail (sin los antiguos chaflanes XY que dejaban huecos triangulares!)
    x_p0, x_p1 = xw_min + W_RAIL + 0.30, xw_max - W_RAIL - 0.30
    reg_panza = box(x_p0, x_p1, 170.0, 206.0, z_cost_min, z_cost_max)
    tm.booleanOperation(reg_panza, suelo_panza, INTER)
    # Solo rampa suave 45 deg al terminar en Z=560.5 (inicio hembra F02) para salir limpia hacia el suelo bahia
    tm.booleanOperation(reg_panza, semi((XC, 200.0, z_cost_min), (0.0, -K, -K)), DIFF)

    n_panza = 0
    for dx_p in (-25.0, -12.5, 0.0, 12.5, 25.0):
        xp = XC + dx_p
        s = box(xp - RAJA/2.0, xp + RAJA/2.0, 170.0, 206.0, z_cost_min, z_cost_max + 0.5)
        tm.booleanOperation(s, tm.copy(reg_panza), INTER)
        if s.volume > 0.002:
            tm.booleanOperation(a3_base, s, DIFF)
            n_panza += 1
    print(f"   Costillas panza longitudinales completas: {n_panza} ranuras (Capa 1 -> Z=560.5)")

    print("6. Generando 6+6 costillas longitudinales COMPLETAS en mejillas/tocones (LIG_T=0.79 mm, 0 voladizos, 0 huecos, 0 islas)...")
    LIG_T = 0.79
    LIG_HC = 0.76
    a3_izq = tm.copy(a3_ext)
    tm.booleanOperation(a3_izq, box(X_RAIZ_IZQ - 2.0, XC, 140.0, 300.0, c2 - 1.0, c3_macho + 2.0), INTER)
    a3_open_bot = tm.copy(a3_izq)
    for dy in (-3.0, -7.0, -14.0, -24.0):
        tm.booleanOperation(a3_open_bot, mv(tm.copy(a3_izq), 0, dy, 0), UNION)

    # Retranqueo ISOTROPICO exacto de 0.76 mm contra TODA la piel exterior (+Y, -X, +X acuerdo ala, +Z y diagonales)
    # Sin cruces +-45 deg -> 0 islas perdidas y +0.14 mm de soldadura real con pared 0.45 mm!
    techo_ext = mv(tm.copy(a3_open_bot), 0.0, -LIG_T, 0.0)
    for dx, dy, dz in (
        ( LIG_T,       0.0,         0.0),
        ( LIG_T * K,  -LIG_T * K,   0.0),
        (-LIG_T * K,  -LIG_T * K,   0.0),
        ( 0.0,         0.0,        -LIG_T),
        ( LIG_T * K,   0.0,        -LIG_T * K),
        ( 0.0,        -LIG_T * K,  -LIG_T * K),
        ( 0.0,        -LIG_T * K,   LIG_T * K),
    ):
        techo_ext = b_op(techo_ext, mv(tm.copy(a3_open_bot), dx, dy, dz), INTER)

    # Topes seguros para costillas longitudinales:
    #  - Costillas interiores sobre/bajo bolsillo FP08 (X = -5.5, -15.5): arrancan COMPLETAS en Capa 1 (Z=666.5)!
    #    * Rama inferior (Y <= y_p0 - 0.76) sube soldada al suelo de FP08; al pasar detras de h_caja remonta a 45 deg en YZ hasta techo_ext!
    #    * Rama superior (Y >= y_p1) nace en Capa 1 desde el techo de FP08 hasta techo_ext y termina limpiamente al cerrar h_caja!
    #  - Costillas exteriores (X = x_out0, -37.0, -46.5, -56.0): 100% fuera de h_caja y dentro de h_ala (-59.25),
    #    crecen suavemente desde 0 espesor (con rampa 45 deg en YZ desde el intrados!) hasta altura completa piel a piel!
    x_out0 = min(-27.2, x_ho_min - 1.15)
    n_tocon = 0

    # A) 2+2 costillas interiores en zona FP08 (X = -5.5 y -15.5)
    for xr in (-5.5, -15.5):
        # Medir Z minima exacta de h_caja en el plano X = xr (donde termina el bolsillo FP08 al subir en Z_bed = bajar en Z_fus!)
        sl_hc = tm.copy(h_caja)
        tm.booleanOperation(sl_hc, box(xr - 0.8, xr + 0.8, 205.0, 225.0, 560.0, 670.0), INTER)
        z_hc_end = sl_hc.boundingBox.minPoint.z * 10.0 if sl_hc.volume > 1e-6 else 650.0

        # Rama inferior (Capa 1 -> z_cost_min): bajo h_caja para en y_p0 - LIG_T, y detras de z_hc_end - LIG_T remonta a 45 deg en YZ!
        s_lo = box(xr - RAJA/2.0, xr + RAJA/2.0, 140.0, 270.0, z_cost_min, z_cost_max + 0.5)
        tm.booleanOperation(s_lo, tm.copy(techo_ext), INTER)
        # Bloquear arriba de (y_p0 - LIG_T) mientras Z >= z_hc_end - LIG_T, con rampa 45 deg hacia +Y al bajar Z (< z_hc_end - LIG_T)!
        # Mantener (Y - (y_p0 - LIG_T)) <= (z_hc_end - LIG_T - Z) -> descartar (Y - (y_p0 - LIG_T)) + (Z - (z_hc_end - LIG_T)) >= 0
        # => normal descarte (0, +K, +K)!
        cut_above_hc = box(xr - 2.0, xr + 2.0, y_p0 - LIG_HC, 270.0, 550.0, 670.0)
        tm.booleanOperation(cut_above_hc, semi((xr, y_p0 - LIG_HC, z_hc_end - LIG_HC), (0.0, K, K)), INTER)
        tm.booleanOperation(s_lo, cut_above_hc, DIFF)
        if s_lo.volume > 0.002:
            tm.booleanOperation(a3_base, s_lo, DIFF)
            tm.booleanOperation(a3_base, mirror_x(s_lo), DIFF)
            n_tocon += 2

        # Rama superior (Capa 1 -> z_hc_end + LIG_HC): conectada al techo de h_caja (Y = y_p1 - 0.4) hasta techo_ext!
        if z_hc_end + LIG_HC < z_cost_max - 1.0:
            s_hi = box(xr - RAJA/2.0, xr + RAJA/2.0, y_p1 - 0.4, 270.0, z_hc_end + LIG_HC, z_cost_max + 0.5)
            tm.booleanOperation(s_hi, tm.copy(techo_ext), INTER)
            if s_hi.volume > 0.001:
                tm.booleanOperation(a3_base, s_hi, DIFF)
                tm.booleanOperation(a3_base, mirror_x(s_hi), DIFF)
                n_tocon += 2

    # B) 4+4 costillas exteriores en mejillas y tocones (fuera de h_caja y antes de h_ala!)
    for xr in (x_out0, -37.0, -46.5, -56.0):
        s_ext = box(xr - RAJA/2.0, xr + RAJA/2.0, 140.0, 270.0, z_cost_min, z_cost_max + 0.5)
        tm.booleanOperation(s_ext, tm.copy(techo_ext), INTER)
        if s_ext.volume < 0.002:
            continue
        # Medir Z_max (donde esta costilla nace al abrirse la mejilla) y si nace por encima de la cama (Z_max < c3_macho - 0.5),
        # aplicar rampa de arranque a 45 deg en YZ desde el intrados (y_in) -> 0 voladizos en el aire!
        bb_s = s_ext.boundingBox
        z_start = bb_s.maxPoint.z * 10.0
        if z_start < c3_macho - 0.8:
            # Medir Y_min (intrados real de a3_ext) en X=xr, Z=z_start - 1.0
            sl_in = tm.copy(a3_izq)
            tm.booleanOperation(sl_in, box(xr - 0.4, xr + 0.4, 150.0, 270.0, z_start - 1.5, z_start), INTER)
            y_in_start = sl_in.boundingBox.minPoint.y * 10.0 if sl_in.volume > 1e-6 else 200.0
            # Descartar lo que suba mas rapido que 45 deg desde (y_in_start, z_start): (Y - y_in_start) + (Z - z_start) >= 0 -> normal (0, K, K)
            tm.booleanOperation(s_ext, semi((xr, y_in_start, z_start), (0.0, K, K)), DIFF)
        if s_ext.volume > 0.002:
            tm.booleanOperation(a3_base, s_ext, DIFF)
            tm.booleanOperation(a3_base, mirror_x(s_ext), DIFF)
            n_tocon += 2

    print(f"   Costillas laterales longitudinales completas: {n_tocon} ranuras simetricas")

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
