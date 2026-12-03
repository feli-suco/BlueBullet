import adsk.core, adsk.fusion, math, os

OUT_02B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)"

def cm(v): return v / 10.0

def bop(tm, target, tool, op):
    ok = tm.booleanOperation(target, tool, op)
    if not ok:
        raise RuntimeError(f"Boolean failed (op={op})")
    return target

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    def P(x, y, z): return adsk.core.Point3D.create(cm(x), cm(y), cm(z))
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def box(x0, x1, y0, y1, z0, z1):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), V(1,0,0), V(0,1,0),
            cm(abs(x1-x0)), cm(abs(y1-y0)), cm(abs(z1-z0))
        ))
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), cm(lx), cm(ly), cm(lz)
        ))
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), cm(r), P(*b), cm(r))
    def cone(a, ra, b, rb):
        return tm.createCylinderOrCone(P(*a), cm(ra), P(*b), cm(rb))
    def rrect_y(x0, x1, z0, z1, r, y0=190.0, y1=250.0):
        # x0 > x1 in receta_ala convention; normalize
        xa, xb = min(x0, x1), max(x0, x1)
        za, zb = min(z0, z1), max(z0, z1)
        b = box(xa + r, xb - r, y0, y1, za, zb)
        bop(tm, b, box(xa, xb, y0, y1, za + r, zb - r), UNION)
        for xc in (xa + r, xb - r):
            for zc in (za + r, zb - r):
                bop(tm, b, cil((xc, y0, zc), (xc, y1, zc), r), UNION)
        return b
    def semi(punto, normal, lejos=400.0):
        """Everything BEHIND the plane (opposite to normal)."""
        k = math.sqrt(sum(q*q for q in normal))
        n = tuple(q/k for q in normal)
        ref = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        a = (n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0])
        ka = math.sqrt(sum(q*q for q in a))
        a = tuple(q/ka for q in a)
        c = tuple(punto[i] - n[i]*lejos for i in range(3))
        return obox(c, n, a, 2*lejos, 1000.0, 1000.0)

    # 1. Exact parameters from receta_ala.py / tapa_servo.py (on X < 38.38 = DER in aviation coords!)
    XC = 38.38
    CX, CZ = -344.85, 356.3
    REB_X_MAX = CX + 21.125   # -323.725
    REB_X_MIN = CX - 44.625   # -389.475
    REB_RZ    = 30.5          # Z = 325.8 .. 386.8
    REB_HONDO = 0.80
    REB_R     = 6.0
    HOLG      = 0.15
    TORNILLOS = [(CX - 37.25, CZ - 26.0), (CX - 37.25, CZ + 26.0), (CX + 13.9, CZ - 26.0), (CX + 13.9, CZ + 26.0)]
    EJE       = (-360.3, 350.25, 3.5)
    RANURA    = (-364.7, -355.9, 334.5, 377.5, 1.0)

    occ_ma = [o for o in root.occurrences if o.component.name == 'Ala v3 maestra'][0]
    H_wing = [b for b in occ_ma.component.bRepBodies if b.name.startswith('Ala v3 izq MH60')][0]
    occ_sv = [o for o in root.occurrences if o.component.name == 'Servo izq'][0]
    b_servo = [b for b in occ_sv.component.bRepBodies if b.name.startswith('MG90S')][0]

    # 2. Fit best-fit plane y = ax*x + az*z + c to the real lower skin of H_wing inside the servo recess!
    #    Sample 7x7 grid via thin box intersections on H_wing
    H_crop = tm.copy(H_wing)
    bop(tm, H_crop, box(REB_X_MIN - 2.0, REB_X_MAX + 2.0, 195.0, 240.0, CZ - REB_RZ - 2.0, CZ + REB_RZ + 2.0), INTER)
    pts = []
    for ix in range(7):
        x = REB_X_MIN + 2.0 + (REB_X_MAX - REB_X_MIN - 4.0) * ix / 6.0
        for iz in range(7):
            z = (CZ - REB_RZ + 2.0) + (2.0 * REB_RZ - 4.0) * iz / 6.0
            sl = tm.copy(H_crop)
            ok = tm.booleanOperation(sl, box(x - 0.1, x + 0.1, 195.0, 240.0, z - 0.1, z + 0.1), INTER)
            if ok and sl.volume > 0:
                pts.append((x, sl.boundingBox.minPoint.y * 10.0, z))

    # Solve least-squares plane y = ax * x + az * z + c
    sxx = sxz = sx = szz = sz = s1 = sxy = szy = sy = 0.0
    for x, y, z in pts:
        sxx += x*x; sxz += x*z; sx += x
        szz += z*z; sz += z; s1 += 1.0
        sxy += x*y; szy += z*y; sy += y
    M = [[sxx, sxz, sx, sxy], [sxz, szz, sz, szy], [sx, sz, s1, sy]]
    for i in range(3):
        piv = M[i][i]
        for j in range(i, 4): M[i][j] /= piv
        for r in range(3):
            if r != i:
                f = M[r][i]
                for j in range(i, 4): M[r][j] -= f * M[i][j]
    ax_p, az_p, c_p = M[0][3], M[1][3], M[2][3]

    # Unit normal pointing UP into the wing (+Y side): (-ax_p, +1, -az_p) / norm
    n_len = math.sqrt(ax_p*ax_p + 1.0 + az_p*az_p)
    n_up = (-ax_p / n_len, 1.0 / n_len, -az_p / n_len)

    # Check deviation of real wing skin vs this flat plane
    devs = [((y - (ax_p*x + az_p*z + c_p)) / n_len) for x, y, z in pts]
    d_min, d_max = min(devs), max(devs)
    print(f"Plano optimo intrados ({len(pts)} pts): y = {ax_p:+.5f}*x + {az_p:+.5f}*z + {c_p:.3f}")
    print(f"  n_up = ({n_up[0]:+.5f}, {n_up[1]:+.5f}, {n_up[2]:+.5f})")
    print(f"  Desviacion piel real respecto al plano: [{d_min:+.3f}, {d_max:+.3f}] mm (total {d_max-d_min:.3f} mm)")

    # Reference point on the flat outer face of the plate (slightly recessed by +0.05 mm inside the mean plane
    # so the plate sits flush/never proud of the recess edges!)
    xm_ref = (REB_X_MIN + REB_X_MAX) / 2.0
    zm_ref = CZ
    ym_ref = ax_p * xm_ref + az_p * zm_ref + c_p + 0.05  # +0.05 mm flush offset
    P_OUTER = (xm_ref, ym_ref, zm_ref)
    # Inner face of the 0.80 mm flat plate: P_OUTER + n_up * 0.80
    TH = 0.80
    P_INNER = tuple(P_OUTER[i] + n_up[i] * TH for i in range(3))

    # 3. Build 100% FLAT plate of thickness TH = 0.80 mm with 45 deg beveled perimeter matching A02 recess!
    #    Stack 8 thin flat slabs (or bevel) parallel to (P_OUTER, n_up) so bottom face is 100% planar at P_OUTER
    #    and top face is 100% planar at P_INNER!
    placa = None
    N_BEV = 8
    for i in range(N_BEV):
        d0 = TH * i / N_BEV
        d1 = TH * (i + 1) / N_BEV
        # Horizontal silhouette inset by d0 + HOLG (45 deg bevel inward as we go into the wing)
        capa = rrect_y(REB_X_MIN + d0 + HOLG, REB_X_MAX - d0 - HOLG,
                       CZ - REB_RZ + d0 + HOLG, CZ + REB_RZ - d0 - HOLG,
                       REB_R - d0 - HOLG, y0=195.0, y1=240.0)
        # Slice strictly between flat planes d0 and d1 along n_up!
        p0 = tuple(P_OUTER[k] + n_up[k] * (d0 - (0.0 if i == 0 else 0.02)) for k in range(3))
        p1 = tuple(P_OUTER[k] + n_up[k] * d1 for k in range(3))
        # Keep behind p1 (opposite to +n_up) AND behind p0 with -n_up (i.e. above p0)
        bop(tm, capa, semi(p1, n_up), INTER)
        bop(tm, capa, semi(p0, tuple(-q for q in n_up)), INTER)
        if placa is None:
            placa = capa
        else:
            bop(tm, placa, capa, UNION)

    # Ensure strictly flat outer & inner faces (zero stepped micro-artifacts)
    bop(tm, placa, semi(P_OUTER, tuple(-q for q in n_up)), INTER)
    bop(tm, placa, semi(P_INNER, n_up), INTER)
    print(f"Placa plana 0.80 mm: vol={placa.volume:.4f} cm3")

    # 4. Build the 2 REINFORCED MG90S servo towers (8.15 x 8.0 mm + buttresses up to M2 screw Y=220.51 + O1.86 teardrop hole!)
    k2 = math.sqrt(0.5)
    X_OREJA, X_PILAR, X_PIE = -346.5 + 0.3, -338.2, -335.0   # 8.0 mm pilar + 3.2 mm contrafuerte (100% libre de A02 y MG90S!)
    Y_ALTO, Y_AGUJERO, R_TORN = 223.8, 220.51, 0.93          # O1.86 mm para M2 sin partir la torreta!
    # Upper limit inside wing (same as tapa_servo.py: cx.Hs(0.4) -> 0.4 mm below extrados)
    H_up = tm.copy(H_crop)
    m_up = adsk.core.Matrix3D.create()
    m_up.translation = V(0, cm(-0.4), 0)
    giro_servo = adsk.core.Matrix3D.create()
    giro_servo.setToRotation(math.atan2(0.05, 1.0), V(1, 0, 0), P(-342.5, 219.75, 356.3))

    soportes = None
    # Caras interiores acercadas 0.25 mm/lado (23.70 mm libres para MG90S) y sobredimensionadas +3.0 mm hacia fuera (8.15 x 8.0 mm!)
    for (z0, z1, zh, lado) in ((336.30, 344.45, 342.38, -1), (368.15, 376.30, 370.34, 1)):
        zf = z0 - 1.4 if lado < 0 else z1 + 1.4   # pies dentro de la bahia A02 (Z=334.9..377.7) -> 0.000000 cm3 colision!
        s = box(X_OREJA, X_PILAR, 205.0, Y_ALTO, z0, z1)
        cf = box(X_PILAR - 0.01, X_PIE, 205.0, Y_ALTO, z0, z1)
        bop(tm, cf, semi((X_PILAR, Y_AGUJERO, 0.0), (1.0, 1.0, 0.0)), INTER)
        pie = box(X_OREJA, X_PIE, 205.0, Y_ALTO, min(z0, zf), max(z1, zf))
        if lado < 0:
            bop(tm, pie, semi((0.0, Y_AGUJERO, z0), (0.0, 1.0, -1.0)), INTER)
        else:
            bop(tm, pie, semi((0.0, Y_AGUJERO, z1), (0.0, 1.0, 1.0)), INTER)
        bop(tm, pie, semi((X_PILAR, Y_AGUJERO, 0.0), (1.0, 1.0, 0.0)), INTER)
        bop(tm, s, cf, UNION)
        bop(tm, s, pie, UNION)
        # Teardrop M2 hole (O1.86 mm, 45 deg peak upward along +Y / +n_up)
        gota = cil((X_OREJA - 1.0, Y_AGUJERO, zh), (X_PIE + 1.0, Y_AGUJERO, zh), R_TORN)
        bop(tm, gota, obox(((X_OREJA + X_PIE)/2, Y_AGUJERO + R_TORN*k2, zh), (1,0,0), (0,k2,k2), 18.0, R_TORN, R_TORN), UNION)
        bop(tm, s, gota, DIFF)
        tm.transform(s, giro_servo)
        # Clip cleanly inside H_crop and strictly above P_OUTER (+0.05 mm inside plate so 100% fused, 0 protrusion!)
        bop(tm, s, tm.copy(H_crop), INTER)
        p_clip = tuple(P_OUTER[k] + n_up[k] * 0.05 for k in range(3))
        bop(tm, s, semi(p_clip, tuple(-q for q in n_up)), INTER)
        if soportes is None:
            soportes = s
        else:
            bop(tm, soportes, s, UNION)

    bop(tm, placa, soportes, UNION)

    # 5. Subtract 4 M2 countersunk screw holes (D=2.20 mm thru, 90 deg countersink to D=4.0 mm on P_OUTER),
    #    servo shaft hole & arm slot!
    for (x, z) in TORNILLOS:
        # Point on P_OUTER plane at (x, z)
        y_pl = ax_p * x + az_p * z + c_p + 0.05
        # Through hole along vertical Y (matches A02 vertical diamond screw holes!)
        bop(tm, placa, cil((x, 195.0, z), (x, 235.0, z), 1.10), DIFF)
        # 90 deg countersink from outer flat face (y_pl - 1.0 with R=3.0 -> y_pl + 0.9 with R=1.10 -> D=4.0 at y_pl)
        bop(tm, placa, cone((x, y_pl - 1.0, z), 3.0, (x, y_pl + 0.9, z), 1.10), DIFF)

    bop(tm, placa, cil((EJE[0], 195.0, EJE[1]), (EJE[0], 235.0, EJE[1]), EJE[2]), DIFF)
    bop(tm, placa, rrect_y(RANURA[0], RANURA[1], RANURA[2], RANURA[3], RANURA[4], 195.0, 235.0), DIFF)

    # Final safety trim: guarantee 0.000 mm below P_OUTER!
    bop(tm, placa, semi(P_OUTER, tuple(-q for q in n_up)), INTER)

    # 6. Mirror across XC = 38.38 mm for the opposite wing (X > 38.38 = IZQ in aviation convention!)
    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * cm(XC),
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    placa_izq = tm.copy(placa)   # X > 38.38 = IZQ (babor en vuelo)
    tm.transform(placa_izq, m_refl)
    placa_der = placa            # X < 38.38 = DER (estribor en vuelo)

    # 7. Collision audit vs MG90S and A02
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_02  = [o for o in occ_top.childOccurrences if o.component.name.startswith('02.')][0]
    occ_02a = [o for o in occ_02.childOccurrences if o.component.name.startswith('02A.')][0]
    occ_02b = [o for o in occ_02.childOccurrences if o.component.name.startswith('02B.')][0]
    occ_a02 = [o for o in occ_02a.childOccurrences if o.component.name.startswith('A02.')][0]
    a02_der = [b for b in occ_a02.component.bRepBodies if (b.boundingBox.minPoint.x + b.boundingBox.maxPoint.x)*5.0 < XC][0]

    def inter_v(a, b):
        c = tm.copy(a)
        ok = tm.booleanOperation(c, tm.copy(b), INTER)
        return c.volume if ok else 0.0

    v_sv  = inter_v(placa_der, b_servo)
    v_a02 = inter_v(placa_der, a02_der)
    print(f"AP05 PLANA: solid={placa_der.isSolid}, lumps={placa_der.lumps.count}, vol={placa_der.volume:.4f} cm3")
    print(f"  COLISION AP05_DER vs MG90S : {v_sv:.6f} cm3")
    print(f"  COLISION AP05_DER vs A02   : {v_a02:.6f} cm3")

    # 8. Replace AP05 in 00. BLUE BULLET v3 - DEFINITIVO -> 02B
    for o in list(occ_02b.childOccurrences):
        if o.component.name.startswith('AP05.'):
            o.deleteMe()
    nc = occ_02b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'AP05. Tapa servo ala izq y der (2x PLA)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    b_izq = nc.component.bRepBodies.add(tm.copy(placa_izq), bf)
    b_izq.name = 'AP05 Tapa servo ala IZQ PLA'
    b_der = nc.component.bRepBodies.add(tm.copy(placa_der), bf)
    b_der.name = 'AP05 Tapa servo ala DER PLA'
    bf.finishEdit()
    b_izq.opacity = 1.0
    b_der.opacity = 1.0
    nc.component.opacity = 1.0

    # 9. Export both STLs with their exact flat bottom plane on Z = 0 (det = +1!)
    def export_flat(body, normal_up, fpath):
        # Build right-handed orthonormal basis (ex, ey, ez) where ez = normal_up -> flat bottom at Z = 0!
        ez = normal_up
        # Pick ex close to +X: orthogonalize (1, 0, 0) against ez
        dot = ez[0]
        ex = (1.0 - dot*ez[0], -dot*ez[1], -dot*ez[2])
        lex = math.sqrt(sum(q*q for q in ex))
        ex = tuple(q/lex for q in ex)
        # ey = ez x ex (guarantees det([ex; ey; ez]) = +1!)
        ey = (ez[1]*ex[2] - ez[2]*ex[1], ez[2]*ex[0] - ez[0]*ex[2], ez[0]*ex[1] - ez[1]*ex[0])
        m = adsk.core.Matrix3D.create()
        m.setWithArray([
            ex[0], ex[1], ex[2], 0.0,
            ey[0], ey[1], ey[2], 0.0,
            ez[0], ez[1], ez[2], 0.0,
            0.0,   0.0,   0.0,   1.0
        ])
        bc = tm.copy(body)
        tm.transform(bc, m)
        bb = bc.boundingBox
        cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
        cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
        z0 = bb.minPoint.z
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-cx, -cy, -z0)
        tm.transform(bc, mt)

        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_AP05'
        bf2 = to.component.features.baseFeatures.add()
        bf2.startEdit()
        to.component.bRepBodies.add(bc, bf2)
        bf2.finishEdit()
        opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        des.exportManager.execute(opts)
        to.deleteMe()
        bb2 = bc.boundingBox
        dims = f"{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f} x {(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f} x {(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm"
        print(f"EXPORTED: {os.path.basename(fpath)} | {os.path.getsize(fpath)/1024:.1f} KB | {dims}")

    # Normal for IZQ (mirrored in X): (-n_up[0], n_up[1], n_up[2])
    n_up_izq = (-n_up[0], n_up[1], n_up[2])
    export_flat(b_izq, n_up_izq, os.path.join(OUT_02B, "AP05. Tapa servo ala izq y der (2x PLA) - IZQ.stl"))
    export_flat(b_der, n_up,     os.path.join(OUT_02B, "AP05. Tapa servo ala izq y der (2x PLA) - DER.stl"))

    # 10. Also run aviation IZQ/DER body rename across all paired components in 00. BLUE BULLET v3 - DEFINITIVO!
    labels = {
        'FP02': 'FP02 Placa raiz fuselaje {S} PLA',
        'FP08': 'FP08 Soporte Inserto M3 {S}',
        'FP09': 'FP09 Refuerzo Conico {S}',
        'FP14': 'FP14 Vaina antena {s} PLA',
        'A01':  'A01 Ala tramo raiz {S} (TE 1.15mm)',
        'A02':  'A02 Ala tramo punta {S}',
        'A04':  'A04 Elevon mitad A {S} (TE 1.15 + rebaje patilla)',
        'A05':  'A05 Elevon mitad B {S} (TE 1.15mm)',
        'A06':  'A06 Winglet mitad raiz {S} (macho curvo NURBS)',
        'A07':  'A07 Winglet mitad punta {S} (costillado piel a piel 42 deg)',
        'AP01': 'AP01 Placa raiz ala {S} PLA',
        'AP02': 'AP02 Clip central elevon {S} PLA',
        'AP03': 'AP03 Pletinas union winglet {S} PLA',
        'AP04': 'AP04 Patilla elevon {S} PLA',
        'AP05': 'AP05 Tapa servo ala {S} PLA',
        'C02':  'C02 Pernos bisagra elevon {S}',
    }
    ren = 0
    for grp in occ_top.childOccurrences:
        for sub in grp.childOccurrences:
            for leaf in sub.childOccurrences:
                comp = leaf.component
                key = comp.name.split('.')[0]
                if comp.bRepBodies.count == 2 and key in labels:
                    tpl = labels[key]
                    for i in range(2):
                        comp.bRepBodies.item(i).name = f"__TMP_{key}_{i}__"
                    for i in range(2):
                        b = comp.bRepBodies.item(i)
                        xm = (b.boundingBox.minPoint.x + b.boundingBox.maxPoint.x) * 5.0
                        side = 'IZQ' if xm > XC else 'DER'
                        b.name = tpl.format(S=side, s=side.lower())
                        ren += 1
    print(f"Cuerpos internos renombrados en Fusion 360 (IZQ=babor, DER=estribor): {ren}")
