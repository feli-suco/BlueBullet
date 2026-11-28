import adsk.core, adsk.fusion, os, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 2.0 * XC - X_RAIZ_IZQ   # 143.51
    C1 = 456.0
    MACHO = 5.5
    Z_CAMA = C1 + MACHO                  # 461.50 (en cama Z_stl=0)
    Z_COLA = 334.60                      # Corte limpio donde el aro superior es 100% cerrado hasta la ULTIMA capa (0 hilo suelto y 0 colision con FP01!)
    MACHO_IN = 0.60
    CHAFLAN = 0.80
    RAJA = 0.08
    LIG = 0.85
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
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r / 10.0, P(*b), r / 10.0)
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
    def inset_xy4(b, d):
        r = tm.copy(b)
        if d <= 0: return r
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r
    def inset_xy8(b, d):
        r = inset_xy4(b, d)
        if d <= 0: return r
        k = d * K
        for dx, dy in ((k, k), (-k, k), (k, -k), (-k, -k)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r
    def inter_vol(a, b):
        c = tm.copy(a)
        try:
            tm.booleanOperation(c, tm.copy(b), INTER)
            return c.volume
        except Exception:
            return 0.0

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    print("1. Cargando maestro de fuselaje y creando machihembrado + enrase integrado de tapa (sin FP03)...")
    occ_m = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_orig = occ_m.component.bRepBodies.itemByName('Fuselaje v3 macizo')
    F = tm.copy(F_orig)
    tm.booleanOperation(F, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, 325.0, Z_CAMA + 3.0), INTER)

    # 1A) Machihembrado a 45 deg en Z = 455.4 .. 461.5 mm (misma geometria exacta que encaja en F02!)
    a1 = tm.copy(F)
    tm.booleanOperation(a1, box(-100.0, 180.0, 150.0, 300.0, 330.0, C1 - MACHO_IN), INTER)
    lo = tm.copy(F)
    tm.booleanOperation(lo, box(-100.0, 180.0, 150.0, 300.0, C1 - MACHO_IN - 0.5, Z_CAMA + 0.5), INTER)

    for i in range(4):
        za = C1 - MACHO_IN + MACHO_IN * i / 4.0
        zb = C1 - MACHO_IN + MACHO_IN * (i + 1) / 4.0 + 0.02
        ins = MACHO_IN * (i + 0.5) / 4.0
        s = inset_xy4(lo, ins)
        tm.booleanOperation(s, box(-100.0, 180.0, 150.0, 300.0, za, zb), INTER)
        tm.booleanOperation(a1, s, UNION)

    m_body = inset_xy8(lo, MACHO_IN)
    tm.booleanOperation(m_body, box(-100.0, 180.0, 150.0, 300.0, C1, Z_CAMA - CHAFLAN + 0.02), INTER)
    tm.booleanOperation(a1, m_body, UNION)

    for i in range(4):
        za = Z_CAMA - CHAFLAN + CHAFLAN * i / 4.0
        zb = Z_CAMA - CHAFLAN + CHAFLAN * (i + 1) / 4.0
        ins = MACHO_IN + CHAFLAN * (i + 0.5) / 4.0
        s = inset_xy4(lo, ins)
        tm.booleanOperation(s, box(-100.0, 180.0, 150.0, 300.0, za, zb), INTER)
        tm.booleanOperation(a1, s, UNION)

    # 1B) ENRASE INTEGRADO CON F05. TAPA (elimina FP03!): piel real sin rebaje en X=[0.60, 76.16], Y>=238, Z=[455.2, 461.5]
    enrase_tapa = tm.copy(F)
    tm.booleanOperation(enrase_tapa, box(0.60, 76.16, 238.0, 260.0, C1 - MACHO_IN - 0.2, Z_CAMA), INTER)
    tm.booleanOperation(a1, enrase_tapa, UNION)

    # =========================================================================
    # 2. CAVIDAD CENTRAL UNIFICADA (1 SOLO LAZO, 0 ISLAS PERDIDAS, 0 VOLADIZOS!)
    # =========================================================================
    print("2. Construyendo cavidad central unificada (tunel O32 + motor + lengueta + tubo O8 abierto + pasacables servo)...")
    Y_TUN = 217.6
    R_TUN = 16.0  # O32 mm

    # A) Gran tunel circular central O32 mm (Z = 365.5 .. 462.0)
    cav = cil((XC, Y_TUN, 365.5), (XC, Y_TUN, Z_CAMA + 1.0), R_TUN)

    # B) Tunel de bancada motor (Z = 331.0 .. 366.0) + transicion ULTRA-PROGRESIVA <= 36 deg (Z = 377.0 .. 366.0, 28 pasos!)
    z0_m, dz_m = 334.1, 0.2
    s_cola = tm.copy(F)
    tm.booleanOperation(s_cola, box(XC - 20.1, XC + 20.1, 150.0, 300.0, z0_m, z0_m + dz_m), INTER)
    scale_z = (378.0 - 331.0) / dz_m
    tz = (331.0 / 10.0) - (z0_m / 10.0) * scale_z
    mat_sc = adsk.core.Matrix3D.create()
    mat_sc.setWithArray([1,0,0,0, 0,1,0,0, 0,0,scale_z,tz, 0,0,0,1])
    tm.transform(s_cola, mat_sc)
    # Inset 0.56 mm limpio (0.000000 cm3 colision con FP01 y aro 100% cerrado en Z_COLA = 334.60!)
    tunel_motor_ext = inset_xy8(s_cola, 0.56)

    # Transicion suave de 11.0 mm de altura (Z = 366.0 .. 377.0) en 28 pasos finos (0.39 mm altura x <=0.28 mm radial -> <=36 deg incluso en las 4 esquinas!)
    # Cada paso es la interseccion entre un cilindro creciente (R=16.0 -> 26.0) y tunel_motor_ext progresivamente ensanchado!
    N_TR = 28
    for i in range(N_TR):
        t_frac = (i + 0.5) / float(N_TR)   # 0 en Z=366.0 (tunel motor), 1 en Z=377.0 (circulo O32)
        za = 366.0 + 11.0 * i / float(N_TR)
        zb = 366.0 + 11.0 * (i + 1) / float(N_TR) + 0.04
        r_step = R_TUN + (25.5 - R_TUN) * (1.0 - t_frac)
        sl_t = tm.copy(tunel_motor_ext)
        tm.booleanOperation(sl_t, cil((XC, Y_TUN, za - 0.1), (XC, Y_TUN, zb + 0.1), r_step), INTER)
        tm.booleanOperation(sl_t, box(XC - 25.0, XC + 25.0, 190.0, 245.0, za, zb), INTER)
        if sl_t.volume > 0.0005:
            tm.booleanOperation(cav, sl_t, UNION)
    tunel_motor = tm.copy(tunel_motor_ext)
    tm.booleanOperation(tunel_motor, box(XC - 25.0, XC + 25.0, 190.0, 245.0, 331.0, 366.05), INTER)
    tm.booleanOperation(cav, tunel_motor, UNION)

    # C) Hueco hembra para lengueta trasera de tapa FP05 (Z = 446.6 .. 462.0, X = XC +- 10.5, Y = 232.0 .. 238.0)
    #    Abre directamente al techo del tunel O32 (Y_top = 233.6) -> CERO raja en la piel superior!
    #    Cierre limpio a 45 deg hacia el tunel O32 (Z = 451.0 -> 446.6): 0 voladizo!
    h_tapa = box(XC - 10.5, XC + 10.5, 232.0, 238.0, 446.5, Z_CAMA + 1.0)
    tm.booleanOperation(h_tapa, semi((XC, 238.0, 451.0), (0.0, K, -K)), DIFF)
    tm.booleanOperation(cav, h_tapa, UNION)

    # D) Tubo de carbono O8 (Y = 217.89, Z = 425.0, R = 4.18) 100% ABIERTO DE LADO A LADO POR EL CENTRO!
    #    Membrana interior de 0.65 mm detras de un rebaje guia exterior de 0.35 mm en la cara plana de la raiz -> X_T8_L = X_RAIZ_IZQ + 1.00!
    Y_T8, Z_T8, R_T8 = 217.89, 425.0, 4.18
    X_T8_L = X_RAIZ_IZQ + 1.00   # -65.75
    X_T8_R = X_RAIZ_DER - 1.00   # +142.51
    def gota_x(x0, x1, y, z, r):
        g = cil((x0, y, z), (x1, y, z), r)
        L = abs(x1 - x0); xm = (x0 + x1) / 2.0
        p1 = obox((xm, y, z + r * K), (0, K, K), (0, -K, K), r, r, L)
        p2 = obox((xm, y, z - r * K), (0, K, K), (0, -K, K), r, r, L)
        tm.booleanOperation(g, p1, UNION)
        tm.booleanOperation(g, p2, UNION)
        return g

    tubo8_full = gota_x(X_T8_L, X_T8_R, Y_T8, Z_T8, R_T8)
    # Recortar suavemente a 45 deg solo la punta extrema superior de la cresta de tubo8 junto a la caja de ala
    # para que nazca apoyada en el alma longitudinal (el tubo circular O8 solo llega a Z=429.18 -> 100% libre!)
    c_t8_l = semi((-58.3, Y_T8, 434.2), (-K, 0.0, K))
    tm.booleanOperation(tubo8_full, c_t8_l, DIFF)
    tm.booleanOperation(tubo8_full, mirror_x(c_t8_l), DIFF)
    tm.booleanOperation(cav, tubo8_full, UNION)

    # E) Tuneles pasacables de servo (Y = 217.24, Z = 406.61, 9.8 mm Z x 4.4 mm Y, puntas a 45 deg en +-Z)
    #    100% ABIERTOS hacia el tunel O32 central; H=4.4 mm deja >= 1.0 mm de piel arriba y abajo en toda la raiz (0 pinch-off!)
    #    y pasa holgadisimo el conector servo estandar (2.6 x 7.8 mm)!
    Y_SV, Z_SV, W_SV, H_SV = 217.24, 406.61, 9.8, 4.4
    r_sv = H_SV / 2.0            # 2.20 mm
    dz_sv = (W_SV - H_SV) / 2.0  # 2.70 mm
    sv_full = box(X_T8_L, X_T8_R, Y_SV - r_sv, Y_SV + r_sv, Z_SV - dz_sv, Z_SV + dz_sv)
    tm.booleanOperation(sv_full, gota_x(X_T8_L, X_T8_R, Y_SV, Z_SV + dz_sv, r_sv), UNION)
    tm.booleanOperation(sv_full, gota_x(X_T8_L, X_T8_R, Y_SV, Z_SV - dz_sv, r_sv), UNION)
    tm.booleanOperation(cav, sv_full, UNION)

    # F) Alma longitudinal continua en Y = 217.6 (0.08 mm) desde la cama (Z=461.5) hasta Z=402.0
    #    Soporta 100% de la cresta del tubo O8 y del pasacables servo -> CERO puentes en el aire!
    alma_long = box(X_T8_L, X_T8_R, Y_TUN - RAJA / 2.0, Y_TUN + RAJA / 2.0, 402.5, Z_CAMA + 1.0)
    prot_caja_l = box(-75.0, -58.3, 210.0, 225.0, 434.2, Z_CAMA + 2.0)
    rampa_caja_l = box(-75.0, -58.3, 210.0, 225.0, 425.0, 434.5)
    tm.booleanOperation(rampa_caja_l, semi((-58.3, Y_TUN, 434.2), (K, 0.0, -K)), DIFF)
    tm.booleanOperation(prot_caja_l, rampa_caja_l, UNION)
    tm.booleanOperation(alma_long, prot_caja_l, DIFF)
    tm.booleanOperation(alma_long, mirror_x(prot_caja_l), DIFF)
    tm.booleanOperation(cav, alma_long, UNION)

    # G) Almas transversales verticales (X = cte, cada 13 mm) desde cama (Z=461.5) hasta Z=413.0 (justo encima del pasacables!)
    #    Pre-recortamos F a Z=[411..463] para que inset_xy tarde 10x menos!
    F_del = tm.copy(F)
    tm.booleanOperation(F_del, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, 411.0, Z_CAMA + 2.0), INTER)
    reg_almas = inset_xy4(F_del, LIG)
    tm.booleanOperation(reg_almas, box(-100.0, 180.0, 150.0, 300.0, 412.5, C1 - MACHO_IN), INTER)
    reg_almas_m = inset_xy4(F_del, LIG + MACHO_IN + CHAFLAN + 0.10)
    tm.booleanOperation(reg_almas_m, box(-100.0, 180.0, 150.0, 300.0, C1 - MACHO_IN - 0.1, Z_CAMA + 1.0), INTER)
    tm.booleanOperation(reg_almas, reg_almas_m, UNION)

    n_almas = 0
    for sgn in (-1, 1):
        for dx in (21.0, 34.0, 47.0, 60.0, 73.0, 86.0):
            xl = XC + sgn * dx
            if xl < -57.5 or xl > 134.3:
                continue
            al = box(xl - RAJA / 2.0, xl + RAJA / 2.0, 180.0, 260.0, 412.5, Z_CAMA + 1.0)
            tm.booleanOperation(al, tm.copy(reg_almas), INTER)
            if al.volume > 0.0005:
                tm.booleanOperation(cav, al, UNION)
                n_almas += 1

    # H) Costillas verticales limpias arriba y abajo del gran tunel O32 (Z = 366.5 .. 461.5), NACIENDO EN LA CAMA!
    F_cen = tm.copy(F)
    tm.booleanOperation(F_cen, box(XC - 20.0, XC + 20.0, 180.0, 260.0, 365.0, Z_CAMA + 2.0), INTER)
    reg_rad_tun = inset_xy4(F_cen, LIG)
    tm.booleanOperation(reg_rad_tun, box(XC - 16.0, XC + 16.0, 180.0, 260.0, 366.5, C1 - MACHO_IN), INTER)
    # En la zona del macho (Z >= 455.4), usar un ligamento unico seguro (LIG + MACHO_IN + CHAFLAN = 2.25 mm) abajo
    # para que nazcan planas en la cama Z=461.5 sin ningun escalon en h=1.0 mm!
    reg_rad_bot_m = inset_xy4(F_cen, LIG + MACHO_IN + CHAFLAN + 0.10)
    tm.booleanOperation(reg_rad_bot_m, box(XC - 16.0, XC + 16.0, 180.0, Y_TUN, C1 - MACHO_IN - 0.1, Z_CAMA + 1.0), INTER)
    # Arriba (Y > 234) la piel esta enrasada sin rebaje -> LIG normal!
    reg_rad_top_m = inset_xy4(F_cen, LIG)
    tm.booleanOperation(reg_rad_top_m, box(XC - 16.0, XC + 16.0, 233.0, 260.0, C1 - MACHO_IN - 0.1, Z_CAMA + 1.0), INTER)
    tm.booleanOperation(reg_rad_tun, reg_rad_bot_m, UNION)
    tm.booleanOperation(reg_rad_tun, reg_rad_top_m, UNION)

    for dx_r in (-7.6, 0.0, 7.6):
        xr_c = XC + dx_r
        # Abajo del tunel O32 (nacen en cama Z=461.5 -> hasta Z=376.5, antes de la transicion del motor!)
        rb_ab = box(xr_c - RAJA / 2.0, xr_c + RAJA / 2.0, 180.0, Y_TUN, 376.5, Z_CAMA + 1.0)
        tm.booleanOperation(rb_ab, tm.copy(reg_rad_tun), INTER)
        if rb_ab.volume > 0.0005:
            tm.booleanOperation(cav, rb_ab, UNION)
        # Arriba del tunel O32 (nacen con rampa 45 deg tras FP05 en Z=446.0 -> hasta Z=376.5)
        rb_ar = box(xr_c - RAJA / 2.0, xr_c + RAJA / 2.0, Y_TUN, 260.0, 376.5, 446.0)
        tm.booleanOperation(rb_ar, semi((xr_c, 233.5, 446.0), (0.0, K, K)), DIFF)
        tm.booleanOperation(rb_ar, tm.copy(reg_rad_tun), INTER)
        if rb_ar.volume > 0.0005:
            tm.booleanOperation(cav, rb_ar, UNION)

    # H2) 2 COSTILLAS DE REFUERZO GPS EN X = XC +- 13.0 mm (25.38 y 51.38 mm, coincidiendo con los 4 tornillos M2!)
    #     Nacen desde el tunel O32 con rampa 45 deg y dejan espacio limpio debajo de los 4 pozos M2 (Y <= Y_piel - 7.0)
    #     para que nunca comuniquen con el exterior (wires == 1 garantizado!)
    print("2a. Anadiendo 2 costillas de refuerzo GPS (X=XC+-13.0) y conducto pasacables GPS interno...")
    F_gps = tm.copy(F)
    tm.booleanOperation(F_gps, box(XC - 16.0, XC + 16.0, 222.0, 260.0, 395.0, 452.0), INTER)
    reg_gps_rib = inset_xy4(F_gps, LIG)
    # Parar 7.2 mm por debajo del lomo exterior en toda la zona de pozos+cunas (Z=408..452) para 0 comunicacion!
    reg_gps_under = mv(tm.copy(F_gps), 0.0, -7.2, 0.0)
    pozo_guard = box(XC - 16.0, XC + 16.0, 222.0, 260.0, 408.0, 452.0)
    tm.booleanOperation(pozo_guard, reg_gps_under, DIFF)
    tm.booleanOperation(reg_gps_rib, pozo_guard, DIFF)
    for dx_g in (-13.0, 13.0):
        xg = XC + dx_g
        rb_g = box(xg - RAJA / 2.0, xg + RAJA / 2.0, Y_TUN, 260.0, 398.0, 449.0)
        tm.booleanOperation(rb_g, semi((xg, 226.8, 449.0), (0.0, K, K)), DIFF)
        tm.booleanOperation(rb_g, tm.copy(reg_gps_rib), INTER)
        if rb_g.volume > 0.0005:
            tm.booleanOperation(cav, rb_g, UNION)

    # H3) CONDUCTO PASACABLES GPS ABIERTO AL TUNEL O32 (X=XC, Z=404.5..407.5, W=9.5 mm)
    #     100% conectado al tunel O32 en TODAS las capas (cero islas cerradas!), rampas 45 deg en +Z y -Z,
    #     y para a 1.15 mm del lomo exterior (+ marca guia exterior 0.30 mm -> membrana real 0.85 mm, 0 pinch-off!)
    Z_GPS_CAB = 406.0
    W_GC, H_GC = 9.5, 4.0
    gps_cab_45 = box(XC - W_GC / 2.0, XC + W_GC / 2.0, 231.0, 250.0, Z_GPS_CAB - 9.0, Z_GPS_CAB + 9.0)
    # Rampa 45 deg en +Z (lado cama): nace en el techo del tunel (Y=233.5, Z=413.5) y sube a 45 deg hacia el lomo en Z=407.5
    tm.booleanOperation(gps_cab_45, semi((XC, 239.5, Z_GPS_CAB + 1.8), (0.0, K, K)), DIFF)
    # Rampa 45 deg en -Z (salida arriba): se retira a 45 deg desde (Y=239.5, Z=404.2) de vuelta al tunel en Z=398.2
    tm.booleanOperation(gps_cab_45, semi((XC, 239.5, Z_GPS_CAB - 1.8), (0.0, K, -K)), DIFF)
    # Parar 1.15 mm antes del lomo exterior (membrana solida 0.85 mm tras marca exterior de 0.30 mm -> 0 pinch-off!)
    tm.booleanOperation(gps_cab_45, mv(tm.copy(F_gps), 0.0, -1.15, 0.0), INTER)
    if gps_cab_45.volume > 0.0005:
        tm.booleanOperation(cav, gps_cab_45, UNION)

    # I) RAJA DE CONTINUIDAD SIMETRICA EN PANZA (X = XC - 15.2 abre al tunel; X = XC + 15.2 simetrica espejo sin romper el tunel!)
    #    Resultado: 2 lineas 100% simetricas en la panza flanqueando la zona central, tornillo M3 en X=XC 100% limpio y wires == 1!
    X_RAJA_L = XC - 15.2
    X_RAJA_R = XC + 15.2
    raja_unica = box(X_RAJA_L - RAJA / 2.0, X_RAJA_L + RAJA / 2.0, 180.0, Y_TUN, 331.0, Z_CAMA + 1.0)
    tm.booleanOperation(cav, raja_unica, UNION)

    tm.booleanOperation(a1, cav, DIFF)

    # Linea simetrica derecha en X = XC + 15.2 (100% simetrica en toda la panza desde Z=461.5 hasta Z=334.1!):
    # - De Z=377.0 a 461.5: pliegue estructural real de 0.08 mm parando 0.95 mm antes del tunel O32 (wires == 1)
    # - De Z=334.0 a 377.0: surco exterior simetrico de 0.18 mm en la panza (deja 0.38+ mm de pared, nunca perfora el tunel motor!)
    raja_sim_r = box(X_RAJA_R - RAJA / 2.0, X_RAJA_R + RAJA / 2.0, 180.0, Y_TUN, 377.0, Z_CAMA + 1.0)
    tm.booleanOperation(raja_sim_r, cil((XC, Y_TUN, 370.0), (XC, Y_TUN, Z_CAMA + 2.0), R_TUN + 0.95), DIFF)
    if raja_sim_r.volume > 0.0002:
        tm.booleanOperation(a1, raja_sim_r, DIFF)
    F_panza_m = tm.copy(F)
    tm.booleanOperation(F_panza_m, box(X_RAJA_R - 2.0, X_RAJA_R + 2.0, 185.0, 215.0, 330.0, 380.0), INTER)
    surco_sim_r = box(X_RAJA_R - 0.12, X_RAJA_R + 0.12, 185.0, 215.0, 331.0, 377.2)
    tm.booleanOperation(surco_sim_r, mv(tm.copy(F_panza_m), 0.0, 0.18, 0.0), DIFF)
    if surco_sim_r.volume > 0.0001:
        tm.booleanOperation(a1, surco_sim_r, DIFF)

    # J) MARCAS GUIA EXTERIORES HUNDIDAS (0.35 mm) EN AMBAS CARAS DE LA RAIZ PARA TUBO O8 Y PASACABLES SERVO!
    #    Asi queda clarisimo donde cortar con cuter la membrana de 0.65 mm antes de pegar FP02!
    print("2b. Grabando marcas guia hundidas (0.35 mm) en ambas raices para tubo O8 y pasacables servo...")
    for x0_g, x1_g in ((X_RAIZ_IZQ - 0.5, X_RAIZ_IZQ + 0.35), (X_RAIZ_DER - 0.35, X_RAIZ_DER + 0.5)):
        # Marca tubo O8
        tm.booleanOperation(a1, gota_x(x0_g, x1_g, Y_T8, Z_T8, R_T8), DIFF)
        # Marca pasacables servo
        g_sv = box(x0_g, x1_g, Y_SV - r_sv, Y_SV + r_sv, Z_SV - dz_sv, Z_SV + dz_sv)
        tm.booleanOperation(g_sv, gota_x(x0_g, x1_g, Y_SV, Z_SV + dz_sv, r_sv), UNION)
        tm.booleanOperation(g_sv, gota_x(x0_g, x1_g, Y_SV, Z_SV - dz_sv, r_sv), UNION)
        tm.booleanOperation(a1, g_sv, DIFF)

    # K) 4 POZOS ROMBOIDALES M2 + CUNA 45 DEG (estrategia de las alas A02!) + MARCA GUIA PASACABLES GPS
    #    Ejes exactos de los 4 tornillos M2 del soporte GPS TPU sobre el lomo de F01:
    #    X = XC +- 13.0 (25.38 y 51.38 mm), Z_piel = 418.02 (traseros) y 442.29 (delanteros)
    print("2c. Creando 4 pozos romboidales M2 (1.45 mm x 6.0 mm + cuna 45 deg) y marca pasacables GPS...")
    TORN_D = 1.45
    TORN_HONDO = 6.0
    RAJA_CUNA = 0.08
    F_lomo = tm.copy(F)
    tm.booleanOperation(F_lomo, box(XC - 20.0, XC + 20.0, 225.0, 260.0, 400.0, 455.0), INTER)
    GPS_TORNILLOS = [
        (XC - 13.0, 418.02), (XC + 13.0, 418.02),
        (XC - 13.0, 442.29), (XC + 13.0, 442.29),
    ]
    for xg, zg in GPS_TORNILLOS:
        # Medir Y_piel exacto del lomo en (xg, zg)
        probe = tm.copy(F_lomo)
        tm.booleanOperation(probe, box(xg - 0.05, xg + 0.05, 225.0, 260.0, zg - 0.05, zg + 0.05), INTER)
        ypiel = probe.boundingBox.maxPoint.y * 10.0
        # Rombo a 45 deg en plano X-Z (puntas en +-Z para 0 voladizos al imprimir en Z!), hondo 6.0 mm en -Y
        # Recortar fondo del pozo a 45 deg desde +Z para que nazca apoyado en la cuna
        h_rombo = obox((xg, ypiel - TORN_HONDO / 2.0 + 1.5, zg), (K, 0, K), (0, 1, 0), TORN_D, TORN_HONDO + 3.0, TORN_D)
        tm.booleanOperation(h_rombo, mv(tm.copy(F_lomo), 0.0, -TORN_HONDO, 0.0), DIFF)
        tm.booleanOperation(a1, h_rombo, DIFF)
        # Cuna triangular simetrica a 45 deg en plano Y-Z (espesor RAJA_CUNA = 0.08 mm) exactamente como A02!
        # Crece progresivamente desde el lomo exterior (Y=ypiel) a 45 deg y alcanza TORN_HONDO antes de Z = zg + 1.05
        s_cuna = (TORN_HONDO + 2.5) * math.sqrt(2.0)
        w_cuna = obox((xg, ypiel + 1.3, zg), (0, K, K), (0, -K, K), s_cuna, s_cuna, RAJA_CUNA)
        tm.booleanOperation(w_cuna, box(xg - 1.0, xg + 1.0, ypiel - TORN_HONDO, ypiel + 3.0, zg - 12.0, zg + 12.0), INTER)
        tm.booleanOperation(w_cuna, mv(tm.copy(F_lomo), 0.0, -TORN_HONDO, 0.0), DIFF)
        tm.booleanOperation(a1, w_cuna, DIFF)

    # Marca guia exterior hundida 0.30 mm en el lomo para el boquete pasacables del GPS (X=XC, Z=404.0..408.0)
    marca_gc = box(XC - W_GC / 2.0, XC + W_GC / 2.0, 236.0, 250.0, Z_GPS_CAB - H_GC / 2.0, Z_GPS_CAB + H_GC / 2.0)
    tm.booleanOperation(marca_gc, mv(tm.copy(F_lomo), 0.0, -0.30, 0.0), DIFF)
    if marca_gc.volume > 0.0001:
        tm.booleanOperation(a1, marca_gc, DIFF)

    # =========================================================================
    # 3. CAJAS TRASERAS DE ALA (Z=440.0, Y=218.58, EXACTAS PARA FP02/AP01!) + MARCAS CONICAS M3
    # =========================================================================
    print("3. Creando cajas traseras de ala (Z=440.0, rampa entrada 45 deg + retirada suave 70 deg) + marcas M3...")
    yc_a1 = 218.58
    for sgn in (-1, 1):
        xr = X_RAIZ_IZQ if sgn < 0 else X_RAIZ_DER
        xf = -59.45 if sgn < 0 else (2.0 * XC - (-59.45))
        x_out = xr + sgn * 2.0
        xa, xb = min(x_out, xf), max(x_out, xf)
        wr = abs(xf - xr)
        hc = box(xa, xb, yc_a1 - 4.80, yc_a1 + 4.80, 434.7, 445.3)
        # Rampa 45 deg de entrada en el lado de la cama (Z=445.3 -> 452.6): 100% autoportante!
        r_in = obox((xr, yc_a1, 445.3), (K, 0, K), (0, 1, 0), wr * math.sqrt(2.0), 9.60, wr * math.sqrt(2.0))
        tm.booleanOperation(hc, r_in, UNION)
        # Retirada progresiva suave (72 deg, Z=434.7 -> 432.5) en el lado superior para 0 escalon y 1.6 mm hasta tubo O8!
        r_out = box(xa, xb, yc_a1 - 4.80, yc_a1 + 4.80, 432.5, 434.8)
        n_out = (0.29, 0.0, -0.957) if sgn < 0 else (-0.29, 0.0, -0.957)
        tm.booleanOperation(r_out, semi((xf, yc_a1, 434.7), n_out), DIFF)
        tm.booleanOperation(hc, r_out, UNION)
        tm.booleanOperation(hc, box(xa, xb, yc_a1 - 4.80, yc_a1 + 4.80, 432.5, 454.0), INTER)
        tm.booleanOperation(a1, hc, DIFF)

        xt = -63.70 if sgn < 0 else (2.0 * XC - (-63.70))
        tm.booleanOperation(a1, cone((xt, 210.5, 440.0), 2.0, (xt, 212.5, 440.0), 0.05), DIFF)

    # =========================================================================
    # 4. REBAJES CONICOS M3 DE BANCADA MOTOR (Z=356.0, 100% LIMPIOS) + PAREDES DE ABRAZO BANCADA
    # =========================================================================
    print("4. Creando rebajes conicos M3 (Z=356.0) y paredes de abrazo bancada (X = XC +- 21.0)...")
    tm.booleanOperation(a1, cone((XC, 238.0, 356.0), 5.4, (XC, 235.25, 356.0), 2.65), DIFF)
    tm.booleanOperation(a1, cone((XC, 196.5, 356.0), 5.4, (XC, 199.25, 356.0), 2.65), DIFF)

    # Paredes de abrazo a la bancada (X = XC +- 21.0 -> 1.45 mm de ligamento limpio junto al tunel motor, 0 islas!)
    x_l = XC - 21.0
    Hb = tm.copy(F)
    tm.booleanOperation(Hb, box(x_l - 8.0, x_l + 3.0, 150.0, 300.0, 325.0, 372.0), INTER)
    Hb_up = mv(tm.copy(Hb), 0.0, LIG, 0.0)
    s_abrazo = box(x_l - RAJA / 2.0, x_l + RAJA / 2.0, 150.0, 300.0, 331.0, 366.0)
    tm.booleanOperation(s_abrazo, tm.copy(Hb), INTER)
    tm.booleanOperation(s_abrazo, Hb_up, INTER)
    # Rampa 45 deg de nacimiento desde el extrados (Y=235 en Z=366 hacia abajo al avanzar hacia Z=331): 0 voladizo!
    tm.booleanOperation(s_abrazo, semi((x_l, 234.5, 366.0), (0.0, -K, K)), DIFF)
    if s_abrazo.volume > 0.0005:
        tm.booleanOperation(a1, tm.copy(s_abrazo), DIFF)
        tm.booleanOperation(a1, mirror_x(s_abrazo), DIFF)

    # =========================================================================
    # 5. COSTILLADO CRUZADO +-45 DEG COMPLETO PARED-A-PARED EN TOCONES TRASEROS (Z = 335 .. 399.5 mm)!
    # =========================================================================
    print("5. Generando costillado cruzado +-45 deg pared-a-pared en tocones traseros (Z=335..399.5)...")
    f_tras = tm.copy(F)
    tm.booleanOperation(f_tras, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, 330.0, 403.0), INTER)
    techo_tras = mv(tm.copy(f_tras), 0.0, -LIG, 0.0)
    techo_tras = b_op(techo_tras, mv(tm.copy(f_tras), +LIG * K, -LIG * K, 0.0), INTER)
    techo_tras = b_op(techo_tras, mv(tm.copy(f_tras), -LIG * K, -LIG * K, 0.0), INTER)

    # Region izquierda: X = [X_RAIZ_IZQ + 1.2 .. XC - 22.4] uniforme en todo el tramo trasero Z=335..399.5
    # (asi no hay ningun escalon lateral en Z=368 al pasar junto a la bancada, y deja 2.4 mm limpios junto al tunel motor y 6 mm junto al O32!)
    reg_tras_izq = box(X_RAIZ_IZQ + 1.2, XC - 22.4, 180.0, 260.0, 335.0, 399.5)
    tm.booleanOperation(reg_tras_izq, techo_tras, INTER)
    # Rampa 45 deg delantera desde el intrados real (Y=202 en Z=399.5) -> cada costilla trasera nace desde la piel con 0 voladizo!
    tm.booleanOperation(reg_tras_izq, semi((XC - 40.0, 202.0, 399.5), (0.0, K, K)), DIFF)

    n_tras = 0
    u_tras_izq = None
    for nrm in ((K, 0.0, K), (K, 0.0, -K)):
        for kk in range(-10, 11):
            off = 15.0 * kk
            p0 = (XC - 45.0 + nrm[0] * off, 218.0, 368.0 + nrm[2] * off)
            s = obox(p0, nrm, (0, 1, 0), RAJA, 80.0, 260.0)
            tm.booleanOperation(s, tm.copy(reg_tras_izq), INTER)
            if s.volume > 0.0005:
                if u_tras_izq is None: u_tras_izq = s
                else: tm.booleanOperation(u_tras_izq, s, UNION)
                n_tras += 2
    if u_tras_izq is not None:
        tm.booleanOperation(a1, u_tras_izq, DIFF)
        tm.booleanOperation(a1, mirror_x(u_tras_izq), DIFF)

    tm.booleanOperation(a1, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, Z_COLA, Z_CAMA), INTER)
    print(f"   F01 Anillo 1 v2 generado: vol={a1.volume:.2f} cm3, caras={a1.faces.count}, lumps={a1.lumps.count}")

    # =========================================================================
    # 6. AUDITORIA DE COLISIONES + ACTUALIZACION F01 EN FUSION 360 + EXPORT STL
    # =========================================================================
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_fus_lw = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_fus_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    b_f05 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F05.')][0].component.bRepBodies.item(0))
    b_fp01 = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP01.')][0].component.bRepBodies.item(0))
    b_fp02_l = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP02.')][0].component.bRepBodies.item(0))
    b_fp02_r = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP02.')][0].component.bRepBodies.item(1))
    b_fp05 = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP05.')][0].component.bRepBodies.item(0))

    # Verificar especificamente que el enrase integrado (sin FP03) tiene 0 colision con F02!
    b_f02 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F02.')][0].component.bRepBodies.item(0))
    log_lines = [
        f"F01 v2 vol={a1.volume:.2f} cm3, caras={a1.faces.count}, lumps={a1.lumps.count}",
        f"  COLISION Enrase F01 vs F02 (zona bahia): {inter_vol(enrase_tapa, b_f02):.6f} cm3",
        f"  COLISION F01 vs F05 (Tapa bahia):        {inter_vol(a1, b_f05):.6f} cm3",
        f"  COLISION F01 vs FP01 (Bancada Z>334):    {inter_vol(a1, b_op(b_fp01, box(0, 80, 190, 245, 334.2, 370.0), INTER)):.6f} cm3",
        f"  COLISION F01 vs FP02_izq (Cajetin):      {inter_vol(a1, b_fp02_l):.6f} cm3",
        f"  COLISION F01 vs FP02_der (Cajetin):      {inter_vol(a1, b_fp02_r):.6f} cm3",
        f"  COLISION F01 vs FP05 (Lengueta):         {inter_vol(a1, b_fp05):.6f} cm3",
    ]
    for ln in log_lines: print(ln)
    with open(r"C:\Users\felip\Documents\Blue Bullet\receta\audit_f01.txt", "w", encoding="utf-8") as fa:
        fa.write("\n".join(log_lines) + "\n")

    for c in list(occ_fus_lw.childOccurrences):
        if c.component.name.startswith('F01.'): c.deleteMe()
    nc = occ_fus_lw.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'F01. Fuselaje Anillo 1 - Cola (LW-PLA costillado)'
    bf = nc.component.features.baseFeatures.add(); bf.startEdit()
    nb = nc.component.bRepBodies.add(tm.copy(a1), bf); nb.name = 'F01 Anillo 1 Costillado LW-PLA'; bf.finishEdit()

    bc = tm.copy(a1)
    mr = adsk.core.Matrix3D.create()
    mr.setWithArray([1, 0, 0, 0,  0, -1, 0, 0,  0, 0, -1, 0,  0, 0, 0, 1])
    tm.transform(bc, mr)
    bb = bc.boundingBox
    mt = adsk.core.Matrix3D.create()
    mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
    tm.transform(bc, mt)
    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_F01'
    bf2 = to.component.features.baseFeatures.add(); bf2.startEdit()
    to.component.bRepBodies.add(bc, bf2); bf2.finishEdit()
    fp_stl = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01A. Estructura Fuselaje (LW-PLA)\F01. Fuselaje Anillo 1 - Cola (LW-PLA costillado).stl"
    opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fp_stl)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    to.deleteMe()
    print(f"   STL F01 v2 OK ({os.path.getsize(fp_stl)/1024:.1f} KB)")

if __name__ == '__main__':
    run(None)
