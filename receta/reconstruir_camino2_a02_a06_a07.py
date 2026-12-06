import adsk.core, adsk.fusion, math, os

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    # =========================================================================
    # CONSTANTES CAMINO 2 (0 AP03 PLA, 0 CUTER, 0 VOLADIZOS, 0 PUENTES!)
    #   - A02 <-> A06 (X = -561.60 mm): 100% MACHIHEMBRADO EN PLANO HORIZONTAL (0 deg)
    #       * A02: macho superior hueco 3.60 mm (inset=0.65 mm, rampa 41 deg, H=255.30 mm < 256 mm)
    #       * A06 (orientacion normal, base plana X=-561.60 en cama, b0+brim):
    #         hembra abierta pared simple 0.42 mm + 7 costillas delanteras arrancando a 45 deg sobre Z=4.20 mm
    #         + C02 y 2 costillas traseras desde Capa 1!
    #   - A06 <-> A07 (plano 45 deg t = 0.00 mm): CORTE PLANO A TOPE (0.00 mm grieta/escalon TE!)
    #       * 2 pines de alineacion en carbono O2.3 mm (L=12 mm, del sobrante de C02; pozos O2.50 mm:
    #         6.0 mm en A06 + 7.0 mm en A07 en Z_w = 252.0 y 290.0 mm, anclados a costillas piel a piel!)
    #       * A07: base plana t=0 en cama Z=0, 9 costillas piel a piel desde Capa 1 hasta punta!
    # =========================================================================
    XC = 38.38
    X0_WL, Y0_WL, R_WL = -561.6, 219.07, 44.7
    A_WL = (X0_WL, Y0_WL + R_WL, 0.0)
    K45 = math.sqrt(0.5)
    n45 = (K45, -K45, 0.0)   # normal plano 45 deg hacia A06/A02 (+t en A06, -t en A07)
    d45 = (K45,  K45, 0.0)   # vector espesor hacia extrados (+w)

    TE_THK    = 1.15
    BLEND_DZ  = 14.0
    RAJA      = 0.08
    LIG       = 0.85
    LIG_WL    = 0.70    # ligamento piel y centro en A06/A07 igual que A01/A02 -> fusion limpia 0.20 mm con pared 0.45 mm!
    LIG_WL_PIN = 0.85   # ligamento en las 2 costillas de pines de A07 (Z=252, 290) -> evita tunelado espiral hasta 0.52-0.55 mm y suelda a 0.42 mm!
    UPDATE_A02 = False  # True para reconstruir tambien A02; False deja A02 intacto
    UPDATE_A06 = False  # True para reconstruir tambien A06; False deja A06 intacto y acelera el script (~35 s)
    UPDATE_A07 = True   # True para reconstruir tambien A07; False deja A07 intacto

    # Parametros union machihembrada A02 <-> A06 (X = -561.60, pared simple 0.42 mm!)
    INSET_MA2 = 0.65    # 0.42 mm pared simple A06 + 0.23 mm holgura limpia de pegamento
    MA2_ZMIN  = 230.50  # 0.78 mm dentro del borde trasero de A02 (Z=229.72) y 3.8 mm delante de C02!
    MA2_X_R0  = -561.20 # inicio rampa compacta 48 deg en A02 -> solo 0.40 mm micro-chaflan exterior!
    MA2_X_R1  = -561.78 # fin rampa (dX=0.58 mm -> ang=48 deg, 0.22 mm/capa; en X=-561.60 inset=0.45 > 0.42!)
    MA2_X_TOP = -565.20 # punta macho A02 (3.60 mm dentro de A06 -> H_A02=255.30 mm < 256 mm!)
    A06_Z_RIB = 4.20    # altura libre en base hembra de A06 (0.60 mm de margen sobre el macho de 3.60 mm!)

    # Parametros 2 pines carbono O2.3 mm (pozos O2.50 mm) en junta plana A06 <-> A07 (t = 0.00 mm)
    PIN_R     = 1.25    # O2.50 mm (igual que C02, holgura limpia para varilla carbono O2.3 mm)
    PIN_ZS    = (252.0, 290.0) # dos zonas mas gruesas del perfil (13.0 y 14.6 mm!)
    PIN_D6    = 6.80    # profundidad en A06 (t = 0 -> +6.8 mm, 0.000000 cm3 obstruccion para pin 12 mm!)
    PIN_D7    = 7.00    # profundidad en A07 (t = 0 -> -7.0 mm) + cono 45 deg superior

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def unit(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    def box(x0, x1, y0=170.0, y1=320.0, z0=150.0, z1=630.0):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0),
            V(1,0,0), V(0,1,0), abs(x1-x0)/10.0, abs(y1-y0)/10.0, abs(z1-z0)/10.0))
    def obox(c, ax, ay, lx, ly, lz):
        ax = unit(ax); ay = unit(ay)
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def semi(pt, nrm, sz=500.0):
        n = unit(nrm)
        ref = (0,0,1) if abs(n[2]) < 0.9 else (1,0,0)
        u = unit((n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0]))
        c = (pt[0]+n[0]*sz/2.0, pt[1]+n[1]*sz/2.0, pt[2]+n[2]*sz/2.0)
        return obox(c, n, u, sz, sz, sz)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx/10.0, dy/10.0, dz/10.0)
        tm.transform(b, m); return b
    def pt_cut(w, z, t=0.0):
        return (A_WL[0] + d45[0]*w + n45[0]*t, A_WL[1] + d45[1]*w + n45[1]*t, z)
    def bop(a, b, op, tag=""):
        ok = tm.booleanOperation(a, b, op)
        if not ok:
            raise RuntimeError(f"Boolean {op} FAILED at '{tag}'")
        return a

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                          0.0, 1.0, 0.0, 0.0,
                          0.0, 0.0, 1.0, 0.0,
                          0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    def mat_x_to_z_neg():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_pos():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_align_z(ez_world, ex_hint=(0.0, 0.0, 1.0)):
        ez = unit(ez_world)
        ey = unit((ez[1]*ex_hint[2]-ez[2]*ex_hint[1], ez[2]*ex_hint[0]-ez[0]*ex_hint[2], ez[0]*ex_hint[1]-ez[1]*ex_hint[0]))
        ex = unit((ey[1]*ez[2]-ey[2]*ez[1], ey[2]*ez[0]-ey[0]*ez[2], ey[0]*ez[1]-ey[1]*ez[0]))
        m = adsk.core.Matrix3D.create()
        m.setWithArray([ex[0],ex[1],ex[2],0, ey[0],ey[1],ey[2],0, ez[0],ez[1],ez[2],0, 0,0,0,1])
        return m

    def section_profile_at_dz(body, origin_pt, normal_v, u_thick_v, dz_list):
        pl = adsk.core.Plane.create(P(*origin_pt), V(*unit(normal_v)))
        sc = tm.planeIntersection(body, pl)
        z_te = sc.boundingBox.minPoint.z * 10.0
        u = unit(u_thick_v)
        segs = []
        for ed in sc.edges:
            ev = ed.evaluator
            ok, t0, t1 = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0, t1, 0.001)
            for k in range(len(ps) - 1):
                p0, p1 = ps[k], ps[k+1]
                w0 = (p0.x*10 - origin_pt[0])*u[0] + (p0.y*10 - origin_pt[1])*u[1]
                w1 = (p1.x*10 - origin_pt[0])*u[0] + (p1.y*10 - origin_pt[1])*u[1]
                segs.append((p0.z*10, w0, p1.z*10, w1))
        out = {}
        for dz in dz_list:
            zq = z_te + dz
            ws = []
            for za, wa, zb, wb in segs:
                if (za <= zq and zb >= zq) or (zb <= zq and za >= zq):
                    if abs(zb - za) > 1e-7:
                        ws.append(wa + (zq - za) / (zb - za) * (wb - wa))
            out[dz] = (min(ws), max(ws)) if len(ws) >= 2 else None
        return z_te, out

    # Localizar componentes en Fusion 360
    occ_top  = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a  = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b  = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]
    occ_a02  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0]
    occ_a05  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A05.')][0]
    occ_a06  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0]
    occ_a07  = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A07.')][0]
    occ_ap03_list = [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP03.')]

    occ_ma = [o for o in root.occurrences if o.component.name == 'Ala v3 maestra'][0]
    b_ala_ma = tm.copy(occ_ma.component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)'))
    occ_wl = [o for o in root.occurrences if o.component.name == 'Winglet izq v2'][0]
    M_wl   = tm.copy(occ_wl.component.bRepBodies.itemByName('Winglet izq v2 macizo'))

    b_a02_orig = [b for b in occ_a02.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    b_a05_der  = [b for b in occ_a05.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]

    # Eje exacto de C02 (perno bisagra elevon carbono O2.3, medido de A06 DER original)
    oc = (-564.77, 220.38, 226.49)
    ax_c = (0.9358, -0.0030, 0.3526)
    r_c = 1.250
    c02_zb_cyl = 6.34
    c02_zb_apex = 7.59
    def pt_on_cyl_axis(x_t):
        t = (x_t - oc[0]) / ax_c[0]
        return (x_t, oc[1] + t*ax_c[1], oc[2] + t*ax_c[2])
    c02_top = pt_on_cyl_axis(X0_WL - c02_zb_cyl)
    c02_bot = pt_on_cyl_axis(X0_WL)
    zw_c02  = c02_top[2]

    for o in list(root.occurrences):
        if o.component.name.startswith('TEMP_C2_'): o.deleteMe()

    # Helper: extrae seccion limpia N_ST=16 en plano X=const (para macho A02)
    N_ST = 16
    def extract_x_section(body_src, x_val, za, inset_y, inset_le):
        sc = tm.planeIntersection(body_src, adsk.core.Plane.create(P(x_val, 0.0, 0.0), V(1, 0, 0)))
        w_wire = sc.wires.item(0)
        pts_yz = []
        for ce in w_wire.coEdges:
            ev = ce.edge.evaluator
            ok, t0, t1 = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0, t1, 0.0008)
            ps = list(ps)
            if ce.isOpposedToEdge: ps.reverse()
            for q in ps:
                y, z = q.y*10.0, q.z*10.0
                if not pts_yz or math.hypot(y - pts_yz[-1][0], z - pts_yz[-1][1]) > 0.08:
                    pts_yz.append((y, z))
        segs = [(pts_yz[i], pts_yz[(i+1)%len(pts_yz)]) for i in range(len(pts_yz))]
        z_hi = max(q[1] for q in pts_yz)
        def yb_at(zq):
            ys = []
            for a_, b_ in segs:
                if (a_[1] - zq)*(b_[1] - zq) <= 0 and abs(b_[1] - a_[1]) > 1e-7:
                    ys.append(a_[0] + (zq - a_[1])/(b_[1] - a_[1])*(b_[0] - a_[0]))
            return (min(ys), max(ys)) if len(ys) >= 2 else None
        zb = z_hi - inset_le
        yb_za = yb_at(za)
        yb_zb = yb_at(min(zb, z_hi - 0.15))
        ym_za = (yb_za[0] + yb_za[1]) / 2.0
        ym_zb = (yb_zb[0] + yb_zb[1]) / 2.0
        upper, lower = [], []
        for i in range(1, N_ST - 1):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za + f * (zb - za)
            yb = yb_at(zq)
            if not yb: continue
            y0, y1 = yb[0] + inset_y, yb[1] - inset_y
            if y1 - y0 < 0.60:
                ym = (yb[0] + yb[1]) / 2.0
                y0, y1 = ym - 0.30, ym + 0.30
            upper.append((y1, zq))
            lower.append((y0, zq))
        lower.reverse()
        return [(ym_za, za)] + upper + [(ym_zb, zb)] + lower

    def loft_x_sections(comp_name, sec_list):
        tmp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp.component.name = comp_name
        tc = tmp.component
        def make_prof(x_val, poly):
            sk3 = tc.sketches.add(tc.xYConstructionPlane)
            sp1 = sk3.sketchPoints.add(P(x_val, 210.0, 230.0))
            sp2 = sk3.sketchPoints.add(P(x_val, 225.0, 230.0))
            sp3 = sk3.sketchPoints.add(P(x_val, 210.0, 330.0))
            pi = tc.constructionPlanes.createInput()
            pi.setByThreePoints(sp1, sp2, sp3)
            pl = tc.constructionPlanes.add(pi)
            sk = tc.sketches.add(pl)
            sk.isComputeDeferred = True
            pts_col = adsk.core.ObjectCollection.create()
            for (y, z) in poly:
                pts_col.add(sk.modelToSketchSpace(P(x_val, y, z)))
            spl = sk.sketchCurves.sketchFittedSplines.add(pts_col)
            spl.isClosed = True
            sk.isComputeDeferred = False
            return sk.profiles.item(0)
        for idx, group in enumerate(sec_list):
            op = adsk.fusion.FeatureOperations.NewBodyFeatureOperation if idx == 0 else adsk.fusion.FeatureOperations.JoinFeatureOperation
            li = tc.features.loftFeatures.createInput(op)
            for (xv, poly) in group:
                li.loftSections.add(make_prof(xv, poly))
            tc.features.loftFeatures.add(li)
        body_out = tm.copy(tc.bRepBodies.item(0))
        tmp.deleteMe()
        return body_out

    # =========================================================================
    # 1. CONSTRUIR A02 DER (MACHO SUPERIOR 3.60 mm, inset=0.65 mm, 0 AP03, H=255.30 mm!)
    # =========================================================================
    if not UPDATE_A02:
        print("1. Manteniendo A02 DER intacto (UPDATE_A02=False)...")
        a02_der = tm.copy(b_a02_orig)
    else:
        print("1. Reconstruyendo A02 DER (macho superior 3.60 mm, inset=0.65 mm, sin AP03)...")
        a02_der = tm.copy(b_a02_orig)
        if 'sin AP03' not in b_a02_orig.name:
            for tag, z0_p, z1_p in (("ap03_rear", 246.3, 257.7), ("ap03_front", 294.3, 305.7)):
                band_p = tm.copy(b_ala_ma)
                bop(band_p, box(-561.70, -538.0, 200.0, 240.0, z0_p - 0.5, z1_p + 0.5), INTER, f"bp_{tag}")
                patch = tm.copy(band_p)
                bop(patch, mv(tm.copy(band_p), 0.0,  0.05, 0.0), INTER, f"p_{tag}_yp")
                bop(patch, mv(tm.copy(band_p), 0.0, -0.05, 0.0), INTER, f"p_{tag}_ym")
                bop(patch, box(-561.65, -538.5, 200.0, 240.0, z0_p, z1_p), INTER, f"p_{tag}_clip")
                bop(a02_der, patch, UNION, f"a02_patch_{tag}")

        X_REST = -560.45
        bop(a02_der, box(X_REST, -300.0, 190.0, 250.0, 200.0, 500.0), INTER, "a02_clip_rest")

        ext_skin = tm.copy(b_ala_ma)
        bop(ext_skin, box(MA2_X_R0, X_REST, 190.0, 250.0, 200.0, 500.0), INTER, "ext_skin_x")
        bop(ext_skin, semi((-561.55, 220.0, 230.18), (0.3806, 0.0, -1.0)), DIFF, "ext_skin_elev")
        bop(a02_der, ext_skin, UNION, "a02_union_ext_skin")

        plug_band = tm.copy(b_ala_ma)
        bop(plug_band, box(MA2_X_R0 + 0.15, X_REST + 0.40, 190.0, 250.0, 230.6, 345.0), INTER, "plug_b")
        plug = tm.copy(plug_band)
        bop(plug, mv(tm.copy(plug_band), 0.0,  0.05, 0.0), INTER, "plug_yp")
        bop(plug, mv(tm.copy(plug_band), 0.0, -0.05, 0.0), INTER, "plug_ym")
        bop(a02_der, plug, UNION, "a02_union_plug")

        p2_anc = extract_x_section(b_ala_ma, MA2_X_R0 + 0.35, 230.50, 0.30, 0.35)
        p2_r0  = extract_x_section(b_ala_ma, MA2_X_R0 - 0.02, 230.35, 0.08, 0.10)
        p2_r1  = extract_x_section(M_wl,     MA2_X_R1,        MA2_ZMIN, INSET_MA2, 0.85)
        p2_mid = extract_x_section(M_wl,     -563.50,         MA2_ZMIN, INSET_MA2, 0.85)
        p2_top = extract_x_section(M_wl,     MA2_X_TOP,       MA2_ZMIN, INSET_MA2, 0.85)

        b_macho_a02 = loft_x_sections('TEMP_C2_MA02', [
            [(MA2_X_R0 + 0.35, p2_anc), (MA2_X_R0 - 0.02, p2_r0)],
            [(MA2_X_R0 - 0.02, p2_r0),  (MA2_X_R1, p2_r1)],
            [(MA2_X_R1, p2_r1), (-563.50, p2_mid), (MA2_X_TOP, p2_top)],
        ])
        bop(a02_der, b_macho_a02, UNION, "a02_union_macho")

        slit_diag = obox((-562.5, 220.0, 271.3), (-K45, 0.0, K45), (0.0, 1.0, 0.0), RAJA, 40.0, 20.0)
        m_prot_src = tm.copy(a02_der)
        bop(m_prot_src, box(MA2_X_TOP - 0.5, X_REST + 0.80, 195.0, 240.0, 260.0, 285.0), INTER, "a02_psrc")
        m_prot_a02 = tm.copy(m_prot_src)
        bop(m_prot_a02, mv(tm.copy(m_prot_src), 0.0, -LIG, 0.0), INTER, "a02_prot_y")
        bop(m_prot_a02, slit_diag, INTER, "a02_diag_core")
        if m_prot_a02.volume > 1e-6:
            rib_d_open = tm.copy(m_prot_a02)
            for dy_o in (-0.4, -0.9, -1.8, -3.6):
                bop(rib_d_open, mv(tm.copy(m_prot_a02), 0.0, dy_o, 0.0), UNION, f"a02_do_{dy_o}")
            bop(rib_d_open, box(MA2_X_TOP - 0.5, X_REST + 0.55, 195.0, 240.0, 260.0, 285.0), INTER, "a02_do_clip")
            bop(a02_der, rib_d_open, DIFF, "a02_cut_diag_rib")

        print(f"   A02 DER listo: lumps={a02_der.lumps.count}, X=[{a02_der.boundingBox.minPoint.x*10:.2f}, {a02_der.boundingBox.maxPoint.x*10:.2f}], vol={a02_der.volume:.3f} cm3")
        assert a02_der.lumps.count == 1

    # =========================================================================
    # 2. CUNA TE 1.15 mm EN A06 (enrase con A05 en th=0, desvanecida en M_wl antes de th=39 deg)
    # =========================================================================
    print("2. Construyendo M_full con cuna TE 1.15 mm desvanecida antes de la junta t=0...")
    thetas = [0.5, 7.0, 14.0, 21.0, 28.0, 34.0, 39.0]
    st_wl = []
    for th_deg in thetas:
        th = math.radians(th_deg)
        n_th = (math.cos(th), -math.sin(th), 0.0)
        u_th = (math.sin(th),  math.cos(th), 0.0)
        z_te, d = section_profile_at_dz(M_wl, A_WL, n_th, u_th, (0.15, BLEND_DZ))
        w0b, w0t = d[0.15]
        w1b, w1t = d[BLEND_DZ]
        wm0 = (w0b + w0t) / 2.0
        cur_thk = w0t - w0b
        if th_deg <= 28.0:
            tgt_thk = max(TE_THK, cur_thk)
            z_off = 0.0
        else:
            f_tr = (th_deg - 28.0) / 11.0
            tgt_thk = max(TE_THK, cur_thk) * (1.0 - f_tr) + max(cur_thk - 0.25, 0.55) * f_tr
            z_off = 0.35 * f_tr
        st_wl.append((th_deg, z_te + z_off, wm0 - tgt_thk/2.0, wm0 + tgt_thk/2.0, w1b + 0.06, w1t - 0.06))
    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))
    st_wl_all = [extrap(st_wl[0], st_wl[1], -2.0)] + st_wl + [extrap(st_wl[-2], st_wl[-1], 40.5)]

    tmp_te = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_te.component.name = 'TEMP_C2_TE'
    tcte = tmp_te.component
    loft_te = tcte.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for (th_deg, z_te, w0b, w0t, w1b, w1t) in st_wl_all:
        th = math.radians(th_deg)
        u_th = (math.sin(th), math.cos(th), 0.0)
        def p3(w, z): return P(A_WL[0] + u_th[0]*w, A_WL[1] + u_th[1]*w, z)
        sk3 = tcte.sketches.add(tcte.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(p3(w0b, z_te))
        sp2 = sk3.sketchPoints.add(p3(w0t, z_te))
        sp3 = sk3.sketchPoints.add(p3(w1t, z_te + BLEND_DZ))
        pi = tcte.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tcte.constructionPlanes.add(pi)
        sk = tcte.sketches.add(pl)
        pts3 = [p3(w0b, z_te), p3(w0t, z_te), p3(w1t, z_te + BLEND_DZ), p3(w1b, z_te + BLEND_DZ)]
        pts2 = [sk.modelToSketchSpace(q) for q in pts3]
        for i in range(4):
            sk.sketchCurves.sketchLines.addByTwoPoints(pts2[i], pts2[(i+1)%4])
        loft_te.loftSections.add(sk.profiles.item(0))
    tcte.features.loftFeatures.add(loft_te)
    cuna_te = tm.copy(tcte.bRepBodies.item(0))
    tmp_te.deleteMe()

    M_full = tm.copy(M_wl)
    cuna_clip = tm.copy(cuna_te)
    bop(cuna_clip, box(-650.0, X0_WL), INTER, "cuna_x")
    bop(cuna_clip, semi(pt_cut(0.0, 250.0, 3.50), (-n45[0], -n45[1], 0.0)), DIFF, "cuna_t35")
    bop(M_full, tm.copy(cuna_clip), UNION, "M_full_cuna")

    # Calcular centros exactos (w_mid) en plano t=0.00 para los 2 pines de carbono O2.3 mm (Z=252 y Z=290 mm)
    sc_t0 = tm.planeIntersection(M_wl, adsk.core.Plane.create(P(*pt_cut(0.0, 250.0, 0.0)), V(*n45)))
    segs_t0 = []
    for ed in sc_t0.edges:
        ev = ed.evaluator
        ok, t0_, t1_ = ev.getParameterExtents()
        ok, ps = ev.getStrokes(t0_, t1_, 0.001)
        for k in range(len(ps)-1):
            w0 = (ps[k].x*10 - A_WL[0])*d45[0] + (ps[k].y*10 - A_WL[1])*d45[1]
            w1 = (ps[k+1].x*10 - A_WL[0])*d45[0] + (ps[k+1].y*10 - A_WL[1])*d45[1]
            segs_t0.append((ps[k].z*10, w0, ps[k+1].z*10, w1))
    pin_centers = []
    for zp in PIN_ZS:
        ws = [w0 + (zp - z0)/(z1 - z0)*(w1 - w0) for z0, w0, z1, w1 in segs_t0 if (z0 - zp)*(z1 - zp) <= 0 and abs(z1 - z0) > 1e-7]
        wm = (min(ws) + max(ws)) / 2.0
        thk = max(ws) - min(ws)
        pin_centers.append((zp, wm, thk))
        print(f"   Pin carbono junta A06-A07 Z={zp:.1f} mm: w_mid={wm:.2f} mm, espesor={thk:.2f} mm")

    # =========================================================================
    # 3. CONSTRUIR A06 DER (ORIENTACION NORMAL: HEMBRA ABIERTA EN CAMA X=-561.60 + CORTE PLANO t=0 + 2 PINES!)
    # =========================================================================
    b_a06_orig = [b for b in occ_a06.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]
    c02_bore = None
    if not UPDATE_A06:
        print("3. Manteniendo A06 DER intacto (UPDATE_A06=False)...")
        a06_der = tm.copy(b_a06_orig)
    else:
        print("3. Construyendo A06 DER (hembra abierta en cama + 7 costillas 45 deg + C02 Capa 1 + 2 pozos pin en t=0)...")
        a06_macizo = tm.copy(M_full)
        bop(a06_macizo, box(-650.0, X0_WL), INTER, "a06_x_raiz")
        bop(a06_macizo, semi(pt_cut(0.0, 250.0, 0.00), (-n45[0], -n45[1], 0.0)), DIFF, "a06_t0")

        # Recortar unicamente la arista ultra-fina superior donde dY < 0.48 mm (~0.26 mm en LE)
        x_bed = X0_WL
        x_min_raw = a06_macizo.boundingBox.minPoint.x * 10.0
        x_top_clean = x_min_raw
        x_probe = x_min_raw + 0.02
        while x_probe < x_bed - 25.0:
            try:
                sc = tm.planeIntersection(a06_macizo, adsk.core.Plane.create(P(x_probe, 0, 0), V(1, 0, 0)))
                sbb = sc.boundingBox
                if sc.wires.count == 1 and (sbb.maxPoint.y - sbb.minPoint.y) * 10.0 >= 0.48:
                    x_top_clean = x_probe
                    break
            except Exception:
                pass
            x_probe += 0.06
        bop(a06_macizo, box(x_top_clean, x_bed), INTER, "a06_clip_top")

        # Helper cono eliptico exacto 38.6 deg (usado tanto para pozos O2.50 como para escudo +LIG_WL de las medias costillas +Y!)
        def make_ellip_cone_x(xc, yc, zc, ay, az, dx_len):
            tmpc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            tmpc.component.name = f'TEMP_C2_EC_{int(zc)}'
            tcc = tmpc.component
            def ellip_prof(xv, yc_loc, r_y, r_z):
                sk3 = tcc.sketches.add(tcc.xYConstructionPlane)
                sp1 = sk3.sketchPoints.add(P(xv, yc_loc, zc))
                sp2 = sk3.sketchPoints.add(P(xv, yc_loc + 10.0, zc))
                sp3 = sk3.sketchPoints.add(P(xv, yc_loc, zc + 10.0))
                pi = tcc.constructionPlanes.createInput()
                pi.setByThreePoints(sp1, sp2, sp3)
                pl = tcc.constructionPlanes.add(pi)
                sk = tcc.sketches.add(pl)
                sk.isComputeDeferred = True
                pts_col = adsk.core.ObjectCollection.create()
                for k in range(24):
                    ang = 2.0 * math.pi * k / 24.0
                    pts_col.add(sk.modelToSketchSpace(P(xv, yc_loc + r_y*math.cos(ang), zc + r_z*math.sin(ang))))
                spl = sk.sketchCurves.sketchFittedSplines.add(pts_col)
                spl.isClosed = True
                sk.isComputeDeferred = False
                return sk.profiles.item(0)
            l0 = tcc.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            l0.loftSections.add(ellip_prof(xc - 0.08, yc + 0.08, ay, az))
            l0.loftSections.add(ellip_prof(xc,        yc,        ay, az))
            tcc.features.loftFeatures.add(l0)
            l1 = tcc.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
            l1.loftSections.add(ellip_prof(xc,          yc, ay,   az))
            l1.loftSections.add(ellip_prof(xc + dx_len, yc, 0.06, 0.05))
            tcc.features.loftFeatures.add(l1)
            b_ec = tm.copy(tcc.bRepBodies.item(0))
            tmpc.deleteMe()
            return b_ec

        # Precalcular escudos +LIG_WL alrededor de los 2 pozos pin (Z=252, 290) para que la media costilla +Y
        # se suelde a 0.70 mm del pozo sin abrir jamas doble camino al pozo!
        pin_shields = {}
        R_SH = PIN_R + LIG_WL
        for zp, wm, _ in pin_centers:
            p_out = pt_cut(wm, zp, -1.5)
            p_in  = pt_cut(wm, zp, PIN_D6 + 1.5)
            sh_c  = tm.createCylinderOrCone(P(*p_out), R_SH/10.0, P(*p_in), R_SH/10.0)
            p_bot_c = pt_cut(wm, zp, PIN_D6)
            bop(sh_c, semi((p_bot_c[0], p_bot_c[1], zp), (1.0, 0.0, 0.0)), DIFF, f"sh_clip_{zp}")
            sh_ec = make_ellip_cone_x(p_bot_c[0], p_bot_c[1], zp, R_SH / K45, R_SH, 2.15 * (R_SH / PIN_R))
            bop(sh_c, sh_ec, UNION, f"sh_ec_{zp}")
            pin_shields[zp] = sh_c

        # Helper costillas en A06:
        #   - start_from_bed=True  (zona trasera Z=211 y C02): arranca completa en Capa 1 (Z_bed=0 -> X=x_bed)
        #   - start_from_bed=False (7 costillas delanteras): deja libre Z_bed=0..A06_Z_RIB (4.20 mm) para el macho de A02
        #     y arranca SIMETRICAMENTE A 45 DEG DESDE AMBAS PIELES (intrados -Y y extrados +Y), encontrandose y
        #     soldandose en la superficie media cilindrica r=R_mid con ligamento central LIG_WL=0.70 mm!
        #   - Retirada superior: llega hasta stop_t_lim=0.85 mm de la cara plana t=0 (sin romper la cara de pegado!)
        def make_rib_a06(zw_r, start_from_bed=False, stop_t_lim=0.85, pin_shield=None):
            band = tm.copy(a06_macizo)
            bop(band, box(x_top_clean - 0.5, x_bed + 0.5, 195.0, 260.0, zw_r - 1.2, zw_r + 1.2), INTER, f"band_{zw_r}")
            if band.volume < 1e-6: return None
            if start_from_bed:
                bed_pad = mv(tm.copy(band), 1.5, 0.0, 0.0)
                bop(bed_pad, box(x_bed - 0.05, x_bed + 2.0, 195.0, 260.0, zw_r - 1.5, zw_r + 1.5), INTER, f"bpad_{zw_r}")
                band_ext = tm.copy(band)
                if bed_pad.volume > 1e-6: bop(band_ext, bed_pad, UNION, f"bext_{zw_r}")
                core = tm.copy(band_ext)
                shifts = [
                    ( 0.0,         -LIG_WL,      0.0),
                    ( LIG_WL,       0.0,         0.0),
                    ( K45*LIG_WL,  -K45*LIG_WL,  0.0),
                    (-K45*LIG_WL,  -K45*LIG_WL,  0.0),
                ]
                if zw_r < 235.0: shifts.append((0.0, 0.0,  LIG_WL))
                if zw_r > 302.0: shifts.append((0.0, 0.0, -LIG_WL))
                for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
                    bop(core, mv(tm.copy(band_ext), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"core_{zw_r}_{idx_s}")
                    if core.volume < 1e-6: return None
                bop(core, box(x_top_clean, x_bed + 0.2, 195.0, 260.0, zw_r - RAJA/2.0, zw_r + RAJA/2.0), INTER, f"sl_{zw_r}")
                if stop_t_lim > 0.0:
                    bop(core, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"tlim_{zw_r}")
                if core.volume < 1e-6: return None
                rib = tm.copy(core)
                for dy_o in (-0.4, -0.9, -1.8, -3.6, -6.5):
                    bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"open_{zw_r}_{dy_o}")
                if stop_t_lim > 0.0:
                    bop(rib, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"tlim2_{zw_r}")
                return rib

            # --- DOBLE RAMPA SIMETRICA A 45 DEG DESDE INTRADOS (-Y) Y EXTRADOS (+Y) ---
            x_rstart = x_bed - A06_Z_RIB
            sc_r = tm.planeIntersection(band, adsk.core.Plane.create(P(x_rstart, 0.0, 0.0), V(1, 0, 0)))
            if sc_r.wires.count == 0: return None
            y_in = sc_r.boundingBox.minPoint.y * 10.0
            y_ex = sc_r.boundingBox.maxPoint.y * 10.0
            r_in = math.hypot(x_rstart - A_WL[0], y_in - A_WL[1])
            r_ex = math.hypot(x_rstart - A_WL[0], y_ex - A_WL[1])
            r_mid = 0.5 * (r_in + r_ex)

            # Medir X exacta donde el plano t=stop_t_lim corta la piel extrados (+Y) en zw_r:
            # por encima de x_ext_stop (X < x_ext_stop), la piel extrados desaparece bajo t=0.85,
            # asi que rib_ext termina ahi limpiamente (0 isla interna!) y rib_int sigue a 45 deg hasta t=0.85!
            th_t0 = math.pi/4.0 - math.asin(min(0.95, stop_t_lim / max(5.0, r_ex)))
            x_ext_t0 = A_WL[0] - r_ex * math.sin(th_t0)
            cap_t = tm.copy(band)
            bop(cap_t, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), INTER, f"capt_{zw_r}")
            if cap_t.volume > 1e-6:
                x_ext_t0 = max(x_ext_t0, cap_t.boundingBox.maxPoint.x * 10.0)
            x_ext_stop = min(x_rstart - 1.5, x_ext_t0 + 0.90)
            y_mid_stop = A_WL[1] - math.sqrt(max(1.0, (r_mid + LIG_WL/2.0)**2 - (x_ext_stop - A_WL[0])**2))

            cyl_ext     = tm.createCylinderOrCone(P(A_WL[0], A_WL[1], zw_r - 2.0), (r_mid - LIG_WL/2.0)/10.0,
                                                  P(A_WL[0], A_WL[1], zw_r + 2.0), (r_mid - LIG_WL/2.0)/10.0)
            cyl_int_cut = tm.createCylinderOrCone(P(A_WL[0], A_WL[1], zw_r - 2.0), (r_mid + LIG_WL/2.0)/10.0,
                                                  P(A_WL[0], A_WL[1], zw_r + 2.0), (r_mid + LIG_WL/2.0)/10.0)

            # 1) Media costilla INTRADOS (-Y): sube a 45 deg desde y_in hasta r_mid+0.35 (y tras x_ext_stop continua a 45 deg hasta t=0.85!)
            LIG_LE = 0.90  # ligamento 3D real en nariz curva (+Z) para resistir hasta 0.55 mm sin pellizcar el borde de ataque!
            core_int = tm.copy(band)
            shifts_int = [
                ( 0.0,         -LIG_WL,      0.0),
                ( LIG_WL,       0.0,         0.0),
                ( K45*LIG_WL,  -K45*LIG_WL,  0.0),
                (-K45*LIG_WL,  -K45*LIG_WL,  0.0),
            ]
            if zw_r < 235.0: shifts_int.append((0.0, 0.0,  LIG_WL))
            if zw_r > 302.0:
                shifts_int.extend([
                    ( 0.0,           0.0,           -LIG_LE),
                    ( 0.0,          -K45*LIG_LE,    -K45*LIG_LE),
                    ( 0.0,          -0.50*LIG_LE,   -0.866*LIG_LE),
                    ( 0.0,          -0.866*LIG_LE,  -0.50*LIG_LE),
                    (-K45*LIG_LE,    0.0,           -K45*LIG_LE),
                ])
            for idx_s, (dx, dy, dz) in enumerate(shifts_int, 1):
                bop(core_int, mv(tm.copy(band), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"ci_{zw_r}_{idx_s}")
                if core_int.volume < 1e-6: break
            rib_int = None
            if core_int.volume > 1e-6:
                bop(core_int, semi((x_rstart, y_in - 0.55, zw_r), (K45, K45, 0.0)), DIFF, f"ri_ramp_{zw_r}")
                # Frenar en r_mid + 0.35 mientras rib_ext esta activa (X >= x_ext_stop), y arriba extender a 45 deg hasta t=0.85!
                cut_mid = tm.copy(cyl_int_cut)
                bop(cut_mid, semi((x_ext_stop, y_mid_stop, zw_r), (K45, K45, 0.0)), INTER, f"ri_cmid_{zw_r}")
                bop(core_int, cut_mid, DIFF, f"ri_dmid_{zw_r}")
                bop(core_int, box(x_top_clean, x_rstart, 195.0, 260.0, zw_r - RAJA/2.0, zw_r + RAJA/2.0), INTER, f"ri_sl_{zw_r}")
                if stop_t_lim > 0.0:
                    bop(core_int, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"ri_tl_{zw_r}")
                if core_int.volume > 1e-6:
                    rib_int = tm.copy(core_int)
                    for dy_o in (-0.4, -0.9, -1.8, -3.6, -6.5):
                        bop(rib_int, mv(tm.copy(core_int), 0.0, dy_o, 0.0), UNION, f"ri_o_{zw_r}_{dy_o}")
                    bop(rib_int, box(x_top_clean - 0.2, x_rstart, 190.0, 265.0, zw_r - RAJA/2.0 - 0.1, zw_r + RAJA/2.0 + 0.1), INTER, f"ri_cl_{zw_r}")
                    if stop_t_lim > 0.0:
                        bop(rib_int, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"ri_tl2_{zw_r}")

            # 2) Media costilla EXTRADOS (+Y): baja a 45 deg desde y_ex hasta r_mid-0.35 (suelda 0.20 mm con rib_int en el centro!)
            core_ext = tm.copy(band)
            shifts_ext = [
                ( LIG_WL,       0.0,         0.0),
                ( K45*LIG_WL,  -K45*LIG_WL,  0.0),
            ]
            if zw_r < 235.0: shifts_ext.append((0.0, 0.0,  LIG_WL))
            if zw_r > 302.0:
                shifts_ext.extend([
                    ( 0.0,           0.0,           -LIG_LE),
                    ( 0.0,           K45*LIG_LE,    -K45*LIG_LE),
                    ( 0.0,           0.50*LIG_LE,   -0.866*LIG_LE),
                    ( 0.0,           0.866*LIG_LE,  -0.50*LIG_LE),
                    (-K45*LIG_LE,    0.0,           -K45*LIG_LE),
                ])
            for idx_s, (dx, dy, dz) in enumerate(shifts_ext, 1):
                bop(core_ext, mv(tm.copy(band), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"ce_{zw_r}_{idx_s}")
                if core_ext.volume < 1e-6: break
            rib_ext = None
            if core_ext.volume > 1e-6 and x_ext_stop < x_rstart - 1.5:
                bop(core_ext, cyl_ext, INTER, f"re_cyl_{zw_r}")
                bop(core_ext, semi((x_rstart, y_ex + 0.55, zw_r), (K45, -K45, 0.0)), DIFF, f"re_ramp_{zw_r}")
                bop(core_ext, box(x_ext_stop, x_rstart, 195.0, 260.0, zw_r - RAJA/2.0, zw_r + RAJA/2.0), INTER, f"re_sl_{zw_r}")
                if stop_t_lim > 0.0:
                    bop(core_ext, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"re_tl_{zw_r}")
                if pin_shield is not None:
                    bop(core_ext, tm.copy(pin_shield), DIFF, f"re_psh_{zw_r}")
                if core_ext.volume > 1e-6:
                    rib_ext = tm.copy(core_ext)
                    for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
                        bop(rib_ext, mv(tm.copy(core_ext), 0.0, dy_o, 0.0), UNION, f"re_o_{zw_r}_{dy_o}")
                    bop(rib_ext, box(x_ext_stop, x_rstart, 190.0, 265.0, zw_r - RAJA/2.0 - 0.1, zw_r + RAJA/2.0 + 0.1), INTER, f"re_cl_{zw_r}")
                    if stop_t_lim > 0.0:
                        bop(rib_ext, semi(pt_cut(0.0, 250.0, stop_t_lim), (-n45[0], -n45[1], 0.0)), DIFF, f"re_tl2_{zw_r}")
                    if pin_shield is not None:
                        bop(rib_ext, tm.copy(pin_shield), DIFF, f"re_psh2_{zw_r}")

            if rib_int is not None and rib_ext is not None:
                bop(rib_int, rib_ext, UNION, f"rib_u_{zw_r}")
                return rib_int
            return rib_int if rib_int is not None else rib_ext

        a06_der = tm.copy(a06_macizo)
        # Precalcular x_open (donde cada pozo pin O2.50 rompe la cara t=0) para retirar su costilla antes y NUNCA partir A06!
        pin_x_open = {zp: pt_cut(wm + PIN_R, zp, 0.0)[0] for zp, wm, _ in pin_centers}
        # Costilla trasera Z=211 desde Capa 1 + 7 costillas delanteras con DOBLE RAMPA SIMETRICA a 45 deg sobre Z_bed=4.20 mm!
        for zw_r, sfb in ((211.0, True),
                          (238.0, False), (252.0, False), (267.0, False), (283.0, False),
                          (290.0, False), (305.0, False), (320.0, False)):
            sl = make_rib_a06(zw_r, start_from_bed=sfb, stop_t_lim=0.85, pin_shield=pin_shields.get(zw_r))
            if sl and sl.volume > 1e-6:
                if zw_r in pin_x_open:
                    bop(sl, box(pin_x_open[zw_r] + 0.40, x_bed + 1.0, 190.0, 265.0, zw_r - 1.0, zw_r + 1.0), INTER, f"rib6_pinclip_{zw_r}")
                if sl.volume > 1e-6:
                    bop(a06_der, sl, DIFF, f"rib6_{zw_r}")

        # Taladro C02 + costilla completa piel a piel desde Capa 1 (detras del macho de A02!)
        p_cyl_top = pt_on_cyl_axis(x_bed - c02_zb_cyl - 0.5)
        p_cyl_bot = pt_on_cyl_axis(x_bed + 1.0)
        c02_cyl = tm.createCylinderOrCone(P(*p_cyl_bot), r_c/10.0, P(*p_cyl_top), r_c/10.0)
        bop(c02_cyl, box(x_bed - c02_zb_cyl, x_bed + 2.0, 210.0, 235.0, 215.0, 240.0), INTER, "c02_cyl_clip")
        p_kn_base = pt_on_cyl_axis(x_bed - c02_zb_cyl)
        p_kn_apex = pt_on_cyl_axis(x_bed - c02_zb_apex)
        c02_cone = tm.createCylinderOrCone(P(*p_kn_base), r_c/10.0, P(*p_kn_apex), 0.01/10.0)
        c02_bore = tm.copy(c02_cyl)
        bop(c02_bore, c02_cone, UNION, "c02_bore_union")
        bop(a06_der, tm.copy(c02_bore), DIFF, "diff_c02_bore")

        band_c02 = tm.copy(a06_macizo)
        bop(band_c02, box(x_bed - c02_zb_cyl - 1.0, x_bed + 0.5, 195.0, 250.0, 224.0, 229.5), INTER, "band_c02")
        pad_c02 = mv(tm.copy(band_c02), 1.5, 0.0, 0.0)
        bop(pad_c02, box(x_bed - 0.05, x_bed + 2.0, 195.0, 250.0, 224.0, 229.5), INTER, "pad_c02")
        bext_c02 = tm.copy(band_c02)
        if pad_c02.volume > 1e-6: bop(bext_c02, pad_c02, UNION, "bext_c02")
        top_c02 = tm.copy(bext_c02)
        for idx_s, (dx, dy, dz) in enumerate(((0.0, -LIG_WL, 0.0), (-K45*LIG_WL, -K45*LIG_WL, 0.0)), 1):
            bop(top_c02, mv(tm.copy(bext_c02), dx + (0.005*idx_s if dx == 0 else 0.0), dy, dz), INTER, f"top_c02_{idx_s}")
        top_c02_open = tm.copy(top_c02)
        for dy_o in (-0.8, -2.0, -4.5):
            bop(top_c02_open, mv(tm.copy(top_c02), 0.0, dy_o, 0.0), UNION, f"top_c02_o_{dy_o}")
        dir_c = unit((ax_c[0], 0.0, ax_c[2]))
        n_slit_c = (-dir_c[2], 0.0, dir_c[0])
        c_slit_c = ((c02_bot[0] + c02_top[0])/2.0, c02_top[1], (c02_bot[2] + c02_top[2])/2.0)
        slit_c02_cyl = obox(c_slit_c, n_slit_c, (0.0, 1.0, 0.0), RAJA, 20.0, 12.0)
        bop(slit_c02_cyl, top_c02_open, INTER, "slit_c02_top")
        bop(slit_c02_cyl, box(x_bed - c02_zb_cyl - 0.02, x_bed + 1.0, 205.0, 240.0, 223.5, 229.5), INTER, "slit_c02_x")
        bop(a06_der, slit_c02_cyl, DIFF, "diff_slit_c02")

        rib_c02_up = make_rib_a06(zw_c02, start_from_bed=True, stop_t_lim=0.85)
        bop(rib_c02_up, box(x_top_clean, x_bed - c02_zb_cyl + 0.05, 195.0, 260.0, zw_c02 - 1.0, zw_c02 + 1.0), INTER, "rib_c02_x")
        bop(a06_der, rib_c02_up, DIFF, "diff_rib_c02_up")

        # 2 pozos cortos de alineacion para pines de carbono O2.3 mm (pozo O2.50 mm, prof=6.8 mm en cara t=0 de A06!)
        # (make_ellip_cone_x ya definido arriba)
        pin6_bores = []
        for zp, wm, _ in pin_centers:
            p_out = pt_cut(wm, zp, -1.5)
            p_in  = pt_cut(wm, zp, PIN_D6 + 1.5)
            pcyl  = tm.createCylinderOrCone(P(*p_out), PIN_R/10.0, P(*p_in), PIN_R/10.0)
            # Cortar limpiamente el cilindro en el plano horizontal exacto X = x_cone_base (eje t = PIN_D6):
            p_bot_c = pt_cut(wm, zp, PIN_D6)
            bop(pcyl, semi((p_bot_c[0], p_bot_c[1], zp), (1.0, 0.0, 0.0)), DIFF, f"p6_clip_{zp}")
            # Unir el cono eliptico exacto 38.6 deg (0 anillo sobresaliente, 0 voladizo en cama A06!):
            econe = make_ellip_cone_x(p_bot_c[0], p_bot_c[1], zp, PIN_R / K45, PIN_R, 2.15)
            bop(pcyl, econe, UNION, f"p6_econe_{zp}")
            bop(a06_der, tm.copy(pcyl), DIFF, f"diff_p6_{zp}")
            pin6_bores.append(pcyl)

            # Conectar el pozo hacia -Y (intrados) hasta x_open + 0.40 -> 0 multiLoop y 0 division al abrir en t=0!
            x_open = pin_x_open[zp]
            p_slit = tm.copy(pcyl)
            for dy_o in (-0.5, -1.5, -3.5, -6.5):
                bop(p_slit, mv(tm.copy(pcyl), 0.0, dy_o, 0.0), UNION, f"ps6_{zp}_{dy_o}")
            bop(p_slit, box(x_open + 0.40, x_bed - A06_Z_RIB - 1.0, 195.0, 260.0, zp - RAJA/2.0, zp + RAJA/2.0), INTER, f"ps6_w_{zp}")
            bop(a06_der, p_slit, DIFF, f"diff_ps6_{zp}")

    # (fin bloque A06 - ejecutado solo si UPDATE_A06=True; indentamos via helper si UPDATE_A06)
    print(f"   A06 DER listo: lumps={a06_der.lumps.count}, vol={a06_der.volume:.3f} cm3")
    assert a06_der.lumps.count == 1

    # =========================================================================
    # 4. CONSTRUIR A07 DER (BASE PLANA t=0 EN CAMA Z=0, 100% ENTERO + 9 COSTILLAS CAPA 1 + 2 POZOS VERTICALES!)
    # =========================================================================
    print("4. Construyendo A07 DER (corte plano a tope t=0 + 9 costillas desde Capa 1 + 2 pozos verticales O2.50 mm)...")
    a07_macizo = tm.copy(M_full)
    bop(a07_macizo, semi(pt_cut(0.0, 250.0, 0.00), n45), DIFF, "a07_t0")

    # Llevar A07 a cama (Z_bed=0 en t=0.00, +Z_bed = -n45 = (-K45, +K45, 0), det=+1)
    m_to_bed7 = mat_align_z((-K45, K45, 0.0), (0.0, 0.0, 1.0))
    a07_bed = tm.copy(a07_macizo)
    tm.transform(a07_bed, m_to_bed7)
    bb7 = a07_bed.boundingBox
    cx7 = (bb7.minPoint.x + bb7.maxPoint.x) / 2.0
    cy7 = (bb7.minPoint.y + bb7.maxPoint.y) / 2.0
    z0_7 = bb7.minPoint.z
    m_comp7 = m_to_bed7.copy()
    arr7 = list(m_comp7.asArray())
    arr7[3] -= cx7; arr7[7] -= cy7; arr7[11] -= z0_7
    m_comp7.setWithArray(arr7)
    m_inv7 = m_comp7.copy(); m_inv7.invert()

    a07_bed = tm.copy(a07_macizo)
    tm.transform(a07_bed, m_comp7)
    H7 = a07_bed.boundingBox.maxPoint.z * 10.0

    def world_to_bed7(pt_w):
        q = P(*pt_w); q.transformBy(m_comp7)
        return (q.x*10.0, q.y*10.0, q.z*10.0)

    # 9 costillas paralelas desde Capa 1 (Z_bed=0) hasta punta (Z=66.9 mm), alineando 2 de ellas
    # EXACTAMENTE con los 2 pozos de pines de carbono (Z_w=252.0 y Z_w=290.0 mm)!
    pin7_xrs = [world_to_bed7(pt_cut(wm, zp, 0.0))[0] for zp, wm, _ in pin_centers]
    # Costillas en coordenadas X_bed (= Z_world - cx7*10): espaciadas ~13 mm cubriendo toda la cuerda
    RIBS_ZW7 = (202.0, 215.0, 228.0, 240.0, 252.0, 265.0, 277.0, 290.0, 303.0)
    RIBS_X7  = [zw - cx7 * 10.0 for zw in RIBS_ZW7]

    def make_rib_a07(xr, lig_val=LIG_WL, pin_guide=None):
        band = tm.copy(a07_bed)
        bop(band, box(xr - 1.2, xr + 1.2, -35.0, 35.0, -0.5, H7 + 0.5), INTER, f"b7_{xr:.1f}")
        if band.volume < 1e-6: return None
        bpad = mv(tm.copy(band), 0.0, 0.0, -1.5)
        bop(bpad, box(xr - 1.5, xr + 1.5, -35.0, 35.0, -2.0, 0.05), INTER, f"bp7_{xr:.1f}")
        bext = tm.copy(band)
        if bpad.volume > 1e-6: bop(bext, bpad, UNION, f"be7_{xr:.1f}")
        core = tm.copy(bext)
        shifts = [
            ( 0.0,         lig_val,       0.0),       # protege -Y_bed (cara exterior visible LISA!)
            ( 0.0,         0.0,          -lig_val),   # protege +Z_bed (punta superior!)
            ( 0.0,         K45*lig_val,  -K45*lig_val), # protege cara inclinada (-Y, +Z)
            ( lig_val,     0.0,           0.0),       # protege TE (-X)
            (-lig_val,     0.0,           0.0),       # protege LE (+X)
            (-K45*lig_val, 0.0,          -K45*lig_val), # protege LE en flecha
        ]
        for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
            bop(core, mv(tm.copy(bext), dx, dy + (0.005*idx_s if dy == 0 else 0.0), dz), INTER, f"c7_{xr:.1f}_{idx_s}")
            if core.volume < 1e-6: return None
        bop(core, box(xr - RAJA/2.0, xr + RAJA/2.0, -35.0, 35.0, -0.2, H7), INTER, f"s7_{xr:.1f}")
        if core.volume < 1e-6: return None

        if pin_guide is not None:
            # En las 2 costillas con pozo de pin (Z_w=252, 290):
            # - Por debajo de z_exit, omitimos la mitad delantera (Y < y_channel(z)) para que el inicio espiral
            #   NO quede atrapado en la pared delantera de la costilla sino que suba por el canal inclinado 40 deg
            #   hacia la mitad trasera (+Y_bed).
            # - A partir de z_exit (sin salto vertical, boca trasera siempre abierta!), la mitad delantera rampa
            #   a 42 deg desde (y_back - 0.6, z_exit) hasta soldarse a la piel exterior lisa (-Y_bed) con LIG_WL_PIN=0.85 mm!
            py_c, y_back_exit, z_exit = pin_guide
            slope_ch = (y_back_exit - py_c) / max(0.5, z_exit - PIN_D7)
            cut_lo = semi((xr, py_c, PIN_D7), (0.0, -1.0, slope_ch))
            bop(cut_lo, box(xr - 2.0, xr + 2.0, -40.0, 40.0, -1.0, z_exit), INTER, f"p7_clo_{xr:.1f}")
            cut_hi = semi((xr, y_back_exit, z_exit), (0.0, -math.cos(math.radians(42.0)), -math.sin(math.radians(42.0))))
            bop(cut_hi, box(xr - 2.0, xr + 2.0, -40.0, 40.0, z_exit, H7 + 2.0), INTER, f"p7_chi_{xr:.1f}")
            bop(core, cut_lo, DIFF, f"p7_dlo_{xr:.1f}")
            bop(core, cut_hi, DIFF, f"p7_dhi_{xr:.1f}")
            if core.volume < 1e-6: return None

        rib = tm.copy(core)
        for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
            bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"o7_{xr:.1f}_{dy_o}")
        return rib

    # Precalcular geometria del canal guia 40 deg para cada pozo de pin O2.50 mm (Z_w=252, 290)
    pin7_guides = {}
    pin7_info = []
    for zp, wm, _ in pin_centers:
        p0_b = world_to_bed7(pt_cut(wm, zp, 0.0))
        px, py = p0_b[0], p0_b[1]
        # Estimar y_back real del perfil en Z_exit (donde el canal a ~40 deg alcanza la cara trasera +Y_bed)
        z_exit = PIN_D7 + 11.6
        sc_ex = tm.planeIntersection(a07_bed, adsk.core.Plane.create(P(0.0, 0.0, z_exit), V(0, 0, 1)))
        # Medir y_max local en X = px
        ys_ex = []
        for ed in sc_ex.edges:
            ev = ed.evaluator
            ok, t0_, t1_ = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0_, t1_, 0.001)
            for k in range(len(ps) - 1):
                x1_, y1_ = ps[k].x*10.0, ps[k].y*10.0
                x2_, y2_ = ps[k+1].x*10.0, ps[k+1].y*10.0
                if (x1_ - px)*(x2_ - px) <= 0 and abs(x2_ - x1_) > 1e-6:
                    ys_ex.append(y1_ + (px - x1_)/(x2_ - x1_)*(y2_ - y1_))
        y_back = max(ys_ex) if ys_ex else (py + 9.5)
        # Ajustar z_exit para que la pared del canal tenga inclinacion maxima <= 39 deg (maxOv <= 0.21 mm)
        # y el vertice del cono termine a y_back - 0.45 mm (fundiendose suavemente en la raja 0.08 mm sin perforar la piel +Y!)
        dy_needed = max(3.0, (y_back - 0.45) - py)
        z_exit = PIN_D7 + dy_needed / math.tan(math.radians(38.0))
        # Re-medir y_back en el z_exit ajustado
        sc_ex2 = tm.planeIntersection(a07_bed, adsk.core.Plane.create(P(0.0, 0.0, z_exit), V(0, 0, 1)))
        ys_ex2 = []
        for ed in sc_ex2.edges:
            ev = ed.evaluator
            ok, t0_, t1_ = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0_, t1_, 0.001)
            for k in range(len(ps) - 1):
                x1_, y1_ = ps[k].x*10.0, ps[k].y*10.0
                x2_, y2_ = ps[k+1].x*10.0, ps[k+1].y*10.0
                if (x1_ - px)*(x2_ - px) <= 0 and abs(x2_ - x1_) > 1e-6:
                    ys_ex2.append(y1_ + (px - x1_)/(x2_ - x1_)*(y2_ - y1_))
        y_back = max(ys_ex2) if ys_ex2 else y_back
        y_exit_pt = y_back - 0.45
        pin7_guides[round(zp, 1)] = (py, y_exit_pt, z_exit)
        pin7_info.append((zp, px, py, y_exit_pt, z_exit))
        print(f"   Canal guia A07 pin Z_w={zp:.0f}: X_bed={px:.2f}, Y={py:.2f}->{y_exit_pt:.2f}, Z_exit={z_exit:.2f} mm")

    a07_cost_bed = tm.copy(a07_bed)
    for zw_r, xr in zip(RIBS_ZW7, RIBS_X7):
        pg = pin7_guides.get(round(zw_r, 1))
        lig_r = LIG_WL_PIN if pg is not None else LIG_WL
        sl = make_rib_a07(xr, lig_val=lig_r, pin_guide=pg)
        if sl and sl.volume > 1e-6:
            bop(a07_cost_bed, sl, DIFF, f"r7_{xr:.1f}")

    # Taladrar los 2 pozos verticales O2.50 mm (Z_bed=0 -> 7.0 mm, 100% compatibles con pines O2.3 mm y A06!)
    # + canal guia inclinado 40 deg hacia la boca trasera (+Y_bed) para encerrar la costura espiral dentro de R252
    # y JAMAS exponerla en la cara aerodinamica exterior lisa (-Y_bed) de 0.42 a 0.52 mm!
    pin7_bores_w = []
    for zp, px, py, y_exit, z_exit in pin7_info:
        pcyl7 = tm.createCylinderOrCone(P(px, py, -1.0), PIN_R/10.0, P(px, py, PIN_D7), PIN_R/10.0)
        tmp7c = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp7c.component.name = f'TEMP_C2_P7C_{int(zp)}'
        tc7 = tmp7c.component
        def make_c7_prof(zv, y_val, rad):
            pi = tc7.constructionPlanes.createInput()
            pi.setByOffset(tc7.xYConstructionPlane, adsk.core.ValueInput.createByReal(zv / 10.0))
            pl = tc7.constructionPlanes.add(pi)
            sk = tc7.sketches.add(pl)
            sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P(px, y_val, zv)), rad / 10.0)
            return sk.profiles.item(0)
        z_mid = PIN_D7 + 0.50 * (z_exit - PIN_D7)
        y_mid = py + 0.50 * (y_exit - py)
        li7 = tc7.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        li7.loftSections.add(make_c7_prof(PIN_D7 - 0.05, py,     PIN_R))
        li7.loftSections.add(make_c7_prof(z_mid,         y_mid,  0.65))
        li7.loftSections.add(make_c7_prof(z_exit,        y_exit, 0.05))
        tc7.features.loftFeatures.add(li7)
        pcon7 = tm.copy(tc7.bRepBodies.item(0))
        tmp7c.deleteMe()
        pb7 = tm.copy(pcyl7)
        bop(pb7, pcon7, UNION, f"p7u_{zp}")
        bop(a07_cost_bed, tm.copy(pb7), DIFF, f"diff_p7_{zp}")
        pb7_w = tm.copy(pb7); tm.transform(pb7_w, m_inv7)
        pin7_bores_w.append(pb7_w)

    a07_der = tm.copy(a07_cost_bed)
    tm.transform(a07_der, m_inv7)
    print(f"   A07 DER listo: lumps={a07_der.lumps.count}, H7={H7:.2f} mm, vol={a07_der.volume:.3f} cm3")
    assert a07_der.lumps.count == 1

    # =========================================================================
    # 5. AUDITORIA COMPLETA DE COLISIONES E INTEGRIDAD EN FUSION 360
    # =========================================================================
    print("5. Auditando colisiones e integridad en Fusion 360 (Camino 2)...")
    # 5a. Macho A02 dentro de hembra abierta A06 (X < -561.60): 0 fuera de M_full y 0 rozando pared 0.48mm!
    m2_in = tm.copy(a02_der)
    bop(m2_in, box(-570.0, X0_WL - 0.02, 190.0, 250.0, 200.0, 360.0), INTER, "m2_in_a06")
    print(f"   Volumen macho A02 dentro de A06 (X<-561.62):  {m2_in.volume:.4f} cm3")
    assert m2_in.volume > 2.5

    mwl_xloc = tm.copy(M_wl)
    bop(mwl_xloc, box(-568.0, X0_WL + 1.0, 195.0, 250.0, 220.0, 350.0), INTER, "mwl_xloc")
    mwl_x48 = tm.copy(mwl_xloc)
    for dx, dy, dz in ((0, 0.48, 0), (0, -0.48, 0), (0, 0, 0.48), (0, 0, -0.48)):
        bop(mwl_x48, mv(tm.copy(mwl_xloc), dx, dy, dz), INTER, "mwl_x48")
    roza2 = tm.copy(m2_in)
    bop(roza2, box(-570.0, X0_WL - 0.15, 190.0, 250.0, 200.0, 360.0), INTER, "r2_x")
    bop(roza2, mwl_x48, DIFF, "r2_diff")
    print(f"   Macho A02 rozando pared 0.48mm de A06:        {roza2.volume:.6f} cm3")
    assert roza2.volume < 0.002

    # 5b. A02 vs A05 (elevon) -> 0 colision
    col_25 = tm.copy(a02_der)
    bop(col_25, tm.copy(b_a05_der), INTER, "col_a02_a05")
    print(f"   Colision A02 vs A05 elevon (debe ser 0):      {col_25.volume:.6f} cm3")
    assert col_25.volume < 1e-5

    # 5c. Obstruccion taladro C02 en A06 -> 0
    if c02_bore is not None:
        c02_chk = tm.copy(c02_bore)
        bop(c02_chk, tm.copy(a06_der), INTER, "chk_c02")
        print(f"   Obstruccion taladro C02 en A06 (debe ser 0):  {c02_chk.volume:.6f} cm3")
        assert c02_chk.volume < 1e-5

    # 5d. Colision A06 vs A07 (corte plano t=0) -> 0.000000 cm3!
    col_67 = tm.copy(a06_der)
    bop(col_67, tm.copy(a07_der), INTER, "col_a06_a07")
    print(f"   Colision A06 vs A07 en t=0 (debe ser 0):      {col_67.volume:.6f} cm3")
    assert col_67.volume < 1e-5

    # 5e. Obstruccion de los 2 pines carbono O2.3 mm (12 mm largo) en A06 + A07 -> 0.000000 cm3!
    for zp, wm, _ in pin_centers:
        pin_real = tm.createCylinderOrCone(P(*pt_cut(wm, zp, -6.5)), 1.15/10.0, P(*pt_cut(wm, zp, 5.5)), 1.15/10.0)
        ch6 = tm.copy(pin_real); bop(ch6, tm.copy(a06_der), INTER, f"chk_p6_{zp}")
        ch7 = tm.copy(pin_real); bop(ch7, tm.copy(a07_der), INTER, f"chk_p7_{zp}")
        print(f"   Obstruccion pin O2.3 Z={zp:.0f} (A06/A07=0):     {ch6.volume:.6f} / {ch7.volume:.6f} cm3")
        assert ch6.volume < 1e-5 and ch7.volume < 1e-5

    # =========================================================================
    # 6. ESPEJOS AVIACION IZQ (X > 38.38), ACTUALIZAR FUSION, ELIMINAR AP03 Y EXPORTAR 6 STLs
    # =========================================================================
    a02_izq = mirror_x(a02_der)
    a06_izq = mirror_x(a06_der)
    a07_izq = mirror_x(a07_der)
    assert (a02_der.boundingBox.minPoint.x*10 < 0 and a02_izq.boundingBox.minPoint.x*10 > 0)
    assert (a06_der.boundingBox.minPoint.x*10 < 0 and a06_izq.boundingBox.minPoint.x*10 > 0)
    assert (a07_der.boundingBox.minPoint.x*10 < 0 and a07_izq.boundingBox.minPoint.x*10 > 0)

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

    if UPDATE_A02:
        replace_comp(occ_a02, [('A02 Ala tramo punta DER (macho superior 3.6mm, sin AP03)', a02_der),
                               ('A02 Ala tramo punta IZQ (macho superior 3.6mm, sin AP03)', a02_izq)])
    if UPDATE_A06:
        replace_comp(occ_a06, [('A06 Winglet mitad raiz DER (hembra cama + costillas V45 + plano t=0)', a06_der),
                               ('A06 Winglet mitad raiz IZQ (hembra cama + costillas V45 + plano t=0)', a06_izq)])
    if UPDATE_A07:
        replace_comp(occ_a07, [('A07 Winglet mitad punta DER (plano t=0 con 2 pines O2.3 + 9 costillas)', a07_der),
                               ('A07 Winglet mitad punta IZQ (plano t=0 con 2 pines O2.3 + 9 costillas)', a07_izq)])

    for occ_ap in occ_ap03_list:
        occ_ap.deleteMe()
        print("   Componente AP03 eliminado de 02B en Fusion 360.")

    OUT_DIR = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\02. ALAS, ELEVONES Y WINGLETS\02A. Estructura Alas y Superficies (LW-PLA costillado)"
    exp_mgr = des.exportManager

    def export_stl(tb_orig, mat_rot, fname):
        b_copy = tm.copy(tb_orig)
        tm.transform(b_copy, mat_rot)
        bb = b_copy.boundingBox
        cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
        cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
        z0 = bb.minPoint.z
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-cx, -cy, -z0)
        tm.transform(b_copy, mt)
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_C2_EXP': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_C2_EXP'
        tc = tmp_e.component
        bf2 = tc.features.baseFeatures.add()
        bf2.startEdit()
        tc.bRepBodies.add(b_copy, bf2)
        bf2.finishEdit()
        fpath = os.path.join(OUT_DIR, fname)
        opts = exp_mgr.createSTLExportOptions(tc.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_e.deleteMe()
        bb2 = b_copy.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"   STL OK ({kb:7.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    if UPDATE_A02:
        export_stl(a02_izq, mat_x_to_z_pos(), "A02. Ala tramo punta izq y der (2x LW-PLA costillado) - IZQ.stl")
        export_stl(a02_der, mat_x_to_z_neg(), "A02. Ala tramo punta izq y der (2x LW-PLA costillado) - DER.stl")
    if UPDATE_A06:
        export_stl(a06_izq, mat_x_to_z_pos(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
        export_stl(a06_der, mat_x_to_z_neg(), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - DER.stl")
    if UPDATE_A07:
        # IZQ usa ex_hint=(0,0,-1) (det=+1) para igualar la orientacion Y de DER (-Y lisa / +Y costillas)
        # y asi fijar el inicio espiral en la costilla central completa R252 en ambas mitades!
        export_stl(a07_izq, mat_align_z(( K45,  K45, 0.0), (0.0, 0.0, -1.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ.stl")
        export_stl(a07_der, mat_align_z((-K45,  K45, 0.0), (0.0, 0.0,  1.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - DER.stl")

    # =========================================================================
    # 7. CAPTURAS 3D OPACAS PARA VERIFICACION VISUAL COMPLETA
    # =========================================================================
    ART = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    vis = []
    for c1 in occ_top.childOccurrences:
        vis.append((c1, c1.isLightBulbOn)); c1.isLightBulbOn = (c1 == occ_alas)
    for c2 in occ_alas.childOccurrences:
        vis.append((c2, c2.isLightBulbOn)); c2.isLightBulbOn = (c2 == occ_02a)
    for c3 in occ_02a.childOccurrences:
        vis.append((c3, c3.isLightBulbOn)); c3.isLightBulbOn = (c3 in (occ_a02, occ_a06, occ_a07))

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False

    # 1. Conjunto ensamblado A02 + A06 + A07 (ambas uniones 100% a ras!)
    cam.target = P(-575.0, 250.0, 260.0)
    cam.eye    = P(-420.0, 325.0, 115.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 22.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "camino2_conjunto_3d.png"), 1200, 900)

    # 2. A06 aislado mostrando la cara plana 45 deg arriba con los 2 pozos O2.50 mm!
    occ_a02.isLightBulbOn = False; occ_a07.isLightBulbOn = False
    cam.target = P(-591.0, 232.0, 270.0)
    cam.eye    = P(-685.0, 325.0, 270.0)
    cam.upVector = V(0, 0, 1)
    cam.viewExtents = 18.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "camino2_a06_pines_45_3d.png"), 1200, 900)

    # 3. Primer plano opaco de la costura A02-A06 desde el mismo angulo que Imagen 2 del usuario!
    occ_a06.isLightBulbOn = True; occ_a02.isLightBulbOn = True; occ_a07.isLightBulbOn = False
    cam.target = P(-561.6, 224.0, 275.0)
    cam.eye    = P(-520.0, 315.0, 190.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 15.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "camino2_a02_a06_zoom_3d.png"), 1200, 900)

    # 4. A07 aislado mostrando la cara trasera de costillas (+Y_bed) y pozos O2.50 mm en la base plana t=0
    occ_a02.isLightBulbOn = False; occ_a06.isLightBulbOn = False; occ_a07.isLightBulbOn = True
    cam.target = P(-615.0, 260.0, 265.0)
    cam.eye    = P(-525.0, 210.0, 185.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 18.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "a07_fixed_3d.png"), 1200, 900)

    for o, st in vis: o.isLightBulbOn = st
    vp.fit(); vp.refresh()
    print("CAMINO 2 COMPLETADO CON EXITO (A02 + A06 + A07, 0 AP03, 0 CUTER).")
