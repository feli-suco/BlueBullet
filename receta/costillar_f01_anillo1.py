import adsk.core, adsk.fusion, os, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 2.0 * XC - X_RAIZ_IZQ   # 143.51
    C1 = 456.0                           # fondo de la zona hembra de 5.5 mm para camisa FP19
    Z_CAMA = 461.50                      # cara delantera plana en cama Z_stl=0, 100% a ras con F02 y F05!
    Z_COLA = 334.60                      # corte limpio a ras de la brida de FP01
    RAJA = 0.08
    RAJA_TOP = 0.06                      # raja de continuidad superior (X=XC-10.0) dentro del hueco abierto de FP19 (panza 100% limpia!)
    LIG_T = 0.79                         # ligamento isotropico piel exterior curva -> +0.11 mm soldadura real en 0.45 mm
    LIG_FP19 = 2.25                      # en Z=456..461.5 deja 2.25 - 0.45 = 1.80 mm -> 0.20 mm holgura real interior frente a FP19 (1.60 mm)!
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

    print("1. Cargando maestro de fuselaje (F01 liso a ras hasta Z=461.5 con hembra para camisa FP19)...")
    occ_m = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_orig = occ_m.component.bRepBodies.itemByName('Fuselaje v3 macizo')
    F = tm.copy(F_orig)
    tm.booleanOperation(F, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, 325.0, Z_CAMA + 3.0), INTER)

    a1 = tm.copy(F)
    tm.booleanOperation(a1, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, Z_COLA, Z_CAMA), INTER)

    # =========================================================================
    # 2. CAVIDAD CENTRAL UNIFICADA CON TUNELES GUIA CERRADOS O8 Y SERVO 100% RESTAURADOS!
    # =========================================================================
    print("2. Construyendo cavidad central (tunel O32 + motor + nicho FP05 + tubo O8 cerrado + pasacables servo cerrado)...")
    Y_TUN = 217.6
    R_TUN = 16.0

    # A) Gran tunel circular central O32 mm (Z = 365.5 .. 462.0)
    cav = cil((XC, Y_TUN, 365.5), (XC, Y_TUN, Z_CAMA + 1.0), R_TUN)

    # B) Tunel bancada motor (Z = 331.0 .. 366.0) + transicion progresiva <= 36 deg (Z = 366.0 .. 377.0)
    z0_m, dz_m = 334.1, 0.2
    s_cola = tm.copy(F)
    tm.booleanOperation(s_cola, box(XC - 20.1, XC + 20.1, 150.0, 300.0, z0_m, z0_m + dz_m), INTER)
    scale_z = (378.0 - 331.0) / dz_m
    tz = (331.0 / 10.0) - (z0_m / 10.0) * scale_z
    mat_sc = adsk.core.Matrix3D.create()
    mat_sc.setWithArray([1,0,0,0, 0,1,0,0, 0,0,scale_z,tz, 0,0,0,1])
    tm.transform(s_cola, mat_sc)
    tunel_motor_ext = inset_xy8(s_cola, 0.56)

    N_TR = 28
    for i in range(N_TR):
        t_frac = (i + 0.5) / float(N_TR)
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

    # C) Hueco hembra para lengueta trasera de tapa FP05 (Z = 446.6 .. 462.0, X = XC +- 10.5, Y = 228.0 .. 238.0)
    h_tapa = box(XC - 10.5, XC + 10.5, 228.0, 238.0, 440.5, Z_CAMA + 1.0)
    tm.booleanOperation(h_tapa, semi((XC, 238.0, 451.0), (0.0, K, -K)), DIFF)
    tm.booleanOperation(cav, h_tapa, UNION)

    # D) TUNEL GUIA CERRADO CONTINUO TUBO CARBONO O8 (Y = 217.89, Z = 425.0, R = 4.18) DE LADO A LADO!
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
    c_t8_l = semi((-58.3, Y_T8, 434.2), (-K, 0.0, K))
    tm.booleanOperation(tubo8_full, c_t8_l, DIFF)
    tm.booleanOperation(tubo8_full, mirror_x(c_t8_l), DIFF)
    tm.booleanOperation(cav, tubo8_full, UNION)

    # E) TUNEL GUIA CERRADO CONTINUO PASACABLES SERVO (Y = 217.24, Z = 406.61, 9.8 x 4.4 mm) DE LADO A LADO!
    Y_SV, Z_SV, W_SV, H_SV = 217.24, 406.61, 9.8, 4.4
    r_sv = H_SV / 2.0
    dz_sv = (W_SV - H_SV) / 2.0
    sv_full = box(X_T8_L, X_T8_R, Y_SV - r_sv, Y_SV + r_sv, Z_SV - dz_sv, Z_SV + dz_sv)
    tm.booleanOperation(sv_full, gota_x(X_T8_L, X_T8_R, Y_SV, Z_SV + dz_sv, r_sv), UNION)
    tm.booleanOperation(sv_full, gota_x(X_T8_L, X_T8_R, Y_SV, Z_SV - dz_sv, r_sv), UNION)
    tm.booleanOperation(cav, sv_full, UNION)

    # F) Alma longitudinal continua en Y = 217.6 (0.08 mm) desde Z = 461.5 hasta Z = 402.5
    #    En Z >= 434.2 para en X = -58.3 / +135.1 (8.5 mm dentro de las puntas -> 6.9 mm libre de FP19!)
    alma_long = box(X_T8_L, X_T8_R, Y_TUN - RAJA / 2.0, Y_TUN + RAJA / 2.0, 402.5, Z_CAMA + 1.0)
    prot_caja_l = box(-75.0, -58.3, 210.0, 225.0, 434.2, Z_CAMA + 2.0)
    rampa_caja_l = box(-75.0, -58.3, 210.0, 225.0, 425.0, 434.5)
    tm.booleanOperation(rampa_caja_l, semi((-58.3, Y_TUN, 434.2), (K, 0.0, -K)), DIFF)
    tm.booleanOperation(prot_caja_l, rampa_caja_l, UNION)
    tm.booleanOperation(alma_long, prot_caja_l, DIFF)
    tm.booleanOperation(alma_long, mirror_x(prot_caja_l), DIFF)
    tm.booleanOperation(cav, alma_long, UNION)

    # G) ALMAS LONGITUDINALES 7+7 (Z = 405.5 .. 461.5) CON RETRANQUEO LIMPIO A LIG_FP19 = 2.25 mm EN Z = 456..461.5!
    #    - En Z = 404.0 .. 454.4: LIG_T = 0.79 mm (soldadura piel a piel)
    #    - En Z = 454.4 .. 456.0: rampa suave 42 deg en 6 escalones de 0.79 -> 2.25 mm (0 voladizos!)
    #    - En Z = 456.0 .. 461.5: LIG_FP19 = 2.25 mm (deja 0.20 mm de holgura real interior frente a FP19!)
    #    - En el techo superior (X=[0.60, 76.16], Y>=236.0, donde FP19 esta abierta!): LIG_T = 0.79 mm desde Capa 1!
    def band_inset(src, x0, x1, y0, y1, za, zb, ins, fast4=False):
        b = tm.copy(src)
        tm.booleanOperation(b, box(x0, x1, y0, y1, za - 0.3, zb + 0.3), INTER)
        b = inset_xy4(b, ins) if fast4 else inset_xy8(b, ins)
        tm.booleanOperation(b, box(x0, x1, y0, y1, za, zb), INTER)
        return b

    z_r_fp19 = C1 - 1.60   # 454.40 mm (1.60 mm de rampa para 1.46 mm de retranqueo -> 42.4 deg!)
    reg_almas = band_inset(F, X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, 404.0, z_r_fp19 + 0.05, LIG_T)
    N_RF = 6
    for i in range(N_RF):
        za = z_r_fp19 + (C1 - z_r_fp19) * i / float(N_RF) - 0.02
        zb = z_r_fp19 + (C1 - z_r_fp19) * (i + 1) / float(N_RF) + 0.03
        ins = LIG_T + (LIG_FP19 - LIG_T) * (i + 0.5) / float(N_RF)
        tm.booleanOperation(reg_almas, band_inset(F, X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, za, zb, ins, fast4=True), UNION)
    tm.booleanOperation(reg_almas, band_inset(F, X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, C1 - 0.03, Z_CAMA + 1.0, LIG_FP19), UNION)

    # Techo superior sobre nicho FP05 (zona abierta de FP19): LIG_T normal desde Capa 1!
    reg_top_fp05 = band_inset(F, 0.0, 77.0, 232.0, 260.0, z_r_fp19 - 0.05, Z_CAMA + 1.0, LIG_T)
    tm.booleanOperation(reg_top_fp05, box(0.60 + LIG_T, 76.16 - LIG_T, 236.0, 260.0, z_r_fp19 - 0.05, Z_CAMA + 1.0), INTER)
    tm.booleanOperation(reg_almas, reg_top_fp05, UNION)

    DX_STATIONS = (24.0, 35.5, 47.0, 58.5, 70.0, 81.5, 93.0)
    n_almas = 0
    for sgn in (-1, 1):
        for dx in DX_STATIONS:
            xl = XC + sgn * dx
            if xl < -57.5 or xl > 134.3:
                continue
            al = box(xl - RAJA / 2.0, xl + RAJA / 2.0, 180.0, 260.0, 405.5, Z_CAMA + 1.0)
            tm.booleanOperation(al, semi((xl, Y_SV, 405.5), (0.0,  K, -K)), DIFF)
            tm.booleanOperation(al, semi((xl, Y_SV, 405.5), (0.0, -K, -K)), DIFF)
            tm.booleanOperation(al, tm.copy(reg_almas), INTER)
            if al.volume > 0.0005:
                tm.booleanOperation(cav, al, UNION)
                n_almas += 1

    # H) Costillas verticales arriba (5 sobre nicho FP05 desde Capa 1!) y abajo (3 en panza, retranqueadas 2.25 mm en Z>=456!)
    reg_rad_tun = tm.copy(reg_almas)
    tm.booleanOperation(reg_rad_tun, box(XC - 16.0, XC + 16.0, 180.0, 260.0, 404.0, Z_CAMA + 1.0), INTER)
    tm.booleanOperation(reg_rad_tun, band_inset(F, XC - 20.0, XC + 20.0, 180.0, 260.0, 366.5, 404.2, LIG_T), UNION)

    F_gc_sl = tm.copy(F)
    tm.booleanOperation(F_gc_sl, box(XC - 8.0, XC + 8.0, 230.0, 260.0, 401.0, 411.0), INTER)
    gc_guard = box(XC - 5.2, XC + 5.2, 230.0, 260.0, 403.4, 408.6)
    tm.booleanOperation(gc_guard, mv(tm.copy(F_gc_sl), 0.0, -1.15, 0.0), DIFF)

    for dx_r in (-7.6, 0.0, 7.6):
        xr_c = XC + dx_r
        dy_tun = math.sqrt(R_TUN * R_TUN - dx_r * dx_r)
        y_tun_top = Y_TUN + dy_tun
        y_tun_bot = Y_TUN - dy_tun
        rb_ab = box(xr_c - RAJA / 2.0, xr_c + RAJA / 2.0, 180.0, Y_TUN, 376.5, Z_CAMA + 1.0)
        tm.booleanOperation(rb_ab, semi((xr_c, y_tun_bot + 0.5, 376.5), (0.0, -K, -K)), DIFF)
        tm.booleanOperation(rb_ab, tm.copy(reg_rad_tun), INTER)
        if rb_ab.volume > 0.0005:
            tm.booleanOperation(cav, rb_ab, UNION)
        rb_ar = box(xr_c - RAJA / 2.0, xr_c + RAJA / 2.0, Y_TUN, 260.0, 376.5, Z_CAMA + 1.0)
        tm.booleanOperation(rb_ar, semi((xr_c, y_tun_top - 0.5, 376.5), (0.0, K, -K)), DIFF)
        tm.booleanOperation(rb_ar, tm.copy(reg_rad_tun), INTER)
        if abs(dx_r) < 1.0:
            tm.booleanOperation(rb_ar, tm.copy(gc_guard), DIFF)
        if rb_ar.volume > 0.0005:
            tm.booleanOperation(cav, rb_ar, UNION)

    # 2 costillas intermedias sobre nicho FP05 (X = XC +- 3.8, Z = 461.5 -> 438.0)
    for dx_n in (-3.8, 3.8):
        xn = XC + dx_n
        y_tun_n = Y_TUN + math.sqrt(R_TUN * R_TUN - dx_n * dx_n)
        rb_n = box(xn - RAJA / 2.0, xn + RAJA / 2.0, Y_TUN, 260.0, 438.0, Z_CAMA + 1.0)
        tm.booleanOperation(rb_n, semi((xn, y_tun_n - 0.5, 438.0), (0.0, K, -K)), DIFF)
        tm.booleanOperation(rb_n, tm.copy(reg_rad_tun), INTER)
        if rb_n.volume > 0.0005:
            tm.booleanOperation(cav, rb_n, UNION)

    # H2) 2 COSTILLAS GPS (X = XC +- 13.0) + CONDUCTO PASACABLES GPS (Z = 406.0)
    print("2a. Anadiendo 2 costillas GPS (X=XC+-13.0) y conducto pasacables GPS...")
    F_gps = tm.copy(F)
    tm.booleanOperation(F_gps, box(XC - 16.0, XC + 16.0, 222.0, 260.0, 395.0, 452.0), INTER)
    reg_gps_rib = inset_xy8(F_gps, LIG_T)
    reg_gps_under = mv(tm.copy(F_gps), 0.0, -7.2, 0.0)
    pozo_guard = box(XC - 16.0, XC + 16.0, 222.0, 260.0, 395.0, 452.0)
    tm.booleanOperation(pozo_guard, reg_gps_under, DIFF)
    tm.booleanOperation(reg_gps_rib, pozo_guard, DIFF)
    y_tun_g = Y_TUN + math.sqrt(R_TUN * R_TUN - 13.0 * 13.0)
    for dx_g in (-13.0, 13.0):
        xg = XC + dx_g
        rb_g = box(xg - RAJA / 2.0, xg + RAJA / 2.0, Y_TUN, 260.0, 398.0, 449.0)
        tm.booleanOperation(rb_g, semi((xg, y_tun_g - 0.5, 449.0), (0.0, K,  K)), DIFF)
        tm.booleanOperation(rb_g, semi((xg, y_tun_g - 0.5, 398.0), (0.0, K, -K)), DIFF)
        tm.booleanOperation(rb_g, tm.copy(reg_gps_rib), INTER)
        if rb_g.volume > 0.0005:
            tm.booleanOperation(cav, rb_g, UNION)

    Z_GPS_CAB = 406.0
    W_GC, H_GC = 9.5, 4.0
    gps_cab_45 = box(XC - W_GC / 2.0, XC + W_GC / 2.0, 231.0, 250.0, Z_GPS_CAB - 9.0, Z_GPS_CAB + 9.0)
    tm.booleanOperation(gps_cab_45, semi((XC, 239.5, Z_GPS_CAB + 1.8), (0.0, K, K)), DIFF)
    tm.booleanOperation(gps_cab_45, semi((XC, 239.5, Z_GPS_CAB - 1.8), (0.0, K, -K)), DIFF)
    tm.booleanOperation(gps_cab_45, mv(tm.copy(F_gps), 0.0, -1.15, 0.0), INTER)
    if gps_cab_45.volume > 0.0005:
        tm.booleanOperation(cav, gps_cab_45, UNION)

    # I) RAJA DE CONTINUIDAD SUPERIOR EN X = XC - 10.0 (28.38 mm, dentro de la zona abierta de FP19!):
    #    Deja la panza 100% libre para que FP19 deslice 5.5 mm dentro de F01 sin tocar ninguna costura!
    X_RAJA_TOP = XC - 10.0
    raja_top = box(X_RAJA_TOP - RAJA_TOP / 2.0, X_RAJA_TOP + RAJA_TOP / 2.0, Y_TUN, 260.0, 331.0, Z_CAMA + 1.0)
    tm.booleanOperation(cav, raja_top, UNION)

    tm.booleanOperation(a1, cav, DIFF)

    # J) MARCAS GUIA EXTERIORES HUNDIDAS (0.35 mm) EN AMBAS RAICES PARA TUBO O8 Y PASACABLES SERVO
    print("2b. Grabando marcas guia hundidas (0.35 mm) en ambas raices para tubo O8 y pasacables servo...")
    for x0_g, x1_g in ((X_RAIZ_IZQ - 0.5, X_RAIZ_IZQ + 0.35), (X_RAIZ_DER - 0.35, X_RAIZ_DER + 0.5)):
        tm.booleanOperation(a1, gota_x(x0_g, x1_g, Y_T8, Z_T8, R_T8), DIFF)
        g_sv = box(x0_g, x1_g, Y_SV - r_sv, Y_SV + r_sv, Z_SV - dz_sv, Z_SV + dz_sv)
        tm.booleanOperation(g_sv, gota_x(x0_g, x1_g, Y_SV, Z_SV + dz_sv, r_sv), UNION)
        tm.booleanOperation(g_sv, gota_x(x0_g, x1_g, Y_SV, Z_SV - dz_sv, r_sv), UNION)
        tm.booleanOperation(a1, g_sv, DIFF)

    # K) 4 POZOS ROMBOIDALES M2 + CUNA 45 DEG + MARCA GUIA PASACABLES GPS
    print("2c. Creando 4 pozos romboidales M2 (1.45 mm x 6.0 mm + cuna 45 deg) y marca pasacables GPS...")
    TORN_D, TORN_HONDO, RAJA_CUNA = 1.45, 6.0, 0.08
    F_lomo = tm.copy(F)
    tm.booleanOperation(F_lomo, box(XC - 20.0, XC + 20.0, 225.0, 260.0, 400.0, 455.0), INTER)
    for xg, zg in [(XC - 13.0, 418.02), (XC + 13.0, 418.02), (XC - 13.0, 442.29), (XC + 13.0, 442.29)]:
        probe = tm.copy(F_lomo)
        tm.booleanOperation(probe, box(xg - 0.05, xg + 0.05, 225.0, 260.0, zg - 0.05, zg + 0.05), INTER)
        ypiel = probe.boundingBox.maxPoint.y * 10.0
        h_rombo = obox((xg, ypiel - TORN_HONDO / 2.0 + 1.5, zg), (K, 0, K), (0, 1, 0), TORN_D, TORN_HONDO + 3.0, TORN_D)
        tm.booleanOperation(h_rombo, mv(tm.copy(F_lomo), 0.0, -TORN_HONDO, 0.0), DIFF)
        tm.booleanOperation(a1, h_rombo, DIFF)
        s_cuna = (TORN_HONDO + 2.5) * math.sqrt(2.0)
        w_cuna = obox((xg, ypiel + 1.3, zg), (0, K, K), (0, -K, K), s_cuna, s_cuna, RAJA_CUNA)
        tm.booleanOperation(w_cuna, box(xg - 1.0, xg + 1.0, ypiel - TORN_HONDO, ypiel + 3.0, zg - 12.0, zg + 12.0), INTER)
        tm.booleanOperation(w_cuna, mv(tm.copy(F_lomo), 0.0, -TORN_HONDO, 0.0), DIFF)
        tm.booleanOperation(a1, w_cuna, DIFF)

    marca_gc = box(XC - W_GC / 2.0, XC + W_GC / 2.0, 236.0, 250.0, Z_GPS_CAB - H_GC / 2.0, Z_GPS_CAB + H_GC / 2.0)
    tm.booleanOperation(marca_gc, mv(tm.copy(F_lomo), 0.0, -0.30, 0.0), DIFF)
    if marca_gc.volume > 0.0001:
        tm.booleanOperation(a1, marca_gc, DIFF)

    # =========================================================================
    # 3. CAJAS TRASERAS DE ALA (Z=440.0, Y=218.58, EXACTAS PARA FP02/AP01!) + MARCAS CONICAS M3
    # =========================================================================
    print("3. Creando cajas traseras de ala (Z=440.0) + marcas M3...")
    yc_a1 = 218.58
    for sgn in (-1, 1):
        xr = X_RAIZ_IZQ if sgn < 0 else X_RAIZ_DER
        xf = -59.45 if sgn < 0 else (2.0 * XC - (-59.45))
        x_out = xr + sgn * 2.0
        xa, xb = min(x_out, xf), max(x_out, xf)
        wr = abs(xf - xr)
        hc = box(xa, xb, yc_a1 - 4.80, yc_a1 + 4.80, 434.7, 445.3)
        r_in = obox((xr, yc_a1, 445.3), (K, 0, K), (0, 1, 0), wr * math.sqrt(2.0), 9.60, wr * math.sqrt(2.0))
        tm.booleanOperation(hc, r_in, UNION)
        r_out = box(xa, xb, yc_a1 - 4.80, yc_a1 + 4.80, 432.5, 434.8)
        n_out = (0.29, 0.0, -0.957) if sgn < 0 else (-0.29, 0.0, -0.957)
        tm.booleanOperation(r_out, semi((xf, yc_a1, 434.7), n_out), DIFF)
        tm.booleanOperation(hc, r_out, UNION)
        tm.booleanOperation(hc, box(xa, xb, yc_a1 - 4.80, yc_a1 + 4.80, 432.5, 454.0), INTER)
        tm.booleanOperation(a1, hc, DIFF)

        xt = -63.70 if sgn < 0 else (2.0 * XC - (-63.70))
        tm.booleanOperation(a1, cone((xt, 210.5, 440.0), 2.0, (xt, 212.5, 440.0), 0.05), DIFF)

    # =========================================================================
    # 4. REBAJES CONICOS M3 DE BANCADA MOTOR (Z=356.0) + PAREDES DE ABRAZO BANCADA (X = XC +- 21.0)
    # =========================================================================
    print("4. Creando rebajes conicos M3 (Z=356.0) y paredes de abrazo bancada (X = XC +- 21.0)...")
    tm.booleanOperation(a1, cone((XC, 238.0, 356.0), 5.4, (XC, 235.25, 356.0), 2.65), DIFF)
    tm.booleanOperation(a1, cone((XC, 196.5, 356.0), 5.4, (XC, 199.25, 356.0), 2.65), DIFF)

    x_l = XC - 21.0
    Hb = tm.copy(F)
    tm.booleanOperation(Hb, box(x_l - 8.0, x_l + 3.0, 150.0, 300.0, 325.0, 372.0), INTER)
    Hb_up = mv(tm.copy(Hb), 0.0, LIG_T, 0.0)
    s_abrazo = box(x_l - RAJA / 2.0, x_l + RAJA / 2.0, 150.0, 300.0, 331.0, 366.0)
    tm.booleanOperation(s_abrazo, tm.copy(Hb), INTER)
    tm.booleanOperation(s_abrazo, Hb_up, INTER)
    tm.booleanOperation(s_abrazo, semi((x_l, 234.5, 366.0), (0.0, -K, K)), DIFF)
    if s_abrazo.volume > 0.0005:
        tm.booleanOperation(a1, tm.copy(s_abrazo), DIFF)
        tm.booleanOperation(a1, mirror_x(s_abrazo), DIFF)

    # =========================================================================
    # 5. COSTILLADO LONGITUDINAL COMPLETO PIEL-A-PIEL EN TOCONES TRASEROS (Z = 335 .. 401.5 mm)
    # =========================================================================
    print("5. Generando 7+7 costillas longitudinales completas en tocones traseros (Z=335..401.5)...")
    f_tras = tm.copy(F)
    tm.booleanOperation(f_tras, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, 330.0, 405.0), INTER)
    f_tras_bot = tm.copy(f_tras)
    for dy in (-4.0, -10.0):
        tm.booleanOperation(f_tras_bot, mv(tm.copy(f_tras), 0.0, dy, 0.0), UNION)
    techo_tras = mv(tm.copy(f_tras_bot), 0.0, -LIG_T, 0.0)
    for dx_s, dy_s, dz_s in (
        ( LIG_T,       0.0,        0.0),
        (-LIG_T,       0.0,        0.0),
        ( LIG_T * K,  -LIG_T * K,  0.0),
        (-LIG_T * K,  -LIG_T * K,  0.0),
        ( 0.0,         0.0,        LIG_T),
        ( 0.0,        -LIG_T * K,  LIG_T * K),
        ( LIG_T * K,   0.0,        LIG_T * K),
        (-LIG_T * K,   0.0,        LIG_T * K),
    ):
        techo_tras = b_op(techo_tras, mv(tm.copy(f_tras_bot), dx_s, dy_s, dz_s), INTER)

    reg_tras_izq = box(X_RAIZ_IZQ + 1.2, XC - 22.8, 180.0, 260.0, 335.0, 401.5)
    tm.booleanOperation(reg_tras_izq, techo_tras, INTER)

    n_tras = 0
    u_tras_izq = None
    for dx in DX_STATIONS:
        xl = XC - dx
        if xl < X_RAIZ_IZQ + 2.0:
            continue
        pr_t = tm.copy(f_tras)
        tm.booleanOperation(pr_t, box(xl - 0.1, xl + 0.1, 180.0, 230.0, 401.2, 401.8), INTER)
        if pr_t.volume <= 0.0:
            continue
        y_int = pr_t.boundingBox.minPoint.y * 10.0
        s = box(xl - RAJA / 2.0, xl + RAJA / 2.0, 180.0, 260.0, 335.0, 401.5)
        tm.booleanOperation(s, semi((xl, y_int - 0.3, 401.5), (0.0, K, K)), DIFF)
        tm.booleanOperation(s, tm.copy(reg_tras_izq), INTER)
        if s.volume > 0.0005:
            if u_tras_izq is None: u_tras_izq = s
            else: tm.booleanOperation(u_tras_izq, s, UNION)
            n_tras += 2
    if u_tras_izq is not None:
        tm.booleanOperation(a1, u_tras_izq, DIFF)
        tm.booleanOperation(a1, mirror_x(u_tras_izq), DIFF)
    print(f"   Costillas longitudinales traseras creadas: {n_tras} (7+7 estaciones alineadas)")

    tm.booleanOperation(a1, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, Z_COLA, Z_CAMA), INTER)
    print(f"   F01 Anillo 1 v5 generado: vol={a1.volume:.2f} cm3, caras={a1.faces.count}, lumps={a1.lumps.count}")
    if a1.lumps.count != 1:
        raise AssertionError(f"ERROR F01 lumps={a1.lumps.count}")

    # =========================================================================
    # 6. AUDITORIA COMPLETA DE COLISIONES (INCLUIDA FP19 REAL!) + EXPORT STL
    # =========================================================================
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_fus_lw = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_fus_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    b_f02 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F02.')][0].component.bRepBodies.item(0))
    b_f05 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F05.')][0].component.bRepBodies.item(0))
    b_fp01 = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP01.')][0].component.bRepBodies.item(0))
    b_fp02_l = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP02.')][0].component.bRepBodies.item(0))
    b_fp02_r = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP02.')][0].component.bRepBodies.item(1))
    b_fp05 = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP05.')][0].component.bRepBodies.item(0))
    b_fp19 = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP19.')][0].component.bRepBodies.item(0))

    # Verificar que FP19 (Z=456..461.45) NO toca ni la piel 0.45 mm de F01 ni las costillas/cavidad interna de F01!
    fp19_f1 = b_op(b_fp19, box(-100, 180, 150, 270, 456.0, 461.45), INTER)
    f01_cav_f1 = b_op(cav, box(-100, 180, 150, 270, 455.9, 461.55), INTER)
    f01_shell_out = b_op(F, box(-100, 180, 150, 270, 455.9, 461.55), INTER)
    f01_wall_045 = b_op(f01_shell_out, inset_xy8(f01_shell_out, 0.45), DIFF)

    log_lines = [
        f"F01 v5 (tuneles cerrados O8+servo + hembra FP19) vol={a1.volume:.2f} cm3, caras={a1.faces.count}, lumps={a1.lumps.count}",
        f"  COLISION F01 vs F02 (costura Z=461.5):    {inter_vol(a1, b_f02):.6f} cm3",
        f"  COLISION FP19 vs F01 pared 0.45 mm:       {inter_vol(fp19_f1, f01_wall_045):.6f} cm3",
        f"  COLISION FP19 vs F01 cav/costillas/alma:  {inter_vol(fp19_f1, f01_cav_f1):.6f} cm3",
        f"  COLISION F01 vs F05 (Tapa bahia):         {inter_vol(a1, b_f05):.6f} cm3",
        f"  COLISION F01 vs FP01 (Bancada Z>334):     {inter_vol(a1, b_op(b_fp01, box(0, 80, 190, 245, 334.2, 370.0), INTER)):.6f} cm3",
        f"  COLISION F01 vs FP02_izq (Cajetin):       {inter_vol(a1, b_fp02_l):.6f} cm3",
        f"  COLISION F01 vs FP02_der (Cajetin):       {inter_vol(a1, b_fp02_r):.6f} cm3",
        f"  COLISION F01 vs FP05 (Lengueta):          {inter_vol(a1, b_fp05):.6f} cm3",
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
    print(f"   STL F01 v5 OK ({os.path.getsize(fp_stl)/1024:.1f} KB)")

if __name__ == '__main__':
    run(None)
