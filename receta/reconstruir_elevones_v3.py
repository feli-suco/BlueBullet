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
    # RECONSTRUCCION INTEGRAL ELEVONES A04 Y A05 (IZQ Y DER) — v3 REFORZADA:
    #   1. UNION A04 <-> A05 MACHO-HEMBRA HUECO GORDO (sin pestaña fina de 0.8 mm!):
    #      - A05 (punta X=-561 en cama, junta arriba): macho hueco aerodinamico cerrado
    #        de 5.8 mm (X=-435.4 -> -429.6 mm, inset=0.68 mm, espesor ~4.3 mm x ~20 mm,
    #        rampa 45 deg X=-436.0 -> -435.35, costilla interna piel a piel).
    #      - A04 (junta X=-435.4 en cama, raiz arriba, imprimir con Bottom = 0 + brim):
    #        hembra abierta de 6.6 mm libres (X=-435.4 -> -428.8 mm), perno central C02
    #        desde Capa 1 y costillas entrando suavemente a 45 deg sobre la hembra!
    #   2. 4 TALADROS CARBONO C02 (varilla O2.30 mm) SUBIDOS DE O2.20 -> O2.55 mm (R=1.275):
    #      - Encaje suave a mano con CA en LW-PLA a 0.45 mm sin forzar ni agrietar la nariz.
    #      - Conos suaves <= 42 deg (dS = 2.30 mm en conos inferiores) + alma piel a piel LIG=0.70.
    #   3. COSTILLADO DENSO EN CELOSIA +-45 DEG (paso 20 mm, doble densidad) + LIG = 0.70 mm:
    #      - Fusion solida de 0.20 mm contra intrados y extrados con pared de 0.45 mm.
    #      - Conserva intactos: borde de fuga 1.15 mm, rebaje 45 deg AP04 y bolsillo AP02.
    # =========================================================================
    XC = 38.38
    K45 = math.sqrt(0.5)
    RAJA = 0.08
    LIG = 0.70
    TE_THK = 1.15
    BLEND_DZ = 14.0
    R_PIN = 2.55 / 2.0      # O2.55 mm para varilla carbono O2.30 mm en LW-PLA 0.45 mm!

    # Junta A04 <-> A05 (misma X exacta del diseno)
    X_JNT_A = -435.40       # cama de A04 (hembra abierta X=-435.40 -> -428.80)
    X_JNT_B = -435.60       # hombro exterior de A05 (0.20 mm holgura nominal junta)
    X_MA_R0 = -436.00       # inicio rampa compacta 45 deg en A05 (solo 0.40 mm micro-chaflan!)
    X_MA_R1 = -435.32       # fin rampa (dX=0.68 mm -> 45 deg exactos!)
    X_MA_TOP = -429.60      # punta macho A05 (5.80 mm dentro de hembra A04!)
    INSET_MA = 0.68         # 0.45 mm pared A04 + 0.23 mm holgura limpia de pegamento!
    A04_HEM_END = -428.80   # fin zona hembra libre en A04 (6.60 mm = 0.80 mm margen sobre macho!)

    # Bolsillo clip central AP02 en A05 (AP02: X=[-441.00,-436.20], Z=[270.73,280.82])
    X_CLIP_LO = -441.70     # fondo del bolsillo del clip AP02 en A05 (0.70 mm holgura axial)

    # Costillas densas dedicadas a elevones (paso 20 mm en celosia +-45 deg!)
    COST_PASO = 20.0
    COST_A0 = -228.33
    COST_B0 = -629.60
    TE_RIB_MARGIN = 4.0

    # Rebaje patilla AP04 en A04 (mismos parametros exactos de crear_patilla_ap04_y_rebaje_a04.py)
    X_HORN = -360.30
    W_BASE_X = 6.00
    Z_BASE_0, Z_BASE_1 = 286.00, 301.00
    PROF_BASE = 1.20
    HOLG_REB = 0.15

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=195.0, y1=245.0, z0=180.0, z1=350.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def semi(pt, nrm, sz=400.0):
        """Semiespacio en direccion +nrm (para DIFF corta +nrm; con INTER mantiene +nrm)"""
        n = unit(nrm)
        ref = (0,0,1) if abs(n[2]) < 0.9 else (1,0,0)
        u = unit((n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0]))
        c = (pt[0] + n[0]*sz/2.0, pt[1] + n[1]*sz/2.0, pt[2] + n[2]*sz/2.0)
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

    # Localizar cuerpos maestros y ensamblaje definitivo
    def find_body(name):
        for o in root.allOccurrences:
            b = o.component.bRepBodies.itemByName(name)
            if b: return b
        raise RuntimeError(f"Body not found: {name}")

    eA5_m = tm.copy(find_body('Elevon mitad A v5 (interior)'))
    eB5_m = tm.copy(find_body('Elevon mitad B v5 (exterior)'))
    H_ala = tm.copy(find_body('Ala v3 izq MH60 12% (superficie exterior)'))

    occ_top  = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a  = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b  = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_02c  = [c for c in occ_alas.childOccurrences if '02C.' in c.component.name][0]

    occ_a04 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A04.')][0]
    occ_a05 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A05.')][0]
    b_a01 = [b for b in [c for c in occ_02a.childOccurrences if c.component.name.startswith('A01.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_a02 = [b for b in [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_a06 = [b for b in [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_ap02 = [b for b in [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP02.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_ap04 = [b for b in [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP04.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_c02  = [b for b in [c for c in occ_02c.childOccurrences if c.component.name.startswith('C02.')][0].component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]

    # Extraer ejes exactos de los 3 pernos C02 DER (Pin 0=punta -561, Pin 1=raiz -316, Pin 2=centro -438)
    pins_c02 = {}
    for i in range(b_c02.lumps.count):
        l = b_c02.lumps.item(i)
        cyl = [f.geometry for f in l.faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
        o = (cyl.origin.x*10, cyl.origin.y*10, cyl.origin.z*10)
        a = (cyl.axis.x, cyl.axis.y, cyl.axis.z)
        if a[0] < 0: a = (-a[0], -a[1], -a[2])
        xm = (l.boundingBox.minPoint.x + l.boundingBox.maxPoint.x)*5.0
        tag = 'tip' if xm < -500 else ('root' if xm > -380 else 'mid')
        pins_c02[tag] = (o, a, l.boundingBox.minPoint.x*10, l.boundingBox.maxPoint.x*10)
    def pin_pt(tag, xv):
        o, a, _, _ = pins_c02[tag]
        t = (xv - o[0]) / a[0]
        return (xv, o[1] + a[1]*t, o[2] + a[2]*t)

    # =========================================================================
    # 1. CUNA LOFT BORDE DE FUGA 1.15 mm (misma que arreglar_elevones_te.py)
    # =========================================================================
    print("1. Construyendo cuna Loft TE 1.15 mm...")
    def section_yz_bounds(body, xv, dz_list):
        pl = adsk.core.Plane.create(P(xv, 0.0, 0.0), V(1, 0, 0))
        sc = tm.planeIntersection(body, pl)
        z_te = sc.boundingBox.minPoint.z * 10.0
        segs = []
        for ed in sc.edges:
            ev = ed.evaluator; ok, t0, t1 = ev.getParameterExtents(); ok, ps = ev.getStrokes(t0, t1, 0.0008)
            for k in range(len(ps)-1): segs.append((ps[k].z*10, ps[k].y*10, ps[k+1].z*10, ps[k+1].y*10))
        out = {}
        for dz in dz_list:
            zq = z_te + dz
            ys = [y0+(zq-z0)/(z1-z0)*(y1-y0) for z0,y0,z1,y1 in segs if (z0-zq)*(z1-zq)<=0 and abs(z1-z0)>1e-7]
            out[dz] = (min(ys), max(ys)) if len(ys)>=2 else None
        return z_te, out

    xs_meas = [-560.5, -530.0, -500.0, -468.0, -435.5, -405.0, -375.0, -345.0, -316.5]
    st_te = []
    for x in xs_meas:
        z_te, d = section_yz_bounds(H_ala, x, (0.12, BLEND_DZ))
        ym0 = (d[0.12][0] + d[0.12][1]) / 2.0
        st_te.append((x, z_te, ym0 - TE_THK/2.0, ym0 + TE_THK/2.0, d[BLEND_DZ][0] + 0.06, d[BLEND_DZ][1] - 0.06))
    def extrap(s0, s1, xn):
        f = (xn - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))
    st_te_all = [extrap(st_te[0], st_te[1], -564.0)] + st_te + [extrap(st_te[-2], st_te[-1], -313.0)]

    for o in list(root.occurrences):
        if o.component.name.startswith('TEMP_ELV3_'): o.deleteMe()
    tmp_te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_te.component.name = 'TEMP_ELV3_TE'
    tcte = tmp_te.component
    li_te = tcte.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for (x, z_te, y0b, y0t, y1b, y1t) in st_te_all:
        pi = tcte.constructionPlanes.createInput()
        pi.setByOffset(tcte.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
        pl = tcte.constructionPlanes.add(pi)
        sk = tcte.sketches.add(pl)
        pts3 = [P(x, y0b, z_te), P(x, y0t, z_te), P(x, y1t, z_te + BLEND_DZ), P(x, y1b, z_te + BLEND_DZ)]
        pts2 = [sk.modelToSketchSpace(q) for q in pts3]
        for i in range(4): sk.sketchCurves.sketchLines.addByTwoPoints(pts2[i], pts2[(i+1)%4])
        li_te.loftSections.add(sk.profiles.item(0))
    tcte.features.loftFeatures.add(li_te)
    cuna_te = tm.copy(tcte.bRepBodies.item(0))
    tmp_te.deleteMe()

    # Solido continuo maestro del elevon completo (eA5 U eB5 U cuna_te)
    E_full = tm.copy(eA5_m)
    bop(E_full, tm.copy(eB5_m), UNION, "E_full_u")
    bop(E_full, tm.copy(cuna_te), UNION, "E_full_te")

    # CRITICO: los cuerpos maestros v5 (eA5_m y eB5_m) heredaban taladros antiguos R=1.575 mm (O3.15 mm)
    # y una raja frontal de 0.05 mm que dejaban solo 0.485 mm de pared en la punta de A05 (R_ext=2.06 mm),
    # provocando que laminadores a >=0.48 mm borraran la nariz entera en las primeras 52 capas!
    # Tapamos limpiamente los 4 taladros antiguos R=1.575 mm + su micro-raja antes de taladrar O2.55 mm real!
    def plug_old_v5_bore(body, tag, x_lo, x_hi):
        o, a, _, _ = pins_c02[tag]
        u_fwd = unit((-a[2], 0.0, a[0]))
        # 1) Cilindro macizo R=1.92 mm (dentro de R_ext>=2.06 mm) para rellenar el viejo taladro R=1.575 mm
        p0 = pin_pt(tag, x_lo - 1.0)
        p1 = pin_pt(tag, x_hi + 1.0)
        pcyl = cil(p0, p1, 1.92)
        bop(pcyl, box(x_lo, x_hi), INTER, f"plug_c_x_{tag}")
        bop(body, pcyl, UNION, f"plug_c_u_{tag}")
        # 2) Tira fina para cerrar la vieja raja de 0.05 mm (tanto delante como su cola trasera) respetando
        #    la superficie exterior exacta mediante copia local desplazada +0.08 mm en +Y!
        loc = tm.copy(body)
        bop(loc, box(x_lo, x_hi), INTER, f"plug_s_loc_{tag}")
        loc_up = mv(tm.copy(loc), 0.0, 0.08, 0.0)
        mid = ((p0[0]+p1[0])/2.0 + u_fwd[0]*0.30,
               (p0[1]+p1[1])/2.0 + u_fwd[1]*0.30,
               (p0[2]+p1[2])/2.0 + u_fwd[2]*0.30)
        L = math.sqrt((p1[0]-p0[0])**2 + (p1[1]-p0[1])**2 + (p1[2]-p0[2])**2)
        strip = obox(mid, a, u_fwd, L, 5.4, 0.14)
        bop(loc_up, strip, INTER, f"plug_s_i_{tag}")
        if loc_up.volume > 1e-7:
            bop(body, loc_up, UNION, f"plug_s_u_{tag}")

    plug_old_v5_bore(E_full, 'tip',  -561.00, -549.50)
    plug_old_v5_bore(E_full, 'mid',  -453.00, -441.55)
    plug_old_v5_bore(E_full, 'mid',  -435.65, -424.20)
    plug_old_v5_bore(E_full, 'root', -327.50, -316.20)

    # =========================================================================
    # 2. PREPARAR SOLIDOS BASE DE A04 Y A05 (con bolsillo AP02, rebaje AP04 y MACHO GORDO en A05!)
    # =========================================================================
    print("2. Construyendo solidos base A04 y A05 (macho hueco gordo 5.8mm en A05)...")
    # A04 base: X = [-435.40, -316.20]
    a04_ext = tm.copy(E_full)
    bop(a04_ext, box(X_JNT_A, -316.20), INTER, "a04_clip_x")

    # A05 base: X = [-561.00, -435.60], con bolsillo exacto para clip AP02 en X = [X_CLIP_LO, -435.60]
    a05_ext = tm.copy(E_full)
    bop(a05_ext, box(-561.00, X_JNT_B), INTER, "a05_clip_x")
    # Plano trasero del bolsillo del clip AP02 (paralelo al eje de bisagra mid, dejando 0.35 mm detras de AP02)
    _, a_mid, _, _ = pins_c02['mid']
    ah_mid = unit((a_mid[0], 0.0, a_mid[2]))
    n_fwd = (-ah_mid[2], 0.0, ah_mid[0])   # apunta hacia delante (+Z)
    # Medir punto mas trasero de AP02 proyectado en n_fwd:
    # AP02 llega a Z=270.73 en X=-441.00 -> a X=-435.60 esa linea paralela esta en Z=270.73 + 0.3771*5.4 = 272.77
    # Con 0.35 mm de holgura: en X=-435.60, Z_clip_back = 272.35 mm (identico al 272.29 mm del A05 anterior!)
    p_clip_back = (-435.60, 220.0, 272.35)
    clip_cut = semi(p_clip_back, n_fwd)
    bop(clip_cut, box(X_CLIP_LO, X_JNT_B + 5.0), INTER, "clip_cut_x")
    bop(a05_ext, clip_cut, DIFF, "a05_cut_clip")

    # Verificar 0 colision con AP02
    assert vol_inter(a05_ext, b_ap02) < 1e-6, f"A05 choca con AP02: {vol_inter(a05_ext, b_ap02)}"

    # Construir MACHO HUECO GORDO en A05 (X = X_MA_R0 (-436.00) -> X_MA_R1 (-435.32) -> X_MA_TOP (-429.60))
    # Seccion cerrada entre Z_TE(x)+11.5 mm (espesor >= 1.1mm tras inset!) y Z_clip_back(x) - 0.68 mm!
    # Helper: extraer contorno cerrado de E_full en plano X=xv con retranqueo inset_y en Y y z_min..z_max
    N_ST = 16
    def male_poly_at_x(xv, inset_y, z_pad_te, z_pad_fwd):
        pl = adsk.core.Plane.create(P(xv, 0.0, 0.0), V(1, 0, 0))
        sc = tm.planeIntersection(E_full, pl)
        segs = []
        for ed in sc.edges:
            ev = ed.evaluator; ok, t0, t1 = ev.getParameterExtents(); ok, ps = ev.getStrokes(t0, t1, 0.0008)
            for k in range(len(ps)-1): segs.append((ps[k].z*10, ps[k].y*10, ps[k+1].z*10, ps[k+1].y*10))
        z_te = sc.boundingBox.minPoint.z * 10.0
        # Linea paralela a p_clip_back: Z_cb(xv) = 272.35 + (a_mid[2]/a_mid[0])*(xv - (-435.60))
        z_cb = 272.35 + (a_mid[2]/a_mid[0]) * (xv - (-435.60))
        za = z_te + z_pad_te
        zb = z_cb - z_pad_fwd
        def yb_at(zq):
            ys = [y0+(zq-z0)/(z1-z0)*(y1-y0) for z0,y0,z1,y1 in segs if (z0-zq)*(z1-zq)<=0 and abs(z1-z0)>1e-7]
            return (min(ys), max(ys)) if len(ys)>=2 else None
        # Asegurar que en za el espesor tras inset_y es >= 0.80 mm
        while za < zb - 6.0:
            yb = yb_at(za)
            if yb and (yb[1] - yb[0] - 2.0*inset_y) >= 0.85:
                break
            za += 0.3
        yb_a = yb_at(za); yb_b = yb_at(zb)
        ym_a = (yb_a[0] + yb_a[1]) / 2.0
        ym_b = (yb_b[0] + yb_b[1]) / 2.0
        upper, lower = [], []
        for i in range(1, N_ST - 1):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za + f * (zb - za)
            yb = yb_at(zq)
            if not yb: continue
            y0, y1 = yb[0] + inset_y, yb[1] - inset_y
            if y1 - y0 < 0.70:
                ym = (yb[0] + yb[1]) / 2.0
                y0, y1 = ym - 0.35, ym + 0.35
            upper.append((y1, zq))
            lower.append((y0, zq))
        lower.reverse()
        # Esquinas delantera/trasera suavemente redondeadas para trazo espiral limpio
        return [(ym_a, za)] + upper + [(ym_b, zb)] + lower

    def build_loft_x(cname, groups):
        tmp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp.component.name = cname
        tc = tmp.component
        def make_prof(xv, poly):
            sk3 = tc.sketches.add(tc.xYConstructionPlane)
            sp1 = sk3.sketchPoints.add(P(xv, 215.0, 250.0))
            sp2 = sk3.sketchPoints.add(P(xv, 225.0, 250.0))
            sp3 = sk3.sketchPoints.add(P(xv, 215.0, 275.0))
            pi = tc.constructionPlanes.createInput(); pi.setByThreePoints(sp1, sp2, sp3)
            pl = tc.constructionPlanes.add(pi)
            sk = tc.sketches.add(pl); sk.isComputeDeferred = True
            col = adsk.core.ObjectCollection.create()
            for y, z in poly: col.add(sk.modelToSketchSpace(P(xv, y, z)))
            spl = sk.sketchCurves.sketchFittedSplines.add(col); spl.isClosed = True
            sk.isComputeDeferred = False
            return sk.profiles.item(0)
        for idx, grp in enumerate(groups):
            op = adsk.fusion.FeatureOperations.NewBodyFeatureOperation if idx == 0 else adsk.fusion.FeatureOperations.JoinFeatureOperation
            li = tc.features.loftFeatures.createInput(op)
            for xv, poly in grp: li.loftSections.add(make_prof(xv, poly))
            tc.features.loftFeatures.add(li)
        res = tm.copy(tc.bRepBodies.item(0))
        tmp.deleteMe()
        return res

    # Recortar A05 limpiamente en X_MA_R0 (-436.00) detras de la linea de anclaje del macho para transicion 45 deg impecable!
    # Nota: delante de p_clip_back ya estaba cortado por clip_cut; detras de p_clip_back, el macho arranca con rampa 45 deg en X_MA_R0=-436.00
    # hasta X_MA_R1=-435.32 (dX=0.68 mm = INSET_MA!) y sigue recto hasta X_MA_TOP=-429.60!
    # Nota importante: en la zona del borde de fuga (detras de za), recortamos A05 a X_JNT_B (-435.60) normalmente,
    # y el macho sale suavemente desde X_MA_R0 (-436.00) -> X_MA_R1 (-435.32) -> X_MA_TOP (-429.60)!
    p_anc = male_poly_at_x(X_MA_R0 - 0.35, 0.25, 10.2, 0.25)
    p_r0  = male_poly_at_x(X_MA_R0,        0.06, 10.2, 0.10)
    p_r1  = male_poly_at_x(X_MA_R1,        INSET_MA, 10.5, INSET_MA)
    p_mid = male_poly_at_x(-432.50,        INSET_MA, 10.5, INSET_MA)
    p_top = male_poly_at_x(X_MA_TOP,       INSET_MA, 10.5, INSET_MA)

    bop(a05_ext, box(-561.00, X_MA_R0), INTER, "a05_trim_r0")
    # Restaurar pequena franja del borde de fuga hasta X_JNT_B detras de la zona del macho para que el TE llegue a X_JNT_B (-435.60)!
    # Mejor aun: dejar que la rampa empiece en X_MA_R0 = -436.00 en todo el contorno -> solo 0.40 mm micro-chaflan en la junta, 0 escalones!
    b_macho_a05 = build_loft_x('TEMP_ELV3_MA05', [
        [(X_MA_R0 - 0.35, p_anc), (X_MA_R0, p_r0)],
        [(X_MA_R0, p_r0), (X_MA_R1, p_r1)],
        [(X_MA_R1, p_r1), (-432.50, p_mid), (X_MA_TOP, p_top)],
    ])
    bop(a05_ext, b_macho_a05, UNION, "a05_u_macho")
    print(f"   Macho hueco gordo A05 creado: X=[-436.00 -> {X_MA_TOP:.2f}], lumps={a05_ext.lumps.count}")

    # =========================================================================
    # 3. REBAJE PATILLA AP04 A 45 DEG EN A04 (exacto de crear_patilla_ap04_y_rebaje_a04.py)
    # =========================================================================
    y_bot_301, y_bot_286 = 216.68, 218.02
    ny_h = unit((0.0, 301.0 - 286.0, -(y_bot_301 - y_bot_286)))
    y_mid_h = (y_bot_301 + y_bot_286) / 2.0
    z_mid_h = (Z_BASE_0 + Z_BASE_1) / 2.0
    x0_r = X_HORN - W_BASE_X/2.0 - HOLG_REB
    x1_r = X_HORN + W_BASE_X/2.0 + HOLG_REB
    z0_r = Z_BASE_0 - HOLG_REB
    z1_r = Z_BASE_1 + HOLG_REB
    p_fondo_r = (X_HORN, y_mid_h + ny_h[1]*PROF_BASE, z_mid_h + ny_h[2]*PROF_BASE)
    rebaje_ap04 = box(x0_r - PROF_BASE - 0.5, x1_r + PROF_BASE + 0.5, 205.0, 226.0, z0_r, z1_r)
    bop(rebaje_ap04, semi(p_fondo_r, ny_h), DIFF, "reb_f")
    bop(rebaje_ap04, semi((x0_r, y_mid_h + PROF_BASE, z_mid_h), (-K45, K45, 0.0)), DIFF, "reb_b0")
    bop(rebaje_ap04, semi((x1_r, y_mid_h + PROF_BASE, z_mid_h), ( K45, K45, 0.0)), DIFF, "reb_b1")
    bop(a04_ext, tm.copy(rebaje_ap04), DIFF, "a04_cut_rebaje")

    # =========================================================================
    # 4. HELPER TECHO(LIG=0.70) LOCAL SOBRE EL SOLIDO REAL (con TE 1.15 y macho!)
    # =========================================================================
    def make_techo(x_lo, x_hi, lig_v):
        b_loc = tm.copy(H_ala)
        bop(b_loc, box(x_lo - 2.0, x_hi + 2.0, 195.0, 245.0, 190.0, 335.0), INTER, "t_loc")
        b_open = tm.copy(b_loc)
        for dy in (-2.0, -5.0):
            bop(b_open, mv(tm.copy(b_loc), 0.0, dy, 0.0), UNION, f"t_ob_{dy}")
        r = mv(tm.copy(b_open), 0.0, -lig_v, 0.0)
        for ang in (30.0, 55.0):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            for sg in (1.0, -1.0):
                bop(r, mv(tm.copy(b_open), 0.0, -lig_v*ca, sg*lig_v*sa), INTER, f"t_{ang}_{sg}")
        return r

    # =========================================================================
    # 5. COSTILLADO DENSO EN CELOSIA +-45 DEG (PASO 20 mm, LIG = 0.70 mm) + 4 TALADROS O2.55 mm
    # =========================================================================
    print("3. Cortando costillado denso +-45 deg (paso 20 mm, LIG=0.70 mm) y taladros O2.55 mm...")
    # Linea recta del borde de fuga para zona_te (margen TE_RIB_MARGIN = 4.0 mm)
    x_ta, z_ta = st_te[0][0], st_te[0][1]
    x_tb, z_tb = st_te[-1][0], st_te[-1][1]
    te_pend = (z_tb - z_ta) / (x_tb - x_ta)
    kte = math.sqrt(1.0 + te_pend**2)
    n_te_fwd = (-te_pend / kte, 0.0, 1.0 / kte)
    # Semiespacio detras de (z_TE + TE_RIB_MARGIN): normal -n_te_fwd
    zona_te = semi((x_ta + n_te_fwd[0]*TE_RIB_MARGIN, 220.0, z_ta + n_te_fwd[2]*TE_RIB_MARGIN), (-n_te_fwd[0], 0.0, -n_te_fwd[2]))

    # Zona nariz/bisagra (protege 3.0 mm delante/detras del eje del perno para que las costillas no muerdan la nariz!)
    p_le_m = (-435.60, 220.0, 272.20)   # ~3.0 mm detras del eje del perno C02 (Z=275.25)
    zona_le = semi(p_le_m, n_fwd)

    # Helper para cortar un taladro O2.55 mm con cono suave + UNA UNICA raja frontal (+Z nariz, 9 en punto):
    # CRITICO: los solidos maestros Elevon v5 ya traen la raja frontal horizontal de 0.08 mm en la punta de la nariz.
    # Cortando nuestra raja de 0.14 mm en la MISMA posicion frontal (+u_fwd centrada en Y_pin) con rampas a 45 deg
    # en ambos extremos, absorbemos 100% la raja original (cero doble-raja, cero cuadrante desconectado) y la nariz
    # queda 360 deg cerrada y perfectamente simetrica extrados/intrados!
    RAJA_PIN = 0.14
    def add_pin_bore(body, techo_b, tag, x_mouth, x_cyl_end, cone_starts_first):
        o, a, _, _ = pins_c02[tag]
        u_fwd = unit((-a[2], 0.0, a[0]))   # estrictamente ortogonal a 'a' en 3D, apunta +Z (nariz)
        if cone_starts_first:
            p_m = pin_pt(tag, x_mouth + 1.2)
            p_e = pin_pt(tag, x_cyl_end)
            p_apx = (p_e[0] - a[0]*2.30, p_e[1] - a[1]*2.30, p_e[2] - a[2]*2.30)
            p_e_ov = (p_e[0] + a[0]*0.03, p_e[1] + a[1]*0.03, p_e[2] + a[2]*0.03)
            bore = cil(p_m, p_e, R_PIN)
            cone = tm.createCylinderOrCone(P(*p_e_ov), R_PIN/10.0, P(*p_apx), 0.0005)
            bop(bore, cone, UNION, f"bu_{tag}")
            bop(body, bore, DIFF, f"bdiff_{tag}")
            # Raja frontal (+u_fwd) naciendo a 45 deg desde la punta de la nariz hasta p_apx
            m0 = pin_pt(tag, p_apx[0] - 4.5)
            m1 = pin_pt(tag, x_mouth + 1.2)
            mid = ((m0[0]+m1[0])/2.0 + u_fwd[0]*2.95,
                   (m0[1]+m1[1])/2.0 + u_fwd[1]*2.95,
                   (m0[2]+m1[2])/2.0 + u_fwd[2]*2.95)
            L = math.sqrt((m1[0]-m0[0])**2 + (m1[1]-m0[1])**2 + (m1[2]-m0[2])**2)
            slit = obox(mid, a, u_fwd, L, 6.0, RAJA_PIN)
            # Rampa <= 36 deg reales en cama (+X) compensando la flecha +0.377*dX de la nariz!
            bop(slit, semi(p_apx, (-0.35, 0.0, -1.0)), DIFF, f"sl_r_{tag}")
            bop(body, slit, DIFF, f"sdiff_{tag}")
            return p_apx[0]
        else:
            p_m = pin_pt(tag, x_mouth - 1.2)
            p_e = pin_pt(tag, x_cyl_end)
            p_apx = (p_e[0] + a[0]*2.00, p_e[1] + a[1]*2.00, p_e[2] + a[2]*2.00)
            p_e_ov = (p_e[0] - a[0]*0.03, p_e[1] - a[1]*0.03, p_e[2] - a[2]*0.03)
            bore = cil(p_m, p_e, R_PIN)
            cone = tm.createCylinderOrCone(P(*p_e_ov), R_PIN/10.0, P(*p_apx), 0.0005)
            bop(bore, cone, UNION, f"bu_{tag}")
            bop(body, bore, DIFF, f"bdiff_{tag}")
            # Raja frontal (+u_fwd) desde la cama hasta p_apx, saliendo suavemente a 45 deg hacia la nariz!
            m0 = pin_pt(tag, x_mouth - 1.2)
            m1 = pin_pt(tag, p_apx[0] + 4.5)
            mid = ((m0[0]+m1[0])/2.0 + u_fwd[0]*2.95,
                   (m0[1]+m1[1])/2.0 + u_fwd[1]*2.95,
                   (m0[2]+m1[2])/2.0 + u_fwd[2]*2.95)
            L = math.sqrt((m1[0]-m0[0])**2 + (m1[1]-m0[1])**2 + (m1[2]-m0[2])**2)
            slit = obox(mid, a, u_fwd, L, 6.0, RAJA_PIN)
            bop(slit, semi(p_apx, ( K45, 0.0, -K45)), DIFF, f"sl_r_{tag}")
            bop(body, slit, DIFF, f"sdiff_{tag}")
            return p_apx[0]

    # Helper costillas densas en celosia +-45 deg subiendo en +X (desde cama x_bed hacia +X!)
    def cut_dense_ribs(body, body_ext_for_hs, techo_b, x_bed, x_top, no_rib_zones, x_start_ribs=None):
        """Corta dos familias de costillas +-45 deg (paso COST_PASO=20 mm), con cunas de arranque
           a 45 deg desde el intrados donde nacen junto a cualquier zona sin costillas (y rectas si
           nacen en la cama x_bed!)."""
        Z_no = None
        for z in no_rib_zones:
            Z_no = tm.copy(z) if Z_no is None else (bop(Z_no, tm.copy(z), UNION, "zno") and Z_no)
        # Helper Hs(+t) = body_ext desplazado +t en Y (todo lo que queda a >= t mm del intrados)
        # Nota: sobre el cuerpo exterior macizo E_full extendido en X!
        def Hs(dy):
            return mv(tm.copy(body_ext_for_hs), 0.0, dy, 0.0)

        n_cut = 0
        for nrm, d0 in (((K45, 0.0, K45), COST_A0), ((K45, 0.0, -K45), COST_B0)):
            reg_nw = tm.copy(techo_b)
            x_lo_r = x_start_ribs if x_start_ribs is not None else (x_bed - 0.5)
            bop(reg_nw, box(x_lo_r, x_top + 0.5), INTER, "reg_x")
            if Z_no is not None:
                bop(reg_nw, Z_no, DIFF, "reg_zno")
            reg = tm.copy(reg_nw)
            # Al subir en +X (+Z_bed = +X), la costilla avanza en +X a lo largo de su plano:
            #   nrm = (K45, 0,  K45) -> vector tangente en +X es (+K45, 0, -K45)
            #   nrm = (K45, 0, -K45) -> vector tangente en +X es (+K45, 0, +K45)
            av = (K45, 0.0, -K45) if nrm[2] > 0 else (K45, 0.0, K45)
            # Cuña de arranque a 45 deg desde el intrados (en 0.3 mm pasos hasta 8 mm, espesor max elevon = 7 mm!)
            # Si una costilla arranca tras x_start_ribs (como sobre la hembra de A04!), incluimos tambien
            # el semiespacio X <= x_start_ribs dentro de Z_wedge para que las costillas nazcan en rampa 45 deg!
            Z_w = tm.copy(Z_no)
            if x_start_ribs is not None:
                bop(Z_w, box(x_bed - 5.0, x_start_ribs), UNION, "zw_hem")
            i = 1
            while 0.35 * i < 8.5:
                t = 0.35 * i + 0.0007 * (i % 5)
                c = mv(tm.copy(Z_w), av[0]*t, 0.0, av[2]*t)
                bop(c, Hs(t), INTER, "w_hs")
                bop(reg, c, DIFF, "w_diff")
                i += 1
            # Restaurar costillas que nacen directamente en la cama x_bed (si no hay hembra abajo!)
            for kk in range(-40, 41):
                d = d0 + COST_PASO * kk
                ccx, ccz = -440.0, 260.0
                off = d - (nrm[0]*ccx + nrm[2]*ccz)
                p0 = (ccx + nrm[0]*off, 220.0, ccz + nrm[2]*off)
                s = obox(p0, nrm, (0, 1, 0), RAJA, 30.0, 450.0)
                sb = s.boundingBox
                if sb.maxPoint.x*10 < x_bed - 2 or sb.minPoint.x*10 > x_top + 2:
                    continue
                r0 = tm.copy(s)
                bop(r0, tm.copy(reg), INTER, "r0")
                if x_start_ribs is None:
                    # Si un trozo de la costilla sin cuna toca la cama x_bed, no necesita cuna ahi!
                    r_full = tm.copy(s)
                    bop(r_full, tm.copy(reg_nw), INTER, "rf")
                    for l in r_full.lumps:
                        if l.boundingBox.minPoint.x * 10.0 <= x_bed + 0.5:
                            lc = tm.copy(l)
                            bop(r0, lc, UNION, "r_bed_u")
                if r0.volume > 1e-6:
                    bop(body, r0, DIFF, f"cut_r_{kk}")
                    n_cut += 1
        return n_cut

    # --- CONSTRUIR A04 DER ---
    print("   Construyendo A04 DER (hembra abierta 6.6mm en cama + costillas paso 20mm + O2.55mm)...")
    a04_der = tm.copy(a04_ext)
    techo_a04 = make_techo(X_JNT_A - 1.0, -315.5, LIG)
    # Zonas sin costillas en A04: TE (4 mm), LE/nariz (3 mm), rebaje AP04 (+0.8 mm margen)
    reb_zone = box(x0_r - PROF_BASE - 1.2, x1_r + PROF_BASE + 1.2, 200.0, 240.0, z0_r - 1.0, z1_r + 1.0)
    # Proteger tambien la zona del perno raiz en el extremo superior (X > -330) detras de zona_le ya esta cubierto!
    n4 = cut_dense_ribs(a04_der, E_full, techo_a04, X_JNT_A, -316.20, [zona_te, zona_le, reb_zone], x_start_ribs=A04_HEM_END)
    # 2 taladros O2.55 mm en A04:
    #   - Central (cama X=-435.40 -> -424.50, cierre conico arriba -> cone_starts_first=False)
    #   - Raiz    (top X=-316.20 <- -326.80, cono abajo -> cone_starts_first=True)
    add_pin_bore(a04_der, techo_a04, 'mid',  X_JNT_A, -424.50, cone_starts_first=False)
    add_pin_bore(a04_der, techo_a04, 'root', -316.20, -326.80, cone_starts_first=True)
    print(f"   A04 DER listo: costillas={n4}, lumps={a04_der.lumps.count}, vol={a04_der.volume:.3f} cm3")

    # --- CONSTRUIR A05 DER ---
    print("   Construyendo A05 DER (macho hueco gordo 5.8mm arriba + costillas paso 20mm + O2.55mm)...")
    a05_der = tm.copy(a05_ext)
    techo_a05 = make_techo(-561.0, X_MA_R0 + 2.0, LIG)
    zona_clip_rib = box(X_CLIP_LO - 1.5, X_MA_TOP + 2.0, 200.0, 240.0, 268.0, 290.0)
    n5 = cut_dense_ribs(a05_der, E_full, techo_a05, -561.00, X_MA_R0 - 0.5, [zona_te, zona_le, zona_clip_rib], x_start_ribs=None)
    # Costilla interna dentro del macho hueco gordo de A05 (paralela al eje del macho, centrada en Z_male_mid ~ Z_cb - 9 mm):
    p_mrib_0 = (-440.0, 220.0, 272.35 + (a_mid[2]/a_mid[0])*(-440.0 + 435.60) - 9.0)
    p_mrib_1 = (X_MA_TOP, 220.0, 272.35 + (a_mid[2]/a_mid[0])*(X_MA_TOP + 435.60) - 9.0)
    mid_mr = ((p_mrib_0[0]+p_mrib_1[0])/2.0, 220.0, (p_mrib_0[2]+p_mrib_1[2])/2.0)
    sl_mr = obox(mid_mr, ah_mid, (0,1,0), math.hypot(p_mrib_1[0]-p_mrib_0[0], p_mrib_1[2]-p_mrib_0[2]) + 1.0, 30.0, RAJA)
    bop(sl_mr, semi((-440.0, 217.5, p_mrib_0[2]), (-K45, K45, 0.0)), DIFF, "mr_ramp")
    m_prot = mv(tm.copy(a05_ext), 0.0, -LIG, 0.0)
    bop(m_prot, mv(tm.copy(a05_ext), 0.0, -LIG - 2.5, 0.0), UNION, "mr_p_bot")
    bop(sl_mr, m_prot, INTER, "mr_techo")
    bop(sl_mr, box(-441.0, X_MA_TOP + 0.5), INTER, "mr_x")
    if sl_mr.volume > 1e-6:
        bop(a05_der, sl_mr, DIFF, "cut_mr")
    # 2 taladros O2.55 mm en A05:
    #   - Punta   (cama X=-561.00 -> -550.30, cierre conico arriba -> cone_starts_first=False)
    #   - Central (top bolsillo clip X=-441.70 <- -452.20, cono abajo -> cone_starts_first=True)
    add_pin_bore(a05_der, techo_a05, 'tip', -561.00,   -550.30, cone_starts_first=False)
    add_pin_bore(a05_der, techo_a05, 'mid', X_CLIP_LO, -452.20, cone_starts_first=True)
    print(f"   A05 DER listo: costillas={n5}+1 macho, lumps={a05_der.lumps.count}, vol={a05_der.volume:.3f} cm3")

    # Limpieza de posibles micro-astillas (< 1e-4 cm3)
    for nm, b in (('A04', a04_der), ('A05', a05_der)):
        for _ in range(3):
            ch = [l.boundingBox for l in b.lumps if l.volume < 1e-4]
            if not ch: break
            for bb in ch:
                bop(b, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                    adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2, (bb.minPoint.y+bb.maxPoint.y)/2, (bb.minPoint.z+bb.maxPoint.z)/2),
                    V(1,0,0), V(0,1,0), bb.maxPoint.x-bb.minPoint.x+0.0004, bb.maxPoint.y-bb.minPoint.y+0.0004, bb.maxPoint.z-bb.minPoint.z+0.0004)), DIFF, "sliver")
        assert b.lumps.count == 1, f"{nm} tiene {b.lumps.count} lumps!"

    # =========================================================================
    # 6. AUDITORIA COMPLETA DE COLISIONES, HOLGURA MACHO-HEMBRA Y ESPEJOS IZQ
    # =========================================================================
    print("4. Auditando colisiones y holgura real macho A05 dentro de hembra A04...")
    # Volumen del macho dentro de A04 (X > -435.40)
    m_in = tm.copy(a05_der)
    bop(m_in, box(X_JNT_A + 0.05, -425.0), INTER, "m_in")
    # Verificar que el macho queda >= 0.48 mm dentro de la piel exterior de A04!
    e_in48 = tm.copy(a04_ext)
    for dx, dy, dz in ((0, 0.48, 0), (0, -0.48, 0), (0, 0, 0.48), (0, 0, -0.48)):
        bop(e_in48, mv(tm.copy(a04_ext), dx, dy, dz), INTER, "e48")
    roza_piel = tm.copy(m_in)
    bop(roza_piel, box(X_JNT_A + 0.15, -425.0), INTER, "rp_x")
    bop(roza_piel, e_in48, DIFF, "rp_d")
    # Verificar 0 interferencia del macho con la vaina impresa (R=1.275+0.48=1.755) del perno central C02 en A04!
    vaina_mid = cil(pin_pt('mid', X_JNT_A - 1.0), pin_pt('mid', -424.0), R_PIN + 0.48)
    print(f"   Volumen macho A05 dentro de hembra A04:        {m_in.volume:.4f} cm3")
    print(f"   Macho A05 rozando pared 0.48mm de A04:         {roza_piel.volume:.6f} cm3")
    print(f"   Macho A05 rozando vaina C02 en A04:            {vol_inter(m_in, vaina_mid):.6f} cm3")
    print(f"   Colision A04 vs A01 / A02 / AP04:              {vol_inter(a04_der, b_a01):.6f} / {vol_inter(a04_der, b_a02):.6f} / {vol_inter(a04_der, b_ap04):.6f} cm3")
    print(f"   Colision A05 vs A02 / A06 / AP02:              {vol_inter(a05_der, b_a02):.6f} / {vol_inter(a05_der, b_a06):.6f} / {vol_inter(a05_der, b_ap02):.6f} cm3")
    print(f"   Obstruccion C02 en A04 / A05 (debe ser 0):     {vol_inter(a04_der, b_c02):.6f} / {vol_inter(a05_der, b_c02):.6f} cm3")

    a04_izq = mirror_x(a04_der)
    a05_izq = mirror_x(a05_der)

    # Actualizar A04 y A05 en 00. BLUE BULLET v3 - DEFINITIVO
    def replace_comp(occ, items):
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        for nm, tb in items:
            nb = comp.bRepBodies.add(tb, bf)
            nb.name = nm
            nb.opacity = 1.0
        bf.finishEdit()

    replace_comp(occ_a04, [
        ('A04 Elevon mitad A DER (hembra, O2.55, costillas 20mm)', a04_der),
        ('A04 Elevon mitad A IZQ (hembra, O2.55, costillas 20mm)', a04_izq),
    ])
    replace_comp(occ_a05, [
        ('A05 Elevon mitad B DER (macho hueco 5.8mm, O2.55, costillas 20mm)', a05_der),
        ('A05 Elevon mitad B IZQ (macho hueco 5.8mm, O2.55, costillas 20mm)', a05_izq),
    ])
    print("Actualizados A04 y A05 (IZQ/DER) en 00. BLUE BULLET v3 - DEFINITIVO.")

    # Exportar los 4 STLs planos en cama (det = +1)
    # DER (X < 0): sube hacia +X (junta A04 en cama X=-435.40; punta A05 en cama X=-561.00) -> mat_pos (+Z_bed = +X)!
    # IZQ (X > 0): sube hacia -X (espejo de DER) -> mat_neg (+Z_bed = -X)!
    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    mat_pos = adsk.core.Matrix3D.create(); mat_pos.setWithArray([0, 0,-1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
    mat_neg = adsk.core.Matrix3D.create(); mat_neg.setWithArray([0, 0, 1, 0,  0, 1, 0, 0, -1, 0, 0, 0,  0, 0, 0, 1])

    def exp_stl(tb, mat, fname):
        bc = tm.copy(tb); tm.transform(bc, mat)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_ELV3_EXP': o.deleteMe()
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); to.component.name = 'TEMP_ELV3_EXP'
        bf = to.component.features.baseFeatures.add(); bf.startEdit(); to.component.bRepBodies.add(bc, bf); bf.finishEdit()
        fpath = os.path.join(OUT_DIR, fname)
        opts = exp_mgr.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        to.deleteMe()
        bb2 = bc.boundingBox; kb = os.path.getsize(fpath)/1024.0
        print(f"   STL OK ({kb:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    exp_stl(a04_der, mat_pos, "A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - DER.stl")
    exp_stl(a04_izq, mat_neg, "A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - IZQ.stl")
    exp_stl(a05_der, mat_pos, "A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - DER.stl")
    exp_stl(a05_izq, mat_neg, "A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - IZQ.stl")
