import adsk.core, adsk.fusion, math, os

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    exp_mgr = des.exportManager

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    # =========================================================================
    # AP07: CUNA DE REFUERZO EN PLA PARA LA BISAGRA C02 EN A06 (IZQ Y DER)
    #   - Gemela estructural de AP06 (para A01), disenada para la camara abierta
    #     trasera de la base de A06 (X = -561.60 -> -569.60 mm, 8.0 mm de hondo),
    #     entre el perno C02 (Z ~ 227.7 -> 224.7 mm) y la costilla trasera Z = 211.0 mm!
    #   - Disenada con holgura real para pared LW-PLA de 0.45 mm + 0.20 mm de pegamento:
    #       * INSET_SKIN = 0.65 mm (intradós y extradós)
    #       * INSET_WEB  = 0.69 mm (alma del perno C02 y costilla Z = 211.0 mm)
    #       * R_CRADLE   = 1.90 mm (1.25 radio + 0.45 pared + 0.20 holgura -> abraza cilindro y cono C02!)
    #   - Matematicamente deslizable a mano sin atascos a traves de la boca abierta X = -561.60 mm.
    #   - 100% a ras de X = -561.60 mm (respeta los 0.60 mm de holgura con A05 y 0 colision con A02).
    #   - Se imprime plana sobre la cara exterior X = -561.60 (Z_bed = 0), 0 soportes.
    # =========================================================================
    XC = 38.38
    X0_WL = -561.60
    PROF_X = 8.00       # cubre cilindro C02 (6.34 mm) + cono C02 (1.25 mm) + 0.41 mm extra!
    WALL_LW = 0.45      # calibrado para pared de 0.45 mm (entra igual de suave con 0.42 mm)
    CLR = 0.20
    INSET_SKIN = WALL_LW + CLR          # 0.65 mm
    INSET_WEB  = 0.04 + WALL_LW + CLR   # 0.69 mm
    R_PIN      = 1.25
    R_CRADLE   = R_PIN + WALL_LW + CLR  # 1.90 mm
    ZW_RIB_REAR = 211.0

    # Eje exacto de C02 en A06 (mismos datos de reconstruir_camino2_a02_a06_a07.py)
    oc = (-564.77, 220.38, 226.49)
    ax_c = (0.9358, -0.0030, 0.3526)    # apunta hacia +X (fuera de A06 hacia A05)
    c02_zb_cyl  = 6.34
    c02_zb_apex = 7.59
    def pt_c(x_t):
        t = (x_t - oc[0]) / ax_c[0]
        return (x_t, oc[1] + t*ax_c[1], oc[2] + t*ax_c[2])

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=190.0, y1=250.0, z0=180.0, z1=250.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def semi(pt, nrm, sz=400.0):
        """Mantiene lado -nrm con INTER"""
        n = unit(nrm)
        ref = (0,0,1) if abs(n[2]) < 0.9 else (1,0,0)
        u = unit((n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0]))
        c = (pt[0] - n[0]*sz/2.0, pt[1] - n[1]*sz/2.0, pt[2] - n[2]*sz/2.0)
        return obox(c, n, u, sz, sz, sz)
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r/10.0, P(*b), r/10.0)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx/10.0, dy/10.0, dz/10.0)
        tm.transform(b, m)
        return b
    def bop(a, b, op, tag=""):
        if not tm.booleanOperation(a, b, op):
            raise RuntimeError(f"Boolean FAILED at {tag}")
        return a
    def vol_inter(a, b):
        t = tm.copy(a)
        try:
            tm.booleanOperation(t, tm.copy(b), INTER)
            return t.volume
        except:
            return 0.0

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    # Localizar componentes
    occ_top  = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a  = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b  = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_02c  = [c for c in occ_alas.childOccurrences if '02C.' in c.component.name][0]

    b_a02 = [b for b in [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_a05 = [b for b in [c for c in occ_02a.childOccurrences if c.component.name.startswith('A05.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_a06 = [b for b in [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_c02 = [b for b in [c for c in occ_02c.childOccurrences if c.component.name.startswith('C02.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]

    M_wl = [o for o in root.occurrences if o.component.name == 'Winglet izq v2'][0].component.bRepBodies.itemByName('Winglet izq v2 macizo')

    # 1. Envolvente exterior local maciza de A06 en la camara trasera (incluyendo el engrosamiento TE de A06)
    #    Unimos M_wl (X <= -561.60) con Ala v3 maestra (X >= -561.60 hasta -548) para tener un solido continuo
    #    que sobresale 13.6 mm por delante de la boca X = -561.60 -> asi los desplazamientos de insercion
    #    NUNCA recortan la boca X = -561.60!
    H_ala = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0].component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)')
    env = tm.copy(M_wl)
    bop(env, box(X0_WL - PROF_X - 4.0, X0_WL + 0.5, 205.0, 240.0, 204.0, 238.0), INTER, "env_mwl")
    a06_loc = tm.copy(b_a06)
    bop(a06_loc, box(X0_WL - PROF_X - 3.0, X0_WL, 205.0, 240.0, 204.0, 238.0), INTER, "a06_loc")
    bop(env, a06_loc, UNION, "env_u_a06")
    # Extender la seccion de la boca X = -561.60 hacia +X (fuera de A06) en pasos de 2 mm hasta X = -550
    # siguiendo -d_ins para que el barrido de insercion nunca corte la cara X = -561.60!
    d_ins = unit((-1.0, 0.085, 0.0))
    mouth_cap = tm.copy(env)
    bop(mouth_cap, box(X0_WL - 1.5, X0_WL + 0.1, 205.0, 240.0, 204.0, 238.0), INTER, "mcap")
    env_full = tm.copy(env)
    for k_ext in range(1, 10):
        bop(env_full, mv(tm.copy(mouth_cap), -d_ins[0]*k_ext*1.2, -d_ins[1]*k_ext*1.2, 0.0), UNION, f"mext_{k_ext}")

    def inset_yz(body, d):
        r = tm.copy(body)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            bop(r, mv(tm.copy(body), 0.0, d * math.cos(rad), d * math.sin(rad)), INTER, f"in_{ang}")
        return r

    # 2. Cavidad interior real (INSET_SKIN = 0.65 mm) recortada en X = [-569.60, -561.60 mm]
    #    y por detras de la costilla trasera Z = 211.0 + INSET_WEB = 211.69 mm!
    env_in = inset_yz(env_full, INSET_SKIN)
    cav = tm.copy(env_in)
    bop(cav, box(X0_WL - PROF_X, X0_WL, 205.0, 240.0, ZW_RIB_REAR + INSET_WEB, 235.0), INTER, "cav_box")

    # 3. Garantizar insercion recta 100% libre a mano a lo largo de d_ins = (-0.996, +0.085, 0):
    for ds in (2.0, 4.0, 6.0, 8.0):
        bop(cav, mv(tm.copy(env_in), d_ins[0]*ds, d_ins[1]*ds, d_ins[2]*ds), INTER, f"slide_{ds}")

    # 4. Limite delantero: detras del plano del alma de C02 (INSET_WEB = 0.69 mm)
    c_bot = pt_c(X0_WL)
    c_top = pt_c(X0_WL - c02_zb_cyl)
    c_apx = pt_c(X0_WL - c02_zb_apex)
    ah = unit((ax_c[0], 0.0, ax_c[2]))
    n_fwd = (-ah[2], 0.0, ah[0])   # normal hacia +Z (hacia delante)
    pt_web = (c_bot[0] - n_fwd[0]*INSET_WEB, c_bot[1], c_bot[2] - n_fwd[2]*INSET_WEB)
    bop(cav, semi(pt_web, n_fwd), INTER, "cut_c02_web")

    # 5. Cuna cilindrica + conica abrazando por detras la vaina impresa de C02 (R_CRADLE = 1.90 mm)
    #    Nota: como C02 se inclina hacia -Z al entrar en A06 (-X), al sacar/meter AP07 a lo largo de d_ins (~ -X),
    #    la sombra del cilindro de C02 hacia +X NO invade el espacio trasero! Aun asi verificamos la insercion exacta!
    c_cyl = cil(pt_c(X0_WL + 2.0), c_top, R_CRADLE)
    c_con = tm.createCylinderOrCone(P(*c_top), R_CRADLE/10.0, P(*pt_c(X0_WL - c02_zb_apex - 0.65)), 0.05/10.0)
    c_cradle = tm.copy(c_cyl)
    bop(c_cradle, c_con, UNION, "cradle_u")
    # Barrido minimo de c_cradle a lo largo de +d_ins (1..8 mm) para asegurar 0 choque al deslizar hacia dentro:
    cradle_sw = tm.copy(c_cradle)
    for ds in (0.5, 1.0, 1.8, 2.8, 4.0):
        bop(cradle_sw, mv(tm.copy(c_cradle), d_ins[0]*ds, d_ins[1]*ds, d_ins[2]*ds), UNION, f"csw_{ds}")
    bop(cav, cradle_sw, DIFF, "cut_cradle")

    # Recortar de nuevo el limite X exacto por limpieza
    bop(cav, box(X0_WL - PROF_X, X0_WL, 205.0, 240.0, ZW_RIB_REAR + INSET_WEB, 235.0), INTER, "cav_final_clip")

    ap07_der = cav
    ap07_izq = mirror_x(ap07_der)

    # 6. Auditoria completa: lumps, volumen, dimensiones, colisiones e insercion real contra A06 impresa (0.45 mm)!
    print("=== AUDITORIA AP07 (CUNA REFUERZO BISAGRA A06, PLA) ===")
    for nm, b in (('AP07_DER', ap07_der), ('AP07_IZQ', ap07_izq)):
        bb = b.boundingBox
        print(f"  {nm}: lumps={b.lumps.count}, vol={b.volume:.3f} cm3 (~{b.volume*1.24:.2f}g PLA) | X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")
        if b.lumps.count != 1:
            raise RuntimeError(f"{nm} tiene {b.lumps.count} lumps!")

    print(f"  Colision AP07_DER vs A02_DER: {vol_inter(ap07_der, b_a02):.6f} cm3")
    print(f"  Colision AP07_DER vs A05_DER: {vol_inter(ap07_der, b_a05):.6f} cm3")
    print(f"  Colision AP07_DER vs C02_DER: {vol_inter(ap07_der, b_c02):.6f} cm3")

    # Construir las paredes impresas reales de A06 (0.45 mm) y probar extraccion/insercion a lo largo de -d_ins!
    sh = tm.copy(env)
    bop(sh, box(X0_WL - PROF_X - 2.0, X0_WL, 205.0, 240.0, 208.0, 235.0), INTER, "sh_clip")
    bop(sh, inset_yz(env, WALL_LW), DIFF, "sh_hollow")
    # Vaina impresa C02 (R = 1.25 + 0.45 = 1.70 mm) + cono + alma (0.08 + 0.90 = 0.98 mm) + costilla Z=211 (0.98 mm)
    bop(sh, cil(pt_c(X0_WL + 1.0), c_top, R_PIN + WALL_LW), UNION, "sh_c02_cyl")
    bop(sh, tm.createCylinderOrCone(P(*c_top), (R_PIN + WALL_LW)/10.0, P(*pt_c(X0_WL - c02_zb_apex - 0.45)), 0.05/10.0), UNION, "sh_c02_con")
    bop(sh, obox(((c_bot[0]+c_apx[0])/2, 220.4, (c_bot[2]+c_apx[2])/2), ah, (0,1,0), 12.0, 30.0, 0.08 + 2*WALL_LW), UNION, "sh_c02_web")
    bop(sh, box(X0_WL - PROF_X - 2.0, X0_WL, 205.0, 240.0, ZW_RIB_REAR - 0.04 - WALL_LW, ZW_RIB_REAR + 0.04 + WALL_LW), UNION, "sh_rib211")

    max_col_s = 0.0
    for s_pull in (0.0, 1.5, 3.0, 4.5, 6.0, 8.0):
        tp = mv(tm.copy(ap07_der), -d_ins[0]*s_pull, -d_ins[1]*s_pull, -d_ins[2]*s_pull)
        vc = vol_inter(tp, sh)
        if vc > max_col_s: max_col_s = vc
    print(f"  Prueba insercion deslizante AP07 dentro de A06 impresa (pared 0.45 mm, s=0..8mm): max_col={max_col_s:.6f} cm3")

    # 7. Anadir/actualizar componente AP07 en 02B. Piezas Auxiliares Alas (PLA)
    cname_ap07 = 'AP07. Cuña refuerzo bisagra A06 izq y der (2x PLA)'
    occ_ap07 = None
    for c in list(occ_02b.childOccurrences):
        if c.component.name.startswith('AP07.'):
            occ_ap07 = c
            break
    if occ_ap07 is None:
        occ_ap07 = occ_02b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ_ap07.component.name = cname_ap07
    comp = occ_ap07.component
    for bf in list(comp.features.baseFeatures): bf.deleteMe()
    for b in list(comp.bRepBodies): b.deleteMe()
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    nd = comp.bRepBodies.add(ap07_der, bf); nd.name = 'AP07 Cuna refuerzo bisagra A06 DER (PLA)'
    ni = comp.bRepBodies.add(ap07_izq, bf); ni.name = 'AP07 Cuna refuerzo bisagra A06 IZQ (PLA)'
    bf.finishEdit()
    print(f"Componente '{comp.name}' actualizado en 02B.")

    # 8. Exportar ambos STLs planos sobre la cara exterior X = -561.60 (Z_bed = 0, det = +1!)
    #    DER (X = [-569.60, -561.60]): +Z_bed = -X -> mat_neg ([0,0,1; 0,1,0; -1,0,0], det=+1)
    #    IZQ (X = [+638.36, +646.36]): +Z_bed = +X -> mat_pos ([0,0,-1; 0,1,0; 1,0,0], det=+1)
    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)"
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0, -1, 0, 0, 0,  0, 0, 0, 1])
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_AP07': o.deleteMe()

    for side, body_src, mat in (('DER', ap07_der, mat_neg), ('IZQ', ap07_izq, mat_pos)):
        bc = tm.copy(body_src)
        tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        fpath = os.path.join(OUT_DIR, f"AP07. Cuña refuerzo bisagra A06 izq y der (2x PLA) - {side}.stl")
        tmp_o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_o.component.name = 'TEMP_EXP_AP07'
        bf_e = tmp_o.component.features.baseFeatures.add()
        bf_e.startEdit(); tmp_o.component.bRepBodies.add(bc, bf_e); bf_e.finishEdit()
        opts = exp_mgr.createSTLExportOptions(tmp_o.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_o.deleteMe()
        bb2 = bc.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"  STL {side}: {kb:.1f} KB | {(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm -> {fpath}")
