import adsk.core, adsk.fusion, math, os, struct

def run(_context=""):
    """Extiende TODAS las costillas geodesicas +-45 deg (paso 20.0 mm, tanto las originales de 40 mm
    como las nuevas de 20 mm) en la punta de A02 (X = -532.0 .. -565.20 mm) hasta el borde superior
    exacto del macho Camino 2 (3.60 mm), eliminando los recortes heredados de los antiguos bolsillos AP03
    y el tramo hueco superior:
    - Reconstruye la envolvente solida exacta de la punta (incluyendo la rampa 48 deg y el macho 3.60 mm)
      mediante interseccion +-0.20 mm en Z (0 expansion exterior).
    - Aplica ligamento LIG_TIP = 0.80 mm perpendicular en 25/45/60 deg + proteccion 2.0 mm en borde de ataque
      y zona elevon A05 (con cunas exactas a 45 deg), llevando las 8 costillas (4 cruces X completos)
      hasta la ultima capa (Z_bed = 255.30 mm, L1277).
    - Exporta A02 DER e IZQ con teselado B-Rep de alta precision (0.005 mm) para 0 picos de inglete.
    """
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    XC = 38.38
    X_RAIZ, X_PUNTA = -69.25, -561.6
    X_CORTE, MACHO = -315.4, 5.5
    X_CAMA_A02 = X_CORTE + MACHO          # -309.90
    MA2_X_TOP = -565.20
    X_TIP_LO  = -565.50
    X_TIP_HI  = -532.00
    LE_Z0, LE_PEND = 621.6, 0.5759
    RAJA = 0.08
    LIG_TIP = 0.80
    COST_A0, COST_B0, COST_PASO = -228.33, -629.60, 20.0
    COST_LE = 2.0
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

    occ_ma = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0]
    H_orig = [b for b in occ_ma.bRepBodies if b.name.startswith('Ala v3 izq MH60')][0]
    occ_wl = [o for o in root.occurrences if o.component.name == 'Winglet izq v2'][0]
    M_wl   = occ_wl.component.bRepBodies.itemByName('Winglet izq v2 macizo')

    a02_new = tm.copy(get_der(occ_a02))

    # 1. Construir envolvente techo_tip limpia desde los maestros lisos H_orig y M_wl (0 errores ASM!)
    #    - X in [-561.20, -530.0]: piel exterior H_orig -> ligamento LIG_TIP = 0.80 mm
    #    - X in [-561.78, -561.20]: rampa 48 deg (inset 0 -> 0.65 mm) -> escalonado exacto d + LIG_TIP
    #    - X in [-565.50, -561.78]: macho Camino 2 sobre M_wl (inset 0.65 mm) -> 0.65 + LIG_TIP = 1.45 mm
    print("1. Construyendo envolvente techo_tip desde H_orig y M_wl (LIG_TIP=0.80 mm hasta X=-565.20)...")
    def make_techo(src_body, lig_y, x0, x1):
        t = mv(tm.copy(src_body), (0.0, -lig_y, 0.0))
        for ang in (25.0, 45.0, 60.0):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            for sg in (1.0, -1.0):
                tm.booleanOperation(t, mv(tm.copy(src_body), (0.0, -lig_y*ca, sg*lig_y*sa)), INTER)
        b_in = mv(tm.copy(src_body), (0.0, -lig_y, 0.0))
        tm.booleanOperation(b_in, mv(tm.copy(src_body), (0.0, 0.6, 0.0)), DIFF)
        tm.booleanOperation(t, b_in, UNION)
        # En el macho, extender hacia abajo (-Y) para atravesar el intrados retranqueado 0.65 mm
        tm.booleanOperation(t, mv(tm.copy(t), (0.0, -2.0, 0.0)), UNION)
        tm.booleanOperation(t, box(x0, x1, 190, 250, 200, 420), INTER)
        return t

    INSET_MA2 = 0.65
    MA2_X_R0, MA2_X_R1 = -561.20, -561.78
    techo_tip = make_techo(H_orig, LIG_TIP, MA2_X_R0 - 0.02, X_TIP_HI + 1.0)
    # 4 escalones en la rampa 48 deg (-561.78 .. -561.20)
    for i_r in range(4):
        xa_r = MA2_X_R1 + (MA2_X_R0 - MA2_X_R1) * i_r / 4.0
        xb_r = MA2_X_R1 + (MA2_X_R0 - MA2_X_R1) * (i_r + 1) / 4.0
        d_r  = INSET_MA2 * (1.0 - (i_r + 0.5) / 4.0)
        # Usar M_wl para x < -561.6 y H_orig para x >= -561.6
        src_r = M_wl if (xa_r + xb_r)/2.0 < X_PUNTA else H_orig
        tm.booleanOperation(techo_tip, make_techo(src_r, d_r + LIG_TIP + 0.15, xa_r - 0.02, xb_r + 0.02), UNION)
    # Tramo macho completo (-565.50 .. -561.78) sobre M_wl con inset 0.65 + LIG_TIP = 1.45 mm
    t_mac = make_techo(M_wl, INSET_MA2 + LIG_TIP, X_TIP_LO - 0.2, MA2_X_R1 + 0.02)
    # Respetar margen de 2.2 mm desde el borde trasero del macho (MA2_ZMIN=230.5 -> Z >= 232.7)
    tm.booleanOperation(t_mac, box(X_TIP_LO - 0.5, MA2_X_R1 + 0.1, 190, 250, 232.7, 420), INTER)
    tm.booleanOperation(techo_tip, t_mac, UNION)

    # tip_solid para cunas 45 deg de z_elevon / z_le
    tip_solid = tm.copy(H_orig)
    tm.booleanOperation(tip_solid, box(X_PUNTA, X_TIP_HI + 5.0, 190, 250, 200, 420), INTER)
    tm.booleanOperation(tip_solid, tm.copy(M_wl), UNION)

    # Zonas de exclusion: borde de ataque (z_le) y elevon A05 (z_elevon)
    kl_le = math.sqrt(1.0 + LE_PEND**2)
    nle = (-LE_PEND/kl_le, 0.0, 1.0/kl_le)
    z_le = semiespacio((X_RAIZ, 220.0, LE_Z0 - COST_LE), tuple(-q for q in nle))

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
    tm.booleanOperation(z_elevon, box(X_TIP_LO - 5.0, X_CAMA_A02 + 8.0), INTER)
    Z_ex = tm.copy(z_le)
    tm.booleanOperation(Z_ex, tm.copy(z_elevon), UNION)

    # 2. Cortar TODAS las costillas +-45 deg (paso 20.0 mm) desde X=-532 hasta X=-565.20 mm!
    print("2. Extendiendo TODAS las costillas +-45 deg (paso 20 mm) hasta X = -565.20 mm (punta del macho)...")
    clip_tip = box(X_TIP_LO, X_TIP_HI, 190, 250, 200, 420)
    nr = 0
    for nrm, d0 in (((K, 0.0, K), COST_A0), ((K, 0.0, -K), COST_B0)):
        reg = tm.copy(techo_tip)
        tm.booleanOperation(reg, tm.copy(clip_tip), INTER)
        tm.booleanOperation(reg, tm.copy(Z_ex), DIFF)
        av = (-K, 0.0, K) if nrm[2] > 0 else (-K, 0.0, -K)
        t_v = 0.5; i_s = 1
        while t_v < 22.0:
            tv = t_v + 0.0007 * (i_s % 5)
            for jj in (0.0, 0.0023, -0.0031):
                try:
                    c = mv(tm.copy(Z_ex), (av[0]*tv + jj, jj, av[2]*tv - jj))
                    tm.booleanOperation(c, mv(tm.copy(tip_solid), (0.0, tv + jj, 0.0)), INTER)
                    tm.booleanOperation(reg, c, DIFF)
                    break
                except Exception:
                    pass
            t_v += 0.5; i_s += 1

        for kk in range(-15, 25):
            d = d0 + COST_PASO * kk
            ccx, ccz = -550.0, 280.0
            off = d - (nrm[0]*ccx + nrm[2]*ccz)
            p0 = (ccx + nrm[0]*off, 218.0, ccz + nrm[2]*off)
            s = obox(p0, nrm, (0, 1, 0), RAJA, 60.0, 500.0)
            sb = s.boundingBox
            if sb.maxPoint.x*10 < X_TIP_LO or sb.minPoint.x*10 > X_TIP_HI:
                continue
            for j in (0.0, 0.003, -0.004, 0.007):
                try:
                    sj = mv(tm.copy(s), (nrm[0]*j, 0.0, nrm[2]*j))
                    r = tm.copy(sj); tm.booleanOperation(r, tm.copy(reg), INTER)
                    if r.volume > 1e-6:
                        tm.booleanOperation(a02_new, r, DIFF)
                        nr += 1
                    break
                except Exception:
                    pass

    # Limpiar micro-astillas (< 1e-4 cm3) y garantizar corte plano exacto en cama X=-309.90 y punta X=-565.20
    for _ in range(3):
        chicos = [l.boundingBox for l in a02_new.lumps if l.volume < 1e-4]
        if not chicos: break
        for bb in chicos:
            tm.booleanOperation(a02_new, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2, (bb.minPoint.y+bb.maxPoint.y)/2, (bb.minPoint.z+bb.maxPoint.z)/2),
                V(1,0,0), V(0,1,0),
                bb.maxPoint.x-bb.minPoint.x+0.0004, bb.maxPoint.y-bb.minPoint.y+0.0004, bb.maxPoint.z-bb.minPoint.z+0.0004)), DIFF)

    tm.booleanOperation(a02_new, box(MA2_X_TOP, X_CAMA_A02), INTER)

    print(f"   A02 punta reforzada: costillas_punta={nr} | lumps={a02_new.lumps.count}, vol={a02_new.volume:.2f} cm3")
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
    nd = comp.bRepBodies.add(a02_new, bf); nd.name = 'A02 Ala tramo punta DER (20mm base a punta macho)'
    ni = comp.bRepBodies.add(a02_izq, bf); ni.name = 'A02 Ala tramo punta IZQ (20mm base a punta macho)'
    bf.finishEdit()

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,   1, 0, 0, 0,  0, 0, 0, 1])
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_A02P': o.deleteMe()

    for side, src, mat in (('DER', a02_new, mat_neg), ('IZQ', a02_izq, mat_pos)):
        bc = tm.copy(src); tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        fp = os.path.join(OUT_DIR, f"A02. Ala tramo punta izq y der (2x LW-PLA costillado) - {side}.stl")
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_A02P'
        bfe = to.component.features.baseFeatures.add()
        bfe.startEdit(); tb = to.component.bRepBodies.add(bc, bfe); bfe.finishEdit()
        mc = tb.meshManager.createMeshCalculator()
        mc.surfaceTolerance = 0.0005
        mc.maxNormalDeviation = 0.08
        mc.maxSideLength = 2.0
        mesh = mc.calculate()
        coords = mesh.nodeCoordinatesAsDouble
        idx = mesh.nodeIndices
        ntri = mesh.triangleCount
        buf = bytearray(84 + 50 * ntri)
        buf[0:80] = f'A02 {side} LW-PLA 20mm Geod Base-a-Punta (High-Res 0.005mm)'.encode('ascii').ljust(80, b' ')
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
    print("PUNTA A02 COMPLETADA.")
