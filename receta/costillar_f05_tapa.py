import adsk.core, adsk.fusion, os, math, struct

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    x_tapa0, x_tapa1 = XC - 38.0, XC + 38.0
    z_tapa_back = 461.8
    z_tapa_front = 659.6
    RAJA = 0.04     # ranura estrecha 0.04 mm (2x mas junta que 0.08 mm -> ambas paredes de cada costilla sueldan entre si en LW-PLA; abierta 100% con slice_closing_radius=0)
    LIG = 0.74      # ligamento isotropico 0.74 mm -> soldadura real +0.16 mm en 0.45 mm (+0.10 mm en 0.42 mm, +0.26 mm en 0.50 mm) sin pinzamientos al incidir a 72-90 deg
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
        r = tm.copy(b); k = d * 0.7071
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (k, k), (-k, k), (k, -k), (-k, -k)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r

    print("1. Construyendo arco base F05 (Tapa bahia, frente-en-cama Z=659.6 -> 461.8)...")
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_full = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    f_tapa_z = tm.copy(F_full)
    tm.booleanOperation(f_tapa_z, box(x_tapa0 - 2.0, x_tapa1 + 2.0, 228.0, 265.0, z_tapa_back - 3.0, z_tapa_front + 3.0), INTER)

    tapa_ext = tm.copy(f_tapa_z)
    tm.booleanOperation(tapa_ext, box(x_tapa0 + 0.40, x_tapa1 - 0.40, 234.40, 265.0, z_tapa_back, z_tapa_front), INTER)
    tapa_base = tm.copy(tapa_ext)

    # Arco interior abierto (5.5 mm en arco, 2.8 mm en faldas laterales)
    cav_tapa_arco = inset_fast(f_tapa_z, 5.5)
    tm.booleanOperation(cav_tapa_arco, box(x_tapa0 + 3.2, x_tapa1 - 3.2, 230.0, 265.0, z_tapa_back - 2.0, z_tapa_front + 2.0), INTER)
    tm.booleanOperation(tapa_base, cav_tapa_arco, DIFF)

    # Cajeado delantero autocentrado para FP06 (deja 2.2 mm de techo + rampa 45 deg atras en Z=615.5)
    f_front_sl = tm.copy(F_full)
    tm.booleanOperation(f_front_sl, box(XC - 16.0, XC + 16.0, 235.0, 265.0, 608.0, z_tapa_front + 3.0), INTER)
    cav_22 = inset_fast(f_front_sl, 2.2)
    cajeado_p7 = box(XC - 10.8, XC + 10.8, 240.0, 265.0, 611.0, z_tapa_front + 2.0)
    tm.booleanOperation(cajeado_p7, cav_22, INTER)
    tm.booleanOperation(cajeado_p7, semi((XC, 250.0, 615.5), (0.0, K, -K)), DIFF)
    tm.booleanOperation(tapa_base, cajeado_p7, DIFF)

    # Cajeado trasero autocentrado para FP05 (rampa 45 deg delante en Z=474.5)
    f_back_sl = tm.copy(F_full)
    tm.booleanOperation(f_back_sl, box(XC - 14.0, XC + 14.0, 232.0, 265.0, z_tapa_back - 3.0, 480.0), INTER)
    cav_28 = inset_fast(f_back_sl, 2.8)
    cajeado_p9 = box(XC - 9.7, XC + 9.7, 235.0, 265.0, z_tapa_back - 1.0, 478.0)
    tm.booleanOperation(cajeado_p9, cav_28, INTER)
    tm.booleanOperation(cajeado_p9, semi((XC, 241.0, 474.5), (0.0, K, K)), DIFF)
    tm.booleanOperation(tapa_base, cajeado_p9, DIFF)

    # Guia de corte exterior (NO pasante, prof 0.35 mm) para el tirador del pestillo (Z=632..649)
    guia_tirador = box(XC - 5.4, XC + 5.4, 249.0, 265.0, 632.0, 649.0)
    tm.booleanOperation(guia_tirador, mv(tm.copy(f_front_sl), 0, -0.35, 0), DIFF)
    tm.booleanOperation(tapa_base, guia_tirador, DIFF)

    print("2. Generando 13 costillas verticales de techo (72-90 deg) + 6 horizontales de falda (90 deg) con RAJA=0.04, LIG=0.74...")
    # Limite interior ISOTROPICO exacto de la piel exterior (0.74 mm en techo curvo, laterales exteriores y base Y=234.4)
    tapa_open_bot = tm.copy(f_tapa_z)
    for dy in (-3.0, -7.0, -14.0):
        tm.booleanOperation(tapa_open_bot, mv(tm.copy(f_tapa_z), 0, dy, 0), UNION)
    techo_tapa = mv(tm.copy(tapa_open_bot), 0.0, -LIG, 0.0)
    for dx, dy, dz in (
        ( LIG,       0.0,       0.0),
        (-LIG,       0.0,       0.0),
        ( LIG * K,  -LIG * K,   0.0),
        (-LIG * K,  -LIG * K,   0.0),
        ( 0.0,      -LIG * K,  -LIG * K),
        ( 0.0,      -LIG * K,   LIG * K),
    ):
        techo_tapa = b_op(techo_tapa, mv(tm.copy(tapa_open_bot), dx, dy, dz), INTER)

    # Region valida para las costillas: todo el interior de la tapa hasta LIG=0.74 mm de cualquier piel exterior
    reg_tapa = box(x_tapa0 + 0.40 + LIG, x_tapa1 - 0.40 - LIG, 234.40 + LIG, 265.0, z_tapa_back - 1.0, z_tapa_front + 1.0)
    tm.booleanOperation(reg_tapa, techo_tapa, INTER)

    # A) 13 costillas VERTICALES en el techo curvo (incidencia 72-90 deg, NUNCA cruzan la esquina techo-falda!)
    #    - 0.0: nace a 45 deg tras el cajeado delantero FP06 (Z < 615.5) evitando guia_tirador (XC +- 5.4)
    #    - +-6.5: 1.1 mm fuera de guia_tirador, cruza techo de 2.2 mm sobre FP06 y 2.8 mm sobre FP05 sin escalones
    #    - +-12.2, +-17.6, +-23.0, +-28.4, +-33.0: altura completa L1..L989 dentro de cav_tapa_arco (XC +- 34.8)
    xs_techo = [-33.0, -28.4, -23.0, -17.6, -12.2, -6.5, 0.0, 6.5, 12.2, 17.6, 23.0, 28.4, 33.0]
    n_ribs_v = 0
    for dx_rib in xs_techo:
        xr = XC + dx_rib
        s = box(xr - RAJA / 2.0, xr + RAJA / 2.0, 232.0, 265.0, z_tapa_back - 2.0, z_tapa_front + 2.0)
        tm.booleanOperation(s, tm.copy(reg_tapa), INTER)
        if abs(dx_rib) < 0.5:
            # La costilla central deja libre el tirador (Z >= 615.5) y nace a 45 deg en la rampa de cajeado_p7
            tm.booleanOperation(s, semi((XC, 250.5, 615.5), (0.0, K, K)), DIFF)
            tm.booleanOperation(s, box(XC - 2.0, XC + 2.0, 230.0, 265.0, 617.0, z_tapa_front + 2.0), DIFF)
        if s.volume > 0.0005:
            tm.booleanOperation(tapa_base, s, DIFF)
            n_ribs_v += 1

    # B) 3+3 costillas HORIZONTALES en las faldas laterales (incidencia EXACTA 90 deg contra la pared vertical!)
    #    Retraen suavemente a 45 deg hacia el interior (x_inner = XC +- 34.8) >= 2.5 mm antes de que el arco interior
    #    baje hasta su altura -> 0 cruces con la esquina techo-falda (L686/L867 geometricamente imposibles!)
    x_in_L = x_tapa0 + 3.20   # XC - 34.80
    x_in_R = x_tapa1 - 3.20   # XC + 34.80
    falda_specs = [
        (236.8, 492.0),   # 2.4 mm sobre base -> activa L1..L838 (168 mm), 2.5 mm bajo arco interior al retraer
        (239.6, 522.0),   # 5.2 mm sobre base -> activa L1..L688 (138 mm), 3.0 mm bajo arco interior al retraer
        (242.4, 562.0),   # 8.0 mm sobre base -> activa L1..L488 ( 98 mm), 3.3 mm bajo arco interior al retraer
    ]
    n_ribs_h = 0
    for y_rib, z_end in falda_specs:
        # Lado izquierdo (X < XC): desde x_tapa0 hasta x_in_L + 1.0 (entra en cavidad interior)
        sL = box(x_tapa0, x_in_L + 1.0, y_rib - RAJA / 2.0, y_rib + RAJA / 2.0, z_end - 1.0, z_tapa_front + 2.0)
        tm.booleanOperation(sL, tm.copy(reg_tapa), INTER)
        tm.booleanOperation(sL, semi((x_in_L, y_rib, z_end), (-K, 0.0, -K)), DIFF)
        if sL.volume > 0.0005:
            tm.booleanOperation(tapa_base, sL, DIFF)
            n_ribs_h += 1
        # Lado derecho (X > XC): simetrico
        sR = box(x_in_R - 1.0, x_tapa1, y_rib - RAJA / 2.0, y_rib + RAJA / 2.0, z_end - 1.0, z_tapa_front + 2.0)
        tm.booleanOperation(sR, tm.copy(reg_tapa), INTER)
        tm.booleanOperation(sR, semi((x_in_R, y_rib, z_end), (K, 0.0, -K)), DIFF)
        if sR.volume > 0.0005:
            tm.booleanOperation(tapa_base, sR, DIFF)
            n_ribs_h += 1

    print(f"   Costillas creadas: {n_ribs_v} verticales techo + {n_ribs_h} horizontales falda = {n_ribs_v + n_ribs_h} total")

    tm.booleanOperation(tapa_base, box(x_tapa0, x_tapa1, 234.0, 265.0, z_tapa_back, z_tapa_front), INTER)
    print(f"3. F05 costillado: vol={tapa_base.volume:.3f} cm3, caras={tapa_base.faces.count}, lumps={tapa_base.lumps.count}")
    if tapa_base.lumps.count != 1:
        raise AssertionError(f"ERROR: lumps={tapa_base.lumps.count}")

    print("4. Sustituyendo F05 definitivo en '00. BLUE BULLET v3 - DEFINITIVO' y exportando STL...")
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus_lw = [c for c in [x for x in occ_top.childOccurrences if '01. FUSELAJE' in x.component.name][0].childOccurrences if '01A.' in c.component.name][0]
    for c in list(occ_fus_lw.childOccurrences):
        if c.component.name.startswith('F05.'):
            c.deleteMe()
    new_f05 = occ_fus_lw.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    new_f05.component.name = 'F05. Tapa bahia superior (LW-PLA costillado)'
    bf = new_f05.component.features.baseFeatures.add()
    bf.startEdit()
    nb = new_f05.component.bRepBodies.add(tm.copy(tapa_base), bf)
    nb.name = 'F05 Tapa Bahia Costillada LW-PLA'
    bf.finishEdit()

    # Exportar STL con det=+1, frente en cama (Z=659.6 -> Z_stl=0, igual que orientacion definitiva)
    bc = tm.copy(tapa_base)
    mr = adsk.core.Matrix3D.create()
    mr.setWithArray([1,0,0,0, 0,-1,0,0, 0,0,-1,0, 0,0,0,1])
    tm.transform(bc, mr)
    bb = bc.boundingBox
    mt = adsk.core.Matrix3D.create()
    mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
    tm.transform(bc, mt)
    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_F05'
    bf2 = to.component.features.baseFeatures.add()
    bf2.startEdit(); tb = to.component.bRepBodies.add(bc, bf2); bf2.finishEdit()
    fpath = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01A. Estructura Fuselaje (LW-PLA)\F05. Tapa bahia superior (LW-PLA costillado).stl"
    # Exportacion con teselador B-Rep de alta resolucion (0.002 mm tolerancia, arista max 2.5 mm):
    # evita triangulos largos de 13 mm en puntas de ranura RAJA=0.04 mm que inducirian biseles de 45 deg en el slicer.
    mc = tb.meshManager.createMeshCalculator()
    mc.surfaceTolerance = 0.0002   # 0.002 mm (cm)
    mc.maxNormalDeviation = 0.05   # ~2.8 deg
    mc.maxSideLength = 0.25        # 2.5 mm (cm)
    mesh = mc.calculate()
    coords = mesh.nodeCoordinatesAsDouble
    idx = mesh.nodeIndices
    ntri = mesh.triangleCount
    buf = bytearray(84 + 50 * ntri)
    buf[0:80] = b'F05 Tapa Bahia Costillada LW-PLA (High-Res Mesh 0.002mm)'.ljust(80, b' ')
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
    with open(fpath, 'wb') as f:
        f.write(buf)
    to.deleteMe()
    print(f"   STL F05 OK ({ntri} tris, {os.path.getsize(fpath)/1024:.1f} KB): {os.path.basename(fpath)}")

if __name__ == '__main__':
    run(None)
