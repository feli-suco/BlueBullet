import adsk.core, adsk.fusion, math, os

def run(_context=""):
    """Corrige dos puntos en la base (macho 5.5 mm, Z_bed = 0) de A02 (DER e IZQ):
    1. Engrosa la pared inferior del embudo del servo en los primeros 1.5 mm del chaflan del macho
       (X = -311.5 .. -309.9 mm) de 0.25 mm -> 0.90 mm para que la Capa 1 imprima el contorno exterior
       100 % continuo (sin zona omitida por el laminador!).
    2. Arranca TODAS las costillas intermedias de 20 mm desde la Capa 1 (X = -309.90 mm, cama_x)
       respetando el ligamento exacto (d + LIG_MACHO = 0.70 mm) del macho escalonado, sin rampas vacias en la base!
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
    X_CORTE, MACHO, MACHO_IN, CHAFLAN = -315.4, 5.5, 0.60, 0.80
    X_CAMA_A02 = X_CORTE + MACHO          # -309.90
    LE_Z0, LE_PEND = 621.6, 0.5759
    RAJA = 0.08
    LIG = 0.70
    LIG_MACHO = 0.70
    COST_A0, COST_B0, COST_PASO = -228.33, -629.60, 40.0
    COST_LE = 2.0
    TUBO = dict(y=217.89, z=425.0, r=8.35 / 2.0, x_fin=-369.6)
    RODEO = 0.70
    C0, C1 = (-344.85, 220.7, 356.3), (-66.0, 217.2, 407.2)
    CX, CZ = -344.85, 356.3
    AB_LARGO, AB_ANCHO = 38.25, 43.5
    REB_RZ = 30.5
    LABIO_RAIZ, EMBUDO, MARGEN_SERVO = 2.5, 36.0, 2.5
    BISAGRA_A, BISAGRA_PEND = (-316.2, 323.2), 0.381
    HOLGURA, MARGEN_BISAGRA = 0.3, 2.5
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
    def inset_yz(body, d):
        r = tm.copy(body)
        if d <= 0: return r
        kd = d * K
        for v in ((0,d,0), (0,-d,0), (0,0,d), (0,0,-d), (0,kd,kd), (0,kd,-kd), (0,-kd,kd), (0,-kd,-kd)):
            tm.booleanOperation(r, mv(tm.copy(body), v), INTER)
        return r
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
    occ_a05  = find_occ(occ_02a, 'A05.')
    occ_a06  = find_occ(occ_02a, 'A06.')
    occ_ap02 = find_occ(occ_02b, 'AP02.')
    occ_ap05 = find_occ(occ_02b, 'AP05.')
    def get_der(occ):
        for i in range(occ.component.bRepBodies.count):
            b = occ.component.bRepBodies.item(i)
            if b.boundingBox.minPoint.x * 10.0 < 0.0:
                return b
        return None

    a02_new = tm.copy(get_der(occ_a02))
    print(f"1. Engrosando pared inferior del embudo en la base del macho A02 (X=-312.5..-309.9 -> pared >= 0.90 mm en Capa 1)...")

    # Reconstruir exactamente la losa escalonada del macho (receta_ala.py lineas 567-575)
    losa = tm.copy(H_orig)
    tm.booleanOperation(losa, box(X_CORTE - MACHO_IN - 0.5, X_CAMA_A02 + 0.5), INTER)
    n_sc = 6
    esc = [(X_CORTE - MACHO_IN*(i+1)/n_sc, X_CORTE - MACHO_IN*i/n_sc, MACHO_IN*(1.0 - i/n_sc)) for i in range(n_sc)]
    esc.append((X_CORTE, X_CAMA_A02 - CHAFLAN, MACHO_IN))
    esc += [(X_CAMA_A02 - CHAFLAN + CHAFLAN*i/4.0, X_CAMA_A02 - CHAFLAN + CHAFLAN*(i+1)/4.0, MACHO_IN + CHAFLAN*(i+0.5)/4.0) for i in range(4)]

    # Relleno limpio en la pared inferior del embudo en la zona del chaflan (X = -312.5 .. -309.9, Z = 330..390)
    # En el chaflan (d=0.6..1.4 mm), garantiza espesor de pared inferior >= 0.95 mm (Hs(d + 0.95)) y rampa suave 45 deg!
    WALL_BOT_MIN = 0.95
    for xa, xb, d in esc:
        if xb <= X_CAMA_A02 - CHAFLAN - 0.5:
            continue
        # Piel del macho en este escalon con inset 0.02 mm para evitar caras coplanares ASM
        s_lip = inset_yz(losa, d + 0.02)
        tm.booleanOperation(s_lip, box(xa - 0.05, xb + 0.02, 190, 250, 330.0, 392.0), INTER)
        # Quedarse solo con la capa inferior de espesor WALL_BOT_MIN (0.95 mm)
        tm.booleanOperation(s_lip, Hs(d + WALL_BOT_MIN), DIFF)
        if s_lip.volume > 1e-5:
            tm.booleanOperation(a02_new, s_lip, UNION)
    # Suavizar el escalon superior del relleno a 45 deg hacia -X (X = -311.5 .. -310.7)
    s_tr = inset_yz(losa, MACHO_IN + 0.02)
    tm.booleanOperation(s_tr, box(X_CAMA_A02 - CHAFLAN - 1.2, X_CAMA_A02 - CHAFLAN + 0.05, 190, 250, 330.0, 392.0), INTER)
    tm.booleanOperation(s_tr, Hs(MACHO_IN + WALL_BOT_MIN + 0.2), DIFF)
    if s_tr.volume > 1e-5:
        tm.booleanOperation(a02_new, s_tr, UNION)

    # Re-cortar la raja estrecha (0.08 mm) del embudo a lo largo de la linea del conducto para mantener la cavidad abierta a la espiral!
    ox_r = CX + AB_LARGO / 2.0
    xf_emb = ox_r + LABIO_RAIZ + EMBUDO
    def linea_con(x):
        f = (x - C0[0]) / (C1[0] - C0[0])
        return C0[1] + (C1[1]-C0[1])*f, C0[2] + (C1[2]-C0[2])*f
    y0f, z0f = linea_con(ox_r - 1.0); y1f, z1f = linea_con(xf_emb + 1.0)
    Lf = math.hypot(xf_emb + 2.0 - ox_r, z1f - z0f)
    ef = ((xf_emb + 2.0 - ox_r)/Lf, 0.0, (z1f - z0f)/Lf)
    fs = obox(((ox_r - 1.0 + xf_emb + 1.0)/2.0, 208.0, (z0f + z1f)/2.0), ef, (0, 1, 0), Lf, 36.0, RAJA)
    tm.booleanOperation(fs, box(X_CORTE - 1.0, X_CAMA_A02 + 0.5, 190, 224.0, 330.0, 392.0), INTER)
    tm.booleanOperation(a02_new, fs, DIFF)

    print("2. Arrancando TODAS las costillas intermedias de 20 mm desde la Capa 1 (X = -309.90 mm) en A02...")
    # Envolvente techo(LIG) para la zona general (X <= X_CORTE - MACHO_IN) + techo escalonado del macho (X > X_CORTE - MACHO_IN)
    techo_gen = Hs(-LIG)
    for ang in (25.0, 45.0, 60.0):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for sg in (1.0, -1.0):
            tm.booleanOperation(techo_gen, mv(tm.copy(H_orig), (0.0, -LIG*ca, sg*LIG*sa)), INTER)
    banda_in = Hs(-LIG)
    tm.booleanOperation(banda_in, Hs(0.6), DIFF)
    tm.booleanOperation(techo_gen, banda_in, UNION)

    techo_a02 = tm.copy(techo_gen)
    tm.booleanOperation(techo_a02, box(-360.0, X_CORTE - MACHO_IN), INTER)
    for xa, xb, d in esc:
        t_sc = mv(tm.copy(H_orig), (0.0, -(d + LIG_MACHO), 0.0))
        # Tambien proteger borde de ataque del macho en -Z!
        tm.booleanOperation(t_sc, mv(tm.copy(H_orig), (0.0, -(d + LIG_MACHO)*K, -(d + LIG_MACHO)*K)), INTER)
        tm.booleanOperation(t_sc, box(xa - 0.01, xb + 0.01), INTER)
        tm.booleanOperation(techo_a02, t_sc, UNION)

    # Zonas de exclusion (SIN z_macho_bot -> costillas arrancan directo en la cama X = -309.90!)
    kl_le = math.sqrt(1.0 + LE_PEND**2)
    nle = (-LE_PEND/kl_le, 0.0, 1.0/kl_le)
    z_le = semiespacio((X_RAIZ, 220.0, LE_Z0 - COST_LE), tuple(-q for q in nle))

    ox_t = CX - AB_LARGO / 2.0
    punta_v = ox_t - (AB_ANCHO / 2.0)
    z_servo = box(punta_v - MARGEN_SERVO, xf_emb + MARGEN_SERVO, 190, 250, CZ - REB_RZ - MARGEN_SERVO, CZ + REB_RZ + MARGEN_SERVO)

    kl_b = math.sqrt(1.0 + BISAGRA_PEND**2)
    nb = (-BISAGRA_PEND/kl_b, 0.0, 1.0/kl_b)
    A_bis = (BISAGRA_A[0], 220.0, BISAGRA_A[1])
    frente_el = 0.0
    for oc_el in (occ_a04, occ_a05, occ_ap02):
        b_el = get_der(oc_el) if oc_el else None
        if b_el is None: continue
        lo, hi = 0.0, 12.0
        for _ in range(12):
            s = (lo + hi) / 2.0
            q = (A_bis[0] + nb[0]*s, A_bis[1], A_bis[2] + nb[2]*s)
            c = tm.copy(b_el); tm.booleanOperation(c, semiespacio(q, tuple(-v for v in nb)), INTER)
            if c.volume > 1e-7: lo = s
            else: hi = s
        frente_el = max(frente_el, hi)
    m_el = frente_el + HOLGURA + MARGEN_BISAGRA
    z_elevon = semiespacio((A_bis[0] + nb[0]*m_el, 220.0, A_bis[2] + nb[2]*m_el), nb)
    tm.booleanOperation(z_elevon, box(X_PUNTA - 5.0, X_CAMA_A02 + 8.0), INTER)

    Z_ex = tm.copy(z_le)
    for zz in (z_servo, z_elevon):
        tm.booleanOperation(Z_ex, tm.copy(zz), UNION)

    # Recortar SOLO la banda inferior de A02 (X = -345 .. -309.90) donde antes faltaban las costillas de 20mm en la base!
    clip_bot = box(-345.0, X_CAMA_A02 + 0.2, 190, 250, 150, 700)
    R_arc = TUBO['r'] + RODEO
    lo_t, hi_t = TUBO['x_fin'], X_RAIZ + 5.0
    nr = na = 0

    for nrm, d0 in (((K, 0.0, K), COST_A0 + COST_PASO/2.0), ((K, 0.0, -K), COST_B0 + COST_PASO/2.0)):
        reg_nw = tm.copy(techo_a02)
        tm.booleanOperation(reg_nw, tm.copy(clip_bot), INTER)
        tm.booleanOperation(reg_nw, tm.copy(Z_ex), DIFF)
        reg = tm.copy(reg_nw)
        av = (-K, 0.0, K) if nrm[2] > 0 else (-K, 0.0, -K)
        t_v = 0.5; i_s = 1
        while t_v < 26.5:
            tv = t_v + 0.0007 * (i_s % 5)
            for jj in (0.0, 0.0023, -0.0031):
                try:
                    c = mv(tm.copy(Z_ex), (av[0]*tv + jj, jj, av[2]*tv - jj))
                    tm.booleanOperation(c, Hs(tv + jj), INTER)
                    tm.booleanOperation(reg, c, DIFF)
                    break
                except Exception:
                    pass
            t_v += 0.5; i_s += 1

        for kk in range(-25, 26):
            d = d0 + COST_PASO * kk
            ccx, ccz = -315.0, 410.0
            off = d - (nrm[0]*ccx + nrm[2]*ccz)
            p0 = (ccx + nrm[0]*off, 218.0, ccz + nrm[2]*off)
            s = obox(p0, nrm, (0, 1, 0), RAJA, 60.0, 1200.0)
            sb = s.boundingBox
            if sb.maxPoint.x*10 < -345.0 or sb.minPoint.x*10 > X_CAMA_A02 + 0.2:
                continue
            r = None; j_ok = 0.0
            for j in (0.0, 0.003, -0.004, 0.007):
                try:
                    sj = mv(tm.copy(s), (nrm[0]*j, 0.0, nrm[2]*j))
                    r0 = tm.copy(sj); tm.booleanOperation(r0, tm.copy(reg), INTER)
                    fnw = tm.copy(sj); tm.booleanOperation(fnw, tm.copy(reg_nw), INTER)
                    # Restaurar trozos que tocan la cama X_CAMA_A02 = -309.90 -> arrancan desde Capa 1!
                    if fnw.volume > 0:
                        for l in fnw.lumps:
                            if l.boundingBox.maxPoint.x * 10.0 >= X_CAMA_A02 - 1.3:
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

            g = d / K + (-TUBO['z'] if nrm[2] > 0 else TUBO['z'])
            W_ = 0.35
            for xa_, xb_ in ((lo_t, g - W_), (g + W_, hi_t)):
                xa_, xb_ = max(xa_, lo_t), min(xb_, hi_t)
                if xa_ < xb_ - 0.1:
                    tm.booleanOperation(r, cil((xb_, TUBO['y'], TUBO['z']), (xa_, TUBO['y'], TUBO['z']), R_arc), DIFF)
            for xa_, xb_, sgn in ((g - R_arc, g - W_, 1.0), (g + W_, g + R_arc, -1.0)):
                xa_, xb_ = max(xa_, lo_t), min(xb_, hi_t)
                if xa_ >= xb_ - 0.1: continue
                lado = -sgn
                arco = cil((xa_, TUBO['y'], TUBO['z']), (xb_, TUBO['y'], TUBO['z']), R_arc + RAJA/2.0)
                tm.booleanOperation(arco, cil((xa_ - 1, TUBO['y'], TUBO['z']), (xb_ + 1, TUBO['y'], TUBO['z']), R_arc - RAJA/2.0), DIFF)
                p0j = tuple(p0[i] + nrm[i]*j_ok for i in range(3))
                tm.booleanOperation(arco, semiespacio(p0j, tuple(lado*q for q in nrm)), INTER)
                tm.booleanOperation(arco, tm.copy(techo_a02), INTER)
                tm.booleanOperation(arco, tm.copy(clip_bot), INTER)
                if arco.volume > 0:
                    tm.booleanOperation(r, arco, UNION); na += 1

            if r.volume > 0:
                tm.booleanOperation(a02_new, r, DIFF); nr += 1

    for _ in range(3):
        chicos = [l.boundingBox for l in a02_new.lumps if l.volume < 1e-4]
        if not chicos: break
        for bb in chicos:
            tm.booleanOperation(a02_new, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2, (bb.minPoint.y+bb.maxPoint.y)/2, (bb.minPoint.z+bb.maxPoint.z)/2),
                V(1,0,0), V(0,1,0),
                bb.maxPoint.x-bb.minPoint.x+0.0004, bb.maxPoint.y-bb.minPoint.y+0.0004, bb.maxPoint.z-bb.minPoint.z+0.0004)), DIFF)

    # Recorte exacto en cama X = -309.90 y refuerzo local 0.88 mm SOLO delante del elevon/servo en X=-372.4 y -442.7
    tm.booleanOperation(a02_new, box(-570.0, X_CAMA_A02), INTER)
    for xc_p, z0_p, z1_p in ((-372.4, 390.0, 460.0), (-442.7, 340.0, 420.0)):
        top_p = tm.copy(H_orig)
        tm.booleanOperation(top_p, mv(tm.copy(H_orig), (0, -0.02, 0)), INTER)
        tm.booleanOperation(top_p, mv(tm.copy(H_orig), (0, -0.88, 0)), DIFF)
        tm.booleanOperation(top_p, box(xc_p - 1.5, xc_p + 1.5, 215.0, 245.0, z0_p, z1_p), INTER)
        if top_p.volume > 1e-6:
            tm.booleanOperation(a02_new, top_p, UNION)

    print(f"   A02 base corregida: costillas_base={nr} (arcos={na}) | lumps={a02_new.lumps.count}, vol={a02_new.volume:.2f} cm3")
    if a02_new.lumps.count != 1:
        raise RuntimeError(f"ERROR A02 lumps={a02_new.lumps.count}!")

    for nm, oc in (('A01', occ_a01), ('A06', occ_a06), ('A04', occ_a04), ('A05', occ_a05), ('AP05', occ_ap05)):
        if oc:
            print(f"   Colision A02 vs {nm:4s}: {vol_inter(a02_new, get_der(oc)):.6f} cm3")

    a02_izq = mirror_x(a02_new)
    comp = occ_a02.component
    for bf in list(comp.features.baseFeatures): bf.deleteMe()
    for b in list(comp.bRepBodies): b.deleteMe()
    bf = comp.features.baseFeatures.add(); bf.startEdit()
    nd = comp.bRepBodies.add(a02_new, bf); nd.name = 'A02 Ala tramo punta DER (20mm desde Capa 1, base embudo solida)'
    ni = comp.bRepBodies.add(a02_izq, bf); ni.name = 'A02 Ala tramo punta IZQ (20mm desde Capa 1, base embudo solida)'
    bf.finishEdit()

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,   1, 0, 0, 0,  0, 0, 0, 1])
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_A02B': o.deleteMe()
    for side, src, mat in (('DER', a02_new, mat_neg), ('IZQ', a02_izq, mat_pos)):
        bc = tm.copy(src); tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        fp = os.path.join(OUT_DIR, f"A02. Ala tramo punta izq y der (2x LW-PLA costillado) - {side}.stl")
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_A02B'
        bfe = to.component.features.baseFeatures.add()
        bfe.startEdit(); to.component.bRepBodies.add(bc, bfe); bfe.finishEdit()
        opts = exp_mgr.createSTLExportOptions(to.component.bRepBodies.item(0), fp)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        to.deleteMe()
        bb2 = bc.boundingBox
        print(f"   STL {side}: {os.path.getsize(fp)/1024:.1f} KB [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]")
    print("CORRECCION BASE A02 COMPLETADA.")
