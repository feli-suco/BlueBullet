import adsk.core, adsk.fusion, os, sys, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    c3 = 660.0
    z_morro_front = 739.5
    RAJA = 0.08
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

    print("1. Cargando envolvente del morro y piezas internas de referencia...")
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_full = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    f_morro_pad = tm.copy(F_full)
    tm.booleanOperation(f_morro_pad, box(-100.0, 180.0, 150.0, 300.0, c3 - 3.0, z_morro_front + 3.0), INTER)

    morro_ext = tm.copy(f_morro_pad)
    tm.booleanOperation(morro_ext, box(-100.0, 180.0, 150.0, 300.0, c3, z_morro_front), INTER)
    morro_base = tm.copy(morro_ext)

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_fus_lw = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_fus_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    b_trineo = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP10.')][0].component.bRepBodies.item(0))
    b_tapa_f = tm.copy([c for c in occ_fus_pla.childOccurrences if c.component.name.startswith('FP13.')][0].component.bRepBodies.item(0))

    dji_refs = []
    occ_rev = root.occurrences.itemByName('1. REVISION SOLIDOS ANILLO3 + MORRO + ALAS:1')
    if occ_rev:
        for s in occ_rev.childOccurrences:
            if 'ref. dji' in s.component.name.lower():
                dji_refs = [tm.copy(b) for b in s.component.bRepBodies]
                break

    # =========================================================================
    # 2. CAZOLETAS M3 (38 DEG AUTOPORTANTE) + REBAJE CONICO A 45 DEG DE 2.0 MM PARA REJILLA!
    # =========================================================================
    y_pc, z_pc = 216.0, 663.8
    p_surf = (-29.26, y_pc, z_pc)
    n_m3 = (-0.900, 0.0, 0.436)
    ax_m3_in = (-n_m3[0], -n_m3[1], -n_m3[2])
    def pt_m3(t): return (p_surf[0] + ax_m3_in[0]*t, p_surf[1] + ax_m3_in[1]*t, p_surf[2] + ax_m3_in[2]*t)

    caz_izq = cone(pt_m3(-1.5), 4.80, pt_m3(1.85), 1.45)
    tm.booleanOperation(caz_izq, semi((-28.23, y_pc, 663.30), (0.62, 0.0, -0.78)), DIFF)
    tm.booleanOperation(morro_base, caz_izq, DIFF)
    tm.booleanOperation(morro_base, mirror_x(caz_izq), DIFF)

    # Forma hexagonal alargada exacta (d_diag=20.0, d_side=19.5 en z_rej_c=696.5)
    z_rej_c = 696.5
    d_diag_hex = 20.0
    d_side_hex = 19.5
    PROF_REBAJE = 2.0  # Rebaje pronunciado de 2.0 mm con bisel a 45 deg en los 6 lados -> la rejilla asienta sin colarse!

    def y_skin_at(x, z):
        pin = tm.copy(f_morro_pad)
        tm.booleanOperation(pin, box(x - 0.15, x + 0.15, 225.0, 270.0, z - 0.15, z + 0.15), INTER)
        return pin.boundingBox.maxPoint.y * 10.0

    def hex_rejilla(d_diag, d_side):
        c_rej = box(XC - d_side, XC + d_side, 220.0, 275.0, z_rej_c - 40.0, z_rej_c + 40.0)
        for nx, nz in ((K, K), (-K, K), (K, -K), (-K, -K)):
            tm.booleanOperation(c_rej, semi((XC + nx * d_diag, 249.0, z_rej_c + nz * d_diag), (nx, 0.0, nz)), DIFF)
        return c_rej

    # Construir el prisma hexagonal EXACTO con bisel a 45 deg pegado a los 6 vertices reales sobre la piel curva del morro!
    # Asi TODOS los 6 lados (incluidos los 2 delanteros!) coinciden a 0.001 mm entre F04 y FP11 desde Y_skin hasta Y_skin - 2.0 mm!
    def hex_bisel_exacto(d_diag, d_side):
        dz_apex = d_diag * math.sqrt(2.0)
        dz_corn = dz_apex - d_side
        verts_xz = [
            (XC,          z_rej_c + dz_apex),  # 0: punta delantera
            (XC + d_side, z_rej_c + dz_corn),  # 1: esquina del-der
            (XC + d_side, z_rej_c - dz_corn),  # 2: esquina tras-der
            (XC,          z_rej_c - dz_apex),  # 3: punta trasera
            (XC - d_side, z_rej_c - dz_corn),  # 4: esquina tras-izq
            (XC - d_side, z_rej_c + dz_corn),  # 5: esquina del-izq
        ]
        verts = [(x, y_skin_at(x, z), z) for (x, z) in verts_xz]
        # Normales horizontales salientes exactas de cada una de las 6 aristas (0->1, 1->2, 2->3, 3->4, 4->5, 5->0)
        out_xz = [
            (K, 0.0, K),    # 0->1: diagonal del-der
            (1.0, 0.0, 0.0),# 1->2: lado der
            (K, 0.0, -K),   # 2->3: diagonal tras-der
            (-K, 0.0, -K),  # 3->4: diagonal tras-izq
            (-1.0, 0.0, 0.0),# 4->5: lado izq
            (-K, 0.0, K),   # 5->0: diagonal del-izq
        ]
        vol = box(XC - d_side - 8.0, XC + d_side + 8.0, 220.0, 275.0, z_rej_c - dz_apex - 8.0, z_rej_c + dz_apex + 8.0)
        for i in range(6):
            v0 = verts[i]
            v1 = verts[(i + 1) % 6]
            ox, _, oz = out_xz[i]
            # Vector arista T = v1 - v0 y vector bisel hacia dentro-abajo a 45 deg D = (-ox, -1.0, -oz)
            T = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
            D = (-ox, -1.0, -oz)
            # Normal del plano que contiene exactamente v0, v1 y baja hacia dentro a 45 deg: N = T x D
            nx = T[1]*D[2] - T[2]*D[1]
            ny = T[2]*D[0] - T[0]*D[2]
            nz = T[0]*D[1] - T[1]*D[0]
            # Asegurar que N apunta hacia AFUERA (producto escalar con out_xz > 0)
            if nx*ox + nz*oz < 0.0:
                nx, ny, nz = -nx, -ny, -nz
            tm.booleanOperation(vol, semi(v0, (nx, ny, nz)), DIFF)
        return vol

    # Rebaje conico de asiento de 2.0 mm de profundidad y bisel a 45 deg en los 6 bordes de F04!
    # - Imprime en 1 solo lazo continuo en modo espiral (0 deg en lados, 30 deg en diagonales -> 0 voladizos!)
    # - Tras imprimir se recorta con cuter SOLO el fondo plano interior, dejando todo el bisel de 45 deg para apoyar FP11 sin colarse!
    asiento_morro = hex_bisel_exacto(d_diag_hex + 0.25, d_side_hex + 0.25)
    tm.booleanOperation(asiento_morro, box(XC - 30.0, XC + 30.0, 234.0, 275.0, 664.0, 730.0), INTER)
    tm.booleanOperation(asiento_morro, mv(tm.copy(f_morro_pad), 0.0, -PROF_REBAJE, 0.0), DIFF)
    tm.booleanOperation(morro_base, asiento_morro, DIFF)

    # =========================================================================
    # 3. 4 CARRILES-PLIEGUE DEL TRINEO FPV (IDENTICOS AL MORRO APROBADO!)
    # =========================================================================
    print("2. Generando 4 carriles-pliegue para FP10. Trineo FPV (identicos al morro aprobado)...")
    x_in_inf = 23.0
    for y_pl in (199.6, 203.8):
        pl_izq = box(-45.0, XC - x_in_inf, y_pl - RAJA / 2.0, y_pl + RAJA / 2.0, 666.7, z_morro_front + 1.0)
        tm.booleanOperation(pl_izq, semi((-28.5, y_pl, 666.7), (0.11, 0.0, -0.994)), DIFF)
        tm.booleanOperation(morro_base, pl_izq, DIFF)
        tm.booleanOperation(morro_base, mirror_x(pl_izq), DIFF)

    x_sup_pl = 13.0
    pl_sup_izq = box(XC - x_sup_pl - RAJA / 2.0, XC - x_sup_pl + RAJA / 2.0, 231.0, 265.0, 715.5, z_morro_front + 1.0)
    tm.booleanOperation(pl_sup_izq, semi((XC - x_sup_pl, 231.0, 718.0), (0.0, -K, -K)), DIFF)
    tm.booleanOperation(morro_base, pl_sup_izq, DIFF)
    tm.booleanOperation(morro_base, mirror_x(pl_sup_izq), DIFF)

    # =========================================================================
    # 4. COSTILLADO PROFUNDO HASTA PAREDES DE BANDEJA, DJI O4 PRO Y CAMARA (IDENTICO AL APROBADO!)
    # =========================================================================
    print("3. Generando costillado profundo pared-a-bandeja/O4 Pro/camara (exactamente igual al aprobado)...")
    anillo_cost = tm.copy(f_morro_pad)
    tm.booleanOperation(anillo_cost, box(-100.0, 180.0, 150.0, 300.0, 666.8, 736.5), INTER)

    zona_prohibida = box(-100.0, 180.0, 198.80, 204.75, 658.0, 742.0)
    tm.booleanOperation(zona_prohibida, box(20.2, 56.6, 198.80, 218.5, 658.0, 711.0), UNION)
    tm.booleanOperation(zona_prohibida, box(23.9, 52.9, 198.80, 275.0, 658.0, 742.0), UNION)
    rej_excl = hex_rejilla(d_diag_hex + 2.2, d_side_hex + 2.2)
    tm.booleanOperation(rej_excl, box(XC - 30.0, XC + 30.0, 238.0, 275.0, 664.0, 730.0), INTER)
    tm.booleanOperation(zona_prohibida, rej_excl, UNION)
    tm.booleanOperation(zona_prohibida, box(XC - 7.5, XC + 7.5, 240.0, 275.0, 664.0, 681.5), UNION)
    tm.booleanOperation(zona_prohibida, box(-50.0, 120.0, 209.0, 223.0, 658.0, 670.5), UNION)
    tm.booleanOperation(anillo_cost, zona_prohibida, DIFF)

    reg_panza_m = tm.copy(anillo_cost)
    tm.booleanOperation(reg_panza_m, box(-40.0, 120.0, 165.0, 198.80, 667.0, 736.5), INTER)
    tm.booleanOperation(reg_panza_m, semi((XC, 194.5, 736.5), (0.0, K, K)), DIFF)
    tm.booleanOperation(reg_panza_m, semi((XC, 183.0, 667.0), (0.0, 0.30, -0.954)), DIFF)
    n_panza_m = 0
    u_panza = None
    for nrm in ((K, 0.0, K), (K, 0.0, -K)):
        for kk in range(-7, 8):
            off = 13.0 * kk
            p0 = (XC + nrm[0] * off, 190.0, 702.0 + nrm[2] * off)
            s = obox(p0, nrm, (0, 1, 0), RAJA, 50.0, 200.0)
            tm.booleanOperation(s, tm.copy(reg_panza_m), INTER)
            if s.volume > 0.0005:
                if u_panza is None: u_panza = s
                else: tm.booleanOperation(u_panza, s, UNION)
                n_panza_m += 1
    if u_panza is not None:
        tm.booleanOperation(morro_base, u_panza, DIFF)

    reg_mej_base = tm.copy(anillo_cost)
    tm.booleanOperation(reg_mej_base, box(-45.0, XC - 1.0, 204.75, 256.0, 667.0, 736.5), INTER)
    tm.booleanOperation(reg_mej_base, semi((5.2, 224.0, 736.5), (K, 0.0, K)), DIFF)
    tm.booleanOperation(reg_mej_base, semi((-28.0, 224.0, 667.0), (0.26, 0.0, -0.966)), DIFF)
    reg_mej_up = tm.copy(reg_mej_base)
    tm.booleanOperation(reg_mej_up, semi((-26.4, 204.75, 665.0), (1.0, -1.0, -0.464)), DIFF)
    reg_mej_dn = tm.copy(reg_mej_base)
    tm.booleanOperation(reg_mej_dn, semi((16.5, 238.0, 696.5), (K, K, 0.0)), DIFF)

    n_mej_m = 0
    u_mej_izq = None
    for nrm, reg_use in (((0.0, K, K), reg_mej_up), ((0.0, K, -K), reg_mej_dn)):
        for kk in range(-6, 7):
            off = 15.0 * kk
            p0 = (XC - 25.0, 224.0 + nrm[1] * off, 702.0 + nrm[2] * off)
            s_izq = obox(p0, nrm, (1, 0, 0), RAJA, 90.0, 200.0)
            tm.booleanOperation(s_izq, tm.copy(reg_use), INTER)
            if s_izq.volume > 0.0005:
                if u_mej_izq is None: u_mej_izq = s_izq
                else: tm.booleanOperation(u_mej_izq, s_izq, UNION)
                n_mej_m += 2
    if u_mej_izq is not None:
        tm.booleanOperation(morro_base, u_mej_izq, DIFF)
        tm.booleanOperation(morro_base, mirror_x(u_mej_izq), DIFF)

    tm.booleanOperation(morro_base, box(-100.0, 180.0, 150.0, 300.0, c3, z_morro_front), INTER)
    print(f"   Costillas morro creadas: panza={n_panza_m}, mejillas+hombros={n_mej_m} | lumps={morro_base.lumps.count}")

    # =========================================================================
    # 5. PIEZAS SEPARADAS DE FACIL IMPRESION:
    #    - FP11. Rejilla antenas DJI (PLA) — calca el hueco con bisel a 45 deg al 100%, sin tubos ni pestana pegados!
    #    - FP12. Orejeta rosca M2 rejilla (PLA) — bajo el reborde trasero de 2.0 mm
    #    - FP14. Vainas sujeta antenas DJI a 45 deg (2x PLA) — separadas para imprimir de pie sin soportes y pegar en los alojamientos de FP11!
    #    - FP15. Pestana delantera rejilla antenas (PLA) — separada para imprimir plana de lado sin soportes y pegar en el encaje delantero de FP11!
    # =========================================================================
    print("4. Generando FP11 (rejilla pura a 45 deg), FP12 (orejeta M2), FP14 (2x vainas separadas) y FP15 (pestana delantera separada)...")
    piel_rej = tm.copy(f_morro_pad)
    tm.booleanOperation(piel_rej, mv(tm.copy(f_morro_pad), 0, -PROF_REBAJE, 0), DIFF)
    tm.booleanOperation(piel_rej, box(XC - 30.0, XC + 30.0, 232.0, 270.0, 665.0, 728.0), INTER)

    # FP11: exactamente el mismo prisma hexagonal biselado a 45 deg que F04 (con 0.25 mm de holgura uniforme en los 6 bordes!)
    rejilla_pla = tm.copy(piel_rej)
    tm.booleanOperation(rejilla_pla, hex_bisel_exacto(d_diag_hex, d_side_hex), INTER)

    # Ranuras de ventilacion limpias (respetando bisel perimetral de 2.8 mm, alojamientos antenas R=5.3, M2 trasero y zona pestana delantera)
    z_m2_rej = 674.5
    zona_ranuras = hex_bisel_exacto(d_diag_hex - 3.0, d_side_hex - 3.0)
    # Proteger collares alrededor de las 2 vainas de antena (y el flanco exterior de cada collar para 0 micro-triangulos!)
    for sgn in (-1, 1):
        p_out_a = (XC + sgn * 18.5, 259.5, z_rej_c - 4.0)
        tm.booleanOperation(zona_ranuras, cil((XC + sgn * 11.5, 243.0, z_rej_c + 0.5), p_out_a, 5.4), DIFF)
        x_f0, x_f1 = (XC + 11.5, XC + 25.0) if sgn > 0 else (XC - 25.0, XC - 11.5)
        tm.booleanOperation(zona_ranuras, box(x_f0, x_f1, 220.0, 275.0, z_rej_c - 6.5, z_rej_c + 8.6), DIFF)
    # Proteger zona M2 trasera (Z <= 679.6) y zona delantera de pegado de FP15 (Z >= 714.5)
    tm.booleanOperation(zona_ranuras, box(XC - 25.0, XC + 25.0, 220.0, 275.0, 660.0, 679.6), DIFF)
    tm.booleanOperation(zona_ranuras, box(XC - 25.0, XC + 25.0, 220.0, 275.0, 714.5, 735.0), DIFF)

    z_s = 680.2
    while z_s < 713.0:
        sl = box(XC - 25.0, XC + 25.0, 225.0, 265.0, z_s, z_s + 2.1)
        tm.booleanOperation(sl, tm.copy(zona_ranuras), INTER)
        if sl.volume > 0.004:
            tm.booleanOperation(rejilla_pla, sl, DIFF)
        z_s += 3.7

    # Alojamientos inclinados a 45 deg en FP11 + FP14 (2 vainas separadas para pegar con CA!)
    vainas_list = []
    vaina_axes = []
    for sgn in (-1, 1):
        p_in = (XC + sgn * 12.5, 245.5, z_rej_c)
        p_out = (XC + sgn * 18.5, 259.5, z_rej_c - 4.0)
        dx_v, dy_v, dz_v = p_out[0] - p_in[0], p_out[1] - p_in[1], p_out[2] - p_in[2]
        L_v = math.sqrt(dx_v*dx_v + dy_v*dy_v + dz_v*dz_v)
        ax_v = (dx_v / L_v, dy_v / L_v, dz_v / L_v)
        vaina_axes.append(ax_v)

        # Vector salida lateral perpendicular al eje del tubo (en +-X)
        raw_out = (sgn * 1.0, 0.0, 0.0)
        dot_oa = raw_out[0]*ax_v[0] + raw_out[1]*ax_v[1] + raw_out[2]*ax_v[2]
        out_v = (raw_out[0] - dot_oa*ax_v[0], raw_out[1] - dot_oa*ax_v[1], raw_out[2] - dot_oa*ax_v[2])
        ko = math.sqrt(sum(q*q for q in out_v))
        out_v = tuple(q / ko for q in out_v)
        mid_v = ((p_in[0] + p_out[0]) / 2.0 + out_v[0] * 5.0,
                 (p_in[1] + p_out[1]) / 2.0 + out_v[1] * 5.0,
                 (p_in[2] + p_out[2]) / 2.0 + out_v[2] * 5.0)

        # A) Taladro alojamiento inclinado en FP11 (R=3.45 mm -> holgura radial 0.15 mm para encolar FP14!) + ranura cable 2.2 mm hacia +-X
        p_deep = (p_in[0] - ax_v[0] * 8.0, p_in[1] - ax_v[1] * 8.0, p_in[2] - ax_v[2] * 8.0)
        aloj_vaina = cil(p_deep, p_out, 3.45)
        tm.booleanOperation(rejilla_pla, aloj_vaina, DIFF)
        slot_placa = obox((p_in[0] + sgn * 6.0, 247.0, p_in[2]), (sgn * 1.0, 0.0, 0.0), (0, 1, 0), 12.0, 16.0, 2.2)
        tm.booleanOperation(slot_placa, mv(tm.copy(piel_rej), 0, 0.15, 0), INTER)
        tm.booleanOperation(rejilla_pla, slot_placa, DIFF)

        # B) Vaina separada FP14 (OD=6.6 mm, ID=4.3 mm, ranura 2.0 mm lateral, enrasada abajo con cara inferior de FP11 -> autocentrada al encolar!)
        vaina = cil(p_deep, p_out, 3.30)
        tm.booleanOperation(vaina, mv(tm.copy(f_morro_pad), 0, -PROF_REBAJE, 0), DIFF)
        vaina_int = cil((p_deep[0], p_deep[1], p_deep[2]), (p_out[0] + ax_v[0]*2.0, p_out[1] + ax_v[1]*2.0, p_out[2] + ax_v[2]*2.0), 2.15)
        tm.booleanOperation(vaina, vaina_int, DIFF)
        slot_vaina = obox(mid_v, ax_v, out_v, L_v + 18.0, 10.0, 2.0)
        tm.booleanOperation(vaina, slot_vaina, DIFF)
        vainas_list.append(vaina)

    # C) Rebaje guia de pegado (0.45 mm) en la cara inferior delantera de FP11 para autocentrarse con FP15!
    encaje_fp15 = box(XC - 3.65, XC + 3.65, 232.0, 255.0, 714.5, 720.5)
    tm.booleanOperation(encaje_fp15, mv(tm.copy(f_morro_pad), 0, -PROF_REBAJE + 0.45, 0), INTER)
    tm.booleanOperation(rejilla_pla, encaje_fp15, DIFF)

    # D) FP15. Pestana delantera separada (PLA): se pega en el rebaje inferior delantero de FP11 y engancha bajo el bisel de 2.0 mm del morro!
    #    - Zona de pegado bajo FP11: Z = 714.7 .. 720.3, entra 0.35 mm en el rebaje de FP11 (de Y_ext - 1.65 a Y_ext - 4.0)
    #    - Lengueta que pasa por debajo del borde delantero de 2.0 mm de F04: Z = 720.3 .. 728.0 (de Y_ext - 2.30 a Y_ext - 4.0 -> holgura 0.30 mm!)
    pest_pad = box(XC - 3.50, XC + 3.50, 232.0, 255.0, 714.7, 720.3)
    tm.booleanOperation(pest_pad, mv(tm.copy(f_morro_pad), 0, -PROF_REBAJE + 0.35, 0), INTER)
    tm.booleanOperation(pest_pad, mv(tm.copy(f_morro_pad), 0, -4.00, 0), DIFF)

    pest_leng = box(XC - 3.50, XC + 3.50, 232.0, 255.0, 714.7, 728.0)
    tm.booleanOperation(pest_leng, mv(tm.copy(f_morro_pad), 0, -PROF_REBAJE - 0.30, 0), INTER)
    tm.booleanOperation(pest_leng, mv(tm.copy(f_morro_pad), 0, -4.00, 0), DIFF)

    pestana_fp15 = tm.copy(pest_pad)
    tm.booleanOperation(pestana_fp15, pest_leng, UNION)
    tm.booleanOperation(pestana_fp15, tm.copy(rejilla_pla), DIFF)  # 0 colision matematica con FP11!

    # E) Taladro pasante + avellanado M2 (DIN 7991) en la punta trasera de FP11 (Z = 674.5)
    tm.booleanOperation(rejilla_pla, cil((XC, 245.0, z_m2_rej), (XC, 260.0, z_m2_rej), 1.15), DIFF)
    tm.booleanOperation(rejilla_pla, cone((XC, 252.8, z_m2_rej), 1.15, (XC, 254.9, z_m2_rej), 2.30), DIFF)

    # F) FP12. Orejeta rosca M2 rejilla (PLA): pegada bajo el reborde trasero de 2.0 mm del morro (Z = 667.0 .. 678.5)
    orejeta_m2 = box(XC - 5.2, XC + 5.2, 243.0, 258.0, 667.0, 678.5)
    tm.booleanOperation(orejeta_m2, mv(tm.copy(f_morro_pad), 0, -PROF_REBAJE - 0.25, 0), INTER)
    tm.booleanOperation(orejeta_m2, mv(tm.copy(f_morro_pad), 0, -6.25, 0), DIFF)
    tm.booleanOperation(orejeta_m2, tm.copy(rejilla_pla), DIFF)
    tm.booleanOperation(orejeta_m2, cil((XC, 245.0, z_m2_rej), (XC, 258.0, z_m2_rej), 0.925), DIFF)

    # =========================================================================
    # 6. AUDITORIA ESTRICTA DE 0 COLISIONES
    # =========================================================================
    log_lines = []
    def log(msg):
        print(msg); log_lines.append(msg)
    log("5. Auditando 0 colisiones (F04, FP11, FP12, FP14, FP15, FP10, FP13 y DJI O4 Pro)...")
    log(f"   COLISION Costillas Morro vs Trineo FPV (en sitio):   {inter_vol(anillo_cost, b_trineo):.6f} cm3")
    log(f"   COLISION Costillas Morro vs Trineo FPV (-20 mm Z):   {inter_vol(anillo_cost, mv(tm.copy(b_trineo), 0, 0, -20.0)):.6f} cm3")
    log(f"   COLISION Costillas Morro vs Trineo FPV (-40 mm Z):   {inter_vol(anillo_cost, mv(tm.copy(b_trineo), 0, 0, -40.0)):.6f} cm3")
    log(f"   COLISION Costillas Morro vs Tapa Frontal FP13:       {inter_vol(anillo_cost, b_tapa_f):.6f} cm3")
    log(f"   COLISION Costillas Morro vs Rejilla FP11:            {inter_vol(anillo_cost, rejilla_pla):.6f} cm3")
    log(f"   COLISION Costillas Morro vs Orejeta FP12:            {inter_vol(anillo_cost, orejeta_m2):.6f} cm3")
    log(f"   COLISION Costillas Morro vs Pestana FP15:            {inter_vol(anillo_cost, pestana_fp15):.6f} cm3")
    for idx_d, bd in enumerate(dji_refs):
        log(f"   COLISION Costillas Morro vs DJI O4 Pro/Cam #{idx_d+1} (sitio):  {inter_vol(anillo_cost, bd):.6f} cm3")
        log(f"   COLISION Costillas Morro vs DJI O4 Pro/Cam #{idx_d+1} (-25 mm): {inter_vol(anillo_cost, mv(tm.copy(bd), 0, 0, -25.0)):.6f} cm3")
    log(f"   COLISION FP11 vs FP12 (orejeta M2):                  {inter_vol(rejilla_pla, orejeta_m2):.6f} cm3")
    log(f"   COLISION FP11 vs FP14_izq (vaina):                   {inter_vol(rejilla_pla, vainas_list[0]):.6f} cm3")
    log(f"   COLISION FP11 vs FP14_der (vaina):                   {inter_vol(rejilla_pla, vainas_list[1]):.6f} cm3")
    log(f"   COLISION FP11 vs FP15 (pestana del.):                {inter_vol(rejilla_pla, pestana_fp15):.6f} cm3")
    log(f"   COLISION FP11 vs Trineo FPV:                         {inter_vol(rejilla_pla, b_trineo):.6f} cm3")
    log(f"   COLISION FP15 vs Trineo FPV:                         {inter_vol(pestana_fp15, b_trineo):.6f} cm3")
    with open(r"C:\Users\felip\Documents\Blue Bullet\receta\audit_f04.txt", "w", encoding="utf-8") as fa:
        fa.write("\n".join(log_lines) + "\n")

    # =========================================================================
    # 7. ACTUALIZAR F04, FP11, FP12, FP14 Y FP15 EN FUSION 360 Y EXPORTAR TODOS LOS STLs!
    # =========================================================================
    print("6. Actualizando F04, FP11, FP12, FP14 y FP15 en '00. BLUE BULLET v3 - DEFINITIVO' y exportando STLs...")
    def replace_comp(parent_occ, prefix, new_name, bodies_named):
        for c in list(parent_occ.childOccurrences):
            if c.component.name.startswith(prefix):
                c.deleteMe()
        nc = parent_occ.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        nc.component.name = new_name
        bf = nc.component.features.baseFeatures.add()
        bf.startEdit()
        for bname, bobj in bodies_named:
            nb = nc.component.bRepBodies.add(tm.copy(bobj), bf)
            nb.name = bname
        bf.finishEdit()

    replace_comp(occ_fus_lw,  'F04.',  'F04. Morro desmontable (LW-PLA costillado)', [('F04 Morro Costillado LW-PLA', morro_base)])
    replace_comp(occ_fus_pla, 'FP11.', 'FP11. Rejilla antenas DJI (PLA)', [('FP11 Rejilla antenas PLA', rejilla_pla)])
    replace_comp(occ_fus_pla, 'FP12.', 'FP12. Orejeta rosca M2 rejilla (PLA)', [('FP12 Orejeta M2 rejilla PLA', orejeta_m2)])
    replace_comp(occ_fus_pla, 'FP14.', 'FP14. Vainas antenas DJI a 45 deg (2x PLA)', [
        ('FP14 Vaina antena izq PLA', vainas_list[0]),
        ('FP14 Vaina antena der PLA', vainas_list[1]),
    ])
    replace_comp(occ_fus_pla, 'FP15.', 'FP15. Pestana delantera rejilla antenas (PLA)', [('FP15 Pestana delantera rejilla PLA', pestana_fp15)])

    # Eliminar posible STL antiguo con nombre viejo de FP11 si existiera distinto
    OUT = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE"
    old_fp11 = os.path.join(OUT, r"01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP11. Rejilla antenas DJI a 45 deg (PLA).stl")
    if os.path.exists(old_fp11):
        os.remove(old_fp11)

    def exp_stl_mat(b_obj, mat_rot, fpath):
        bc = tm.copy(b_obj)
        tm.transform(bc, mat_rot)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_F04'
        bf = to.component.features.baseFeatures.add()
        bf.startEdit(); to.component.bRepBodies.add(bc, bf); bf.finishEdit()
        opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        des.exportManager.execute(opts)
        to.deleteMe()
        print(f"   STL OK ({os.path.getsize(fpath)/1024:.1f} KB): {os.path.basename(fpath)}")

    def mat_from_arr(arr):
        m = adsk.core.Matrix3D.create(); m.setWithArray(arr); return m

    def mat_align_vec_to_neg_z(ax):
        # Alinea el eje del tubo ax hacia -Z para que la boca superior plana p_out apoye 100% plana en Z=0 (det=+1!)
        zv = (-ax[0], -ax[1], -ax[2])
        ref = (0.0, 0.0, 1.0) if abs(zv[2]) < 0.9 else (1.0, 0.0, 0.0)
        xv = (ref[1]*zv[2] - ref[2]*zv[1], ref[2]*zv[0] - ref[0]*zv[2], ref[0]*zv[1] - ref[1]*zv[0])
        kx = math.sqrt(sum(q*q for q in xv)); xv = tuple(q/kx for q in xv)
        yv = (zv[1]*xv[2] - zv[2]*xv[1], zv[2]*xv[0] - zv[0]*xv[2], zv[0]*xv[1] - zv[1]*xv[0])
        return mat_from_arr([xv[0], xv[1], xv[2], 0,  yv[0], yv[1], yv[2], 0,  zv[0], zv[1], zv[2], 0,  0, 0, 0, 1])

    # Exportar F04 (punta en cama Z=0)
    exp_stl_mat(morro_base, mat_from_arr([1,0,0,0, 0,-1,0,0, 0,0,-1,0, 0,0,0,1]),
                os.path.join(OUT, r"01A. Estructura Fuselaje (LW-PLA)\F04. Morro desmontable (LW-PLA costillado).stl"))
    # Exportar FP11 (cara superior/exterior hacia arriba, lista para imprimir plana!)
    exp_stl_mat(rejilla_pla, mat_from_arr([1,0,0,0, 0,0,-1,0, 0,1,0,0, 0,0,0,1]),
                os.path.join(OUT, r"01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP11. Rejilla antenas DJI (PLA).stl"))
    # Exportar FP12 (orejeta M2 plana en cama)
    exp_stl_mat(orejeta_m2, mat_from_arr([1,0,0,0, 0,0,-1,0, 0,1,0,0, 0,0,0,1]),
                os.path.join(OUT, r"01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP12. Orejeta rosca M2 rejilla (PLA).stl"))
    # Exportar FP14 izq y der (DE PIE sobre su boca superior plana -> 0 voladizos, 0 soportes!)
    exp_stl_mat(vainas_list[0], mat_align_vec_to_neg_z(vaina_axes[0]),
                os.path.join(OUT, r"01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP14A. Vaina antena DJI izq a 45 deg (PLA).stl"))
    exp_stl_mat(vainas_list[1], mat_align_vec_to_neg_z(vaina_axes[1]),
                os.path.join(OUT, r"01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP14B. Vaina antena DJI der a 45 deg (PLA).stl"))
    # Exportar FP15 (plana de lado sobre su cara plana X -> 0 soportes, maxima resistencia a flexion!)
    exp_stl_mat(pestana_fp15, mat_from_arr([0,0,1,0, 0,1,0,0, -1,0,0,0, 0,0,0,1]),
                os.path.join(OUT, r"01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP15. Pestana delantera rejilla antenas (PLA).stl"))

    # Captura detalle superior-delantero (mismo angulo que Imagen 1 del usuario para verificar encaje exacto en los 6 lados!)
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.target = P(XC, 248.0, z_rej_c)
    cam.eye = P(XC + 52.0, 295.0, z_rej_c + 42.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(r'C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c\f04_rejilla_v3_encaje.png', 1400, 950)
    print("F04 + FP11 + FP12 + FP14A/B + FP15 COMPLETADOS CON EXITO!")

if __name__ == '__main__':
    run(None)
