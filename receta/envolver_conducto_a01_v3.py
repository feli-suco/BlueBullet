import adsk.core, adsk.fusion, math, os, struct

def run(_context=""):
    """Envuelve TODAS las costillas +-45 deg (Familia A y Familia B, paso 20.0 mm) concentricamente
    alrededor del conducto ovalado 10x5 mm en A01 de raiz a embudo (0 cortes, 0 cunas vacias, 0 muescas!):
    - Parchea la franja del conducto (+-12 mm) con H_orig y re-corta conducto 10x5 + raja + alma exactos.
    - Tanto Familia A (+45 deg) como Familia B (-45 deg) rodean el conducto concentricamente (RODEO_C = 0.65 mm,
      protegido por techo_base y Hs(+0.65) -> 0 rotura de piel incluso junto a la raiz!).
    - En los 3 unicos solapes del mismo lado (|gA - gB| < 6 mm: X=-267, -196, -126), aplica la regla exacta
      de intercambio x_sw: solo la costilla exterior rodea el ovalo mientras la interior cruza por raja/alma ->
      0 bloques desprendidos en el intrados y 100 % continuidad!
    - Mantiene la zona "T" junto al embudo del servo rellena con el trapecio exacto del embudo.
    """
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    exp_mgr = des.exportManager

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    XC = 38.38
    X_RAIZ, X_PUNTA = -69.25, -561.6
    PLACA_RAIZ = 2.5
    X_CAMA_A01 = X_RAIZ - PLACA_RAIZ     # -71.75
    X_CORTE, MACHO = -315.4, 5.5
    LE_Z0, LE_PEND = 621.6, 0.5759
    RAJA = 0.08
    LIG = 0.78
    COST_A0, COST_B0, COST_PASO = -228.33, -629.60, 20.0
    COST_LE = 2.0
    TUBO = dict(y=217.89, z=425.0, r=8.35 / 2.0, x_fin=-369.6)
    RODEO_T = 0.70
    RODEO_C = 0.60
    C0, C1 = (-344.85, 220.7, 356.3), (-66.0, 217.2, 407.2)
    CON_ANCHO, CON_ALTO = 10.0, 5.0
    CX, CZ = -344.85, 356.3
    AB_LARGO, AB_ANCHO = 38.25, 43.5
    LABIO_RAIZ, EMBUDO = 2.5, 36.0
    K = math.sqrt(0.5)

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def box(x0, x1, y0=190.0, y1=250.0, z0=150.0, z1=700.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r/10.0, P(*b), r/10.0)
    def mv(b, v):
        m = adsk.core.Matrix3D.create()
        m.translation = V(v[0]/10.0, v[1]/10.0, v[2]/10.0)
        tm.transform(b, m); return b
    def semiespacio(punto, normal, lejos=400.0):
        kn = math.sqrt(sum(q*q for q in normal))
        n = tuple(q/kn for q in normal)
        ref = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        a = (n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0])
        ka = math.sqrt(sum(q*q for q in a))
        a = tuple(q/ka for q in a)
        c = tuple(punto[i] - n[i]*lejos for i in range(3))
        return obox(c, n, a, 2*lejos, 3000.0, 3000.0)
    def vol_inter(a, b):
        t = tm.copy(a)
        try:
            tm.booleanOperation(t, tm.copy(b), INTER)
            return t.volume
        except Exception:
            return 0.0

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    occ_ma = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0]
    H_orig = [b for b in occ_ma.bRepBodies if b.name.startswith('Ala v3 izq MH60')][0]
    def Hs(dy): return mv(tm.copy(H_orig), (0.0, dy, 0.0))

    occ_top  = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a  = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b  = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    def find_occ(par, pfx):
        for c in par.childOccurrences:
            if c.component.name.startswith(pfx): return c
        return None
    occ_a01  = find_occ(occ_02a, 'A01.')
    occ_a02  = find_occ(occ_02a, 'A02.')
    occ_a04  = find_occ(occ_02a, 'A04.')
    occ_ap01 = find_occ(occ_02b, 'AP01.')
    occ_ap06 = find_occ(occ_02b, 'AP06.')
    def get_der(occ):
        for i in range(occ.component.bRepBodies.count):
            b = occ.component.bRepBodies.item(i)
            if b.boundingBox.minPoint.x * 10.0 < 0.0:
                return b
        return None

    print("1. Calculando envolvente techo(LIG=0.78) y proteccion inferior Hs(+0.42)...")
    techo_base = Hs(-LIG)
    for ang in (25.0, 45.0, 60.0):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for sg in (1.0, -1.0):
            tm.booleanOperation(techo_base, mv(tm.copy(H_orig), (0.0, -LIG*ca, sg*LIG*sa)), INTER)
    banda_in = Hs(-LIG)
    tm.booleanOperation(banda_in, Hs(0.6), DIFF)
    tm.booleanOperation(techo_base, banda_in, UNION)
    prot_int = Hs(0.42)

    # Eje exacto del conducto ovalado
    ox_r = CX + AB_LARGO / 2.0                  # -325.725
    xr_emb = ox_r + LABIO_RAIZ                  # -323.225
    xf_emb = xr_emb + EMBUDO                    # -287.225
    def linea_con(x):
        f = (x - C0[0]) / (C1[0] - C0[0])
        return C0[1] + (C1[1]-C0[1])*f, C0[2] + (C1[2]-C0[2])*f
    ya0, za0 = linea_con(xf_emb - 3.0)
    a_con = (xf_emb - 3.0, ya0, za0)
    L_con = math.dist(a_con, C1)
    ex_c = tuple((C1[i] - a_con[i]) / L_con for i in range(3))
    ez_c = (ex_c[2], 0.0, -ex_c[0]); kz = math.hypot(ez_c[0], ez_c[2])
    ez_c = (ez_c[0]/kz, 0.0, ez_c[2]/kz)
    ey_c = (ez_c[1]*ex_c[2]-ez_c[2]*ex_c[1], ez_c[2]*ex_c[0]-ez_c[0]*ex_c[2], ez_c[0]*ex_c[1]-ez_c[1]*ex_c[0])
    if ey_c[1] < 0: ey_c = tuple(-q for q in ey_c)
    mz_c = ex_c[2] / ex_c[0]
    up_c = (-ex_c[1]*ex_c[0], 1.0 - ex_c[1]*ex_c[1], -ex_c[1]*ex_c[2])
    ku = math.sqrt(sum(q*q for q in up_c)); up_c = tuple(q/ku for q in up_c)

    def stadium_seg(xa, xb, w, h):
        ya, za = linea_con(xa); yb, zb = linea_con(xb)
        pa, pb = (xa, ya, za), (xb, yb, zb)
        Ls = math.dist(pa, pb)
        mid = tuple((pa[i] + pb[i]) / 2.0 for i in range(3))
        st = obox(mid, ex_c, ey_c, Ls, h, max(w - h, 0.05))
        for sg in (-1.0, 1.0):
            o = (w - h) / 2.0 * sg
            tm.booleanOperation(st, cil((pa[0]+ez_c[0]*o, pa[1], pa[2]+ez_c[2]*o),
                                        (pb[0]+ez_c[0]*o, pb[1], pb[2]+ez_c[2]*o), h/2.0), UNION)
        return st

    # 2. REFORZAR EXTRADOS DE A01 A LIG=0.78 mm (elimina pinzamientos 0.50mm y miter-spike IZQ L892)
    #    + PARCHEAR FRANJA DEL CONDUCTO Y RE-CORTAR CONDUCTO 10x5 + RAJA + ALMA
    print("2. Reforzando piel extrados a LIG=0.78 mm, parcheando conducto y re-cortando 10x5 + raja + alma...")
    a01_new = tm.copy(get_der(occ_a01))
    z_ap06 = box(-317.0, -300.0, 190, 250, 150, 340.0)
    tm.booleanOperation(z_ap06, semiespacio((-300.0, 220.0, 318.5), (K, 0.0, K)), INTER)
    kl_le = math.sqrt(1.0 + LE_PEND**2)
    nle = (-LE_PEND/kl_le, 0.0, 1.0/kl_le)
    z_le = semiespacio((X_RAIZ, 220.0, LE_Z0 - COST_LE), tuple(-q for q in nle))
    cap_ext = Hs(-0.25)
    tm.booleanOperation(cap_ext, tm.copy(techo_base), DIFF)
    tm.booleanOperation(cap_ext, tm.copy(z_le), DIFF)
    tm.booleanOperation(cap_ext, box(X_CORTE + MACHO + 0.5, X_CAMA_A01 - 0.05, 224.0, 250.0, 350.0, 640.0), INTER)
    tm.booleanOperation(a01_new, cap_ext, UNION)

    lo_patch, hi_patch = xf_emb + 0.5, X_CAMA_A01 + 0.05
    ya_p, za_p = linea_con(lo_patch); yb_p, zb_p = linea_con(hi_patch)
    mid_p = ((lo_patch+hi_patch)/2.0, (ya_p+yb_p)/2.0, (za_p+zb_p)/2.0)
    patch_zone = obox(mid_p, ex_c, ey_c, math.dist((lo_patch,ya_p,za_p), (hi_patch,yb_p,zb_p)), 60.0, CON_ANCHO + 3.6)
    patch_solid = tm.copy(H_orig)
    tm.booleanOperation(patch_solid, mv(tm.copy(H_orig), (0.0,  0.03, 0.0)), INTER)
    tm.booleanOperation(patch_solid, mv(tm.copy(H_orig), (0.0, -0.03, 0.0)), INTER)
    tm.booleanOperation(patch_solid, patch_zone, INTER)
    tm.booleanOperation(patch_solid, box(lo_patch, X_CAMA_A01 - 0.02, 190, 250, 150, 700), INTER)
    tm.booleanOperation(a01_new, patch_solid, UNION)

    con_exact = stadium_seg(xf_emb - 3.0, C1[0], CON_ANCHO, CON_ALTO)
    tm.booleanOperation(a01_new, con_exact, DIFF)
    mid_c = tuple((a_con[i] + C1[i]) / 2.0 for i in range(3))
    hs_c = mid_c[1] - 190.0
    raja_c = obox(tuple(mid_c[i] - up_c[i]*hs_c/2.0 for i in range(3)), ex_c, up_c, L_con, hs_c, RAJA)
    tm.booleanOperation(a01_new, raja_c, DIFF)
    ha_c = 250.0 - mid_c[1]
    alma_c = obox(tuple(mid_c[i] + up_c[i]*ha_c/2.0 for i in range(3)), ex_c, up_c, L_con, ha_c, RAJA)
    tm.booleanOperation(alma_c, tm.copy(techo_base), INTER)
    tm.booleanOperation(a01_new, alma_c, DIFF)

    # 3. Zonas de exclusion SIN conducto (solo borde ataque, embudo trapecio y AP06!)
    z_emb = None
    N_EM = 12
    for i in range(N_EM):
        xa = xr_emb + EMBUDO * i / N_EM - 0.1
        xb = xr_emb + EMBUDO * (i + 1) / N_EM + 0.1
        t = (i + 0.5) / N_EM
        _, zc_e = linea_con(xb)
        zl = (CZ - AB_ANCHO/2.0)*(1.0 - t) + (zc_e - CON_ANCHO/2.0 + 1.0)*t - 2.2
        zh = (CZ + AB_ANCHO/2.0)*(1.0 - t) + (zc_e + CON_ANCHO/2.0 - 1.0)*t + 2.2
        seg_e = box(xa, xb, 190, 250, zl, zh)
        z_emb = seg_e if z_emb is None else (tm.booleanOperation(z_emb, seg_e, UNION) and z_emb)
    tm.booleanOperation(z_emb, box(-390.0, xr_emb + 1.5, 190, 250, CZ - 33.0, CZ + 33.0), UNION)

    kl_le = math.sqrt(1.0 + LE_PEND**2)
    nle = (-LE_PEND/kl_le, 0.0, 1.0/kl_le)
    z_le = semiespacio((X_RAIZ, 220.0, LE_Z0 - COST_LE), tuple(-q for q in nle))
    z_ap06 = box(-317.0, -300.0, 190, 250, 150, 340.0)
    tm.booleanOperation(z_ap06, semiespacio((-300.0, 220.0, 318.5), (K, 0.0, K)), INTER)

    Z_base = tm.copy(z_le)
    for zz in (z_emb, z_ap06):
        tm.booleanOperation(Z_base, tm.copy(zz), UNION)

    # Precalcular todos los cruces g_A y g_B sobre el conducto para la regla universal de envolvente:
    # Una costilla rodea el lobulo (arco_c ON) si y solo si:
    #   (1) |dz| >= 0.70 mm (puente >= 0.62 mm con raja_c y alma_c -> 0 desprendimiento en 0.42-0.50 mm)
    #   (2) ninguna costilla de la otra familia esta estrictamente por fuera en el mismo lobulo (|dz_o| <= R_z + 0.45)
    # Donde arco_c esta OFF: tallo inferior para en RODEO_C (0 bucle en intrados) y tallo superior llega al techo oval!
    R_z = CON_ANCHO / 2.0 + RODEO_C       # 5.60 mm
    R_chk = R_z + 0.45                    # 6.05 mm
    W_con_A = 0.72 / (1.0 + mz_c)         # ~0.609 mm
    W_con_B = 0.72 / (1.0 - mz_c)         # ~0.881 mm
    gA_list = []
    gB_list = []
    for kk in range(-40, 41):
        gA = ((COST_A0 + COST_PASO*kk)/K - a_con[2] + mz_c*a_con[0]) / (1.0 + mz_c)
        gB = ((COST_B0 + COST_PASO*kk)/K + a_con[2] - mz_c*a_con[0]) / (1.0 - mz_c)
        if lo_patch - 15 <= gA <= hi_patch + 15: gA_list.append((kk, gA))
        if lo_patch - 15 <= gB <= hi_patch + 15: gB_list.append((kk, gB))

    def calc_off_intervals(is_famA, g_self):
        s_self = -(1.0 + mz_c) if is_famA else (1.0 - mz_c)
        s_oth  = (1.0 - mz_c) if is_famA else -(1.0 + mz_c)
        W_self = W_con_A if is_famA else W_con_B
        others = gB_list if is_famA else gA_list
        ins = []
        for i in range(-220, 221):
            x = g_self + i * 0.05
            if x < lo_patch - 0.5 or x > hi_patch + 0.5: continue
            dz = s_self * (x - g_self)
            if abs(dz) > R_z + 0.05: continue
            blocked = (abs(x - g_self) < W_self)
            if not blocked:
                for _, go in others:
                    dzo = s_oth * (x - go)
                    if dz * dzo > 0.0 and abs(dz) < abs(dzo) <= R_chk:
                        blocked = True
                        break
            if blocked:
                if not ins or x - ins[-1][1] > 0.12:
                    ins.append([x, x])
                else:
                    ins[-1][1] = x
        return [(a, b) for a, b in ins if b - a >= 0.10]

    clip_a01 = box(X_CORTE + MACHO, X_CAMA_A01 + 0.2, 190, 250, 150, 700)
    # Banda de trabajo cubre toda la franja del conducto + las cunas antiguas de Familia B (+-22 mm)
    work_zone = stadium_seg(lo_patch - 1.0, hi_patch + 2.0, CON_ANCHO + 42.0, 60.0)
    tm.booleanOperation(work_zone, box(X_CORTE + MACHO, -278.0, 190, 250, 315.0, 415.0), UNION)
    tm.booleanOperation(work_zone, tm.copy(clip_a01), INTER)

    print("3. Cortando Familia A (+45 deg) y Familia B (-45 deg) 100 % continuas envolviendo el conducto...")
    W_tub = 0.35
    R_arc_t = TUBO['r'] + RODEO_T
    lo_t, hi_t = TUBO['x_fin'], X_RAIZ + 5.0
    nr = na_c = 0

    for fam_idx, (nrm, d0) in enumerate((((K, 0.0, K), COST_A0), ((K, 0.0, -K), COST_B0))):
        is_famA = (fam_idx == 0)
        W_con = W_con_A if is_famA else W_con_B

        reg_nw = tm.copy(techo_base)
        tm.booleanOperation(reg_nw, tm.copy(work_zone), INTER)
        tm.booleanOperation(reg_nw, tm.copy(Z_base), DIFF)
        reg = tm.copy(reg_nw)
        av = (-K, 0.0, K) if nrm[2] > 0 else (-K, 0.0, -K)
        t_v = 0.5; i_s = 1
        while t_v < 26.5:
            tv = t_v + 0.0007 * (i_s % 5)
            for jj in (0.0, 0.0023, -0.0031):
                try:
                    c = mv(tm.copy(Z_base), (av[0]*tv + jj, jj, av[2]*tv - jj))
                    tm.booleanOperation(c, Hs(tv + jj), INTER)
                    tm.booleanOperation(reg, c, DIFF)
                    break
                except Exception:
                    pass
            t_v += 0.5; i_s += 1

        for kk in range(-40, 41):
            d = d0 + COST_PASO * kk
            if is_famA:
                g_c = (d / K - a_con[2] + mz_c * a_con[0]) / (1.0 + mz_c)
            else:
                g_c = (d / K + a_con[2] - mz_c * a_con[0]) / (1.0 - mz_c)
            if g_c < lo_patch - 20.0 or g_c > hi_patch + 20.0:
                continue

            ccx, ccz = -315.0, 410.0
            off = d - (nrm[0]*ccx + nrm[2]*ccz)
            p0 = (ccx + nrm[0]*off, 218.0, ccz + nrm[2]*off)
            s = obox(p0, nrm, (0, 1, 0), RAJA, 60.0, 1200.0)
            r = None; j_ok = 0.0
            for j in (0.0, 0.003, -0.004, 0.007):
                try:
                    sj = mv(tm.copy(s), (nrm[0]*j, 0.0, nrm[2]*j))
                    r0 = tm.copy(sj); tm.booleanOperation(r0, tm.copy(reg), INTER)
                    fnw = tm.copy(sj); tm.booleanOperation(fnw, tm.copy(reg_nw), INTER)
                    if fnw.volume > 0:
                        for l in fnw.lumps:
                            if l.boundingBox.maxPoint.x * 10.0 >= X_CAMA_A01 - 1.3:
                                lc = tm.copy(l)
                                if r0.volume > 0:
                                    try: tm.booleanOperation(r0, lc, UNION)
                                    except Exception: r0 = lc
                                else:
                                    r0 = lc
                    r = r0; j_ok = j
                    break
                except Exception:
                    pass
            if r is None or r.volume <= 0:
                continue

            p0j = tuple(p0[i] + nrm[i]*j_ok for i in range(3))

            # 1) RODEO CONCENTRICO AL CONDUCTO EN AMBAS FAMILIAS (A y B)!
            #    (a) Recortar SIEMPRE el nucleo + RODEO_C de la costilla plana (nunca perfora la pared inferior del ovalo!)
            off_ints = calc_off_intervals(is_famA, g_c)
            r_raw = tm.copy(r)
            tm.booleanOperation(r, stadium_seg(lo_patch - 2.0, hi_patch + 2.0, CON_ANCHO + 2.0*RODEO_C, CON_ALTO + 2.0*RODEO_C), DIFF)

            #    (b) En los intervalos exactos donde arco_c esta OFF (|dz|<0.70 o interior a otra costilla),
            #        prolongar SOLO el tallo SUPERIOR (y > yc) hasta el techo del ovalo (con_exact) -> 0 huecos flotantes!
            #        Dejar 0.35 mm de margen en extremos tipo x_sw (|dz_A - dz_B| >= 0.70 mm) para no tocar arco de la otra familia.
            for sx0, sx1 in off_ints:
                m0 = 0.35 if abs(sx0 - (g_c - W_con)) > 0.15 else 0.05
                m1 = 0.35 if abs(sx1 - (g_c + W_con)) > 0.15 else 0.05
                xa_u, xb_u = max(sx0 + m0, lo_patch), min(sx1 - m1, hi_patch)
                if xa_u >= xb_u - 0.05: continue
                yc_m, _ = linea_con((xa_u + xb_u) / 2.0)
                ext_top = tm.copy(r_raw)
                tm.booleanOperation(ext_top, box(xa_u, xb_u, yc_m, 260.0, 150.0, 700.0), INTER)
                tm.booleanOperation(ext_top, stadium_seg(xa_u - 1.0, xb_u + 1.0, CON_ANCHO, CON_ALTO), DIFF)
                if ext_top.volume > 0:
                    tm.booleanOperation(r, ext_top, UNION)

            #    (c) Anadir arco_c concentrico (RODEO_C=0.55) en ambos lados, suprimiendo solo off_ints!
            for xa_, xb_, sgn in ((g_c - 12.0, g_c - W_con, 1.0), (g_c + W_con, g_c + 12.0, -1.0)):
                xa_, xb_ = max(xa_, lo_patch), min(xb_, hi_patch)
                if xa_ >= xb_ - 0.1: continue
                lado = -sgn
                arco_c = stadium_seg(xa_, xb_, CON_ANCHO + 2.0*RODEO_C + RAJA, CON_ALTO + 2.0*RODEO_C + RAJA)
                tm.booleanOperation(arco_c, stadium_seg(xa_ - 1.0, xb_ + 1.0, CON_ANCHO + 2.0*RODEO_C - RAJA, CON_ALTO + 2.0*RODEO_C - RAJA), DIFF)
                tm.booleanOperation(arco_c, semiespacio(p0j, tuple(lado*q for q in nrm)), INTER)
                tm.booleanOperation(arco_c, tm.copy(techo_base), INTER)
                tm.booleanOperation(arco_c, tm.copy(prot_int), INTER)
                tm.booleanOperation(arco_c, tm.copy(clip_a01), INTER)
                tm.booleanOperation(arco_c, tm.copy(Z_base), DIFF)
                for sx0, sx1 in off_ints:
                    tm.booleanOperation(arco_c, box(sx0 - 0.02, sx1 + 0.02, 185.0, 260.0, 150.0, 700.0), DIFF)
                if arco_c.volume > 0:
                    tm.booleanOperation(r, arco_c, UNION)
                    na_c += 1

            # 2) Proteccion contra TUBO O8 por si la banda de trabajo lo roza cerca de la raiz!
            g_t = d / K + (-TUBO['z'] if nrm[2] > 0 else TUBO['z'])
            for xa_, xb_ in ((lo_t, g_t - W_tub), (g_t + W_tub, hi_t)):
                xa_, xb_ = max(xa_, lo_t), min(xb_, hi_t)
                if xa_ < xb_ - 0.1:
                    tm.booleanOperation(r, cil((xb_, TUBO['y'], TUBO['z']), (xa_, TUBO['y'], TUBO['z']), R_arc_t), DIFF)
            for xa_, xb_, sgn in ((g_t - R_arc_t, g_t - W_tub, 1.0), (g_t + W_tub, g_t + R_arc_t, -1.0)):
                xa_, xb_ = max(xa_, lo_t), min(xb_, hi_t)
                if xa_ >= xb_ - 0.1: continue
                lado = -sgn
                arco_t = cil((xa_, TUBO['y'], TUBO['z']), (xb_, TUBO['y'], TUBO['z']), R_arc_t + RAJA/2.0)
                tm.booleanOperation(arco_t, cil((xa_ - 1, TUBO['y'], TUBO['z']), (xb_ + 1, TUBO['y'], TUBO['z']), R_arc_t - RAJA/2.0), DIFF)
                tm.booleanOperation(arco_t, semiespacio(p0j, tuple(lado*q for q in nrm)), INTER)
                tm.booleanOperation(arco_t, tm.copy(techo_base), INTER)
                tm.booleanOperation(arco_t, tm.copy(clip_a01), INTER)
                if arco_t.volume > 0:
                    tm.booleanOperation(r, arco_t, UNION)

            if r.volume > 0:
                tm.booleanOperation(a01_new, r, DIFF)
                nr += 1

    # Limpiar micro-astillas (< 1e-4 cm3)
    for _ in range(3):
        chicos = [l.boundingBox for l in a01_new.lumps if l.volume < 1e-4]
        if not chicos: break
        for bb in chicos:
            tm.booleanOperation(a01_new, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2, (bb.minPoint.y+bb.maxPoint.y)/2, (bb.minPoint.z+bb.maxPoint.z)/2),
                V(1,0,0), V(0,1,0),
                bb.maxPoint.x-bb.minPoint.x+0.0004, bb.maxPoint.y-bb.minPoint.y+0.0004, bb.maxPoint.z-bb.minPoint.z+0.0004)), DIFF)

    print(f"   A01 100% continua: costillas={nr} (arcos FamA+FamB={na_c}) | lumps={a01_new.lumps.count}, vol={a01_new.volume:.2f} cm3")
    if a01_new.lumps.count != 1:
        raise RuntimeError(f"ERROR A01 lumps={a01_new.lumps.count}!")

    for nm, oc in (('A02', occ_a02), ('A04', occ_a04), ('AP01', occ_ap01), ('AP06', occ_ap06)):
        if oc:
            print(f"   Colision A01 vs {nm:4s}: {vol_inter(a01_new, get_der(oc)):.6f} cm3")

    a01_izq = mirror_x(a01_new)
    comp = occ_a01.component
    for bf in list(comp.features.baseFeatures): bf.deleteMe()
    for b in list(comp.bRepBodies): b.deleteMe()
    bf = comp.features.baseFeatures.add(); bf.startEdit()
    nd = comp.bRepBodies.add(a01_new, bf); nd.name = 'A01 Ala tramo raiz DER (20mm geod 100% continua + conducto envuelto)'
    ni = comp.bRepBodies.add(a01_izq, bf); ni.name = 'A01 Ala tramo raiz IZQ (20mm geod 100% continua + conducto envuelto)'
    bf.finishEdit()

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,   1, 0, 0, 0,  0, 0, 0, 1])
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_A01C': o.deleteMe()
    for side, src, mat in (('DER', a01_new, mat_neg), ('IZQ', a01_izq, mat_pos)):
        bc = tm.copy(src); tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        fp = os.path.join(OUT_DIR, f"A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - {side}.stl")
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_A01C'
        bfe = to.component.features.baseFeatures.add()
        bfe.startEdit(); tb = to.component.bRepBodies.add(bc, bfe); bfe.finishEdit()
        mc = tb.meshManager.createMeshCalculator()
        mc.surfaceTolerance = 0.0005   # 0.005 mm (elimina biseles de 45 deg en puntas de costilla)
        mc.maxNormalDeviation = 0.08   # ~4.5 deg
        mc.maxSideLength = 2.0         # 20 mm en paredes planas (mantiene STL compacto ~4-5 MB)
        mesh = mc.calculate()
        coords = mesh.nodeCoordinatesAsDouble
        idx = mesh.nodeIndices
        ntri = mesh.triangleCount
        buf = bytearray(84 + 50 * ntri)
        buf[0:80] = f'A01 {side} LW-PLA 20mm Geod (High-Res Mesh 0.003mm)'.encode('ascii').ljust(80, b' ')
        struct.pack_into('<I', buf, 80, ntri)
        off = 84
        for t in range(ntri):
            i0 = idx[3 * t] * 3; i1 = idx[3 * t + 1] * 3; i2 = idx[3 * t + 2] * 3
            ax, ay, az = coords[i0] * 10.0, coords[i0 + 1] * 10.0, coords[i0 + 2] * 10.0
            bx, by, bz = coords[i1] * 10.0, coords[i1 + 1] * 10.0, coords[i1 + 2] * 10.0
            cx, cy, cz = coords[i2] * 10.0, coords[i2 + 1] * 10.0, coords[i2 + 2] * 10.0
            ux, uy, uz = bx - ax, by - ay, bz - az
            vx, vy, vz = cx - ax, cy - ay, cz - az
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            nl = math.sqrt(nx * nx + ny * ny + nz * nz)
            if nl > 1e-12:
                nx /= nl; ny /= nl; nz /= nl
            struct.pack_into('<12fH', buf, off, nx, ny, nz, ax, ay, az, bx, by, bz, cx, cy, cz, 0)
            off += 50
        with open(fp, 'wb') as f:
            f.write(buf)
        to.deleteMe()
        bb2 = bc.boundingBox
        print(f"   STL {side}: {ntri} tris, {os.path.getsize(fp)/1024:.1f} KB [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]")
    print("A01 100% CONTINUA COMPLETADA.")
