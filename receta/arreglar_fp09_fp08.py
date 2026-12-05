import adsk.core, adsk.fusion, math, os

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    XC = 38.38
    c3 = 660.0
    c3_macho = 666.50
    z_morro_front = 739.5
    UPDATE_FP09 = False  # Solo actualizar FP08 sin tocar FP09 existente
    K = 1.0 / math.sqrt(2.0)

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0, y1, z0, z1):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def cil(p1, p2, r): return tm.createCylinderOrCone(P(*p1), r/10.0, P(*p2), r/10.0)
    def cone(p1, r1, p2, r2): return tm.createCylinderOrCone(P(*p1), r1/10.0, P(*p2), r2/10.0)
    def semi(pt, nrm, sz=500.0):
        n = unit(nrm)
        ref = (0,1,0) if abs(n[1]) < 0.9 else (1,0,0)
        u = unit((n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0]))
        c = (pt[0]+n[0]*sz/2, pt[1]+n[1]*sz/2, pt[2]+n[2]*sz/2)
        return obox(c, n, u, sz, sz, sz)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(dx/10.0, dy/10.0, dz/10.0)
        tm.transform(b, m); return b
    def inset_fast(body, d):
        res = tm.copy(body)
        for dx, dy in ((d,0),(-d,0),(0,d),(0,-d),(d*K,d*K),(d*K,-d*K),(-d*K,d*K),(-d*K,-d*K)):
            tm.booleanOperation(res, mv(tm.copy(body), dx, dy, 0.0), INTER)
        return res

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    def vol_inter(a, b):
        t = tm.copy(a)
        try:
            tm.booleanOperation(t, tm.copy(b), INTER)
            return t.volume
        except:
            return 0.0

    # =========================================================================
    # 1. PARAMETROS EXACTOS DEL EJE M3 DEL MORRO (IDENTICOS A costillar_f04_morro.py)
    # =========================================================================
    y_pc, z_pc = 216.0, 663.8
    p_surf = (-29.26, y_pc, z_pc)
    n_m3 = (-0.900, 0.0, 0.436)
    ax_m3_in = unit((-n_m3[0], -n_m3[1], -n_m3[2]))
    def pt_m3(t): return (p_surf[0] + ax_m3_in[0]*t, p_surf[1] + ax_m3_in[1]*t, p_surf[2] + ax_m3_in[2]*t)

    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_full = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    f_morro_pad = tm.copy(F_full)
    tm.booleanOperation(f_morro_pad, box(-100.0, 180.0, 150.0, 300.0, c3 - 6.0, z_morro_front + 3.0), INTER)

    # Piel interior real de F04 (espesor pared espiral LW-PLA = 0.50 mm + 0.05 mm tolerancia CA = 0.55 mm)
    WALL_F04 = 0.55
    piel_int_f04 = inset_fast(f_morro_pad, WALL_F04)

    # =========================================================================
    # 2. RECONSTRUCCION LIMPIA DE FP09 (REFUERZOS CONICOS MORRO IZQ Y DER)
    # =========================================================================
    # Cazoleta exterior de F04 (exacta de costillar_f04_morro.py):
    #   caz_izq = cone(pt_m3(-1.5), 4.80, pt_m3(1.85), 1.45) - semi((-28.23, y_pc, 663.30), (0.62, 0.0, -0.78))
    # Dilatacion exacta de WALL_F04 = 0.55 mm hacia adentro (respaldo interior real de la pared LW-PLA de F04):
    # - Cono a 45 deg desplazado WALL_F04 * sqrt(2) en +ax_m3_in, barrido hacia delante (-ax_m3_in) para 0 anillo flotante!
    # - Recortado por el plano trasero de 38 deg desplazado WALL_F04 en su normal N_caz = unit((0.62, 0.0, -0.78))
    # - Recortado en punta a t = 1.85 + WALL_F04 = 2.40 mm
    d_cone = WALL_F04 * math.sqrt(2.0)  # 0.778 mm
    caz_dil = cone(pt_m3(-1.5 + d_cone), 4.80, pt_m3(1.85 + d_cone), 1.45)
    # Barrido frontal completo para garantizar que NADA de FP09 pueda quedar delante del cono
    caz_front = cil(pt_m3(-6.0), pt_m3(-1.5 + d_cone + 0.05), 5.50)
    tm.booleanOperation(caz_dil, caz_front, UNION)
    # Limite en el plano trasero de 38 deg desplazado WALL_F04 hacia dentro del morro
    n_caz = unit((0.62, 0.0, -0.78))
    p_caz_0 = (-28.23, y_pc, 663.30)
    p_caz_in = (p_caz_0[0] + n_caz[0]*WALL_F04, p_caz_0[1] + n_caz[1]*WALL_F04, p_caz_0[2] + n_caz[2]*WALL_F04)
    tm.booleanOperation(caz_dil, semi(p_caz_in, n_caz), DIFF)
    # Limite en el fondo plano de la cazoleta (t = 1.85 + WALL_F04)
    tm.booleanOperation(caz_dil, semi(pt_m3(1.85 + WALL_F04), ax_m3_in), DIFF)

    # Cuerpo principal de FP09: cilindro limpio R = 4.20 mm hasta t = 6.90 mm (apoyo plano contra FP08 en t = 7.00 mm)
    ref_izq = cil(pt_m3(-2.0), pt_m3(6.90), 4.20)
    # Recorte limpio por la piel interior de F04 (0.55 mm dentro del fuselaje)
    tm.booleanOperation(ref_izq, piel_int_f04, INTER)
    # Recorte limpio del respaldo conico de F04 (0 anillos flotantes, asiento conico continuo a 45 deg!)
    tm.booleanOperation(ref_izq, caz_dil, DIFF)
    # Taladro pasante limpio M3 (O 3.40 mm -> R = 1.70 mm)
    tm.booleanOperation(ref_izq, cil(pt_m3(-6.0), pt_m3(8.5), 1.70), DIFF)
    # Pequeno chaflan de 0.35 mm en la arista trasera interior del taladro para facilitar entrada del tornillo
    tm.booleanOperation(ref_izq, cone(pt_m3(6.55), 1.70, pt_m3(6.95), 2.10), DIFF)

    ref_der = mirror_x(ref_izq)

    # =========================================================================
    # 3. NUEVO FP08 A RAS DEL BORDE DELANTERO DE F03 (Z = 666.50 mm) + ESQUINA 45 DEG + INSERTO TERMICO M3xD5xL4
    # =========================================================================
    # En F03, el cajeado h_caja tiene 5 caras de apoyo:
    #   - Suelo / Techo:    Y = 211.80 .. 220.20 mm  -> FP08 en Y = 212.00 .. 220.00 (holgura 0.20 mm/lado)
    #   - Pared frontal:    t = 6.80 mm (f[540])     -> FP08 en t = 7.00 mm (holgura 0.20 mm a F03, 0.10 mm a FP09)
    #   - Pared lateral -s: s = -4.70 mm (f[538])    -> FP08 en s = -4.50 mm (holgura 0.20 mm) hasta el quiebro t=11.45
    #   - Rampa esquina 45: X + Z = 633.57 (f[537])  -> FP08 en X + Z >= 633.853 (0.20 mm normal de holgura!)
    #   - Espalda plana:    t = 16.50 mm (largo 9.50 mm perpendicular al eje M3, 100% compatible M3x16!)
    #   - Cara delantera:   Z = 666.50 mm (100% A RAS con el borde delantero del cuello macho de F03 -> maxima rigidez y colocacion intuitiva!)
    # Nota convencion aeronautica (mirando desde cola hacia +Z): X < XC es DER (estribor), X > XC es IZQ (babor).
    T_MIN_FP08 = 7.00
    T_MAX_FP08 = 16.50
    u_perp = unit((-ax_m3_in[2], 0.0, ax_m3_in[0]))  # (+0.436, 0, +0.900) apunta a +s
    t_mid = (T_MIN_FP08 + T_MAX_FP08) / 2.0
    len_t = T_MAX_FP08 - T_MIN_FP08
    # Bloque envolvente generoso en s in [-9.0, +15.0] (ancho 24.0 mm, s_mid = +3.0) para llegar limpio hasta Z = 666.50 mm!
    c_base = pt_m3(t_mid)
    c_sop = (c_base[0] + u_perp[0]*3.0, y_pc, c_base[2] + u_perp[2]*3.0)
    sop_der = obox(c_sop, ax_m3_in, (0, 1, 0), len_t, 8.0, 24.0)

    # Tallar la esquina trasera exacta: valido si (s >= -4.50) OR (X + Z >= 633.853)
    p_s_lim = (p_surf[0] + u_perp[0]*(-4.50), y_pc, p_surf[2] + u_perp[2]*(-4.50))
    cut_s = semi(p_s_lim, (-u_perp[0], 0.0, -u_perp[2]))   # s < -4.50
    p_ramp_lim = (-21.01 + 0.20*K, y_pc, 654.58 + 0.20*K)
    cut_ramp = semi(p_ramp_lim, (-K, 0.0, -K))             # X + Z < 633.853
    tm.booleanOperation(cut_s, cut_ramp, INTER)
    tm.booleanOperation(sop_der, cut_s, DIFF)

    # Recorte delantero plano 100% A RAS con el borde delantero de F03 (Z = 666.50 mm)!
    tm.booleanOperation(sop_der, semi((0.0, y_pc, c3_macho), (0.0, 0.0, 1.0)), DIFF)

    # Agujero de inserto termico de laton M3 x OD5 x L4 mm desde la espalda plana t = 16.50 mm:
    # O 4.30 mm (R = 2.15 mm) prof. 4.60 mm (t = 11.90 .. 16.50 mm) + chaflan entrada 0.45 mm a 45 deg
    # Respaldo solido delantero de 4.90 mm (t = 7.00 .. 11.90 mm) con taladro pasante M3 O 3.40 mm (R = 1.70 mm)
    tm.booleanOperation(sop_der, cil(pt_m3(T_MAX_FP08 - 4.60), pt_m3(T_MAX_FP08 + 1.0), 2.15), DIFF)
    tm.booleanOperation(sop_der, cone(pt_m3(T_MAX_FP08 - 0.45), 2.15, pt_m3(T_MAX_FP08 + 0.05), 2.65), DIFF)
    tm.booleanOperation(sop_der, cil(pt_m3(T_MIN_FP08 - 1.0), pt_m3(T_MAX_FP08 + 1.0), 1.70), DIFF)
    sop_izq = mirror_x(sop_der)

    # =========================================================================
    # 4. AUDITORIA GEOMETRICA Y DE COLISIONES REALES
    # =========================================================================
    # Construir cascara REAL de 0.50 mm de F04 alrededor de la cazoleta para auditar colision real con pared LW-PLA!
    caz_ext = cone(pt_m3(-1.5), 4.80, pt_m3(1.85), 1.45)
    tm.booleanOperation(caz_ext, semi(p_caz_0, n_caz), DIFF)
    f04_ext_local = tm.copy(f_morro_pad)
    tm.booleanOperation(f04_ext_local, box(-40.0, 0.0, 200.0, 232.0, 656.0, 676.0), INTER)
    tm.booleanOperation(f04_ext_local, caz_ext, DIFF)
    # Cascara real de 0.48 mm de F04 (pared real LW-PLA de 0.45-0.48 mm)
    d_c48 = 0.48 * math.sqrt(2.0)
    caz_48 = cone(pt_m3(-1.5 + d_c48), 4.80, pt_m3(1.85 + d_c48), 1.45)
    tm.booleanOperation(caz_48, cil(pt_m3(-6.0), pt_m3(-1.5 + d_c48 + 0.05), 5.50), UNION)
    p_caz_48 = (p_caz_0[0] + n_caz[0]*0.48, p_caz_0[1] + n_caz[1]*0.48, p_caz_0[2] + n_caz[2]*0.48)
    tm.booleanOperation(caz_48, semi(p_caz_48, n_caz), DIFF)
    tm.booleanOperation(caz_48, semi(pt_m3(1.85 + 0.48), ax_m3_in), DIFF)
    f04_int_48 = inset_fast(f_morro_pad, 0.48)
    tm.booleanOperation(f04_int_48, caz_48, DIFF)
    f04_shell_real = tm.copy(f04_ext_local)
    tm.booleanOperation(f04_shell_real, f04_int_48, DIFF)

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_lw  = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    b_f03  = [c for c in occ_lw.childOccurrences if c.component.name.startswith('F03.')][0].component.bRepBodies.item(0)
    b_fp04 = [c for c in occ_pla.childOccurrences if c.component.name.startswith('FP04.')][0].component.bRepBodies.item(0)
    b_fp10 = [c for c in occ_pla.childOccurrences if c.component.name.startswith('FP10.')][0].component.bRepBodies.item(0)
    b_fp16 = [c for c in occ_pla.childOccurrences if c.component.name.startswith('FP16.')][0].component.bRepBodies.item(0)

    col_fp09_shell   = vol_inter(ref_izq, f04_shell_real)
    col_fp08_shell   = vol_inter(sop_der, f04_shell_real)
    col_fp09_fp08_d  = vol_inter(ref_izq, sop_der)
    col_fp09_fp08_i  = vol_inter(ref_der, sop_izq)
    col_fp08_f03_d   = vol_inter(sop_der, b_f03)
    col_fp08_f03_i   = vol_inter(sop_izq, b_f03)
    col_fp08_fp04    = vol_inter(sop_der, b_fp04) + vol_inter(sop_izq, b_fp04)
    col_fp08_fp10    = vol_inter(sop_der, b_fp10) + vol_inter(sop_izq, b_fp10)
    col_fp08_fp10_s  = vol_inter(sop_der, mv(tm.copy(b_fp10), 0, 0, -20.0)) + vol_inter(sop_izq, mv(tm.copy(b_fp10), 0, 0, -20.0))
    col_fp08_fp16    = vol_inter(sop_der, b_fp16) + vol_inter(sop_izq, b_fp16)

    print("=== AUDITORIA NUEVO FP08 A RAS (Z = 666.50 mm) ===")
    bb8d = sop_der.boundingBox
    bb8i = sop_izq.boundingBox
    print(f"FP08_DER (X<XC): vol={sop_der.volume:.4f} cm3, faces={sop_der.faces.count}, X=[{bb8d.minPoint.x*10:.2f},{bb8d.maxPoint.x*10:.2f}] Y=[{bb8d.minPoint.y*10:.2f},{bb8d.maxPoint.y*10:.2f}] Z=[{bb8d.minPoint.z*10:.2f},{bb8d.maxPoint.z*10:.2f}]")
    print(f"FP08_IZQ (X>XC): vol={sop_izq.volume:.4f} cm3, faces={sop_izq.faces.count}, X=[{bb8i.minPoint.x*10:.2f},{bb8i.maxPoint.x*10:.2f}] Y=[{bb8i.minPoint.y*10:.2f},{bb8i.maxPoint.y*10:.2f}] Z=[{bb8i.minPoint.z*10:.2f},{bb8i.maxPoint.z*10:.2f}]")
    print(f"Colision FP08_DER vs pared real 0.48mm F04:  {col_fp08_shell:.6f} cm3")
    print(f"Colision FP08_DER vs FP09_DER:               {col_fp09_fp08_d:.6f} cm3")
    print(f"Colision FP08_IZQ vs FP09_IZQ:               {col_fp09_fp08_i:.6f} cm3")
    print(f"Colision FP08_DER vs F03 (en posicion):      {col_fp08_f03_d:.6f} cm3")
    print(f"Colision FP08_IZQ vs F03 (en posicion):      {col_fp08_f03_i:.6f} cm3")
    print(f"Colision FP08 vs FP04 (Pletina tapa):        {col_fp08_fp04:.6f} cm3")
    print(f"Colision FP08 vs FP10 (Trineo FPV sitio):    {col_fp08_fp10:.6f} cm3")
    print(f"Colision FP08 vs FP10 (Trineo FPV -20mm Z):  {col_fp08_fp10_s:.6f} cm3")
    print(f"Colision FP08 vs FP16 (Bandeja Matek):       {col_fp08_fp16:.6f} cm3")
    # Test de insercion desde la bahia (+X -> -X): deslizar FP08_DER en +X varios mm y comprobar 0 colision con F03!
    for dx_ins in (2.0, 5.0, 10.0, 15.0):
        c_ins = vol_inter(mv(tm.copy(sop_der), dx_ins, 0.0, 0.0), b_f03)
        print(f"Colision FP08_DER montaje (+{dx_ins:4.1f}mm en +X) vs F03: {c_ins:.6f} cm3")

    # =========================================================================
    # 5. ACTUALIZAR FP08 (Y OPCIONALMENTE FP09) EN 00. BLUE BULLET v3 - DEFINITIVO
    # =========================================================================
    def replace_bodies(prefix, bodies_named):
        occ = [c for c in occ_pla.childOccurrences if c.component.name.startswith(prefix)][0]
        comp = occ.component
        for bf in list(comp.features.baseFeatures):
            bf.deleteMe()
        for b in list(comp.bRepBodies):
            b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        for nm, tb in bodies_named:
            nb = comp.bRepBodies.add(tb, bf)
            nb.name = nm
        bf.finishEdit()
        return occ

    occ_fp09 = [c for c in occ_pla.childOccurrences if c.component.name.startswith('FP09.')][0]
    if UPDATE_FP09:
        occ_fp09 = replace_bodies('FP09.', [('FP09 Refuerzo Conico DER', ref_izq), ('FP09 Refuerzo Conico IZQ', ref_der)])
    occ_fp08 = replace_bodies('FP08.', [('FP08 Soporte Inserto M3 DER', sop_der), ('FP08 Soporte Inserto M3 IZQ', sop_izq)])
    print("Actualizado FP08 (DER e IZQ) en 00. BLUE BULLET v3 - DEFINITIVO.")

    # =========================================================================
    # 6. EXPORTAR STLs ORIENTADOS PLANOS SOBRE CARA PERPENDICULAR AL EJE M3 (det = +1, 0 SOPORTES!)
    # =========================================================================
    # Base ortonormal dextrógira (det = +1) para cada pieza:
    # - Para FP09_L: cara plana trasera t = 6.90 mm en Z = 0, asiento conico mirando hacia +Z!
    #   e_z_bed = -ax_m3_in (apunta hacia +Z en cama -> asiento conico hacia arriba, 0 soportes!)
    #   e_y_bed = (0, 1, 0)
    #   e_x_bed = e_y_bed x e_z_bed -> det(M) = +1 exacto!
    # - Para FP08_L: cara plana frontal t = 7.00 mm en Z = 0, hueco inserto termico (t = 14.0 mm) mirando hacia +Z!
    #   e_z_bed = +ax_m3_in (apunta hacia +Z en cama -> agujero inserto O4.30 redondo perfecto hacia arriba!)
    #   e_y_bed = (0, 1, 0)
    #   e_x_bed = e_y_bed x e_z_bed -> det(M) = +1 exacto!
    def mat_align_z(ez_world):
        ez = unit(ez_world)
        ey = (0.0, 1.0, 0.0)
        ex = unit((ey[1]*ez[2]-ey[2]*ez[1], ey[2]*ez[0]-ey[0]*ez[2], ey[0]*ez[1]-ey[1]*ez[0]))
        # Comprobar determinante +1: ex . (ey x ez)
        det = ex[0]*(ey[1]*ez[2]-ey[2]*ez[1]) + ex[1]*(ey[2]*ez[0]-ey[0]*ez[2]) + ex[2]*(ey[0]*ez[1]-ey[1]*ez[0])
        assert abs(det - 1.0) < 1e-6, f"det={det}"
        m = adsk.core.Matrix3D.create()
        m.setWithArray([
            ex[0], ex[1], ex[2], 0.0,
            ey[0], ey[1], ey[2], 0.0,
            ez[0], ez[1], ez[2], 0.0,
            0.0,   0.0,   0.0,   1.0
        ])
        return m

    ax_m3_in_der = (-ax_m3_in[0], ax_m3_in[1], ax_m3_in[2])
    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)"
    exp_mgr = des.exportManager

    def export_stl(tb_orig, mat_rot, fname):
        b_copy = tm.copy(tb_orig)
        tm.transform(b_copy, mat_rot)
        bb = b_copy.boundingBox
        cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
        cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
        z0 = bb.minPoint.z
        mt = adsk.core.Matrix3D.create()
        mt.translation = adsk.core.Vector3D.create(-cx, -cy, -z0)
        tm.transform(b_copy, mt)

        for o in list(root.occurrences):
            if o.component.name == 'TEMP_EXPORT_FP09': o.deleteMe()
        tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_occ.component.name = 'TEMP_EXPORT_FP09'
        tmp_comp = tmp_occ.component
        bf = tmp_comp.features.baseFeatures.add()
        bf.startEdit()
        tmp_comp.bRepBodies.add(b_copy, bf)
        bf.finishEdit()
        fpath = os.path.join(OUT_DIR, fname)
        opts = exp_mgr.createSTLExportOptions(tmp_comp.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_occ.deleteMe()
        bb2 = b_copy.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"  STL OK ({kb:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    if UPDATE_FP09:
        export_stl(ref_izq, mat_align_z((-ax_m3_in[0], -ax_m3_in[1], -ax_m3_in[2])),
                   "FP09. Refuerzos conicos morro izq y der (2x PLA) - DER.stl")
        export_stl(ref_der, mat_align_z((-ax_m3_in_der[0], -ax_m3_in_der[1], -ax_m3_in_der[2])),
                   "FP09. Refuerzos conicos morro izq y der (2x PLA) - IZQ.stl")
    # Exportar FP08 DER (X<XC, eje ax_m3_in) e IZQ (X>XC, eje ax_m3_in_der) con cara frontal t=7.00 en Z=0 y hueco inserto O4.30 hacia +Z!
    export_stl(sop_der, mat_align_z(ax_m3_in),
               "FP08. Soportes inserto M3 morro izq y der (2x PLA) - DER.stl")
    export_stl(sop_izq, mat_align_z(ax_m3_in_der),
               "FP08. Soportes inserto M3 morro izq y der (2x PLA) - IZQ.stl")

    # =========================================================================
    # 7. CAPTURAS VISUALES DE VERIFICACION (PRIMER PLANO 3D + CORTE ENSAMBLAJE)
    # =========================================================================
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"

    # Guardar visibilidad original
    vis_root = [(o, o.isLightBulbOn) for o in root.occurrences]
    vis_sub = []
    for c1 in occ_top.childOccurrences:
        vis_sub.append((c1, c1.isLightBulbOn))
        for c2 in c1.childOccurrences:
            vis_sub.append((c2, c2.isLightBulbOn))
            for c3 in c2.childOccurrences:
                vis_sub.append((c3, c3.isLightBulbOn))

    # Captura 1: SOLO FP09_L desde el mismo angulo que la foto del usuario (mirando la cara conica frontal!)
    for o in root.occurrences:
        o.isLightBulbOn = (o == occ_top)
    for c1 in occ_top.childOccurrences:
        c1.isLightBulbOn = (c1 == occ_fus)
    for c2 in occ_fus.childOccurrences:
        c2.isLightBulbOn = (c2 == occ_pla)
    for c3 in occ_pla.childOccurrences:
        c3.isLightBulbOn = (c3 == occ_fp09)

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    c_fp09 = pt_m3(3.5)
    cam.target = P(*c_fp09)
    # Mirando hacia la cara conica frontal (-ax_m3_in) con un ligero angulo 3/4
    cam.eye = P(c_fp09[0] - 18.0, c_fp09[1] + 8.0, c_fp09[2] + 15.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp09_limpio_3d.png"), 1200, 900)

    # Captura 2: Corte horizontal en Y = 216.0 mostrando F04 (pared real 0.48mm) + FP09 + FP08 en un componente temporal
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_VIS_SECCION_FP09': o.deleteMe()
    tmp_vis = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_vis.component.name = 'TEMP_VIS_SECCION_FP09'
    vc = tmp_vis.component
    bf_v = vc.features.baseFeatures.add()
    bf_v.startEdit()
    # Cortar por Y <= 216.0 para ver el interior del cono y taladro perfectamente en seccion!
    cut_y = box(-100.0, 20.0, 150.0, y_pc, 640.0, 685.0)
    s_f04 = tm.copy(f04_shell_real); tm.booleanOperation(s_f04, cut_y, INTER)
    s_fp09 = tm.copy(ref_izq);       tm.booleanOperation(s_fp09, cut_y, INTER)
    s_fp08 = tm.copy(sop_der);       tm.booleanOperation(s_fp08, cut_y, INTER)
    vc.bRepBodies.add(s_f04, bf_v).name = 'F04_pared_real_048mm'
    vc.bRepBodies.add(s_fp09, bf_v).name = 'FP09_seccion'
    vc.bRepBodies.add(s_fp08, bf_v).name = 'FP08_seccion'
    bf_v.finishEdit()

    occ_top.isLightBulbOn = False
    tmp_vis.isLightBulbOn = True
    c_mid = pt_m3(6.0)
    cam.target = P(*c_mid)
    cam.eye = P(c_mid[0] - 8.0, y_pc + 28.0, c_mid[2] + 8.0)
    cam.upVector = V(0, 0, 1)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp09_fp08_corte_ensamblaje.png"), 1200, 900)
    tmp_vis.deleteMe()

    # Captura 3: Vista en planta (desde -Y / +Y) de FP08 encajado en la esquina de F03 + FP09 (mismo angulo que la foto del usuario!)
    occ_f03 = [c for c in occ_lw.childOccurrences if c.component.name.startswith('F03.')][0]
    occ_top.isLightBulbOn = True
    for c1 in occ_top.childOccurrences:
        c1.isLightBulbOn = (c1 == occ_fus)
    for c2 in occ_fus.childOccurrences:
        c2.isLightBulbOn = (c2 in (occ_lw, occ_pla))
    for c3 in occ_lw.childOccurrences:
        c3.isLightBulbOn = (c3 == occ_f03)
    for c3 in occ_pla.childOccurrences:
        c3.isLightBulbOn = (c3 in (occ_fp08, occ_fp09))
    # Hacer F03 semitransparente solo para la foto (restaurar luego!)
    b_f03_live = occ_f03.component.bRepBodies.item(0)
    orig_opac = b_f03_live.opacity
    b_f03_live.opacity = 0.25
    c_esq = pt_m3(10.0)
    cam.target = P(c_esq[0], y_pc, c_esq[2])
    cam.eye = P(c_esq[0], y_pc - 36.0, c_esq[2])
    cam.upVector = V(0, 0, -1)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp08_esquina_f03.png"), 1200, 900)
    b_f03_live.opacity = orig_opac

    # Restaurar visibilidad original
    for o, st in vis_root:
        if o.isValid: o.isLightBulbOn = st
    for o, st in vis_sub:
        if o.isValid: o.isLightBulbOn = st
    vp.refresh()
    print("Capturas guardadas OK.")
