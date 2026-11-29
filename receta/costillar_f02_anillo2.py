import adsk.core, adsk.fusion, os, math

def run(_context=None):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 143.51
    c1 = 456.0
    c_hembra = 461.5      # 5.5 mm camisa hembra trasera limpia para el macho de F01
    c2 = 555.0
    c2_macho = 560.5      # 5.5 mm cuello macho delantero (apoyado plano en cama Z=0!)
    MACHO_IN = 0.60
    z_ramp_start = c2 - 1.20  # transicion suave Loft 1.20 mm (identica a F03!)
    RAJA = 0.08
    LIG = 0.76            # ligamento panza -> +0.14 mm soldadura real con pared 0.45 mm
    LIG_T = 0.79          # ligamento isotropico piel mejillas/tocones -> +0.11 mm soldadura real y 0 drops!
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
        return obox(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0),
                    (1, 0, 0), (0, 1, 0), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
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
        r = tm.copy(b); k = d * K
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (k, k), (-k, k), (k, -k), (-k, -k)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r
    def inset_x(b, dx):
        r = tm.copy(b)
        tm.booleanOperation(r, mv(tm.copy(b), dx, 0, 0), INTER)
        tm.booleanOperation(r, mv(tm.copy(b), -dx, 0, 0), INTER)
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

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    print("1. Construyendo envolvente exterior a2_ext (cuello macho Loft 1.20 mm, plano en cama Z=560.5)...")
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_orig = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    tm.booleanOperation(F_orig, box(X_RAIZ_IZQ - 2.0, X_RAIZ_DER + 2.0, 150.0, 300.0, c1 - 2.0, c2_macho + 3.0), INTER)

    b_main = tm.copy(F_orig)
    tm.booleanOperation(b_main, box(-100.0, 180.0, 150.0, 300.0, c1 - 1.0, z_ramp_start), INTER)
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
    tb1 = t_comp.bRepBodies.add(b_main, bf_t)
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

    print("2. Vaciando bahia, escalon de tapa y railes de bateria FP17 (identicos a F03)...")
    x_tapa0, x_tapa1 = XC - 38.0, XC + 38.0
    y_corte_tapa, y_escalon_tapa = 236.5, 234.0
    prisma_tapa = extrude_y_slice(F_orig, y_corte_tapa, x_tapa0, x_tapa1, c1 - 2.0, c2_macho + 2.0)
    p_tapa_x25 = inset_x(prisma_tapa, 2.5)
    p_tapa_x60 = inset_x(prisma_tapa, 6.0)
    tm.booleanOperation(a2_base, box(x_tapa0, x_tapa1, y_escalon_tapa, 270.0, c1 - 1.0, c2_macho + 2.0), DIFF)

    f_centro = tm.copy(F_orig)
    tm.booleanOperation(f_centro, box(XC - 43.0, XC + 43.0, 150.0, 270.0, c1 - 2.0, c2_macho + 2.0), INTER)
    f_centro_in25 = inset_fast(f_centro, 2.5)

    hueco_bahia = tm.copy(p_tapa_x25)
    tm.booleanOperation(hueco_bahia, box(x_tapa0, x_tapa1, 200.0, y_corte_tapa + 0.5, c1 - 1.0, c2_macho + 2.0), INTER)
    tm.booleanOperation(hueco_bahia, f_centro_in25, INTER)

    mensula_apoyo = tm.copy(p_tapa_x25)
    tm.booleanOperation(mensula_apoyo, tm.copy(p_tapa_x60), DIFF)
    tm.booleanOperation(mensula_apoyo, box(x_tapa0, x_tapa1, 230.5, y_escalon_tapa, c1 - 1.0, c2_macho + 2.0), INTER)
    tm.booleanOperation(hueco_bahia, mensula_apoyo, DIFF)

    bb_hb = hueco_bahia.boundingBox
    xw_min, xw_max = bb_hb.minPoint.x * 10.0, bb_hb.maxPoint.x * 10.0
    W_RAIL, H_RAIL = 4.0, 5.0
    rail_izq = box(xw_min - 1.0, xw_min + W_RAIL, 199.0, 200.0 + H_RAIL, c1 - 2.0, c2_macho + 2.0)
    rail_der = box(xw_max - W_RAIL, xw_max + 1.0, 199.0, 200.0 + H_RAIL, c1 - 2.0, c2_macho + 2.0)
    tm.booleanOperation(rail_izq, obox((xw_min + W_RAIL, 200.0 + H_RAIL, 500.0), (K, -K, 0), (K, K, 0), 4.0, 4.0, 300.0), DIFF)
    tm.booleanOperation(rail_der, obox((xw_max - W_RAIL, 200.0 + H_RAIL, 500.0), (-K, -K, 0), (-K, K, 0), 4.0, 4.0, 300.0), DIFF)
    tm.booleanOperation(hueco_bahia, rail_izq, DIFF)
    tm.booleanOperation(hueco_bahia, rail_der, DIFF)
    tm.booleanOperation(a2_base, hueco_bahia, DIFF)

    print("3. Generando 5 costillas longitudinales COMPLETAS en la PANZA (Capa 1 -> Z=461.5, LIG=0.76 mm, 0 voladizos)...")
    z_cost_min, z_cost_max = c_hembra, c2_macho
    suelo_panza = inset_fast(a2_ext, LIG)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a2_ext), 0, LIG, 0), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a2_ext), 0, LIG * K, -LIG * K), INTER)
    suelo_panza = b_op(suelo_panza, mv(tm.copy(a2_ext), 0, LIG * K, +LIG * K), INTER)

    x_p0, x_p1 = xw_min + W_RAIL + 0.30, xw_max - W_RAIL - 0.30
    reg_panza = box(x_p0, x_p1, 170.0, 206.0, z_cost_min, z_cost_max)
    tm.booleanOperation(reg_panza, suelo_panza, INTER)
    # Rampa limpia 45 deg al terminar en Z=461.5 (inicio hembra F01)
    tm.booleanOperation(reg_panza, semi((XC, 200.0, z_cost_min), (0.0, -K, -K)), DIFF)

    n_panza = 0
    for dx_p in (-25.0, -12.5, 0.0, 12.5, 25.0):
        xp = XC + dx_p
        s = box(xp - RAJA/2.0, xp + RAJA/2.0, 170.0, 206.0, z_cost_min, z_cost_max + 0.5)
        tm.booleanOperation(s, tm.copy(reg_panza), INTER)
        if s.volume > 0.002:
            tm.booleanOperation(a2_base, s, DIFF)
            n_panza += 1
    print(f"   Costillas panza longitudinales completas: {n_panza} ranuras")

    print("4. Generando 6+6 costillas longitudinales COMPLETAS en mejillas/tocones (Capa 1 -> Z=461.5, LIG_T=0.79 mm)...")
    a2_izq = tm.copy(a2_ext)
    tm.booleanOperation(a2_izq, box(X_RAIZ_IZQ - 2.0, XC, 140.0, 300.0, c1 - 1.0, c2_macho + 2.0), INTER)
    a2_open_bot = tm.copy(a2_izq)
    for dy in (-3.0, -7.0, -14.0, -24.0):
        tm.booleanOperation(a2_open_bot, mv(tm.copy(a2_izq), 0, dy, 0), UNION)

    techo_ext = mv(tm.copy(a2_open_bot), 0.0, -LIG_T, 0.0)
    for dx, dy, dz in (
        ( LIG_T,       0.0,         0.0),
        ( LIG_T * K,  -LIG_T * K,   0.0),
        (-LIG_T * K,  -LIG_T * K,   0.0),
        ( 0.0,         0.0,        -LIG_T),
        ( 0.0,        -LIG_T * K,  -LIG_T * K),
        ( 0.0,        -LIG_T * K,   LIG_T * K),
    ):
        techo_ext = b_op(techo_ext, mv(tm.copy(a2_open_bot), dx, dy, dz), INTER)

    n_tocon = 0
    for xr in (-5.5, -16.5, -27.5, -38.5, -49.5, -60.0):
        s_izq = box(xr - RAJA/2.0, xr + RAJA/2.0, 140.0, 270.0, z_cost_min, z_cost_max + 0.5)
        tm.booleanOperation(s_izq, tm.copy(techo_ext), INTER)
        if s_izq.volume > 0.002:
            tm.booleanOperation(a2_base, s_izq, DIFF)
            tm.booleanOperation(a2_base, mirror_x(s_izq), DIFF)
            n_tocon += 2
    print(f"   Costillas laterales longitudinales completas: {n_tocon} ranuras simetricas")

    tm.booleanOperation(a2_base, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, c1, c2_macho), INTER)
    print(f"5. F02 costillado: vol={a2_base.volume:.3f} cm3, lumps={a2_base.lumps.count}")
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
