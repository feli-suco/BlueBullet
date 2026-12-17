import adsk.core, adsk.fusion, math, os

def run(_context=""):
    """Intercala costillas geodésicas cruzadas +-45 deg a paso 20.0 mm (d0 + 20 + 40*k)
    directamente sobre los cuerpos definitivos A01 DER y A02 DER (y espeja a IZQ),
    preservando al 100 % el TE 1.15 mm, el cono reforzado C02 + cuna AP06, la unión A01<->A02
    y el macho Camino 2 A02<->A06 (sin tocar A06/A07).
    _context: 'a01', 'a02', o '' (ambos).
    """
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    exp_mgr = des.exportManager

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    # Constantes exactas de receta_ala.py
    XC = 38.38
    X_RAIZ, X_PUNTA = -69.25, -561.6
    PLACA_RAIZ = 2.5
    X_CAMA_A01 = X_RAIZ - PLACA_RAIZ     # -71.75
    X_CORTE, MACHO = -315.4, 5.5
    LE_Z0, LE_PEND = 621.6, 0.5759
    RAJA = 0.08
    LIG = 0.70
    COST_A0, COST_B0, COST_PASO = -228.33, -629.60, 40.0
    COST_LE = 2.0
    TUBO = dict(y=217.89, z=425.0, r=8.35 / 2.0, x_fin=-369.6)
    APARTE, RODEO = 1.5, 0.7
    C0, C1 = (-344.85, 220.7, 356.3), (-66.0, 217.2, 407.2)
    CON_ANCHO = 10.0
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

    # Localizar maestro y componentes definitivos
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
    occ_ap01 = find_occ(occ_02b, 'AP01.')
    occ_ap02 = find_occ(occ_02b, 'AP02.')
    occ_ap05 = find_occ(occ_02b, 'AP05.')
    occ_ap06 = find_occ(occ_02b, 'AP06.')

    def get_der(occ):
        for i in range(occ.component.bRepBodies.count):
            b = occ.component.bRepBodies.item(i)
            if b.boundingBox.minPoint.x * 10.0 < 0.0:
                return b
        return None

    # Construir techo perpendicular (exacto receta_ala.py: 25/45/60 deg en Y-Z)
    print("0. Calculando envolvente techo(LIG=0.70) y zonas de exclusion...")
    techo_base = Hs(-LIG)
    for ang in (25.0, 45.0, 60.0):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for sg in (1.0, -1.0):
            tm.booleanOperation(techo_base, mv(tm.copy(H_orig), (0.0, -LIG*ca, sg*LIG*sa)), INTER)
    banda_in = Hs(-LIG)
    tm.booleanOperation(banda_in, Hs(0.6), DIFF)
    tm.booleanOperation(techo_base, banda_in, UNION)

    # Zonas de exclusion comunes (exactas de receta_ala.py)
    kl_le = math.sqrt(1.0 + LE_PEND**2)
    nle = (-LE_PEND/kl_le, 0.0, 1.0/kl_le)
    z_le = semiespacio((X_RAIZ, 220.0, LE_Z0 - COST_LE), tuple(-q for q in nle))

    # Conducto servo
    ox_r = CX + AB_LARGO / 2.0
    ox_t = CX - AB_LARGO / 2.0
    xf_emb = ox_r + LABIO_RAIZ + EMBUDO
    f_c = (xf_emb - 3.0 - C0[0]) / (C1[0] - C0[0])
    a_con = (xf_emb - 3.0, C0[1] + (C1[1]-C0[1])*f_c, C0[2] + (C1[2]-C0[2])*f_c)
    L_con = math.dist(a_con, C1)
    ex_c = tuple((C1[i] - a_con[i]) / L_con for i in range(3))
    exh = (ex_c[0], 0.0, ex_c[2]); kh = math.hypot(exh[0], exh[2])
    exh = (exh[0]/kh, 0.0, exh[2]/kh)
    mid_c = tuple((a_con[i] + C1[i]) / 2.0 for i in range(3))
    z_con = obox((mid_c[0], 220.0, mid_c[2]), exh, (0, 1, 0), L_con * kh, 60.0, CON_ANCHO + 2.0 * APARTE)

    # Hueco servo
    punta_v = ox_t - (AB_ANCHO / 2.0)
    z_servo = box(punta_v - MARGEN_SERVO, xf_emb + MARGEN_SERVO, 190, 250, CZ - REB_RZ - MARGEN_SERVO, CZ + REB_RZ + MARGEN_SERVO)

    # Zona elevon (medida desde A04, A05, AP02 DER)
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
            c = tm.copy(b_el)
            tm.booleanOperation(c, semiespacio(q, tuple(-v for v in nb)), INTER)
            if c.volume > 1e-7: lo = s
            else: hi = s
        frente_el = max(frente_el, hi)
    m_el = frente_el + HOLGURA + MARGEN_BISAGRA
    z_elevon = semiespacio((A_bis[0] + nb[0]*m_el, 220.0, A_bis[2] + nb[2]*m_el), nb)
    tm.booleanOperation(z_elevon, box(X_PUNTA - 5.0, X_CORTE + MACHO + 8.0), INTER)
    print(f"   zona_elevon margen = {m_el:.2f} mm (frente={frente_el:.2f})")

    def add_mid_ribs(W, x_clip0, x_clip1, extra_zonas, cama_x=None):
        """Intercala SOLO las costillas intermedias d = d0 + 20.0 + 40.0 * kk en W (sube hacia -X)."""
        zonas = [z_le, z_con, z_servo, z_elevon] + list(extra_zonas)
        Z = tm.copy(zonas[0])
        for z in zonas[1:]:
            tm.booleanOperation(Z, tm.copy(z), UNION)
        wb = W.boundingBox
        clip_bx = box(x_clip0, x_clip1, wb.minPoint.y*10 - 5, wb.maxPoint.y*10 + 5, wb.minPoint.z*10 - 5, wb.maxPoint.z*10 + 5)

        costs = []
        for nrm, d0 in (((K, 0.0, K), COST_A0 + COST_PASO/2.0), ((K, 0.0, -K), COST_B0 + COST_PASO/2.0)):
            region_nw = tm.copy(techo_base)
            tm.booleanOperation(region_nw, tm.copy(clip_bx), INTER)
            tm.booleanOperation(region_nw, tm.copy(Z), DIFF)
            region = tm.copy(region_nw)
            av = (-K, 0.0, K) if nrm[2] > 0 else (-K, 0.0, -K)
            # Cunas de arranque a 45 deg (paso 0.5 mm hasta 26 mm -> rapido y exacto 45 deg!)
            t_v = 0.5
            i_step = 1
            while t_v < 26.5:
                tv = t_v + 0.0007 * (i_step % 5)
                for jj in (0.0, 0.0023, -0.0031):
                    try:
                        c = mv(tm.copy(Z), (av[0]*tv + jj, jj, av[2]*tv - jj))
                        tm.booleanOperation(c, Hs(tv + jj), INTER)
                        tm.booleanOperation(region, c, DIFF)
                        break
                    except Exception:
                        pass
                t_v += 0.5; i_step += 1

            for kk in range(-25, 26):
                d = d0 + COST_PASO * kk
                ccx, ccz = -315.0, 410.0
                off = d - (nrm[0]*ccx + nrm[2]*ccz)
                yc = (wb.minPoint.y + wb.maxPoint.y) * 5.0
                p0 = (ccx + nrm[0]*off, yc, ccz + nrm[2]*off)
                s = obox(p0, nrm, (0, 1, 0), RAJA, (wb.maxPoint.y - wb.minPoint.y)*10 + 20.0, 1200.0)
                sb = s.boundingBox
                if sb.maxPoint.x*10 < x_clip0 or sb.minPoint.x*10 > x_clip1:
                    continue
                for j in (0.0, 0.003, -0.004, 0.007):
                    try:
                        sj = mv(tm.copy(s), (nrm[0]*j, 0.0, nrm[2]*j))
                        r0 = tm.copy(sj); tm.booleanOperation(r0, tm.copy(region), INTER)
                        fnw = tm.copy(sj); tm.booleanOperation(fnw, tm.copy(region_nw), INTER)
                        if r0.volume > 0 or fnw.volume > 0:
                            costs.append(dict(nrm=nrm, d=d, p0=p0, j=j, r=r0, fnw=fnw))
                        break
                    except Exception:
                        pass

        # Restaurar trozos que nacen directo en la cama (sin cuna!)
        if cama_x is not None:
            for cf in costs:
                if cf['fnw'].volume <= 0: continue
                for l in cf['fnw'].lumps:
                    if l.boundingBox.maxPoint.x * 10.0 >= cama_x - 1.3:
                        lc = tm.copy(l)
                        if cf['r'].volume > 0:
                            try: tm.booleanOperation(cf['r'], lc, UNION)
                            except Exception: cf['r'] = lc
                        else:
                            cf['r'] = lc

        # Paso final: arcos concentricos alrededor de TUBO O8 + restar de W
        nr = na = 0
        R_arc = TUBO['r'] + RODEO
        lo_t, hi_t = TUBO['x_fin'], X_RAIZ + 5.0
        for cf in costs:
            r, nrm, d, p0, j = cf['r'], cf['nrm'], cf['d'], cf['p0'], cf['j']
            if r.volume <= 0: continue
            g = d / K + (-TUBO['z'] if nrm[2] > 0 else TUBO['z'])
            W_ = 0.35
            for xa_, xb_ in ((lo_t, g - W_), (g + W_, hi_t)):
                xa_, xb_ = max(xa_, lo_t), min(xb_, hi_t)
                if xa_ < xb_:
                    tm.booleanOperation(r, cil((xb_, TUBO['y'], TUBO['z']), (xa_, TUBO['y'], TUBO['z']), R_arc), DIFF)
            for xa_, xb_, sgn in ((g - R_arc, g - W_, 1.0), (g + W_, g + R_arc, -1.0)):
                xa_, xb_ = max(xa_, lo_t), min(xb_, hi_t)
                if xa_ >= xb_: continue
                lado = -sgn
                arco = cil((xa_, TUBO['y'], TUBO['z']), (xb_, TUBO['y'], TUBO['z']), R_arc + RAJA/2.0)
                tm.booleanOperation(arco, cil((xa_ - 1, TUBO['y'], TUBO['z']), (xb_ + 1, TUBO['y'], TUBO['z']), R_arc - RAJA/2.0), DIFF)
                p0j = tuple(p0[i] + nrm[i]*j for i in range(3))
                tm.booleanOperation(arco, semiespacio(p0j, tuple(lado*q for q in nrm)), INTER)
                tm.booleanOperation(arco, tm.copy(techo_base), INTER)
                tm.booleanOperation(arco, tm.copy(clip_bx), INTER)
                if arco.volume > 0:
                    tm.booleanOperation(r, arco, UNION); na += 1
            if r.volume > 0:
                tm.booleanOperation(W, r, DIFF); nr += 1

        # Quitar micro-astillas (< 1e-4 cm3)
        for _ in range(3):
            chicos = [l.boundingBox for l in W.lumps if l.volume < 1e-4]
            if not chicos: break
            for bb in chicos:
                tm.booleanOperation(W, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                    adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2, (bb.minPoint.y+bb.maxPoint.y)/2, (bb.minPoint.z+bb.maxPoint.z)/2),
                    V(1,0,0), V(0,1,0),
                    bb.maxPoint.x-bb.minPoint.x+0.0004, bb.maxPoint.y-bb.minPoint.y+0.0004, bb.maxPoint.z-bb.minPoint.z+0.0004)), DIFF)
        print(f"   Costillas intermedias anadidas: {nr} (arcos tubo={na}) | lumps={W.lumps.count}, vol={W.volume:.2f} cm3")
        if W.lumps.count != 1:
            raise RuntimeError(f"ERROR lumps={W.lumps.count} tras anadir costillas 20mm!")
        return W

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,   1, 0, 0, 0,  0, 0, 0, 1])

    def update_and_export(occ_tgt, b_der, name_tpl, stl_tpl):
        b_izq = mirror_x(b_der)
        comp = occ_tgt.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add(); bf.startEdit()
        nd = comp.bRepBodies.add(b_der, bf); nd.name = name_tpl.format(side='DER')
        ni = comp.bRepBodies.add(b_izq, bf); ni.name = name_tpl.format(side='IZQ')
        bf.finishEdit()
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_EXP_ALA20': o.deleteMe()
        for side, src, mat in (('DER', b_der, mat_neg), ('IZQ', b_izq, mat_pos)):
            bc = tm.copy(src); tm.transform(bc, mat)
            bb = bc.boundingBox
            mt = adsk.core.Matrix3D.create()
            mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
            tm.transform(bc, mt)
            fp = os.path.join(OUT_DIR, stl_tpl.format(side=side))
            to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            to.component.name = 'TEMP_EXP_ALA20'
            bfe = to.component.features.baseFeatures.add()
            bfe.startEdit(); to.component.bRepBodies.add(bc, bfe); bfe.finishEdit()
            opts = exp_mgr.createSTLExportOptions(to.component.bRepBodies.item(0), fp)
            opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            opts.sendToPrintUtility = False
            exp_mgr.execute(opts)
            to.deleteMe()
            bb2 = bc.boundingBox
            print(f"   STL {side}: {os.path.getsize(fp)/1024:.1f} KB [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]")

    mode = (_context or "").strip().lower()
    DO_A01 = (mode in ("", "a01"))
    DO_A02 = (mode in ("", "a02"))

    if DO_A01:
        print("1. Reforzando A01 (paso 40 -> 20 mm, preservando hembra 5.5 mm, TE 1.15 mm, cono C02 y AP06)...")
        b_a01_orig = get_der(occ_a01)
        if '20mm' in b_a01_orig.name:
            raise RuntimeError("A01 ya tiene costillado 20mm aplicado!")
        a01_new = tm.copy(b_a01_orig)
        # Proteger zona perno C02 + cuna AP06 (X <= -300 detras de Costilla A kk=6 x+z <= 18.5)
        z_ap06 = box(-317.0, -300.0, 190, 250, 150, 340.0)
        tm.booleanOperation(z_ap06, semiespacio((-300.0, 220.0, 318.5), (K, 0.0, K)), INTER)
        a01_new = add_mid_ribs(a01_new, X_CORTE + MACHO, X_CAMA_A01 + 0.2, [z_ap06], cama_x=X_CAMA_A01)
        # Colisiones A01
        for nm, oc in (('A02', occ_a02), ('A04', occ_a04), ('AP01', occ_ap01), ('AP06', occ_ap06)):
            if oc:
                print(f"   Colision A01 vs {nm:4s}: {vol_inter(a01_new, get_der(oc)):.6f} cm3")
        update_and_export(occ_a01, a01_new, 'A01 Ala tramo raiz {side} (20mm geod, TE 1.15mm, cono C02)',
                          'A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - {side}.stl')

    if DO_A02:
        print("2. Reforzando A02 (paso 40 -> 20 mm, preservando macho A01, TE 1.15 mm, servo AP05 y macho Camino 2 A06)...")
        b_a02_orig = get_der(occ_a02)
        if '20mm' in b_a02_orig.name:
            raise RuntimeError("A02 ya tiene costillado 20mm aplicado!")
        a02_new = tm.copy(b_a02_orig)
        # Proteger macho inferior 5.5 mm (X >= -316.2) -> costillas nuevas arrancan en cuna 45 deg justo encima del macho!
        z_macho_bot = box(-316.2, -305.0, 190, 250, 150, 700)
        a02_new = add_mid_ribs(a02_new, -560.0, -315.4, [z_macho_bot], cama_x=None)
        # Colisiones A02
        for nm, oc in (('A01', occ_a01), ('A06', occ_a06), ('A04', occ_a04), ('A05', occ_a05), ('AP05', occ_ap05)):
            if oc:
                print(f"   Colision A02 vs {nm:4s}: {vol_inter(a02_new, get_der(oc)):.6f} cm3")
        update_and_export(occ_a02, a02_new, 'A02 Ala tramo punta {side} (20mm geod, Camino 2 sin AP03)',
                          'A02. Ala tramo punta izq y der (2x LW-PLA costillado) - {side}.stl')

    print("REFUERZO ALAS 20 MM COMPLETADO.")
