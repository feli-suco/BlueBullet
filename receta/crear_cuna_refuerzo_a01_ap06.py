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
    # AP06: CUNA DE REFUERZO EN PLA PARA EL HUECO TRASERO DE LA BISAGRA EN A01
    #   - Encaja a ras en el hueco abierto trasero de A01 (X = -315.40 -> -305.40 mm,
    #     10.0 mm de profundidad), detras del perno C02 (O2.50 mm) y hasta el borde de fuga.
    #   - Abraza por detras el cilindro + cono del perno C02 (R = 1.87 mm = 1.25 + 0.42 pared + 0.20 holgura)
    #     y apoya a 0.20 mm de la Costilla A diagonal y de ambas pieles (intradós y extradós).
    #   - Matematicamente deslizable a mano a lo largo del eje del perno (a_pin) sin atascos.
    #   - Impresion en PLA 100% plana sobre la cara exterior X = -315.40 (Z_bed = 0), 0 soportes.
    # =========================================================================
    XC = 38.38
    X_CORTE = -315.40
    PROF_X  = 10.00      # profundidad en X: -315.40 -> -305.40 mm (cubre cilindro 6.0 + cono 2.3 + 1.7 sobre Costilla A)
    WALL_LW = 0.42       # pared impresa de A01 en LW-PLA modo espiral
    CLR     = 0.20       # holgura de deslizamiento + pegado con CA por cada cara
    INSET_SKIN = WALL_LW + CLR          # 0.62 mm desde la piel exterior de A01
    INSET_WEB  = 0.04 + WALL_LW + CLR   # 0.66 mm desde el plano medio de la ranura (0.08/2 + 0.42 + 0.20)
    R_PIN      = 1.25
    R_CRADLE   = R_PIN + WALL_LW + CLR  # 1.87 mm (abraza cilindro impreso R=1.67 con 0.20 de holgura)
    k = math.sqrt(0.5)
    C_RIBA = 11.67 / k   # x + z = 16.50387 mm (Costilla A kk=6)

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=190.0, y1=250.0, z0=150.0, z1=650.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def semi(pt, nrm, sz=400.0):
        """Mantiene el semiespacio en direccion -nrm (elimina lado +nrm cuando se usa con DIFF, o mantiene -nrm con INTER)"""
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
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_02c = [c for c in occ_alas.childOccurrences if '02C.' in c.component.name][0]
    occ_a01 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A01.')][0]
    occ_a02 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0]
    occ_a04 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A04.')][0]
    occ_c02 = [c for c in occ_02c.childOccurrences if c.component.name.startswith('C02.')][0]

    H_orig = [o for o in root.occurrences if o.name.startswith('Ala v3 maestra')][0].component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)')
    b_a01_der = [occ_a01.component.bRepBodies.item(i) for i in range(occ_a01.component.bRepBodies.count) if occ_a01.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]
    b_a02_der = [occ_a02.component.bRepBodies.item(i) for i in range(occ_a02.component.bRepBodies.count) if occ_a02.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]
    b_a04_der = [occ_a04.component.bRepBodies.item(i) for i in range(occ_a04.component.bRepBodies.count) if occ_a04.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]
    b_c02_der = [occ_c02.component.bRepBodies.item(i) for i in range(occ_c02.component.bRepBodies.count) if occ_c02.component.bRepBodies.item(i).boundingBox.minPoint.x*10 < 0][0]

    # Eje exacto del Perno raiz O3
    pb = None
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName('Perno raiz O3')
        if b: pb = b; break
    cyl_g = [f.geometry for f in pb.faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
    o_pin = (cyl_g.origin.x * 10.0, cyl_g.origin.y * 10.0, cyl_g.origin.z * 10.0)
    a_pin = (cyl_g.axis.x, cyl_g.axis.y, cyl_g.axis.z)
    if a_pin[0] < 0:
        a_pin = (-a_pin[0], -a_pin[1], -a_pin[2])
    def p_pin(s):
        return (o_pin[0] + a_pin[0]*s, o_pin[1] + a_pin[1]*s, o_pin[2] + a_pin[2]*s)

    s_mouth = (X_CORTE - o_pin[0]) / a_pin[0]
    s_top   = (X_CORTE - 3.0 - o_pin[0]) / a_pin[0]
    s_fin   = (pb.boundingBox.maxPoint.x * 10.0 + 0.3 - o_pin[0]) / a_pin[0]
    s_int   = (C_RIBA - (o_pin[0] + o_pin[2])) / (a_pin[0] + a_pin[2])
    p_mouth = p_pin(s_mouth)
    p_top   = p_pin(s_top)
    p_fin   = p_pin(s_fin)
    p_int   = p_pin(s_int)

    # 1. Envolvente exterior local maciza de A01 (H_orig U A01_DER para incluir el TE engrosado 1.15 mm!)
    #    H_orig continua suavemente hacia -X mas alla de X_CORTE, asi que inset_yz es 100% limpio en X = -315.40
    env = tm.copy(H_orig)
    bop(env, box(X_CORTE - 5.0, X_CORTE + PROF_X + 4.0, 200.0, 240.0, 276.0, 332.0), INTER, "env_H")
    a01_te = tm.copy(b_a01_der)
    bop(a01_te, box(X_CORTE, X_CORTE + PROF_X + 4.0, 200.0, 240.0, 276.0, 305.0), INTER, "a01_te")
    bop(env, a01_te, UNION, "env_u_te")
    # Extender ligeramente el TE engrosado hacia -X siguiendo el barrido del ala (sin encoger en X=-315.40)
    bop(env, mv(tm.copy(a01_te), -2.0, 0.0, -0.7), UNION, "env_ext_te")

    # 2. Cavidad interior real disponible (inset perpendicular INSET_SKIN = 0.62 mm en intrados y extrados)
    def inset_yz(body, d):
        r = tm.copy(body)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            bop(r, mv(tm.copy(body), 0.0, d * math.cos(rad), d * math.sin(rad)), INTER, f"in_{ang}")
        return r

    cav_int = inset_yz(env, INSET_SKIN)
    # Recortar exactamente al rango X = [-315.40, -305.40 mm] (10.0 mm de profundidad)
    bop(cav_int, box(X_CORTE, X_CORTE + PROF_X, 200.0, 240.0, 278.0, 326.0), INTER, "cav_x")

    # 4. Cortar limite delantero: detras del plano del eje del perno (INSET_WEB = 0.66 mm)
    #    Normal del plano del eje del perno apuntando hacia +Z (hacia delante):
    ah = unit((a_pin[0], 0.0, a_pin[2]))
    n_fwd = (-ah[2], 0.0, ah[0])   # n_fwd . ah = 0, n_fwd[2] > 0 (apunta hacia delante +Z)
    pt_web = (p_mouth[0] - n_fwd[0]*INSET_WEB, p_mouth[1], p_mouth[2] - n_fwd[2]*INSET_WEB)
    bop(cav_int, semi(pt_web, n_fwd), INTER, "cut_pin_web")

    # 5. Cuna cilindrica + conica abrazando la vaina impresa del perno C02 (R_CRADLE = 1.87 mm)
    #    Nota: para deslizamiento libre a lo largo de a_pin, la cuna cilindrica de radio R_CRADLE
    #    se extiende a lo largo de todo el eje del perno (desde p_top hasta p_int + 1.5),
    #    ya que el cono es mas estrecho que el cilindro -> al deslizar hacia dentro abraza el cilindro
    #    en toda su longitud y nunca choca con el cono!
    cradle_cyl = cil(p_top, p_pin(s_int + 2.0), R_CRADLE)
    bop(cav_int, cradle_cyl, DIFF, "cut_cradle")

    # 6. Chaflan trasero/interior paralelo a Costilla A (x + z <= C_RIBA - INSET_WEB * sqrt(2))
    #    deja exactamente 0.20 mm de holgura frente a la pared impresa de Costilla A!
    pt_riba = (p_int[0] - k*INSET_WEB, p_int[1], p_int[2] - k*INSET_WEB)
    bop(cav_int, semi(pt_riba, (k, 0.0, k)), INTER, "cut_riba")

    # 7. Recortar la punta trasera ultra-fina (borde de fuga) donde el espesor PLA cae por debajo de 0.95 mm,
    #    usando un plano paralelo al borde de fuga (recto, 2 perimetros solidos minimos en PLA!)
    #    Medir exactamente en X = -315.40 donde el espesor Y de cav_int alcanza 0.95 mm:
    pl_m = adsk.core.Plane.create(P(X_CORTE + 0.05, 0.0, 0.0), V(1, 0, 0))
    sc_m = tm.planeIntersection(cav_int, pl_m)
    segs_m = []
    for ed in sc_m.edges:
        ev = ed.evaluator; ok, t0, t1 = ev.getParameterExtents(); ok, ps = ev.getStrokes(t0, t1, 0.0008)
        for j in range(len(ps)-1):
            segs_m.append((ps[j].z*10, ps[j].y*10, ps[j+1].z*10, ps[j+1].y*10))
    z_cut_m = sc_m.boundingBox.minPoint.z * 10.0
    for iz in range(int(z_cut_m*10), int(p_mouth[2]*10)):
        zq = iz / 10.0
        ys = [y0 + (zq-z0)/(z1-z0)*(y1-y0) for z0,y0,z1,y1 in segs_m if (z0-zq)*(z1-zq)<=0 and abs(z1-z0)>1e-7]
        if len(ys) >= 2 and (max(ys) - min(ys)) >= 0.95:
            z_cut_m = zq
            break
    # Plano paralelo al eje a_pin (normal -n_fwd) pasando por (X_CORTE, 220, z_cut_m)
    bop(cav_int, semi((X_CORTE, 220.0, z_cut_m), (-n_fwd[0], 0.0, -n_fwd[2])), INTER, "trim_te_tip")

    ap06_der = cav_int
    ap06_izq = mirror_x(ap06_der)

    # 8. Auditoria completa: lumps, volumen, dimensiones, colisiones y prueba de insercion deslizante!
    print("=== AUDITORIA AP06 (CUNA REFUERZO BISAGRA A01, PLA) ===")
    for nm, b in (('AP06_DER', ap06_der), ('AP06_IZQ', ap06_izq)):
        bb = b.boundingBox
        print(f"  {nm}: lumps={b.lumps.count}, vol={b.volume:.3f} cm3 (~{b.volume*1.24:.2f}g PLA) | X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")
        if b.lumps.count != 1:
            raise RuntimeError(f"{nm} tiene {b.lumps.count} lumps!")

    print(f"  Colision AP06_DER vs A02_DER: {vol_inter(ap06_der, b_a02_der):.6f} cm3")
    print(f"  Colision AP06_DER vs A04_DER: {vol_inter(ap06_der, b_a04_der):.6f} cm3")
    print(f"  Colision AP06_DER vs C02_DER: {vol_inter(ap06_der, b_c02_der):.6f} cm3")

    # Prueba de holgura real contra las paredes impresas (0.42 mm) de A01 durante TODO el deslizamiento!
    # Construir las paredes impresas reales de A01 en la zona:
    #   - piel exterior 0.42 mm: env - inset_yz(env, 0.42)
    #   - vaina perno impresa: cil(R=1.67)
    #   - alma impresa: espesor 0.92 mm sobre a_pin
    #   - Costilla A impresa: espesor 0.92 mm sobre C_RIBA
    shell_a01 = tm.copy(env)
    bop(shell_a01, box(X_CORTE, X_CORTE + PROF_X + 2.0, 200.0, 240.0, 278.0, 330.0), INTER, "sh_clip")
    bop(shell_a01, inset_yz(env, WALL_LW), DIFF, "sh_hollow")
    bop(shell_a01, cil(p_top, p_fin, R_PIN + WALL_LW), UNION, "sh_pin")
    bop(shell_a01, obox(((p_top[0]+p_int[0])/2, 220.0, (p_top[2]+p_int[2])/2), ah, (0,1,0), math.hypot(p_int[0]-p_top[0], p_int[2]-p_top[2]), 50.0, 0.08 + 2*WALL_LW), UNION, "sh_web")
    bop(shell_a01, obox((p_int[0]+3.0, 220.0, p_int[2]-3.0), (k,0,k), (0,1,0), 0.08 + 2*WALL_LW, 50.0, 20.0), UNION, "sh_riba")

    max_slide_col = 0.0
    for s_pull in (0.0, 2.0, 4.0, 6.0, 8.0, 10.0):
        t_plug = mv(tm.copy(ap06_der), -a_pin[0]*s_pull, -a_pin[1]*s_pull, -a_pin[2]*s_pull)
        vc = vol_inter(t_plug, shell_a01)
        if vc > max_slide_col: max_slide_col = vc
    print(f"  Prueba insercion deslizante AP06 dentro de A01 impresa (pared 0.42 mm, s=0..10mm): max_col={max_slide_col:.6f} cm3")

    # 9. Anadir/actualizar componente AP06 en 02B. Piezas Auxiliares Alas (PLA)
    cname_ap06 = 'AP06. Cuña refuerzo bisagra A01 izq y der (2x PLA)'
    occ_ap06 = None
    for c in list(occ_02b.childOccurrences):
        if c.component.name.startswith('AP06.'):
            occ_ap06 = c
            break
    if occ_ap06 is None:
        occ_ap06 = occ_02b.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ_ap06.component.name = cname_ap06
    comp = occ_ap06.component
    for bf in list(comp.features.baseFeatures): bf.deleteMe()
    for b in list(comp.bRepBodies): b.deleteMe()
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    n_der = comp.bRepBodies.add(ap06_der, bf); n_der.name = 'AP06 Cuna refuerzo bisagra A01 DER (PLA)'
    n_izq = comp.bRepBodies.add(ap06_izq, bf); n_izq.name = 'AP06 Cuna refuerzo bisagra A01 IZQ (PLA)'
    bf.finishEdit()
    print(f"Componente '{comp.name}' actualizado en 02B.")

    # 10. Exportar ambos STLs apoyados planos sobre la cara exterior X = -315.40 (Z_bed = 0, det = +1!)
    #     Para DER (X = [-315.40, -305.40]): +Z_bed = +X -> mat_pos ([0,0,-1; 0,1,0; 1,0,0], det=+1)
    #     Para IZQ (X = [+382.16, +392.16]): +Z_bed = -X -> mat_neg ([0,0,1; 0,1,0; -1,0,0], det=+1)
    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)"
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0, -1, 0, 0, 0,  0, 0, 0, 1])

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_AP06': o.deleteMe()

    for side, body_src, mat in (('DER', ap06_der, mat_pos), ('IZQ', ap06_izq, mat_neg)):
        bc = tm.copy(body_src)
        tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        fpath = os.path.join(OUT_DIR, f"AP06. Cuña refuerzo bisagra A01 izq y der (2x PLA) - {side}.stl")
        tmp_o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_o.component.name = 'TEMP_EXP_AP06'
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
