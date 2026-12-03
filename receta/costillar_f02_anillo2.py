import adsk.core, adsk.fusion, os, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 2.0 * XC - X_RAIZ_IZQ   # 143.51
    c1 = 461.50                           # cara trasera plana 100% a ras con F01 (Z=461.50) y F05 (Z=461.80)
    c_hembra = 467.50                     # 6.0 mm de camisa hembra trasera limpia para la camisa machihembrada FP19 (Z=461.5..467.0)
    c2 = 555.0
    c2_macho = 560.5                      # 5.5 mm de cuello macho delantero (plano en cama Z_stl = 0)
    z_ramp_start = c2 - 1.20              # rampa suave delantera de 1.20 mm por Loft (0.60 mm en 1.20 mm -> 26.6 deg, 0 voladizos!)
    MACHO_IN = 0.60
    RAJA = 0.08
    LIG = 0.76                            # panza -> +0.14 mm soldadura real en pared 0.45 mm
    LIG_T = 0.79                          # piel exterior curva mejillas -> +0.11 mm soldadura real en 0.45 mm (+0.05 mm en 0.42 mm)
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
        if d <= 1e-6: return tm.copy(b)
        r = tm.copy(b); k = d * 0.7071
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (k, k), (-k, k), (k, -k), (-k, -k)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r
    def inset_x(b, d):
        if d <= 1e-6: return tm.copy(b)
        r = tm.copy(b)
        r = b_op(r, mv(tm.copy(b), d, 0, 0), INTER)
        r = b_op(r, mv(tm.copy(b), -d, 0, 0), INTER)
        return r
    def extrude_y_slice(F, y_pos, x0, x1, z0, z1, dy_box=120.0):
        c = tm.copy(F)
        tm.booleanOperation(c, box(x0, x1, y_pos - 0.25, y_pos + 0.25, z0, z1), INTER)
        m = adsk.core.Matrix3D.create()
        scale_y = dy_box / 0.5
        tz = (y_pos / 10.0) - (y_pos / 10.0) * scale_y
        m.setWithArray([1.0, 0.0, 0.0, 0.0,
                        0.0, scale_y, 0.0, tz,
                        0.0, 0.0, 1.0, 0.0,
                        0.0, 0.0, 0.0, 1.0])
        tm.transform(c, m)
        return c
    def zigzag_rib(x_center, amp, z_start, z_end, half_p, phase, y0, y1, raja):
        """Costilla continua en zigzag +-35 deg en plano X-Z (0 voladizos, 0 cruces X, alta rigidez lateral y torsional)."""
        pts = []
        z = z_start
        step = 0
        while True:
            sgn = phase if (step % 2 == 0) else -phase
            pts.append((x_center + sgn * amp, z))
            if z <= z_end - 0.1:
                break
            z_next = z - half_p
            if z_next < z_end - half_p * 0.5:
                # ultimo tramo prolongado suavemente mas alla de z_end
                pass
            z = z_next
            step += 1
        u = None
        ym = (y0 + y1) / 2.0
        ly = abs(y1 - y0)
        for i in range(len(pts) - 1):
            xa, za = pts[i]
            xb, zb = pts[i + 1]
            dx, dz = xb - xa, zb - za
            L = math.hypot(dx, dz)
            tx, tz = dx / L, dz / L
            nx, nz = -tz, tx
            seg = obox(((xa + xb) / 2.0, ym, (za + zb) / 2.0), (nx, 0.0, nz), (0.0, 1.0, 0.0), raja, ly, L + raja * 1.6)
            if u is None: u = seg
            else: tm.booleanOperation(u, seg, UNION)
        return u

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    print("1. Construyendo envolvente exterior a2_ext (boca trasera plana Z=461.5 para FP19 + cuello macho delantero Loft 1.20 mm en 360 deg)...")
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_orig = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    # Recortar EXACTAMENTE a X_RAIZ_IZQ..X_RAIZ_DER ANTES de inset_fast para que las raices de ala tambien entren 0.60 mm en F03!
    tm.booleanOperation(F_orig, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, c1 - 2.0, c2_macho + 3.0), INTER)

    b_main_clean = tm.copy(F_orig)
    tm.booleanOperation(b_main_clean, box(-100.0, 180.0, 150.0, 300.0, c1 - 1.0, z_ramp_start), INTER)

    # Cuello macho DELANTERO (Z = c2 .. c2_macho = 555.0..560.5, Loft suave 1.20 mm en Z = 553.8..555.0)
    lo_macho = tm.copy(F_orig)
    tm.booleanOperation(lo_macho, box(-100.0, 180.0, 150.0, 300.0, z_ramp_start - 1.0, c2_macho + 2.5), INTER)
    b_macho_in = inset_fast(lo_macho, MACHO_IN)
    tm.booleanOperation(b_macho_in, box(-100.0, 180.0, 150.0, 300.0, c2, c2_macho + 2.0), INTER)

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_F02': o.deleteMe()
    temp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    temp_occ.component.name = 'TEMP_LOFT_F02'
    t_comp = temp_occ.component
    bf_t = t_comp.features.baseFeatures.add()
    bf_t.startEdit()
    tb1 = t_comp.bRepBodies.add(b_main_clean, bf_t)
    tb2 = t_comp.bRepBodies.add(b_macho_in, bf_t)
    bf_t.finishEdit()
    f1 = [f for f in tb1.faces if abs(f.boundingBox.minPoint.z*10 - z_ramp_start) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z_ramp_start) < 0.05][0]
    f2 = [f for f in tb2.faces if abs(f.boundingBox.minPoint.z*10 - c2) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - c2) < 0.05][0]
    lf = t_comp.features.loftFeatures
    li = lf.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    li.loftSections.add(f1); li.loftSections.add(f2)
    lf.add(li)
    a2_ext = tm.copy(t_comp.bRepBodies.item(0))
    temp_occ.deleteMe()

    a2_base = tm.copy(a2_ext)
    tm.booleanOperation(a2_base, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, c1, c2_macho), INTER)

    print("2. Vaciando bahia, escalon de tapa y railes FP17 con rebaje interior 360 deg (0.60 mm) en el cuello macho Z=555..560.5...")
    x_tapa0, x_tapa1 = XC - 38.0, XC + 38.0
    y_corte_tapa, y_escalon_tapa = 236.5, 234.0
    prisma_tapa = extrude_y_slice(F_orig, y_corte_tapa, x_tapa0, x_tapa1, c1 - 2.0, c2_macho + 2.0)
    f_centro = tm.copy(F_orig)
    tm.booleanOperation(f_centro, box(XC - 43.0, XC + 43.0, 150.0, 270.0, c1 - 2.0, c2_macho + 2.0), INTER)
    W_RAIL, H_RAIL = 4.0, 5.0

    # Obtener xw_min / xw_max reales del cuerpo principal (d_off = 0) como referencia fija de railes
    p_x25_ref = inset_x(prisma_tapa, 2.5)
    bb_ref = p_x25_ref.boundingBox
    xw_min_ref, xw_max_ref = bb_ref.minPoint.x * 10.0, bb_ref.maxPoint.x * 10.0

    def build_bay_cut(d_off, za, zb):
        """Construye el vaciado de bahia + rebaje superior de tapa expandido d_off (mm) hacia el solido en Z=[za..zb]."""
        p_x25 = inset_x(prisma_tapa, 2.5 - d_off)
        p_x60 = inset_x(prisma_tapa, 6.0 - d_off)
        fc_in = inset_fast(f_centro, 2.5 - d_off)

        hb = tm.copy(p_x25)
        tm.booleanOperation(hb, box(x_tapa0 - d_off, x_tapa1 + d_off, 200.0 - d_off, y_corte_tapa + 0.5, za, zb), INTER)
        tm.booleanOperation(hb, fc_in, INTER)

        mens = tm.copy(p_x25)
        tm.booleanOperation(mens, tm.copy(p_x60), DIFF)
        tm.booleanOperation(mens, box(x_tapa0 - d_off, x_tapa1 + d_off, 230.5 + d_off, y_escalon_tapa - d_off, za, zb), INTER)
        tm.booleanOperation(hb, mens, DIFF)

        # Railes encogidos EXACTAMENTE d_off hacia el solido en pared vertical, techo y chaflan 45 deg -> 0.15 mm holgura real dentro de F03!
        r_l = box(xw_min_ref - d_off - 1.5, xw_min_ref + W_RAIL - d_off, 198.0, 200.0 + H_RAIL - d_off, za - 0.5, zb + 0.5)
        r_r = box(xw_max_ref - W_RAIL + d_off, xw_max_ref + d_off + 1.5, 198.0, 200.0 + H_RAIL - d_off, za - 0.5, zb + 0.5)
        tm.booleanOperation(r_l, obox((xw_min_ref + W_RAIL - d_off * K, 200.0 + H_RAIL - d_off * K, 500.0), (K, -K, 0), (K, K, 0), 4.0, 4.0, 300.0), DIFF)
        tm.booleanOperation(r_r, obox((xw_max_ref - W_RAIL + d_off * K, 200.0 + H_RAIL - d_off * K, 500.0), (-K, -K, 0), (-K, K, 0), 4.0, 4.0, 300.0), DIFF)
        tm.booleanOperation(hb, r_l, DIFF)
        tm.booleanOperation(hb, r_r, DIFF)

        # Unir con la abertura superior de la tapa (expandida d_off en X y -d_off en Y!)
        top_cut = box(x_tapa0 - d_off, x_tapa1 + d_off, y_escalon_tapa - d_off, 270.0, za, zb)
        tm.booleanOperation(hb, top_cut, UNION)
        return hb, xw_min_ref, xw_max_ref

    # Cuerpo principal Z = c1 .. z_ramp_start (d_off = 0.00), rampa suave en 4 escalones finos (0.15 mm c/u = 0.10 mm/capa!) y cuello macho Z = c2 .. c2_macho (d_off = 0.60)
    hb_main, xw_min, xw_max = build_bay_cut(0.0, c1 - 1.0, z_ramp_start + 0.02)
    tm.booleanOperation(a2_base, hb_main, DIFF)
    N_RAMP = 4
    for i in range(N_RAMP):
        za = z_ramp_start + (c2 - z_ramp_start) * i / float(N_RAMP)
        zb = z_ramp_start + (c2 - z_ramp_start) * (i + 1) / float(N_RAMP) + 0.02
        d_i = MACHO_IN * (i + 0.5) / float(N_RAMP)
        hb_i, _, _ = build_bay_cut(d_i, za, zb)
        tm.booleanOperation(a2_base, hb_i, DIFF)
    hb_macho, _, _ = build_bay_cut(MACHO_IN, c2 - 0.02, c2_macho + 2.0)
    tm.booleanOperation(a2_base, hb_macho, DIFF)
    print(f"   Bahia vaciada: xw=[{xw_min:.2f}, {xw_max:.2f}], rebaje interior macho 360 deg = {MACHO_IN:.2f} mm OK!")

    print("3. Generando 5 costillas ZIGZAG +-35 deg en contrafase en la PANZA (celosia soldada nodo a nodo + railes, 0 voladizos)...")
    z_cost_min, z_cost_max = c_hembra, c2_macho
    suelo_panza = inset_fast(a2_ext, LIG)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a2_ext), 0, LIG, 0), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a2_ext), 0, LIG * K, -LIG * K), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a2_ext), 0, LIG * K, +LIG * K), INTER)

    # Region panza completa de rail a rail (respetando el rebaje del suelo en el cuello macho!)
    x_p0, x_p1 = xw_min + W_RAIL + 0.30, xw_max - W_RAIL - 0.30
    reg_panza = box(x_p0, x_p1, 170.0, 206.0, z_cost_min, z_cost_max)
    tm.booleanOperation(reg_panza, suelo_panza, INTER)
    # Rampa limpia 45 deg al terminar en Z=461.5 (inicio hembra F01)
    tm.booleanOperation(reg_panza, semi((XC, 200.0, z_cost_min), (0.0, -K, -K)), DIFF)

    # 5 costillas zigzag en contrafase (paso 12.4 mm, amp +-5.72 mm -> pared solida entre nodos 0.86 mm -> soldadura LW-PLA con 0 pinzamientos!)
    # Los picos exteriores alcanzan XC +- 30.52 mm (a 0.98 mm de los railes X = XC +- 31.50 mm!)
    PANZA_STATIONS = [(-24.8, 1), (-12.4, -1), (0.0, 1), (12.4, -1), (24.8, 1)]
    AMP_P = 5.72
    HP_P = 16.5   # 6 medios ciclos en 99 mm -> angulo 35.0 deg (0.14 mm/capa!)
    n_panza = 0
    for dx_p, ph in PANZA_STATIONS:
        s = zigzag_rib(XC + dx_p, AMP_P, z_cost_max + 0.5, z_cost_min - 1.0, HP_P, ph, 170.0, 206.0, RAJA)
        tm.booleanOperation(s, tm.copy(reg_panza), INTER)
        if s.volume > 0.002:
            tm.booleanOperation(a2_base, s, DIFF)
            n_panza += 1
    print(f"   Celosia zigzag panza creada: {n_panza} costillas continuas en contrafase")

    print("4. Generando 5+5 costillas ZIGZAG +-36 deg en contrafase en MEJILLAS (soldadas a piel, nodo-a-nodo y pared lateral bahia!)...")
    a2_izq = tm.copy(a2_ext)
    tm.booleanOperation(a2_izq, box(X_RAIZ_IZQ - 2.0, XC, 140.0, 300.0, c1 - 1.0, c2_macho + 2.0), INTER)
    a2_open_bot = tm.copy(a2_izq)
    for dy in (-3.0, -7.0, -14.0, -24.0):
        tm.booleanOperation(a2_open_bot, mv(tm.copy(a2_izq), 0, dy, 0), UNION)

    techo_ext = mv(tm.copy(a2_open_bot), 0.0, -LIG_T, 0.0)
    for dx, dy, dz in (
        ( LIG_T,       0.0,         0.0),
        (-LIG_T,       0.0,         0.0),
        ( LIG_T * K,  -LIG_T * K,   0.0),
        (-LIG_T * K,  -LIG_T * K,   0.0),
        ( 0.0,         0.0,        -LIG_T),
        ( 0.0,        -LIG_T * K,  -LIG_T * K),
        ( 0.0,        -LIG_T * K,   LIG_T * K),
    ):
        techo_ext = b_op(techo_ext, mv(tm.copy(a2_open_bot), dx, dy, dz), INTER)

    # Limite lateral contra la pared vertical de la bahia (X=xw_min=+2.88) Y contra el escalon superior de la tapa (X=x_tapa0=+0.38 en Y>=234.0)!
    # Bisel empinado (2,1,0) desde (x_tapa0-LIG_T, y_escalon_tapa-LIG_T): sube 0.29 mm/capa y termina en X=-7.4 mm (3.2 mm libre del nodo X=-10.6 mm!)
    reg_mej = tm.copy(techo_ext)
    guard_bahia = box(xw_min - LIG_T, XC, 140.0, 270.0, c1 - 1.0, c2_macho + 2.0)
    tm.booleanOperation(guard_bahia, box(xw_min - MACHO_IN - LIG_T, XC, 140.0, 270.0, z_ramp_start, c2_macho + 2.0), UNION)
    g_can1 = semi((x_tapa0 - LIG_T, y_escalon_tapa - LIG_T, 500.0), (2.0, 1.0, 0.0))
    tm.booleanOperation(g_can1, box(-15.0, XC, y_escalon_tapa - LIG_T, 270.0, c1 - 1.0, c2_macho + 2.0), INTER)
    tm.booleanOperation(guard_bahia, g_can1, UNION)
    tm.booleanOperation(guard_bahia, box(x_tapa0 - MACHO_IN - LIG_T, XC, y_escalon_tapa - MACHO_IN - LIG_T, 270.0, z_ramp_start, c2_macho + 2.0), UNION)
    tm.booleanOperation(reg_mej, guard_bahia, DIFF)

    # 5 costillas zigzag en contrafase en cada mejilla (paso 13.5 mm, amp +-6.26 mm -> pared solida entre nodos 0.88 mm -> soldadura LW-PLA, 0 pinzamientos!)
    # Fase inicial = -1 en la costilla interior (-4.25): en Z=543, 508, 473 llega a +2.01 mm (0.87 mm de la pared bahia +2.88 -> SOLDADA!)
    MEJ_STATIONS = [(-4.25, -1), (-17.75, 1), (-31.25, -1), (-44.75, 1), (-58.25, -1)]
    AMP_M = 6.26
    HP_M = 17.5   # angulo 35.9 deg (0.145 mm/capa!)
    n_tocon = 0
    for xc_m, ph in MEJ_STATIONS:
        s_izq = zigzag_rib(xc_m, AMP_M, z_cost_max + 0.5, z_cost_min - 1.0, HP_M, ph, 140.0, 270.0, RAJA)
        tm.booleanOperation(s_izq, box(X_RAIZ_IZQ + 0.80, xw_min, 140.0, 270.0, z_cost_min, z_cost_max + 0.5), INTER)
        tm.booleanOperation(s_izq, tm.copy(reg_mej), INTER)
        if s_izq.volume > 0.002:
            tm.booleanOperation(a2_base, s_izq, DIFF)
            tm.booleanOperation(a2_base, mirror_x(s_izq), DIFF)
            n_tocon += 2
    print(f"   Celosia zigzag mejillas creada: {n_tocon} costillas simetricas soldadas a piel y pared de bahia")

    tm.booleanOperation(a2_base, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, c1, c2_macho), INTER)
    print(f"5. F02 costillado v4: vol={a2_base.volume:.3f} cm3, caras={a2_base.faces.count}, lumps={a2_base.lumps.count}")
    if a2_base.lumps.count != 1:
        raise AssertionError(f"ERROR: lumps={a2_base.lumps.count}")

    # Actualizar F02 en 00. BLUE BULLET v3 - DEFINITIVO
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01.' in c.component.name][0]
    occ_fus_lw = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_f02 = [c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F02.')][0]
    comp_f02 = occ_f02.component
    for bf_old in list(comp_f02.features.baseFeatures): bf_old.deleteMe()
    for b_old in list(comp_f02.bRepBodies): b_old.deleteMe()
    bf = comp_f02.features.baseFeatures.add()
    bf.startEdit()
    nb = comp_f02.bRepBodies.add(tm.copy(a2_base), bf)
    nb.name = 'F02 Anillo 2 Costillado LW-PLA'
    bf.finishEdit()

    # Auditar colisiones contra piezas auxiliares y tapa
    bodies = {}
    for grp in occ_fus.childOccurrences:
        for ch in grp.childOccurrences:
            k = ch.component.name.split('.')[0]
            bodies[k] = list(ch.component.bRepBodies)
    print("6. Colisiones F02 nuevo vs auxiliares:")
    for k in ('F05', 'FP02', 'FP05', 'FP17'):
        for b in bodies.get(k, []):
            t = tm.copy(a2_base)
            tm.booleanOperation(t, tm.copy(b), INTER)
            print(f"   F02 vs {k:4s} ({b.name[:24]:24s}): {t.volume:.6f} cm3")
            assert t.volume < 1e-5, f"Colision F02 vs {k}: {t.volume}"

    # Exportar STL definitivo (macho delantero Z=560.5 apoyado plano en cama Z=0, det=+1)
    b_exp = tm.copy(a2_base)
    m_flip = adsk.core.Matrix3D.create()
    m_flip.setWithArray([1, 0, 0, 0,  0, -1, 0, 0,  0, 0, -1, 0,  0, 0, 0, 1])
    tm.transform(b_exp, m_flip)
    bb = b_exp.boundingBox
    mt = adsk.core.Matrix3D.create()
    mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
    tm.transform(b_exp, mt)
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_F02': o.deleteMe()
    tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_occ.component.name = 'TEMP_EXP_F02'
    bf2 = tmp_occ.component.features.baseFeatures.add()
    bf2.startEdit(); tmp_occ.component.bRepBodies.add(b_exp, bf2); bf2.finishEdit()
    fpath = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01A. Estructura Fuselaje (LW-PLA)\F02. Fuselaje Anillo 2 - Centro (LW-PLA costillado).stl"
    opts = des.exportManager.createSTLExportOptions(tmp_occ.component.bRepBodies.item(0), fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    tmp_occ.deleteMe()
    bb2 = b_exp.boundingBox
    print(f"F02 EXPORTADO ({os.path.getsize(fpath)/1024:.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]!")

if __name__ == '__main__':
    run(None)
