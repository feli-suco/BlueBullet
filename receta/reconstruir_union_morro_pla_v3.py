import adsk.core, adsk.fusion, math, os

OUT_01A = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01A. Estructura Fuselaje (LW-PLA)"
OUT_01B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)"
ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    XC = 38.38
    K  = math.sqrt(0.5)
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 143.51

    # =========================================================================
    # ARQUITECTURA COLLAR EXTERIOR PLA + COSTILLAS DESDE CAPA 1 (0 HUECOS, 0 CUTER, 0 SOPORTES!)
    #   - F03  (LW-PLA): Z = 555.0 -> 660.0 | cuello macho exterior (inset=1.65 mm, Z=655..660, Loft 2.0 mm)
    #                    -> TODAS las costillas arrancan COMPLETAS desde Capa 1 (Z_bed=0)!
    #   - FP20 (PLA):    Z = 655.0 -> 662.5 | brida 2.5 mm (660..662.5) + COLLAR EXTERIOR 5 mm (655..660, pared 1.5 mm)
    #                    abrazando F03 por fuera a ras + ranura FP07 + 4 taladros M3 pasantes!
    #   - FP21 (PLA):    Z = 662.5 -> 673.5 | brida 6.0 mm (662.5..668.5) + COLLAR EXTERIOR 5 mm (668.5..673.5, pared 1.5 mm)
    #                    abrazando F04 por fuera a ras + 4 insertos M3 anti-arrancamiento ENRASADOS (0 mm saliente en F04!) + libre FP10/FP11/FP12!
    #   - F04  (LW-PLA): Z = 668.5 -> 739.5 | cuello macho exterior (inset=1.65 mm, Z=668.5..673.5, Loft 1.65 mm)
    #                    -> TODAS las costillas monocasco 360 deg 100% COMPLETAS desde Capa 1 (0 huecos, 0 rampas!)
    # =========================================================================
    C2            = 555.0
    C_HEMBRA_A2   = 560.5
    Z_F03_END     = 660.0
    Z_JOINT       = 662.5
    Z_F04_START   = 668.5
    Z_MORRO_FRONT = 739.5

    LIP_LEN       = 5.00   # longitud total del collar exterior PLA (3.80 mm recto + 1.20 mm bisel interior)
    NECK_STR      = 3.80   # tramo recto de encaje (pared maciza 1.50 mm en FP20 y 1.50..3.5 mm en FP21)
    COLLAR_THK    = 1.50   # pared maciza PLA del collar exterior (3-4 perimetros)
    COLLAR_LIP    = 0.55   # labio exterior biselado del collar (0.55 mm -> costura <= 0.45 mm casi invisible!)
    NECK_INSET    = 1.65   # 1.50 mm collar PLA + 0.15 mm holgura CA
    LOFT_DZ       = 1.65   # rampa Loft exacta a 45 deg en F03 y ~28 deg en F04 (termina a 0.45 mm del collar!)
    RAJA          = 0.08
    LIG           = 0.76

    # 4 tornillos M3x10 axiales desde la bahia (insertos M3 por delante en FP21 -> anti-arrancamiento!)
    BOLTS = [
        (11.50, 240.00),
        (2.0 * XC - 11.50, 240.00),
        ( 7.40, 206.50),
        (2.0 * XC -  7.40, 206.50),
    ]
    R_TURRET = 4.30
    R_INS    = 4.30 / 2.0
    R_PAS    = 3.25 / 2.0
    R_THRU   = 3.40 / 2.0
    TUR_LEN  = 6.00        # Z = 662.5 -> 668.5 ENRASADO con Z_F04_START (1.60 mm pared anti-arrancamiento + 4.40 mm inserto + chaflan, 0 mm saliente en F04!)

    def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx / 10.0, ly / 10.0, lz / 10.0))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (1, 0, 0), (0, 1, 0), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r / 10.0, P(*b), r / 10.0)
    def cone(a, ra, b, rb):
        return tm.createCylinderOrCone(P(*a), ra / 10.0, P(*b), rb / 10.0)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create(); m.translation = V(dx / 10.0, dy / 10.0, dz / 10.0)
        tm.transform(b, m); return b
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
                tc = tm.copy(tool)
                if j: mv(tc, j, j, j)
                r = tm.copy(target)
                tm.booleanOperation(r, tc, op)
                return r
            except Exception:
                pass
        tm.booleanOperation(target, tool, op)
        return target
    def inset_xy_fast(b, d):
        r = tm.copy(b); kd = d * K
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (kd, kd), (-kd, kd), (kd, -kd), (-kd, -kd)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0.0), INTER)
        return r
    def inset_x(b, dx):
        r = tm.copy(b)
        tm.booleanOperation(r, mv(tm.copy(b),  dx, 0.0, 0.0), INTER)
        tm.booleanOperation(r, mv(tm.copy(b), -dx, 0.0, 0.0), INTER)
        return r
    def extrude_y_slice(F, y_pos, x0, x1, z0, z1, dy_box=120.0):
        c = tm.copy(F)
        tm.booleanOperation(c, box(x0, x1, y_pos - 0.25, y_pos + 0.25, z0, z1), INTER)
        m = adsk.core.Matrix3D.create()
        sy = dy_box / 0.5
        ty = (y_pos / 10.0) - (y_pos / 10.0) * sy
        m.setWithArray([1, 0, 0, 0,  0, sy, 0, ty,  0, 0, 1, 0,  0, 0, 0, 1])
        tm.transform(c, m)
        return c
    def vol_inter(a, b):
        c = tm.copy(a)
        try:
            ok = tm.booleanOperation(c, tm.copy(b), INTER)
            return c.volume if ok else 0.0
        except Exception:
            return 0.0
    def zigzag_rib(x_center, amp, z_start, z_end, half_p, phase, y0, y1, raja):
        pts = []; z = z_start; step = 0
        while True:
            sgn = phase if (step % 2 == 0) else -phase
            pts.append((x_center + sgn * amp, z))
            if z <= z_end - 0.1: break
            z -= half_p; step += 1
        u = None; ym = (y0 + y1) / 2.0; ly = abs(y1 - y0)
        for i in range(len(pts) - 1):
            xa, za = pts[i]; xb, zb = pts[i + 1]
            dx, dz = xb - xa, zb - za; L = math.hypot(dx, dz)
            nx, nz = -dz / L, dx / L
            seg = obox(((xa + xb) / 2.0, ym, (za + zb) / 2.0), (nx, 0.0, nz), (0.0, 1.0, 0.0), raja, ly, L + raja * 1.6)
            if u is None: u = seg
            else: tm.booleanOperation(u, seg, UNION)
        return u
    def loft_sections_z(b1, z1, b2, z2, tag_tmp):
        """Loft exacto entre la seccion de b1 en z1 y la seccion de b2 en z2."""
        s1 = tm.copy(b1); tm.booleanOperation(s1, box(-100.0, 180.0, 150.0, 300.0, z1 - 0.5, z1), INTER)
        s2 = tm.copy(b2); tm.booleanOperation(s2, box(-100.0, 180.0, 150.0, 300.0, z2, z2 + 0.5), INTER)
        for o in list(root.occurrences):
            if o.component.name == tag_tmp: o.deleteMe()
        tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tocc.component.name = tag_tmp
        tc = tocc.component
        bf = tc.features.baseFeatures.add()
        bf.startEdit()
        tb1 = tc.bRepBodies.add(s1, bf)
        tb2 = tc.bRepBodies.add(s2, bf)
        bf.finishEdit()
        f1 = [f for f in tb1.faces if abs(f.boundingBox.minPoint.z*10 - z1) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z1) < 0.05][0]
        f2 = [f for f in tb2.faces if abs(f.boundingBox.minPoint.z*10 - z2) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z2) < 0.05][0]
        li = tc.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        li.loftSections.add(f1); li.loftSections.add(f2)
        lf = tc.features.loftFeatures.add(li)
        res = tm.copy(lf.bodies.item(0))
        tocc.deleteMe()
        return res

    def prismatic_z(b_src, z_sec, z0, z1, tag_tmp):
        """Extruye prismaticamente en Z la seccion exacta de b_src en z_sec desde z0 hasta z1."""
        b_thin = tm.copy(b_src)
        tm.booleanOperation(b_thin, box(-100.0, 180.0, 150.0, 300.0, z_sec - 0.5, z_sec), INTER)
        b_bot = mv(tm.copy(b_thin), 0.0, 0.0, z0 - z_sec)
        b_top = mv(tm.copy(b_thin), 0.0, 0.0, z1 - (z_sec - 0.5))
        for o in list(root.occurrences):
            if o.component.name == tag_tmp: o.deleteMe()
        tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tocc.component.name = tag_tmp
        tc = tocc.component
        bf = tc.features.baseFeatures.add()
        bf.startEdit()
        tb1 = tc.bRepBodies.add(b_bot, bf)
        tb2 = tc.bRepBodies.add(b_top, bf)
        bf.finishEdit()
        f1 = [f for f in tb1.faces if abs(f.boundingBox.minPoint.z*10 - z0) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z0) < 0.05][0]
        f2 = [f for f in tb2.faces if abs(f.boundingBox.minPoint.z*10 - z1) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z1) < 0.05][0]
        li = tc.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        li.loftSections.add(f1); li.loftSections.add(f2)
        lf = tc.features.loftFeatures.add(li)
        res = tm.copy(lf.bodies.item(0))
        tocc.deleteMe()
        return res

    def make_male_neck_body(F_src, z_bed, z_far, neck_len, inset_d, loft_dz, tag_tmp, prismatic=False):
        """Crea el cuerpo exterior con cuello macho retranqueado `inset_d` en los `neck_len` de cama + Loft suave `loft_dz`."""
        sgn = 1.0 if z_far > z_bed else -1.0
        z_neck_end = z_bed + sgn * neck_len
        z_loft_end = z_neck_end + sgn * loft_dz
        b_main = tm.copy(F_src)
        tm.booleanOperation(b_main, box(-100.0, 180.0, 150.0, 300.0, min(z_loft_end, z_far), max(z_loft_end, z_far)), INTER)
        b_pad = tm.copy(F_src)
        tm.booleanOperation(b_pad, box(-100.0, 180.0, 150.0, 300.0, min(z_bed - sgn*2.0, z_loft_end + sgn*2.0), max(z_bed - sgn*2.0, z_loft_end + sgn*2.0)), INTER)
        b_neck_raw = inset_xy_fast(b_pad, inset_d)
        if prismatic:
            b_neck = prismatic_z(b_neck_raw, z_neck_end, min(z_bed, z_neck_end), max(z_bed, z_neck_end), tag_tmp + '_P')
        else:
            b_neck = tm.copy(b_neck_raw)
            tm.booleanOperation(b_neck, box(-100.0, 180.0, 150.0, 300.0, min(z_bed, z_neck_end), max(z_bed, z_neck_end)), INTER)
        for o in list(root.occurrences):
            if o.component.name == tag_tmp: o.deleteMe()
        tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tocc.component.name = tag_tmp
        tc = tocc.component
        bf = tc.features.baseFeatures.add()
        bf.startEdit()
        tb1 = tc.bRepBodies.add(b_main, bf)
        tb2 = tc.bRepBodies.add(b_neck, bf)
        bf.finishEdit()
        f1 = [f for f in tb1.faces if abs(f.boundingBox.minPoint.z*10 - z_loft_end) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z_loft_end) < 0.05][0]
        f2 = [f for f in tb2.faces if abs(f.boundingBox.minPoint.z*10 - z_neck_end) < 0.05 and abs(f.boundingBox.maxPoint.z*10 - z_neck_end) < 0.05][0]
        li = tc.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
        li.loftSections.add(f1); li.loftSections.add(f2)
        tc.features.loftFeatures.add(li)
        res = tm.copy(tc.bRepBodies.item(0))
        tocc.deleteMe()
        return res

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_full = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01.' in c.component.name][0]
    occ_01a = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_01b = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]
    def find_occ(par, prefix):
        for c in par.childOccurrences:
            if c.component.name.startswith(prefix): return c
        return None

    occ_f03  = find_occ(occ_01a, 'F03.')
    occ_f04  = find_occ(occ_01a, 'F04.')
    occ_f05  = find_occ(occ_01a, 'F05.')
    occ_fp07 = find_occ(occ_01b, 'FP07.')
    occ_fp10 = find_occ(occ_01b, 'FP10.')
    occ_fp11 = find_occ(occ_01b, 'FP11.')
    occ_fp12 = find_occ(occ_01b, 'FP12.')
    occ_fp13 = find_occ(occ_01b, 'FP13.')
    occ_fp16 = find_occ(occ_01b, 'FP16.')

    # Helper rebaje hexagonal exacto FP11 (usado tanto en FP21 para librar la punta trasera de FP11 como en F04!)
    z_rej_c = 696.5; d_diag_hex = 20.0; d_side_hex = 19.5; PROF_REBAJE = 2.0
    f_rej_pad = tm.copy(F_full)
    tm.booleanOperation(f_rej_pad, box(-60.0, 140.0, 170.0, 275.0, 660.0, 742.0), INTER)
    def y_skin_at(x, z):
        pin = tm.copy(f_rej_pad)
        tm.booleanOperation(pin, box(x - 0.15, x + 0.15, 225.0, 270.0, z - 0.15, z + 0.15), INTER)
        return pin.boundingBox.maxPoint.y * 10.0
    def hex_rejilla(d_diag, d_side):
        c_rej = box(XC - d_side, XC + d_side, 220.0, 275.0, z_rej_c - 40.0, z_rej_c + 40.0)
        for nx, nz in ((K, K), (-K, K), (K, -K), (-K, -K)):
            tm.booleanOperation(c_rej, semi((XC + nx * d_diag, 249.0, z_rej_c + nz * d_diag), (nx, 0.0, nz)), DIFF)
        return c_rej
    def hex_bisel_exacto(d_diag, d_side):
        dz_apex = d_diag * math.sqrt(2.0); dz_corn = dz_apex - d_side
        verts_xz = [
            (XC,          z_rej_c + dz_apex), (XC + d_side, z_rej_c + dz_corn),
            (XC + d_side, z_rej_c - dz_corn), (XC,          z_rej_c - dz_apex),
            (XC - d_side, z_rej_c - dz_corn), (XC - d_side, z_rej_c + dz_corn),
        ]
        verts = [(x, y_skin_at(x, z), z) for (x, z) in verts_xz]
        out_xz = [(K,0,K), (1,0,0), (K,0,-K), (-K,0,-K), (-1,0,0), (-K,0,K)]
        vol = box(XC - d_side - 8.0, XC + d_side + 8.0, 220.0, 275.0, z_rej_c - dz_apex - 8.0, z_rej_c + dz_apex + 8.0)
        for i in range(6):
            v0, v1 = verts[i], verts[(i + 1) % 6]
            ox, _, oz = out_xz[i]
            T = (v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2])
            D = (-ox, -1.0, -oz)
            nx, ny, nz = T[1]*D[2]-T[2]*D[1], T[2]*D[0]-T[0]*D[2], T[0]*D[1]-T[1]*D[0]
            if nx*ox + nz*oz < 0.0: nx, ny, nz = -nx, -ny, -nz
            tm.booleanOperation(vol, semi(v0, (nx, ny, nz)), DIFF)
        return vol

    asiento_fp11 = hex_bisel_exacto(d_diag_hex + 0.25, d_side_hex + 0.25)
    tm.booleanOperation(asiento_fp11, box(XC - 30.0, XC + 30.0, 234.0, 275.0, 665.0, 730.0), INTER)
    tm.booleanOperation(asiento_fp11, mv(tm.copy(f_rej_pad), 0.0, -PROF_REBAJE, 0.0), DIFF)

    mode = (_context or "").strip().lower()
    DO_RINGS = (mode in ("", "rings", "fp21", "morro"))
    DO_FP20  = (mode in ("", "rings"))
    DO_FP21  = (mode in ("", "rings", "fp21", "morro"))
    DO_F03   = (mode in ("", "f03"))
    DO_F04   = (mode in ("", "f04", "morro"))
    fp20 = fp21 = a3_base = morro_base = None

    # =========================================================================
    # 1. ANILLOS PLA CON COLLAR EXTERIOR ABRAZANDO F03 Y F04 (FP20 y FP21, 0 SOPORTES!)
    # =========================================================================
    if DO_RINGS:
        print("1. Construyendo anillos PLA con COLLAR EXTERIOR 1.50 mm abrazando F03 y F04 (libre FP10/FP11/FP12)...")
        f_band_j = tm.copy(F_full)
        tm.booleanOperation(f_band_j, box(-50.0, 130.0, 170.0, 270.0, 652.0, 678.0), INTER)
        f_col_in = inset_xy_fast(f_band_j, COLLAR_THK)
        f_fl_in  = inset_xy_fast(f_band_j, 4.0)

        win_center = box(14.5, 2.0*XC - 14.5, 198.0, 238.0, 654.0, 676.0)
        win_bot    = box(16.0, 2.0*XC - 16.0, 187.5, 194.5, 654.0, 676.0)
        win_side_l = tm.copy(f_fl_in); tm.booleanOperation(win_side_l, box(-50.0, 1.5, 170.0, 270.0, 654.0, 676.0), INTER)
        win_side_r = mirror_x(win_side_l)
        win_mid_l  = box(2.5, 14.8, 214.0, 232.5, 654.0, 676.0)
        win_mid_r  = mirror_x(win_mid_l)

        def make_flange(z0, z1):
            fl = tm.copy(f_band_j)
            tm.booleanOperation(fl, box(-50.0, 130.0, 170.0, 270.0, z0, z1), INTER)
            for w in (win_center, win_bot, win_side_l, win_side_r, win_mid_l, win_mid_r):
                if w.volume > 1e-5:
                    tm.booleanOperation(fl, tm.copy(w), DIFF)
            for bx, by in BOLTS:
                boss = cil((bx, by, z0), (bx, by, z1), 4.60)
                tm.booleanOperation(boss, tm.copy(f_band_j), INTER)
                tm.booleanOperation(fl, boss, UNION)
            return fl

        SLOT_X0, SLOT_X1 = 31.98, 44.78
        SLOT_Y0, SLOT_Y1 = 248.40, 252.60
        f_col_lip = inset_xy_fast(f_band_j, COLLAR_LIP)

        # --- FP20 (en F03, Z=655..662.5): brida 2.5 mm + COLLAR EXTERIOR 5 mm con bisel interior 1.2 mm (costura 0.45 mm a ras!) ---
        if DO_FP20:
            fp20_bore = tm.copy(f_col_in)
            tm.booleanOperation(fp20_bore, box(-50.0, 130.0, 170.0, 270.0, Z_F03_END - NECK_STR, Z_F03_END + 0.5), INTER)
            fp20_flare = loft_sections_z(f_col_lip, Z_F03_END - LIP_LEN - 0.1, f_col_in, Z_F03_END - NECK_STR, 'TEMP_FLARE_FP20')
            tm.booleanOperation(fp20_bore, fp20_flare, UNION)
            fp20 = make_flange(Z_F03_END, Z_JOINT)
            fp20_col = tm.copy(f_band_j)
            tm.booleanOperation(fp20_col, fp20_bore, DIFF)
            tm.booleanOperation(fp20_col, box(-50.0, 130.0, 170.0, 270.0, Z_F03_END - LIP_LEN, Z_F03_END + 0.2), INTER)
            tm.booleanOperation(fp20_col, box(XC - 38.0, XC + 38.0, 233.6, 270.0, Z_F03_END - LIP_LEN - 1.0, Z_F03_END + 0.1), DIFF)
            tm.booleanOperation(fp20, fp20_col, UNION)
            tm.booleanOperation(fp20, box(SLOT_X0, SLOT_X1, SLOT_Y0, SLOT_Y1, Z_F03_END - 1.0, Z_JOINT + 1.0), DIFF)
            for bx, by in BOLTS:
                tm.booleanOperation(fp20, cil((bx, by, Z_F03_END - 1.0), (bx, by, Z_JOINT + 1.0), R_PAS), DIFF)
            print(f"   FP20: lumps={fp20.lumps.count}, vol={fp20.volume:.3f} cm3 (~{fp20.volume*1.24:.1f}g)")
            assert fp20.lumps.count == 1

        # --- FP21 (en F04, Z=662.5..673.5): brida 6.0 mm ENRASADA (0 mm saliente en F04!) + COLLAR PRISMATICO 3.8 mm + BISEL 1.2 mm ---
        if DO_FP21:
            f_col_in_prism = prismatic_z(f_col_in, Z_F04_START + NECK_STR, Z_F04_START - 0.5, Z_F04_START + NECK_STR, 'TEMP_PRISM_FP21')
            fp21_flare = loft_sections_z(f_col_in_prism, Z_F04_START + NECK_STR, f_col_lip, Z_F04_START + LIP_LEN + 0.1, 'TEMP_FLARE_FP21')
            fp21_bore = tm.copy(f_col_in_prism)
            tm.booleanOperation(fp21_bore, fp21_flare, UNION)
            fp21 = make_flange(Z_JOINT, Z_F04_START)
            # Despejar el paso de la base del trineo FP10 (X=12.58..64.18, Y=200.2..203.8, Z>=666.7) -> 0 colision con FP10 y +0.50 mm libres respecto a torreta inferior!
            tm.booleanOperation(fp21, box(12.20, 2.0*XC - 12.20, 199.5, 204.5, Z_JOINT - 1.0, Z_F04_START + 1.0), DIFF)
            fp21_col = tm.copy(f_band_j)
            tm.booleanOperation(fp21_col, fp21_bore, DIFF)
            tm.booleanOperation(fp21_col, box(-50.0, 130.0, 170.0, 270.0, Z_F04_START - 0.2, Z_F04_START + LIP_LEN), INTER)
            # --- FP12 INTEGRADA EN FP21 (orejeta maciza M2 en X=38.38, Z=674.50, 0 soportes!) ---
            # 1) Dejar libre el rebaje hexagonal de FP11 en el collar exterior y la bolsa ciega de FP07 (Z=662.5..665.4, +0.60 mm delante de FP07!)
            tm.booleanOperation(fp21_col, tm.copy(asiento_fp11), DIFF)
            tm.booleanOperation(fp21, fp21_col, UNION)
            tm.booleanOperation(fp21, tm.copy(asiento_fp11), DIFF)
            # Bolsa ciega del pestillo FP07 (Z=662.5..665.4 -> puente corto 12.8 mm en PLA, 0 soportes; tope limpio a +0.60 mm de FP07!)
            tm.booleanOperation(fp21, box(SLOT_X0, SLOT_X1, SLOT_Y0, SLOT_Y1, Z_JOINT - 1.0, 665.40), DIFF)
            # Lengueta maciza M2 integrada (Z=665.4..678.5): cara superior a 0.55 mm bajo el suelo de asiento_fp11 (0.45 mm piel F04 + 0.10 mm holgura!)
            lug_m2 = box(32.13, 44.63, 246.80, 256.00, 665.40, 678.50)
            tm.booleanOperation(lug_m2, mv(tm.copy(f_rej_pad), 0.0, -(PROF_REBAJE + 0.55), 0.0), INTER)
            # Chaflan guia delantero a 45 deg en la punta (Z=677.5..678.5) para encaje suave al deslizar F04
            tm.booleanOperation(lug_m2, semi((XC, 250.30, 678.50), (0.0, K, K)), DIFF)
            tm.booleanOperation(fp21, lug_m2, UNION)
            # Taladro rosca M2 exacto coaxial con FP11 (X=38.38, Z=674.50, Ø1.85 mm -> r=0.925 mm)
            tm.booleanOperation(fp21, cil((XC, 246.00, 674.50), (XC, 256.00, 674.50), 0.925), DIFF)
            for bx, by in BOLTS:
                tm.booleanOperation(fp21, cil((bx, by, Z_JOINT - 0.1), (bx, by, Z_JOINT + 2.10), R_THRU), DIFF)
                tm.booleanOperation(fp21, cone((bx, by, Z_JOINT + 1.60), R_THRU, (bx, by, Z_JOINT + 2.05), R_INS), DIFF)
                tm.booleanOperation(fp21, cil((bx, by, Z_JOINT + 2.00), (bx, by, Z_JOINT + TUR_LEN + 0.1), R_INS), DIFF)
                tm.booleanOperation(fp21, cone((bx, by, Z_JOINT + TUR_LEN - 0.45), R_INS, (bx, by, Z_JOINT + TUR_LEN + 0.1), R_INS + 0.55), DIFF)
            print(f"   FP21 (brida 6.0 mm enrasada + FP12 M2 integrada): lumps={fp21.lumps.count}, vol={fp21.volume:.3f} cm3 (~{fp21.volume*1.24:.1f}g)")
            assert fp21.lumps.count == 1

    # =========================================================================
    # 2. F03 (ANILLO 3, LW-PLA ESPIRAL): CUELLO MACHO EXTERIOR 5 mm + COSTILLAS DESDE CAPA 1!
    # =========================================================================
    if DO_F03:
        print("2. Reconstruyendo F03 (cuello macho 1.65 mm en cama Z=660 + TODAS las costillas desde Capa 1, 0 cuter!)...")
        F_orig3 = tm.copy(F_full)
        tm.booleanOperation(F_orig3, box(X_RAIZ_IZQ - 2.0, X_RAIZ_DER + 2.0, 150.0, 300.0, C2 - 2.0, Z_F03_END + 3.0), INTER)
        a3_ext = make_male_neck_body(F_orig3, Z_F03_END, C2, NECK_STR, NECK_INSET, LOFT_DZ, 'TEMP_LOFT_F03_N')
        a3_base = tm.copy(a3_ext)
        tm.booleanOperation(a3_base, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, C2, Z_F03_END), INTER)

        # Bahia, railes y muesca clip FP16 (identicos!)
        x_tapa0, x_tapa1 = XC - 38.0, XC + 38.0
        y_corte_tapa, y_escalon_tapa = 236.5, 234.0
        prisma_tapa = extrude_y_slice(F_orig3, y_corte_tapa, x_tapa0, x_tapa1, C2 - 2.0, Z_F03_END + 2.0)
        p_tapa_x25 = inset_x(prisma_tapa, 2.5)
        p_tapa_x60 = inset_x(prisma_tapa, 6.0)
        tm.booleanOperation(a3_base, box(x_tapa0, x_tapa1, y_escalon_tapa, 270.0, C2 - 1.0, Z_F03_END + 2.0), DIFF)

        f_centro = tm.copy(F_orig3)
        tm.booleanOperation(f_centro, box(XC - 43.0, XC + 43.0, 150.0, 270.0, C2 - 2.0, Z_F03_END + 2.0), INTER)
        f_centro_in25 = inset_xy_fast(f_centro, 2.5)

        hueco_bahia = tm.copy(p_tapa_x25)
        tm.booleanOperation(hueco_bahia, box(x_tapa0, x_tapa1, 200.0, y_corte_tapa + 0.5, C2 - 1.0, Z_F03_END + 2.0), INTER)
        tm.booleanOperation(hueco_bahia, f_centro_in25, INTER)
        mensula_apoyo = tm.copy(p_tapa_x25)
        tm.booleanOperation(mensula_apoyo, tm.copy(p_tapa_x60), DIFF)
        tm.booleanOperation(mensula_apoyo, box(x_tapa0, x_tapa1, 230.5, y_escalon_tapa, C2 - 1.0, Z_F03_END + 2.0), INTER)
        tm.booleanOperation(hueco_bahia, mensula_apoyo, DIFF)

        bb_hb = hueco_bahia.boundingBox
        xw_min, xw_max = bb_hb.minPoint.x * 10.0, bb_hb.maxPoint.x * 10.0
        W_RAIL, H_RAIL = 4.0, 5.0
        rail_izq = box(xw_min - 1.0, xw_min + W_RAIL, 199.0, 200.0 + H_RAIL, C2 - 2.0, Z_F03_END + 2.0)
        rail_der = box(xw_max - W_RAIL, xw_max + 1.0, 199.0, 200.0 + H_RAIL, C2 - 2.0, Z_F03_END + 2.0)
        tm.booleanOperation(rail_izq, obox((xw_min + W_RAIL, 200.0 + H_RAIL, 600.0), (K, -K, 0), (K, K, 0), 4.0, 4.0, 300.0), DIFF)
        tm.booleanOperation(rail_der, obox((xw_max - W_RAIL, 200.0 + H_RAIL, 600.0), (-K, -K, 0), (-K, K, 0), 4.0, 4.0, 300.0), DIFF)
        tm.booleanOperation(hueco_bahia, rail_izq, DIFF)
        tm.booleanOperation(hueco_bahia, rail_der, DIFF)
        tm.booleanOperation(a3_base, hueco_bahia, DIFF)

        clip_der = box(-0.30, xw_min + 1.5, 211.80, 220.40, 636.50, 654.80)
        tm.booleanOperation(clip_der, obox((xw_min, 216.10, 636.50), (K, 0, K),  (0, 1, 0), 5.6, 8.6, 5.6), UNION)
        tm.booleanOperation(clip_der, obox((xw_min, 216.10, 654.80), (K, 0, -K), (0, 1, 0), 5.6, 8.6, 5.6), UNION)
        tm.booleanOperation(clip_der, box(-0.30, xw_min + 1.5, 211.80, 220.40, 631.00, 659.50), INTER)
        tm.booleanOperation(a3_base, clip_der, DIFF)
        tm.booleanOperation(a3_base, mirror_x(clip_der), DIFF)

        yc_ala = 219.46
        for sgn in (-1, 1):
            xr = X_RAIZ_IZQ if sgn < 0 else X_RAIZ_DER
            wr = 7.5; xf = xr - sgn * wr; x_out = xr + sgn * 2.0
            x_min_c, x_max_c = min(x_out, xf), max(x_out, xf)
            h_ala = box(x_min_c, x_max_c, yc_ala - 4.8, yc_ala + 4.8, 594.7, 605.3)
            for zc in (594.7, 605.3):
                tm.booleanOperation(h_ala, obox((xr, yc_ala, zc), (K, 0, K), (0, 1, 0), wr * math.sqrt(2.0), 9.6, wr * math.sqrt(2.0)), UNION)
            tm.booleanOperation(h_ala, box(x_min_c, x_max_c, yc_ala - 4.8, yc_ala + 4.8, 585.0, 615.0), INTER)
            tm.booleanOperation(a3_base, h_ala, DIFF)
            xt = -63.70 if sgn < 0 else (2.0 * XC - (-63.70))
            tm.booleanOperation(a3_base, cone((xt, 206.35, 600.0), 2.0, (xt, 208.35, 600.0), 0.05), DIFF)

        # TODAS las costillas de F03 arrancan COMPLETAS desde Capa 1 (Z = Z_F03_END = 660.0 -> Z = 560.5)!
        # Extender a3_ext +2 mm mas alla de la cama antes de calcular ligamento (Regla 3.4 del manual!)
        a3_pad = tm.copy(a3_ext)
        cap3 = tm.copy(a3_ext)
        tm.booleanOperation(cap3, box(-100.0, 180.0, 150.0, 300.0, Z_F03_END - 2.0, Z_F03_END), INTER)
        tm.booleanOperation(a3_pad, mv(cap3, 0.0, 0.0, 2.0), UNION)

        suelo_panza = inset_xy_fast(a3_pad, LIG)
        suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_pad), 0, LIG, 0), INTER)
        suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_pad), 0, LIG * K, -LIG * K), INTER)
        suelo_panza = b_op(suelo_panza, mv(tm.copy(a3_pad), 0, LIG * K, +LIG * K), INTER)

        # 2a. PANZA DENSA DESDE CAPA 1 HASTA Z=561 (5 costillas zigzag desde el suelo de bahia + 2 bajo los railes!)
        x_p0, x_p1 = xw_min + W_RAIL + 0.30, xw_max - W_RAIL - 0.30
        reg_panza = box(x_p0, x_p1, 170.0, 206.0, C_HEMBRA_A2, Z_F03_END + 0.5)
        tm.booleanOperation(reg_panza, suelo_panza, INTER)

        for dx_p, ph in ((-24.8, 1), (-12.4, -1), (0.0, 1), (12.4, -1), (24.8, 1)):
            s = zigzag_rib(XC + dx_p, 5.72, Z_F03_END + 0.5, C_HEMBRA_A2 - 0.5, 17.5, ph, 170.0, 206.0, RAJA)
            tm.booleanOperation(s, tm.copy(reg_panza), INTER)
            if s.volume > 0.002:
                tm.booleanOperation(a3_base, s, DIFF)

        # Costillas bajo los railes de la bahia (X=xw_min+1.15, Y<=203.9 -> ligamento exacto 0.79 mm al chaflan del canal Matek, 0 rotura!)
        x_ur = xw_min + 1.15
        s_ur = box(x_ur - RAJA/2.0, x_ur + RAJA/2.0, 170.0, 203.9, C_HEMBRA_A2, Z_F03_END + 0.5)
        tm.booleanOperation(a3_base, s_ur, DIFF)
        tm.booleanOperation(a3_base, mirror_x(s_ur), DIFF)

        # 2b. MEJILLAS Y TOCONES DE ALA 100% RELLENOS DESDE CAPA 1 HASTA Z=561 (SIN CUNA VACIA TRASERA!)
        a3_open_bot = tm.copy(a3_pad)
        for dy_d in (-2.0, -5.0, -10.0, -18.0):
            tm.booleanOperation(a3_open_bot, mv(tm.copy(a3_pad), 0.0, dy_d, 0.0), UNION)
        techo_ext = tm.copy(a3_open_bot)
        for dx_t, dy_t, dz_t in ((0, -LIG, 0), (LIG*K, -LIG*K, 0), (-LIG*K, -LIG*K, 0), (0, -LIG*K, -LIG*K), (0, -LIG*K, LIG*K), (LIG, 0, 0), (-LIG, 0, 0)):
            techo_ext = b_op(techo_ext, mv(tm.copy(a3_open_bot), dx_t, dy_t, dz_t), INTER)

        reg_toc_l = box(X_RAIZ_IZQ + 8.0, -1.5, 175.0, 265.0, C_HEMBRA_A2, Z_F03_END + 0.5)
        tm.booleanOperation(reg_toc_l, techo_ext, INTER)

        # 5 costillas zigzag trianguladas (amp=4.30, paso=9.60): picos soldados a 0.76-0.84 mm contra -58.3, entre si y contra -9.5!
        for xr_t, ph in ((-53.12, 1), (-43.52, -1), (-33.92, 1), (-24.32, -1), (-14.72, 1)):
            s_t = zigzag_rib(xr_t, 4.30, Z_F03_END + 0.5, C_HEMBRA_A2 - 0.5, 17.5, ph, 175.0, 265.0, RAJA)
            tm.booleanOperation(s_t, tm.copy(reg_toc_l), INTER)
            if s_t.volume > 0.002:
                tm.booleanOperation(a3_base, s_t, DIFF)
                tm.booleanOperation(a3_base, mirror_x(s_t), DIFF)

        for x_st in (-9.5, -58.3):
            s_st = box(x_st - RAJA/2.0, x_st + RAJA/2.0, 175.0, 265.0, C_HEMBRA_A2, Z_F03_END + 0.5)
            tm.booleanOperation(s_st, tm.copy(reg_toc_l), INTER)
            if s_st.volume > 0.002:
                tm.booleanOperation(a3_base, s_st, DIFF)
                tm.booleanOperation(a3_base, mirror_x(s_st), DIFF)

        # Muro escalera junto a la bahia (X=-2.0) con 5 travesanos hacia la pared de bahia/rail (el de Y=201 suelda en T a s_ur!)
        # y 2 travesanos hacia fuera (soldando en X=-9.5+LIG) -> cavidad interior 100% rigida y 0 paredes flojas!
        s_bay = box(-2.0 - RAJA/2.0, -2.0 + RAJA/2.0, 175.0, 265.0, C_HEMBRA_A2, Z_F03_END + 0.5)
        tm.booleanOperation(s_bay, tm.copy(reg_toc_l), INTER)
        r_rail = box(-2.0, x_ur - LIG, 201.0 - RAJA/2.0, 201.0 + RAJA/2.0, C_HEMBRA_A2, Z_F03_END + 0.5)
        tm.booleanOperation(s_bay, r_rail, UNION)
        for y_rung in (207.5, 210.5, 222.0, 228.5):
            r_in = box(-2.0, xw_min - LIG, y_rung - RAJA/2.0, y_rung + RAJA/2.0, C_HEMBRA_A2, Z_F03_END + 0.5)
            tm.booleanOperation(s_bay, r_in, UNION)
        for y_out in (202.0, 228.5):
            r_out = box(-9.5 + LIG, -2.0, y_out - RAJA/2.0, y_out + RAJA/2.0, C_HEMBRA_A2, Z_F03_END + 0.5)
            tm.booleanOperation(r_out, tm.copy(reg_toc_l), INTER)
            if r_out.volume > 0.0005:
                tm.booleanOperation(s_bay, r_out, UNION)
        if s_bay.volume > 0.002:
            tm.booleanOperation(a3_base, s_bay, DIFF)
            tm.booleanOperation(a3_base, mirror_x(s_bay), DIFF)

        # Costilla delantera en la punta del tocon de ala (X=-62.8, Z=617..660, justo delante del cajetin h_ala!)
        reg_tip_l = box(X_RAIZ_IZQ + 1.0, X_RAIZ_IZQ + 6.5, 175.0, 265.0, 617.0, Z_F03_END + 0.5)
        tm.booleanOperation(reg_tip_l, techo_ext, INTER)
        s_tip = box(-62.8 - RAJA/2.0, -62.8 + RAJA/2.0, 175.0, 265.0, 617.0, Z_F03_END + 0.5)
        tm.booleanOperation(s_tip, reg_tip_l, INTER)
        if s_tip.volume > 0.002:
            tm.booleanOperation(a3_base, s_tip, DIFF)
            tm.booleanOperation(a3_base, mirror_x(s_tip), DIFF)

        print(f"   F03 listo: lumps={a3_base.lumps.count}")
        assert a3_base.lumps.count == 1

    # =========================================================================
    # 3. F04 (MORRO MONOCASCO 360 DEG): CUELLO MACHO EXTERIOR 5 mm + TODAS LAS COSTILLAS DESDE CAPA 1!
    # =========================================================================
    if DO_F04:
        print("3. Reconstruyendo F04 (cuello macho 1.65 mm en cama Z=666.5 + TODAS las costillas TECHO<->PANZA desde Capa 1!)...")
        f_morro_src = tm.copy(F_full)
        tm.booleanOperation(f_morro_src, box(-100.0, 180.0, 150.0, 300.0, Z_F04_START - 3.0, Z_MORRO_FRONT + 3.0), INTER)
        morro_ext = make_male_neck_body(f_morro_src, Z_F04_START, Z_MORRO_FRONT, NECK_STR, NECK_INSET, LOFT_DZ, 'TEMP_LOFT_F04_N', prismatic=True)
        morro_base = tm.copy(morro_ext)
        tm.booleanOperation(morro_base, box(-100.0, 180.0, 150.0, 300.0, Z_F04_START, Z_MORRO_FRONT), INTER)

        # Rebaje biselado 45 deg para rejilla FP11 (identico!)
        tm.booleanOperation(morro_base, tm.copy(asiento_fp11), DIFF)

        # Proteccion 3D uniforme LIG=0.76 mm (4 desplazamientos axiales + cuello prismatico protegido!)
        def inset_4(b, d):
            r = tm.copy(b)
            for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                r = b_op(r, mv(tm.copy(b), dx, dy, 0.0), INTER)
            return r
        f_m_prot = inset_4(f_morro_src, LIG)
        f_m_prot = b_op(f_m_prot, mv(tm.copy(f_morro_src), 0.0, 0.0, -LIG), INTER)
        f_m_neck_prot = prismatic_z(inset_4(f_morro_src, NECK_INSET + LIG), Z_F04_START + NECK_STR, Z_F04_START - 2.0, Z_F04_START + NECK_STR + LOFT_DZ + 0.5, 'TEMP_PRISM_F04_P')
        f_m_hi_prot = tm.copy(f_m_prot)
        tm.booleanOperation(f_m_hi_prot, box(-100.0, 180.0, 150.0, 300.0, Z_F04_START + NECK_STR + LOFT_DZ, Z_MORRO_FRONT + 2.0), INTER)
        f_m_prot = tm.copy(f_m_hi_prot)
        tm.booleanOperation(f_m_prot, f_m_neck_prot, UNION)

        # Tunel estricto de FP10 + DJI O4 Pro + camara + FP11 + FP12 (0 torretas sobresaliendo de FP21 -> 0 huecos en Capa 1!)
        z_proh = box(12.0, 2.0*XC - 12.0, 199.4, 203.9, 665.0, 742.0)
        tm.booleanOperation(z_proh, box(20.0, 2.0*XC - 20.0, 203.5, 234.8, 665.0, 742.0), UNION)
        rej_ex = hex_rejilla(d_diag_hex + 1.8, d_side_hex + 1.8)
        tm.booleanOperation(rej_ex, box(XC - 30.0, XC + 30.0, 236.0, 275.0, 665.0, 730.0), INTER)
        tm.booleanOperation(z_proh, rej_ex, UNION)
        tm.booleanOperation(z_proh, box(XC - 8.0, XC + 8.0, 240.0, 275.0, 665.0, 682.0), UNION)

        f_m_open_bot = tm.copy(f_m_prot)
        tm.booleanOperation(f_m_open_bot, mv(tm.copy(f_m_prot), 0.0, -6.0, 0.0), UNION)
        f_m_open_top = tm.copy(f_m_prot)
        tm.booleanOperation(f_m_open_top, mv(tm.copy(f_m_prot), 0.0,  6.0, 0.0), UNION)

        z_m_rib0 = Z_F04_START            # 666.5 mm -> DESDE CAPA 1 (Z_bed = 0.0 mm), SIN HUECOS NI RAMPAS!
        z_m_rib1 = Z_MORRO_FRONT - 2.5    # 737.0 mm

        # 3a. PANZA DENSA DESDE CAPA 1 (5 costillas zigzag +-30 deg bajo FP10, Y=panza..199.4!)
        reg_pm = box(11.8, 2.0*XC - 11.8, 170.0, 199.4, z_m_rib0 - 0.5, z_m_rib1)
        tm.booleanOperation(reg_pm, tm.copy(f_m_open_bot), INTER)
        tm.booleanOperation(reg_pm, tm.copy(z_proh), DIFF)
        tm.booleanOperation(reg_pm, semi((XC, 194.5, z_m_rib1), (0.0, math.sin(math.radians(40.0)), math.cos(math.radians(40.0)))), DIFF)

        n_pm = 0
        for dx_p, ph in ((-20.0, 1), (-10.0, -1), (0.0, 1), (10.0, -1), (20.0, 1)):
            sp = zigzag_rib(XC + dx_p, 4.6, z_m_rib1 + 0.5, z_m_rib0 - 1.0, 14.5, ph, 170.0, 199.4, RAJA)
            tm.booleanOperation(sp, tm.copy(reg_pm), INTER)
            if sp.volume > 0.0005:
                tm.booleanOperation(morro_base, sp, DIFF)
                n_pm += 1

        # 3b. FLANCOS 100% CERRADOS TECHO <-> PANZA DESDE CAPA 1 (SIN RAMPAS INFERIORES, CERO HUECOS!)
        #     Mitad superior + mitad inferior soldadas punta-a-punta con LIG_MID_M=0.58 mm (+0.26 mm a 0.42, +0.32 mm a 0.45)!
        Y_MID_M = 219.0
        LIG_MID_M = 0.58
        reg_fl_top = box(-40.0, 11.8, Y_MID_M + LIG_MID_M/2.0, 270.0, z_m_rib0 - 0.5, z_m_rib1)
        tm.booleanOperation(reg_fl_top, tm.copy(f_m_open_top), INTER)
        tm.booleanOperation(reg_fl_top, tm.copy(z_proh), DIFF)

        reg_fl_bot = box(-40.0, 11.8, 170.0, Y_MID_M - LIG_MID_M/2.0, z_m_rib0 - 0.5, z_m_rib1)
        tm.booleanOperation(reg_fl_bot, tm.copy(f_m_open_bot), INTER)
        tm.booleanOperation(reg_fl_bot, tm.copy(z_proh), DIFF)

        n_sl = 0
        for x_s, ph_s in ((-20.5, 1), (-12.5, -1), (-4.5, 1), (3.5, -1)):
            s_t = zigzag_rib(x_s, 3.60, z_m_rib1 + 0.5, z_m_rib0 - 1.0, 15.0, ph_s, Y_MID_M + LIG_MID_M/2.0, 270.0, RAJA)
            tm.booleanOperation(s_t, tm.copy(reg_fl_top), INTER)
            if s_t.volume > 0.0005:
                tm.booleanOperation(morro_base, s_t, DIFF)
                tm.booleanOperation(morro_base, mirror_x(s_t), DIFF)
                n_sl += 2
            s_b = zigzag_rib(x_s, 3.60, z_m_rib1 + 0.5, z_m_rib0 - 1.0, 15.0, ph_s, 170.0, Y_MID_M - LIG_MID_M/2.0, RAJA)
            tm.booleanOperation(s_b, tm.copy(reg_fl_bot), INTER)
            if s_b.volume > 0.0005:
                tm.booleanOperation(morro_base, s_b, DIFF)
                tm.booleanOperation(morro_base, mirror_x(s_b), DIFF)
                n_sl += 2

        # Muro guia vertical TECHO <-> PANZA 100% COMPLETO DESDE CAPA 1 (0 huecos, 0 rampas!) pegado a FP10 (X=11.4 y espejo X=65.36)
        for reg_g, y0g, y1g in ((reg_fl_top, Y_MID_M + LIG_MID_M/2.0, 270.0), (reg_fl_bot, 170.0, Y_MID_M - LIG_MID_M/2.0)):
            sg = box(11.4 - RAJA/2.0, 11.4 + RAJA/2.0, y0g, y1g, z_m_rib0 - 0.5, z_m_rib1)
            tm.booleanOperation(sg, tm.copy(reg_g), INTER)
            if sg.volume > 0.0005:
                tm.booleanOperation(morro_base, sg, DIFF)
                tm.booleanOperation(morro_base, mirror_x(sg), DIFF)
                n_sl += 2

        # 3c. TABIQUES INTERIORES EN "L" PEGADOS A DJI O4 PRO DESDE CAPA 1 (X=16.4 + pata horizontal en Y=204 soldada a X=11.4!)
        LIG_FOOT = 0.62
        reg_in_l = box(11.4 + LIG_FOOT, 17.0, 204.0, 270.0, z_m_rib0 - 0.5, z_m_rib1)
        tm.booleanOperation(reg_in_l, tm.copy(f_m_open_top), INTER)
        tm.booleanOperation(reg_in_l, tm.copy(z_proh), DIFF)
        for x_in in (16.4,):
            si = box(x_in - RAJA/2.0, x_in + RAJA/2.0, 204.0, 270.0, z_m_rib0 - 0.5, z_m_rib1)
            si_foot = box(11.4 + LIG_FOOT, x_in + RAJA/2.0, 204.0, 204.0 + RAJA, z_m_rib0 - 0.5, z_m_rib1)
            tm.booleanOperation(si, si_foot, UNION)
            tm.booleanOperation(si, tm.copy(reg_in_l), INTER)
            if si.volume > 0.0005:
                tm.booleanOperation(morro_base, si, DIFF)
                tm.booleanOperation(morro_base, mirror_x(si), DIFF)
                n_sl += 2

        # 3d. REFUERZO LOMO DELANTERO DELANTE DE FP11 (Z=724..737, Y=234.8..techo!)
        reg_crown = box(18.0, 2.0*XC - 18.0, 234.8, 265.0, 722.0, z_m_rib1)
        tm.booleanOperation(reg_crown, tm.copy(f_m_open_top), INTER)
        tm.booleanOperation(reg_crown, tm.copy(z_proh), DIFF)
        tm.booleanOperation(reg_crown, semi((XC, 241.5, 726.0), (0.0, -math.sin(math.radians(42.0)), -math.cos(math.radians(42.0)))), DIFF)
        n_cr = 0
        for dx_c in (-9.5, 0.0, 9.5):
            xc_r = XC + dx_c
            sc_r = box(xc_r - RAJA/2.0, xc_r + RAJA/2.0, 234.8, 265.0, 722.0, z_m_rib1)
            tm.booleanOperation(sc_r, tm.copy(reg_crown), INTER)
            if sc_r.volume > 0.0005:
                tm.booleanOperation(morro_base, sc_r, DIFF)
                n_cr += 1

        tm.booleanOperation(morro_base, box(-100.0, 180.0, 150.0, 300.0, Z_F04_START, Z_MORRO_FRONT), INTER)
        print(f"   F04 listo: celosia_panza={n_pm}, flancos_y_tabiques={n_sl}, lomo={n_cr} | lumps={morro_base.lumps.count}")
        assert morro_base.lumps.count == 1

    # =========================================================================
    # 4. ACTUALIZAR FUSION 360, AUDITAR COLISIONES Y EXPORTAR STLs CANONICOS!
    # =========================================================================
    def upsert_comp(parent_occ, comp_name, body_name, tb):
        occ = find_occ(parent_occ, comp_name.split('.')[0] + '.')
        if occ is None:
            occ = parent_occ.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name = comp_name
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        nb = comp.bRepBodies.add(tb, bf)
        nb.name = body_name
        nb.opacity = 1.0
        bf.finishEdit()
        occ.isLightBulbOn = True
        return occ

    if DO_F03:   upsert_comp(occ_01a, occ_f03.component.name, 'F03 Anillo 3 Costillado LW-PLA (cuello macho Capa 1, 0 cuter)', a3_base)
    if DO_F04:   upsert_comp(occ_01a, occ_f04.component.name, 'F04 Morro Monocasco 360 LW-PLA (cuello macho Capa 1)', morro_base)
    if DO_FP20:  upsert_comp(occ_01b, 'FP20. Anillo union morro F03 (PLA)', 'FP20 Anillo collar exterior F03 (4x M3 + ranura FP07)', fp20)
    if DO_FP21:  upsert_comp(occ_01b, 'FP21. Anillo union morro F04 (PLA)', 'FP21 Anillo collar exterior F04 (brida 6 mm + 4x M3 + orejeta M2 FP11 integrada)', fp21)
    for leg in ('FP04.', 'FP08.', 'FP09.', 'FP12.'):
        o_leg = find_occ(occ_01b, leg)
        if o_leg: o_leg.isLightBulbOn = False

    b_fp16 = tm.copy(occ_fp16.component.bRepBodies.item(0))
    b_fp10 = tm.copy(occ_fp10.component.bRepBodies.item(0))
    b_fp07 = tm.copy(occ_fp07.component.bRepBodies.item(0))
    b_fp11 = tm.copy(occ_fp11.component.bRepBodies.item(0))
    b_fp12 = tm.copy(occ_fp12.component.bRepBodies.item(0))
    b_f05  = tm.copy(occ_f05.component.bRepBodies.item(0))
    chk_list = []
    if DO_FP20:
        b_fp21_chk = fp21 if DO_FP21 else tm.copy(find_occ(occ_01b, 'FP21.').component.bRepBodies.item(0))
        chk_list += [("FP20 vs FP21", fp20, b_fp21_chk), ("FP20 vs F05", fp20, b_f05), ("FP20 vs FP07", fp20, b_fp07),
                     ("FP20 vs FP16", fp20, b_fp16)]
    if DO_FP21:
        b_fp20_chk = fp20 if DO_FP20 else tm.copy(find_occ(occ_01b, 'FP20.').component.bRepBodies.item(0))
        chk_list += [("FP21 vs FP20", fp21, b_fp20_chk), ("FP21 vs FP07", fp21, b_fp07), ("FP21 vs FP10", fp21, b_fp10),
                     ("FP21 vs FP11", fp21, b_fp11)]
    if DO_F03:
        b_fp20 = fp20 if DO_FP20 else tm.copy(find_occ(occ_01b, 'FP20.').component.bRepBodies.item(0))
        chk_list += [("F03 vs FP20", a3_base, b_fp20), ("F03 vs F05", a3_base, b_f05), ("F03 vs FP16", a3_base, b_fp16)]
    if DO_F04:
        b_fp21 = fp21 if DO_FP21 else tm.copy(find_occ(occ_01b, 'FP21.').component.bRepBodies.item(0))
        chk_list += [("F04 vs FP21 (collar)", morro_base, b_fp21), ("F04 vs FP11", morro_base, b_fp11)]
    for nm, ba, bb in chk_list:
        v = vol_inter(ba, bb)
        print(f"   Colision {nm:26s}: {v:.6f} cm3 {'OK' if v < 1e-4 else 'COLISION!'}")

    exp_mgr = des.exportManager
    def export_stl(tb_orig, flip_z, out_dir, fname):
        bc = tm.copy(tb_orig)
        if flip_z:
            mr = adsk.core.Matrix3D.create()
            mr.setWithArray([1, 0, 0, 0,  0, -1, 0, 0,  0, 0, -1, 0,  0, 0, 0, 1])
            tm.transform(bc, mr)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_M_EXP': o.deleteMe()
        te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        te.component.name = 'TEMP_M_EXP'
        tc = te.component
        bf = tc.features.baseFeatures.add()
        bf.startEdit(); tc.bRepBodies.add(bc, bf); bf.finishEdit()
        fpath = os.path.join(out_dir, fname)
        opts = exp_mgr.createSTLExportOptions(tc.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        te.deleteMe()
        bb2 = bc.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"   STL OK ({kb:7.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm] {fname}")

    if DO_F03:   export_stl(a3_base,    True,  OUT_01A, "F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado).stl")
    if DO_F04:   export_stl(morro_base, False, OUT_01A, "F04. Morro desmontable (LW-PLA costillado).stl")
    if DO_FP20:  export_stl(fp20,       True,  OUT_01B, "FP20. Anillo union morro F03 (PLA).stl")
    if DO_FP21:  export_stl(fp21,       False, OUT_01B, "FP21. Anillo union morro F04 (PLA).stl")
    print("UNION MORRO COLLAR EXTERIOR + CAPA 1 COMPLETADA.")
