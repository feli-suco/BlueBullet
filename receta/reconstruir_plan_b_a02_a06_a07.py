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
    # CONSTANTES PLAN B (100% MACHIHEMBRADO, CERO PLETINAS PLA AP03!)
    #   - A02: macho superior en cima horizontal X=-561.60 -> -565.60 (inset=1.18 mm)
    #   - A06 (INVERTIDO sobre plano 45 deg t=0):
    #       * Base en cama (Z=0): macho curvo 3.00 mm (inset=0.65 mm) para A07
    #       * Cima a 45 deg (X=-561.60): cavidad hembra REAL abierta 4.20 mm (pared=0.92 mm) para A02
    #         + taladro C02 entrando a 45 deg hacia abajo (abierto, auto-soportado)
    #   - A07 (base plana t=0 en cama Z=0, b0+brim): hembra abierta pared simple 0.42 mm
    #       + 9 costillas piel a piel arrancando en rampa limpia a 45 deg sobre Z=3.60 mm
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

    # Parametros union A02 <-> A06 (X = -561.60)
    INSET_CAV6 = 0.92   # pared doble (2x0.42+0.08) de la cavidad hembra real abierta en A06
    CAV6_DEPTH = 3.80   # profundidad cavidad hembra en A06 (X = -561.60 -> -565.40)
    CAV6_ZMIN  = 230.65 # pared trasera 0.93 mm detras de la cavidad (separa limpiamente de C02 en Z=226.7!)
    T_CAV6_FL  = 26.20  # plano horizontal en cama A06 (Z_bed=29.20 mm) donde abre la cavidad -> 0 puente en L145!
    INSET_MA2  = 1.18   # macho A02 = 0.92 + 0.26 mm holgura radial limpia
    MA2_ZMIN   = 231.05 # 0.40 mm holgura trasera dentro de la cavidad
    MA2_X_R0   = -560.65 # inicio rampa 45 deg en A02 (en X=-561.60: inset=0.934 > 0.92 -> encaje a fondo!)
    MA2_X_R1   = -561.85 # fin rampa 45 deg (dX=1.20 mm, ang=44.5 deg, 0.20 mm/capa!)
    MA2_X_TOP  = -565.20 # punta del macho A02 (3.60 mm dentro de A06 -> H_A02=255.30 mm < 256 mm Bambu A1!)

    # Parametros union A06 <-> A07 (plano 45 deg t = 0.00)
    T_PIN_6    = -3.00  # macho de A06 entra 3.00 mm dentro de A07 (en cama de A06: Z_bed = 0!)
    T_FLARE0_6 = -0.15  # inicio rampa compacta de A06 (t = -0.15 -> +0.30, en t=0 inset=0.44 > 0.42 pared A07!)
    T_RAMP_6   =  0.30  # fin rampa en piel exacta de M_wl (solo 0.30 mm micro-bisel!)
    INSET_M6   =  0.65  # 0.42 mm pared simple de A07 + 0.23 mm holgura de pegamento
    Z_TE_LAP   = 204.0  # frontera complementaria exacta Z - t = 204.0 para solape TE 100% a ras!
    Z_RIB_A07  =  3.60  # altura libre en base hembra de A07 antes de arrancar las 9 costillas a 45 deg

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
    b_a06_orig = [b for b in occ_a06.component.bRepBodies if b.boundingBox.minPoint.x*10 < 0][0]

    # Medir eje exacto de C02 (perno bisagra elevon carbono O2.3) desde A06 DER actual
    cyl_face  = [f for f in b_a06_orig.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType][0]
    cg = cyl_face.geometry
    ax_c = (cg.axis.x, cg.axis.y, cg.axis.z)
    if ax_c[0] < 0: ax_c = (-ax_c[0], -ax_c[1], -ax_c[2])
    oc = (cg.origin.x*10.0, cg.origin.y*10.0, cg.origin.z*10.0)
    r_c = cg.radius * 10.0
    c02_zb_cyl = X0_WL - cyl_face.boundingBox.minPoint.x * 10.0
    def pt_on_cyl_axis(x_t):
        t = (x_t - oc[0]) / ax_c[0]
        return (x_t, oc[1] + t*ax_c[1], oc[2] + t*ax_c[2])
    c02_top = pt_on_cyl_axis(X0_WL - c02_zb_cyl)
    c02_bot = pt_on_cyl_axis(X0_WL)
    zw_c02  = c02_top[2]

    # Limpiar temporales previos
    for o in list(root.occurrences):
        if o.component.name.startswith('TEMP_PLANB_'): o.deleteMe()

    # Helper generico: extrae seccion limpia N_ST=16 en plano X=const (para A02 macho y A06 cavidad)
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
        # Crear tramos pareados para evitar sobreoscilacion spline entre rampa y tramo recto
        for idx, group in enumerate(sec_list):
            op = adsk.fusion.FeatureOperations.NewBodyFeatureOperation if idx == 0 else adsk.fusion.FeatureOperations.JoinFeatureOperation
            li = tc.features.loftFeatures.createInput(op)
            for (xv, poly) in group:
                li.loftSections.add(make_prof(xv, poly))
            tc.features.loftFeatures.add(li)
        body_out = tm.copy(tc.bRepBodies.item(0))
        tmp.deleteMe()
        return body_out

    # Helper generico: extrae seccion limpia N_ST=16 en plano 45 deg t=const (para macho A06)
    def extract_t_section(body_src, t_val, za, inset_body, inset_le):
        sc = tm.planeIntersection(body_src, adsk.core.Plane.create(P(*pt_cut(0.0, 250.0, t_val)), V(*n45)))
        w_wire = sc.wires.item(0)
        pts_wz = []
        for ce in w_wire.coEdges:
            ev = ce.edge.evaluator
            ok, t0, t1 = ev.getParameterExtents()
            ok, ps = ev.getStrokes(t0, t1, 0.0008)
            ps = list(ps)
            if ce.isOpposedToEdge: ps.reverse()
            for q in ps:
                w = (q.x*10 - A_WL[0])*d45[0] + (q.y*10 - A_WL[1])*d45[1]
                z = q.z*10
                if not pts_wz or math.hypot(w - pts_wz[-1][0], z - pts_wz[-1][1]) > 0.08:
                    pts_wz.append((w, z))
        segs = [(pts_wz[i], pts_wz[(i+1)%len(pts_wz)]) for i in range(len(pts_wz))]
        z_hi = max(q[1] for q in pts_wz)
        def wb_at(zq):
            ws = []
            for a_, b_ in segs:
                if (a_[1] - zq)*(b_[1] - zq) <= 0 and abs(b_[1] - a_[1]) > 1e-7:
                    ws.append(a_[0] + (zq - a_[1])/(b_[1] - a_[1])*(b_[0] - a_[0]))
            return (min(ws), max(ws)) if len(ws) >= 2 else None
        zb = z_hi - inset_le
        wb_za = wb_at(za)
        wb_zb = wb_at(min(zb, z_hi - 0.15))
        wm_za = (wb_za[0] + wb_za[1]) / 2.0
        wm_zb = (wb_zb[0] + wb_zb[1]) / 2.0
        upper, lower = [], []
        for i in range(1, N_ST - 1):
            u = i / float(N_ST - 1)
            f = 0.5 * (1.0 - math.cos(math.pi * u))
            zq = za + f * (zb - za)
            wb = wb_at(zq)
            if not wb: continue
            w0, w1 = wb[0] + inset_body, wb[1] - inset_body
            if w1 - w0 < 0.50:
                wm = (wb[0] + wb[1]) / 2.0
                w0, w1 = wm - 0.25, wm + 0.25
            upper.append((w1, zq))
            lower.append((w0, zq))
        lower.reverse()
        return [(wm_za, za)] + upper + [(wm_zb, zb)] + lower

    # =========================================================================
    # 1. CONSTRUIR A02 DER (SIN CAJERAS AP03 + MACHO SUPERIOR EN X=-561.60 -> -565.60)
    # =========================================================================
    print("1. Reconstruyendo A02 DER (eliminando cajeras AP03 + macho superior 4.0 mm)...")
    a02_der = tm.copy(b_a02_orig)

    # 1a. Parchear limpiamente las 2 cajeras AP03 solo si A02 aun las tiene (idempotente y ahorra 45 s!)
    if 'sin AP03' not in b_a02_orig.name:
        for tag, z0_p, z1_p in (("ap03_rear", 246.3, 257.7), ("ap03_front", 294.3, 305.7)):
            band_p = tm.copy(b_ala_ma)
            bop(band_p, box(-561.70, -538.0, 200.0, 240.0, z0_p - 0.5, z1_p + 0.5), INTER, f"bp_{tag}")
            patch = tm.copy(band_p)
            bop(patch, mv(tm.copy(band_p), 0.0,  0.05, 0.0), INTER, f"p_{tag}_yp")
            bop(patch, mv(tm.copy(band_p), 0.0, -0.05, 0.0), INTER, f"p_{tag}_ym")
            bop(patch, box(-561.65, -538.5, 200.0, 240.0, z0_p, z1_p), INTER, f"p_{tag}_clip")
            bop(a02_der, patch, UNION, f"a02_patch_{tag}")

    # 1b. Recortar A02 en inicio de rampa X = MA2_X_R0 (-560.65 mm) para empalme limpio con el macho
    bop(a02_der, box(MA2_X_R0, -300.0, 190.0, 250.0, 200.0, 500.0), INTER, "a02_clip_r0")

    # 1c. Construir macho superior de A02 por Loft + chaflan 45 deg en extrados (T >= T_CAV6_FL + 0.35)
    #     para encajar 100% sin colision con el suelo anti-voladizo de cav_a06 y 0.20 mm/capa en A02!
    p2_anc = extract_x_section(b_ala_ma, MA2_X_R0 + 0.35, 230.50, 0.35, 0.40)
    p2_r0  = extract_x_section(b_ala_ma, MA2_X_R0 - 0.02, 230.25, 0.12, 0.15)
    p2_r1  = extract_x_section(M_wl,     MA2_X_R1,        MA2_ZMIN, INSET_MA2, INSET_MA2)
    p2_mid = extract_x_section(M_wl,     -563.50,         MA2_ZMIN, INSET_MA2, INSET_MA2)
    p2_top = extract_x_section(M_wl,     MA2_X_TOP,       MA2_ZMIN, INSET_MA2, INSET_MA2)

    b_macho_a02 = loft_x_sections('TEMP_PLANB_MA02', [
        [(MA2_X_R0 + 0.35, p2_anc), (MA2_X_R0 - 0.02, p2_r0)],
        [(MA2_X_R0 - 0.02, p2_r0),  (MA2_X_R1, p2_r1)],
        [(MA2_X_R1, p2_r1), (-563.50, p2_mid), (MA2_X_TOP, p2_top)],
    ])
    # Chaflan 45 deg suave de autocentrado en el borde extrados del macho A02 (sin escalon horizontal en L1258!):
    # Calculado para quedar 100% dentro del suelo inclinado (k=1.65) de cav_a06 con 0.000000 cm3 de colision!
    # En X=-561.60 (boca), Y_crest_in=227.01 -> en A06 bed Z0=29.00, Y0=-(X+Y)*K45=236.59
    # Para quedar dentro de Y_bed <= Y0 + 1.65*(Z_bed - Z0) hasta X=-565.20, el plano a 45 deg en A02 (t >= T_BEV_A02)
    # debe cortar en T_BEV_A02 = 30.20 (deja 3.60 mm completos en toda la zona media/intrados y rampa 45 deg arriba!)
    T_BEV_A02 = 31.40
    bev_m2 = semi(pt_cut(0.0, 250.0, T_BEV_A02), (-n45[0], -n45[1], 0.0))
    bop(b_macho_a02, bev_m2, DIFF, "a02_macho_bev45")
    bop(a02_der, b_macho_a02, UNION, "a02_union_macho")

    # 1d. Continuar suavemente la unica costilla diagonal de A02 (Z - X = 833.80) a traves de la rampa y macho
    #     para que no quede tapada en plano en X=-560.65! (abierta hacia -Y intrados, LIG=0.85 mm desde +Y)
    rib_diag_band = tm.copy(b_macho_a02)
    # Plano Z - X = 833.80 -> normal (-K45, 0, +K45), pasa por (-560.0, 220.0, 273.8)
    slit_diag = obox((-562.5, 220.0, 271.3), (-K45, 0.0, K45), (0.0, 1.0, 0.0), RAJA, 40.0, 16.0)
    # Proteger +Y (extrados) y +Z (LE) dejando LIG=0.85 mm
    m_prot_a02 = tm.copy(b_macho_a02)
    bop(m_prot_a02, mv(tm.copy(b_macho_a02), 0.0, -LIG, 0.0), INTER, "a02_prot_y")
    bop(m_prot_a02, slit_diag, INTER, "a02_diag_core")
    if m_prot_a02.volume > 1e-6:
        rib_d_open = tm.copy(m_prot_a02)
        for dy_o in (-0.4, -0.9, -1.8, -3.6):
            bop(rib_d_open, mv(tm.copy(m_prot_a02), 0.0, dy_o, 0.0), UNION, f"a02_do_{dy_o}")
        bop(rib_d_open, box(MA2_X_TOP - 0.5, MA2_X_R0 + 0.3, 195.0, 240.0, 260.0, 285.0), INTER, "a02_do_clip")
        bop(a02_der, rib_d_open, DIFF, "a02_cut_diag_rib")

    print(f"   A02 DER listo: lumps={a02_der.lumps.count}, X=[{a02_der.boundingBox.minPoint.x*10:.2f}, {a02_der.boundingBox.maxPoint.x*10:.2f}], vol={a02_der.volume:.3f} cm3")
    assert a02_der.lumps.count == 1

    # =========================================================================
    # 2. CUNA TE 1.15 mm EN A06 (enrase con A05 en th=0, desvanecida dentro de M_wl antes de th=39 deg)
    # =========================================================================
    print("2. Construyendo M_full con cuna TE 1.15 mm desvanecida antes de la union A06-A07...")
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
    tmp_te.component.name = 'TEMP_PLANB_TE'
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

    # =========================================================================
    # 3. CONSTRUIR A06 DER (PLAN B — INVERTIDO SOBRE PLANO t=0):
    #    - Base en cama (Z_bed=0 en t=-3.00): macho curvo 3.00 mm (inset=0.65) + solape TE exacto (Z - t <= 204.0)
    #    - Cima a 45 deg (X=-561.60): cavidad hembra REAL abierta 4.20 mm (pared=0.92 mm, Z >= 230.65)
    #    - Taladro C02 entrando hacia abajo a 45 deg + 9 costillas piel a piel desde Z_bed=0!
    # =========================================================================
    print("3. Construyendo A06 DER (macho en cama t=-3.00 + cavidad hembra abierta en X=-561.60)...")
    # 3a. Macho curvo de A06 entrando en A07 (t = -3.00 -> -1.50 -> -0.15 -> +0.30 -> +0.75)
    za_m6 = Z_TE_LAP - 4.0  # 200.0 mm (dentro de la cuna TE!)
    p6_m30 = extract_t_section(M_wl, T_PIN_6,        za_m6, INSET_M6, 0.65)
    p6_m15 = extract_t_section(M_wl, -1.50,          za_m6, INSET_M6, 0.65)
    p6_m01 = extract_t_section(M_wl, T_FLARE0_6,     za_m6, INSET_M6, 0.65)
    p6_p03 = extract_t_section(M_wl, T_RAMP_6,       za_m6, 0.02,     0.03)
    p6_anc = extract_t_section(M_wl, T_RAMP_6 + 0.45,za_m6, 0.08,     0.10)

    tmp6 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp6.component.name = 'TEMP_PLANB_MA06'
    tc6 = tmp6.component
    def make_prof6(t_val, poly):
        sk3 = tc6.sketches.add(tc6.xYConstructionPlane)
        sp1 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 200.0, t_val)))
        sp2 = sk3.sketchPoints.add(P(*pt_cut(-35.0, 200.0, t_val)))
        sp3 = sk3.sketchPoints.add(P(*pt_cut(-45.0, 300.0, t_val)))
        pi = tc6.constructionPlanes.createInput()
        pi.setByThreePoints(sp1, sp2, sp3)
        pl = tc6.constructionPlanes.add(pi)
        sk = tc6.sketches.add(pl)
        sk.isComputeDeferred = True
        pts_col = adsk.core.ObjectCollection.create()
        for (w, z) in poly:
            pts_col.add(sk.modelToSketchSpace(P(*pt_cut(w, z, t_val))))
        spl = sk.sketchCurves.sketchFittedSplines.add(pts_col)
        spl.isClosed = True
        sk.isComputeDeferred = False
        return sk.profiles.item(0)

    la6 = tc6.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    la6.loftSections.add(make_prof6(T_PIN_6,    p6_m30))
    la6.loftSections.add(make_prof6(-1.50,      p6_m15))
    la6.loftSections.add(make_prof6(T_FLARE0_6, p6_m01))
    tc6.features.loftFeatures.add(la6)
    lb6 = tc6.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    lb6.loftSections.add(make_prof6(T_FLARE0_6, p6_m01))
    lb6.loftSections.add(make_prof6(T_RAMP_6,   p6_p03))
    tc6.features.loftFeatures.add(lb6)
    lc6 = tc6.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    lc6.loftSections.add(make_prof6(T_RAMP_6,        p6_p03))
    lc6.loftSections.add(make_prof6(T_RAMP_6 + 0.45, p6_anc))
    tc6.features.loftFeatures.add(lc6)
    b_macho_6 = tm.copy(tc6.bRepBodies.item(0))
    tmp6.deleteMe()

    # 3b. Cuerpo exterior continuo de A06:
    #     - Zona principal (t >= +0.30, X <= X0_WL)
    #     - Zona macho (t in [-3.00, +0.30]): b_macho_6 (Z >= 200.0) + lengueta fina de apoyo en cama en el TE
    #       (Z in [187.2..200.5], espesor 0.52 mm centrada en M_wl, se recorta con tijera/una en 2 s tras imprimir ->
    #       0 voladizo en A06 Y A07 queda 100% entero sin ningun corte en el TE!)
    a06_macizo = tm.copy(M_full)
    bop(a06_macizo, box(-650.0, X0_WL), INTER, "a06_x_max")
    bop(a06_macizo, semi(pt_cut(0.0, 250.0, T_RAMP_6), (-n45[0], -n45[1], 0.0)), DIFF, "a06_clip_ramp6")

    # Lengueta fina de apoyo en cama bajo el TE fino de A06 (t in [-3.00, +0.35], Z <= 201.5 mm, espesor ~0.55 mm)
    te_fin_6 = tm.copy(M_wl)
    bop(te_fin_6, semi(pt_cut(0.0, 250.0, T_PIN_6), (-n45[0], -n45[1], 0.0)), DIFF, "tef_lo")
    bop(te_fin_6, semi(pt_cut(0.0, 250.0, T_RAMP_6 + 0.35), n45), DIFF, "tef_hi")
    bop(te_fin_6, box(-650.0, -550.0, 180.0, 320.0, 180.0, 202.0), INTER, "tef_z")
    # Retranquear 0.22 mm por cada cara (+d45/-d45) para dejar lamina fina (~0.55 mm) centrada en el TE
    te_fin_thin = tm.copy(te_fin_6)
    bop(te_fin_thin, mv(tm.copy(te_fin_6),  0.22*K45,  0.22*K45, 0.0), INTER, "tef_t1")
    bop(te_fin_thin, mv(tm.copy(te_fin_6), -0.22*K45, -0.22*K45, 0.0), INTER, "tef_t2")
    # Suavizar el escalon de la lengueta a la piel completa en t = 0.00 -> +0.30 (45 deg):
    bop(a06_macizo, te_fin_thin, UNION, "a06_union_tefin")
    bop(a06_macizo, b_macho_6, UNION, "a06_union_m6")

    # 3c. Tallar la CAVIDAD HEMBRA REAL ABIERTA en la cima a 45 deg de A06 (X = -565.40 -> -561.60)!
    #     CLAVE ANTI-VOLADIZO (0 puente en L146!): recortar la cavidad con el plano inclinado en cama A06:
    #     Y_bed <= Y0 + K_SLOPE*(Z_bed - Z0) con K_SLOPE=1.65 (avance +0.33 mm/capa < 0.42 mm pared -> 0 puente!).
    #     En coordenadas mundo: (-d45 - K*n45)·(p - p0) <= 0 -> normal de descarte = (-d45 - K*n45) = (-K45*(1+K), K45*(K-1), 0)!
    x_cav_fl = X0_WL - CAV6_DEPTH  # -565.40 mm
    pc_fl  = extract_x_section(M_wl, x_cav_fl,       CAV6_ZMIN, INSET_CAV6, INSET_CAV6)
    pc_mid = extract_x_section(M_wl, X0_WL - 1.90,   CAV6_ZMIN, INSET_CAV6, INSET_CAV6)
    pc_top = extract_x_section(M_wl, X0_WL - 0.02,   CAV6_ZMIN, INSET_CAV6, INSET_CAV6)
    cav_a06 = loft_x_sections('TEMP_PLANB_CAV6', [
        [(x_cav_fl, pc_fl), (X0_WL - 1.90, pc_mid), (X0_WL - 0.02, pc_top)],
        [(X0_WL - 0.02, pc_top), (X0_WL + 1.20, pc_top)],
    ])
    # Punto p0 donde la boca interior (X=-561.60, Y=227.01) rompe la piel extrados:
    K_SLOPE = 2.00
    p0_cav = (X0_WL, 227.01, 250.0)
    # Normal que apunta hacia la zona a DESCARTAR (Y_bed > Y0 + K*(Z_bed - Z0)):
    n_cav_cut = (-K45*(1.0 + K_SLOPE), K45*(K_SLOPE - 1.0), 0.0)
    bop(cav_a06, semi(p0_cav, n_cav_cut), DIFF, "cav6_sloped_floor")
    a06_shell = tm.copy(a06_macizo)
    bop(a06_shell, tm.copy(cav_a06), DIFF, "a06_carve_female")

    # 3d. Taladro C02 (perno bisagra elevon): entra desde X=-561.60 hacia abajo a 45 deg en cama de A06!
    p_cyl_top = pt_on_cyl_axis(X0_WL - c02_zb_cyl - 0.5)
    p_cyl_bot = pt_on_cyl_axis(X0_WL + 1.5)
    c02_cyl = tm.createCylinderOrCone(P(*p_cyl_bot), r_c/10.0, P(*p_cyl_top), r_c/10.0)
    bop(c02_cyl, box(X0_WL - c02_zb_cyl, X0_WL + 2.0, 210.0, 235.0, 215.0, 240.0), INTER, "c02_cyl_clip")
    # Remate inferior en plano 45 deg de cama A06 (sin techo horizontal en L142!)
    c02_bore = tm.copy(c02_cyl)
    bop(c02_bore, semi(pt_on_cyl_axis(X0_WL - c02_zb_cyl + 0.5), (-K45, K45, 0.0)), DIFF, "c02_bot_45")
    bop(a06_shell, tm.copy(c02_bore), DIFF, "a06_diff_c02")

    # 3e. Llevar A06 a SU CAMA INVERTIDA (+Z_bed = +n45 = (+K45,-K45,0), Z=0 en t=-3.00!) para cortar las 9 costillas!
    m_to_bed6 = mat_align_z((K45, -K45, 0.0), (0.0, 0.0, 1.0))
    # Verificar sentido de +Y_bed (hacia extrados o intrados)
    # ez = (+K45, -K45, 0), ex_hint = (0,0,1) -> ey = ez x (0,0,1) = (-K45, -K45, 0) = -d45 (hacia INTRADOS!)
    # ex = ey x ez = (0, 0, +1) -> +X_bed = +Z_world (hacia LE!), +Y_bed = -d45 (hacia INTRADOS!), -Y_bed = +d45 (EXTRADO LISO!)
    a06_bed = tm.copy(a06_shell)
    tm.transform(a06_bed, m_to_bed6)
    bb6 = a06_bed.boundingBox
    cx6 = (bb6.minPoint.x + bb6.maxPoint.x) / 2.0
    cy6 = (bb6.minPoint.y + bb6.maxPoint.y) / 2.0
    z0_6 = bb6.minPoint.z
    m_comp6 = m_to_bed6.copy()
    arr6 = list(m_comp6.asArray())
    arr6[3] -= cx6; arr6[7] -= cy6; arr6[11] -= z0_6
    m_comp6.setWithArray(arr6)
    m_inv6 = m_comp6.copy(); m_inv6.invert()

    a06_bed = tm.copy(a06_shell)
    tm.transform(a06_bed, m_comp6)
    H6 = a06_bed.boundingBox.maxPoint.z * 10.0

    # Transformar tambien a06_macizo (sin cavidad) y el plano de retirada X = x_cav_fl - 0.70 a cama de A06
    a06_mac_bed = tm.copy(a06_macizo)
    tm.transform(a06_mac_bed, m_comp6)
    def world_to_bed6(pt_w):
        q = P(*pt_w); q.transformBy(m_comp6)
        return (q.x*10.0, q.y*10.0, q.z*10.0)
    def vec_to_bed6(v_w):
        v = V(*v_w); v.transformBy(m_to_bed6)
        return (v.x, v.y, v.z)

    p_ret_cav = world_to_bed6((x_cav_fl - 0.70, 220.0, 250.0))  # plano X = -566.50 (0.70 mm bajo fondo cavidad)
    n_x_bed6  = vec_to_bed6((1.0, 0.0, 0.0))                     # normal hacia +X (hacia la cavidad hembra!)
    p_x0_bed6 = world_to_bed6((X0_WL - 0.25, 220.0, 250.0))      # proteger cara superior X=-561.60 en zona trasera

    print(f"   A06 en cama invertida: H6={H6:.2f} mm -> cortando 9 costillas piel a piel desde Z=0...")
    # Posiciones Z_world -> X_bed: X_bed = Z_world - cx6*10
    def make_rib_a06_inv(zw_r, stop_before_cav=True):
        xr = zw_r - cx6 * 10.0
        band = tm.copy(a06_mac_bed)
        bop(band, box(xr - 1.2, xr + 1.2, -40.0, 40.0, -0.5, H6 + 0.5), INTER, f"b6_{zw_r}")
        if band.volume < 1e-6: return None
        # Pad bajo la cama (Z <= 0) para proteger +Z sin comer el arranque en Z=0
        bpad = mv(tm.copy(band), 0.0, 0.0, -1.5)
        bop(bpad, box(xr - 1.5, xr + 1.5, -40.0, 40.0, -2.0, 0.05), INTER, f"bp6_{zw_r}")
        bext = tm.copy(band)
        if bpad.volume > 1e-6: bop(bext, bpad, UNION, f"be6_{zw_r}")
        core = tm.copy(bext)
        # +Y_bed es INTRADOS (donde abrimos las costillas!), -Y_bed es EXTRADOS (cara exterior LISA protegida!)
        shifts = [
            ( 0.0,      LIG,       0.0),     # protege -Y_bed (extrados LISO!)
            ( 0.0,      0.0,      -LIG),     # protege +Z_bed (cima!)
            ( 0.0,      K45*LIG,  -K45*LIG), # protege cara inclinada a 45 deg arriba!
            ( LIG,      0.0,       0.0),     # protege TE (-X_bed)
            (-LIG,      0.0,       0.0),     # protege LE (+X_bed)
        ]
        for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
            bop(core, mv(tm.copy(bext), dx, dy + (0.005*idx_s if dy == 0 else 0.0), dz), INTER, f"c6_{zw_r}_{idx_s}")
            if core.volume < 1e-6: return None
        bop(core, box(xr - RAJA/2.0, xr + RAJA/2.0, -40.0, 40.0, -0.2, H6), INTER, f"s6_{zw_r}")
        if stop_before_cav:
            # Retirada limpia a 45 deg en X = -566.50 (0.70 mm debajo del fondo de la cavidad hembra!)
            bop(core, semi(p_ret_cav, n_x_bed6), DIFF, f"ret6_{zw_r}")
        if core.volume < 1e-6: return None
        rib = tm.copy(core)
        for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
            bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"o6_{zw_r}_{dy_o}")
        if stop_before_cav:
            bop(rib, semi(p_ret_cav, n_x_bed6), DIFF, f"ret6b_{zw_r}")
        return rib

    # 9 costillas en A06 (TODAS <= 311 mm para arrancar en cama Z_bed=0 sin inicios en el aire!):
    # - Traseras (detras de cavidad Z < 230.65): 211.0 y zw_c02 (retirada a 45 deg antes de que C02 abra en X=-561.60!)
    # - Delanteras (bajo cavidad Z >= 238): 238, 251, 264, 277, 290, 301, 311
    a06_cost_bed = tm.copy(a06_bed)
    for zw_r, stop_cav in ((211.0, False), (zw_c02, True),
                           (238.0, True), (251.0, True), (264.0, True), (277.0, True),
                           (290.0, True), (301.0, True), (311.0, True)):
        sl = make_rib_a06_inv(zw_r, stop_before_cav=stop_cav)
        if sl and sl.volume > 1e-6:
            bop(a06_cost_bed, sl, DIFF, f"r6_{zw_r}")
            sbb = sl.boundingBox
            print(f"   Costilla A06 Z_w={zw_r:5.1f} (stop_cav={str(stop_cav):5s}) OK (Z_bed=[{sbb.minPoint.z*10:.1f}..{sbb.maxPoint.z*10:.1f} mm])")

    # Conectar el taladro C02 al intrados (+Y_bed) hasta justo 0.12 mm antes de que C02 abra en X=-561.60:
    # asi la capa previa L163 imprime el aro completo de C02 justo debajo de la abertura L164 -> 0 salto 2.5mm!
    c02_bed = tm.copy(c02_bore)
    tm.transform(c02_bed, m_comp6)
    z_c02_lo = c02_bed.boundingBox.minPoint.z * 10.0
    p_c02_open = world_to_bed6((X0_WL, c02_bot[1] + r_c, c02_bot[2]))
    z_c02_open = p_c02_open[2]
    c02_slit = tm.copy(c02_bed)
    for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
        bop(c02_slit, mv(tm.copy(c02_bed), 0.0, dy_o, 0.0), UNION, f"c02s_{dy_o}")
    xr_c02 = zw_c02 - cx6 * 10.0
    bop(c02_slit, box(xr_c02 - RAJA/2.0, xr_c02 + RAJA/2.0, -40.0, 40.0, z_c02_lo - 0.5, z_c02_open - 0.12), INTER, "c02_slit_w")
    bop(a06_cost_bed, c02_slit, DIFF, "a06_diff_c02_slit")

    a06_der = tm.copy(a06_cost_bed)
    tm.transform(a06_der, m_inv6)
    print(f"   A06 DER listo: lumps={a06_der.lumps.count}, vol={a06_der.volume:.3f} cm3")
    assert a06_der.lumps.count == 1

    # =========================================================================
    # 4. CONSTRUIR A07 DER (PLAN B — 100% ENTERO HASTA TE EN CAMA t=0 + 9 COSTILLAS A 45 DEG!)
    # =========================================================================
    print("4. Construyendo A07 DER (hembra abierta 100% entera en cama t=0 + 9 costillas a 45 deg)...")
    a07_macizo = tm.copy(M_full)
    # Quitar UNICAMENTE t > 0.00 (plano de cama t=0.00 mm — 0 recorte TE -> 0 voladizo en L15!)
    bop(a07_macizo, semi(pt_cut(0.0, 250.0, 0.00), n45), DIFF, "a07_t0")

    # Llevar A07 a cama (Z_bed=0 en t=0.00, +Z_bed = -n45 = (-K45, +K45, 0), det=+1)
    m_to_bed7 = mat_align_z((-K45, K45, 0.0), (0.0, 0.0, 1.0))
    # ez = (-K45, +K45, 0), ex_hint = (0,0,1) -> ey = ez x (0,0,1) = (+K45, +K45, 0) = +d45 (hacia INTRADOS interior de A07!)
    # ex = ey x ez = (0, 0, +1) -> +X_bed = +Z_world (hacia LE!), +Y_bed = +d45 (INTRADOS donde abrimos costillas!)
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
    print(f"   A07 en cama (hembra abierta Z=0..{Z_RIB_A07:.1f} mm): H7={H7:.2f} mm -> cortando 9 costillas a 45 deg...")

    # Para que las 9 costillas entren limpiamente en rampa a 45 deg desde el intrados (+Y_bed) sobre Z_bed = Z_RIB_A07:
    # Encontrar Y_max local (piel de intrados) en cada costilla xr y cortar la zona bajo el plano a 45 deg:
    # (Z_bed - Z_RIB_A07) + (Y_bed - y_in) >= 0  ->  normal (0, +K45, +K45) pasando por (xr, y_in, Z_RIB_A07)!
    # En Y_bed = y_in (intrados): arranca en Z_bed = Z_RIB_A07 (3.60 mm).
    # Al avanzar hacia -Y_bed (extrados): Z_start = Z_RIB_A07 + (y_in - Y_bed) -> sube a 45 deg exactos (0.20 mm/capa)!
    def make_rib_a07_45(xr):
        band = tm.copy(a07_bed)
        bop(band, box(xr - 1.2, xr + 1.2, -35.0, 35.0, -0.5, H7 + 0.5), INTER, f"b7_{xr}")
        if band.volume < 1e-6: return None
        # Medir Y_max (piel de intrados) justo en Z_bed = Z_RIB_A07
        sc_z = tm.planeIntersection(band, adsk.core.Plane.create(P(xr, 0.0, Z_RIB_A07), V(0, 0, 1)))
        if sc_z.wires.count == 0: return None
        y_in = sc_z.boundingBox.maxPoint.y * 10.0

        core = tm.copy(band)
        shifts = [
            ( 0.0,      LIG,       0.0),     # protege -Y_bed (cara exterior visible LISA!)
            ( 0.0,      0.0,      -LIG),     # protege +Z_bed (punta superior!)
            ( 0.0,      K45*LIG,  -K45*LIG), # protege cara inclinada (-Y, +Z)
            ( LIG,      0.0,       0.0),     # protege TE (-X)
            (-LIG,      0.0,       0.0),     # protege LE (+X)
            (-K45*LIG,  0.0,      -K45*LIG), # protege LE en flecha
        ]
        for idx_s, (dx, dy, dz) in enumerate(shifts, 1):
            bop(core, mv(tm.copy(band), dx, dy + (0.005*idx_s if dy == 0 else 0.0), dz), INTER, f"c7_{xr}_{idx_s}")
            if core.volume < 1e-6: return None
        # Cortar zona bajo Z_RIB_A07 + rampa 45 deg desde fuera de la piel intrados (y_in+0.55) -> arranque suave 0.20mm/capa!
        bop(core, semi((xr, y_in + 0.55, Z_RIB_A07), (0.0, -K45, -K45)), DIFF, f"ramp7_{xr}")
        bop(core, box(xr - RAJA/2.0, xr + RAJA/2.0, -35.0, 35.0, Z_RIB_A07, H7), INTER, f"s7_{xr}")
        if core.volume < 1e-6: return None
        rib = tm.copy(core)
        for dy_o in (0.4, 0.9, 1.8, 3.6, 6.5):
            bop(rib, mv(tm.copy(core), 0.0, dy_o, 0.0), UNION, f"o7_{xr}_{dy_o}")
        # Recortar la apertura por debajo de Z_RIB_A07 para garantizar boca hembra 100% lisa!
        bop(rib, box(xr - RAJA/2.0 - 0.1, xr + RAJA/2.0 + 0.1, -35.0, 35.0, Z_RIB_A07, H7), INTER, f"s7b_{xr}")
        return rib

    RIBS_X7 = (-50.0, -37.0, -24.0, -11.0, 2.0, 15.0, 28.0, 41.0, 54.0)
    a07_cost_bed = tm.copy(a07_bed)
    for xr in RIBS_X7:
        sl = make_rib_a07_45(xr)
        if sl and sl.volume > 1e-6:
            bop(a07_cost_bed, sl, DIFF, f"r7_{xr}")
            sbb = sl.boundingBox
            print(f"   Costilla A07 X={xr:+5.1f} OK (Z_bed=[{sbb.minPoint.z*10:.1f}..{sbb.maxPoint.z*10:.1f} mm])")

    a07_der = tm.copy(a07_cost_bed)
    tm.transform(a07_der, m_inv7)
    print(f"   A07 DER listo: lumps={a07_der.lumps.count}, vol={a07_der.volume:.3f} cm3")
    assert a07_der.lumps.count == 1

    # =========================================================================
    # 5. AUDITORIA COMPLETA DE ENCAJES Y COLISIONES EN FUSION 360
    # =========================================================================
    print("5. Auditando colisiones e integridad en Fusion 360 (Plan B)...")
    # 5a. A02 vs A06 (colision debe ser 0.000000 cm3!)
    col_26 = tm.copy(a02_der)
    bop(col_26, tm.copy(a06_der), INTER, "col_a02_a06")
    print(f"   Colision A02 vs A06 (debe ser 0):             {col_26.volume:.6f} cm3")
    assert col_26.volume < 1e-4, f"Colision A02 vs A06: {col_26.volume}"

    # 5b. Volumen del macho de A02 dentro de la cavidad de A06 (X < -561.60)
    m2_in = tm.copy(a02_der)
    bop(m2_in, box(-570.0, X0_WL - 0.02, 190.0, 250.0, 200.0, 360.0), INTER, "m2_in_a06")
    print(f"   Volumen macho A02 dentro de cavidad A06:      {m2_in.volume:.4f} cm3")
    assert m2_in.volume > 1.0

    # 5c. A02 vs A05 (elevon) -> 0 colision
    col_25 = tm.copy(a02_der)
    bop(col_25, tm.copy(b_a05_der), INTER, "col_a02_a05")
    print(f"   Colision A02 vs A05 elevon (debe ser 0):      {col_25.volume:.6f} cm3")
    assert col_25.volume < 1e-5

    # 5d. Obstruccion taladro C02 en A06 -> 0
    c02_chk = tm.copy(c02_bore)
    bop(c02_chk, tm.copy(a06_der), INTER, "chk_c02")
    print(f"   Obstruccion taladro C02 en A06 (debe ser 0):  {c02_chk.volume:.6f} cm3")
    assert c02_chk.volume < 1e-5

    # 5e. Macho A06 dentro de A07 (t < -0.02, Z >= 202.0): 0 fuera de M_full y 0 rozando pared 0.48mm de A07!
    m6_in = tm.copy(a06_der)
    bop(m6_in, semi(pt_cut(0.0, 250.0, -0.02), n45), DIFF, "m6_only")
    bop(m6_in, box(-650, -550, 180, 320, 202.0, 340), INTER, "m6_z_macho")
    print(f"   Volumen macho A06 dentro de A07 (Z>=202):     {m6_in.volume:.4f} cm3")
    fuera6 = tm.copy(m6_in)
    bop(fuera6, tm.copy(M_full), DIFF, "m6_vs_mfull")
    print(f"   Macho A06 fuera de piel M_full (debe ser 0):  {fuera6.volume:.6f} cm3")
    assert fuera6.volume < 0.002

    mwl_loc = tm.copy(M_wl)
    bop(mwl_loc, semi(pt_cut(0.0, 250.0, -4.5), (-n45[0], -n45[1], 0.0)), DIFF, "mwl_loc_lo")
    bop(mwl_loc, semi(pt_cut(0.0, 250.0,  1.5), n45), DIFF, "mwl_loc_hi")
    mwl_in48 = tm.copy(mwl_loc)
    for dx, dy, dz in ((0.48*K45, 0.48*K45, 0), (-0.48*K45, -0.48*K45, 0), (0, 0, 0.48), (0, 0, -0.48)):
        bop(mwl_in48, mv(tm.copy(mwl_loc), dx, dy, dz), INTER, "mwl_in48")
    roza48 = tm.copy(m6_in)
    bop(roza48, semi(pt_cut(0.0, 250.0, -0.15), n45), DIFF, "m6_roza48_t")
    bop(roza48, mwl_in48, DIFF, "m6_roza48")
    print(f"   Macho A06 rozando pared 0.48mm de A07:        {roza48.volume:.6f} cm3")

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

    replace_comp(occ_a02, [('A02 Ala tramo punta DER (macho superior 4mm, sin AP03)', a02_der),
                           ('A02 Ala tramo punta IZQ (macho superior 4mm, sin AP03)', a02_izq)])
    replace_comp(occ_a06, [('A06 Winglet mitad raiz DER (Plan B: macho cama + hembra 45 deg abierta)', a06_der),
                           ('A06 Winglet mitad raiz IZQ (Plan B: macho cama + hembra 45 deg abierta)', a06_izq)])
    replace_comp(occ_a07, [('A07 Winglet mitad punta DER (Plan B: hembra abierta cama + 9 costillas 45 deg)', a07_der),
                           ('A07 Winglet mitad punta IZQ (Plan B: hembra abierta cama + 9 costillas 45 deg)', a07_izq)])

    # Eliminar componente obsoleto AP03 de 02B en Fusion 360
    for occ_ap in occ_ap03_list:
        occ_ap.deleteMe()
        print("   Componente AP03 (pletinas PLA winglet) eliminado de 02B en Fusion 360.")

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
            if o.component.name == 'TEMP_PLANB_EXP': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_PLANB_EXP'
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

    export_stl(a02_izq, mat_x_to_z_pos(), "A02. Ala tramo punta izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a02_der, mat_x_to_z_neg(), "A02. Ala tramo punta izq y der (2x LW-PLA costillado) - DER.stl")
    # A06 INVERTIDO sobre plano t=0 (+Z_bed = +n45 en DER, espejo en IZQ!)
    export_stl(a06_izq, mat_align_z((-K45, -K45, 0.0)), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a06_der, mat_align_z(( K45, -K45, 0.0)), "A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - DER.stl")
    # A07 sobre plano t=0 (+Z_bed = -n45 en DER, espejo en IZQ!)
    export_stl(a07_izq, mat_align_z(( K45,  K45, 0.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(a07_der, mat_align_z((-K45,  K45, 0.0)), "A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - DER.stl")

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

    # 1. Conjunto ensamblado A02 + A06 + A07 (ambas uniones a ras!)
    cam.target = P(-575.0, 245.0, 260.0)
    cam.eye    = P(-420.0, 320.0, 120.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 22.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "planb_conjunto_a02_a06_a07_3d.png"), 1200, 900)

    # 2. Vista de A06 aislado mostrando la CAVIDAD HEMBRA REAL ABIERTA en X=-561.60 + C02!
    occ_a02.isLightBulbOn = False; occ_a07.isLightBulbOn = False
    cam.target = P(-575.0, 224.0, 265.0)
    cam.eye    = P(-470.0, 255.0, 220.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 14.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "planb_a06_hembra_abierta_3d.png"), 1200, 900)

    # 3. Vista de A02 aislado mostrando el MACHO SUPERIOR 4mm (sin cajeras AP03!)
    occ_a06.isLightBulbOn = False; occ_a02.isLightBulbOn = True
    cam.target = P(-555.0, 220.0, 285.0)
    cam.eye    = P(-645.0, 265.0, 240.0)
    cam.upVector = V(0, 1, 0)
    cam.viewExtents = 13.0
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(os.path.join(ART, "planb_a02_macho_top_3d.png"), 1200, 900)

    for o, st in vis: o.isLightBulbOn = st
    vp.fit(); vp.refresh()
    print("PLAN B COMPLETADO CON EXITO (A02 + A06 + A07, 0 AP03).")
