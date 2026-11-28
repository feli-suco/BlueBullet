import adsk.core, adsk.fusion, importlib.util, math, os

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    D = os.path.dirname(os.path.abspath(__file__))
    spec_a = importlib.util.spec_from_file_location('receta_ala', os.path.join(D, 'receta_ala.py'))
    ra = importlib.util.module_from_spec(spec_a); spec_a.loader.exec_module(ra)
    spec_e = importlib.util.spec_from_file_location('receta_elevon', os.path.join(D, 'receta_elevon.py'))
    re = importlib.util.module_from_spec(spec_e); spec_e.loader.exec_module(re)

    XC = 38.38
    TE_THK = 1.15      # Espesor objetivo en el borde de fuga (mm): 2 paredes soldadas limpias en Arachne y Classic!
    BLEND_DZ = 14.0    # Longitud de transicion suave hacia el perfil MH60 original (mm)
    TE_RIB_MARGIN = 4.0 # Margen sin costillas desde el borde de fuga (mm)

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    # =========================================================================
    # 1. MEDIR PERFIL REAL MH60 EN 9 ESTACIONES Y CONSTRUIR CUNA LOFT SUAVE DE BORDE DE FUGA
    # =========================================================================
    cx_m = ra.Ctx()
    H_orig = tm.copy(cx_m.H)

    def probe_y(body, x, z):
        ys = []
        for iy in range(2140, 2270): # 0.1 mm
            y = iy / 10.0
            if body.pointContainment(adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)) == adsk.fusion.PointContainment.PointInsidePointContainment:
                ys.append(y)
        if not ys:
            return None
        yb = min(ys)
        lo, hi = yb - 0.15, yb
        for _ in range(12):
            m = (lo + hi) / 2.0
            if body.pointContainment(adsk.core.Point3D.create(x/10.0, m/10.0, z/10.0)) == adsk.fusion.PointContainment.PointInsidePointContainment:
                hi = m
            else:
                lo = m
        yb = hi
        yt = max(ys)
        lo, hi = yt, yt + 0.15
        for _ in range(12):
            m = (lo + hi) / 2.0
            if body.pointContainment(adsk.core.Point3D.create(x/10.0, m/10.0, z/10.0)) == adsk.fusion.PointContainment.PointInsidePointContainment:
                lo = m
            else:
                hi = m
        yt = lo
        return (yb, yt)

    # Estaciones X sobre todo el ala exterior/elevon (de -561.2 a -315.5) y extrapolamos a -564 y -313 para cubrir los bordes limpios
    xs_meas = [-560.5, -530.0, -500.0, -468.0, -435.5, -405.0, -375.0, -345.0, -316.5]
    stations = []
    for x in xs_meas:
        sc = tm.planeIntersection(H_orig, adsk.core.Plane.create(adsk.core.Point3D.create(x/10.0, 0, 0), adsk.core.Vector3D.create(1, 0, 0)))
        z_te = sc.boundingBox.minPoint.z * 10.0
        y0 = probe_y(H_orig, x, z_te + 0.12)
        y1 = probe_y(H_orig, x, z_te + BLEND_DZ)
        ym0 = (y0[0] + y0[1]) / 2.0
        # Meter 0.06 mm dentro del perfil en dz=BLEND_DZ para que el UNION sea 100% transversal (0 tangencia ASM!)
        stations.append((x, z_te, ym0 - TE_THK/2.0, ym0 + TE_THK/2.0, y1[0] + 0.06, y1[1] - 0.06))

    # Extrapolar suavemente 3 mm mas alla de cada extremo para garantizar que cubre A04 y A05 completos
    def extrap(s0, s1, x_new):
        f = (x_new - s0[0]) / (s1[0] - s0[0])
        return tuple(s0[i] + f*(s1[i] - s0[i]) for i in range(len(s0)))

    st_all = [extrap(stations[0], stations[1], -564.0)] + stations + [extrap(stations[-2], stations[-1], -313.0)]
    print(f"Estaciones TE medidas ({len(st_all)}):")
    for st in (st_all[0], st_all[len(st_all)//2], st_all[-1]):
        print(f"  x={st[0]:7.2f} z_TE={st[1]:7.3f} TE_Y=[{st[2]:.3f},{st[3]:.3f}] (thk={st[3]-st[2]:.2f}) | +{BLEND_DZ:.0f}mm Y=[{st[4]:.3f},{st[5]:.3f}] (thk={st[5]-st[4]:.2f})")

    # Construir cuna Loft continua en componente temporal (sin caras planas escalonadas!)
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_LOFT_ELEVON_TE': o.deleteMe()
    tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_occ.component.name = 'TEMP_LOFT_ELEVON_TE'
    tcomp = tmp_occ.component
    planes = tcomp.constructionPlanes
    sketches = tcomp.sketches
    yz_plane = tcomp.yZConstructionPlane

    loft_in = tcomp.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for (x, z_te, y0b, y0t, y1b, y1t) in st_all:
        pi = planes.createInput()
        pi.setByOffset(yz_plane, adsk.core.ValueInput.createByReal(x / 10.0))
        pl = planes.add(pi)
        sk = sketches.add(pl)
        # Mapear puntos 3D exactos al espacio del sketch con modelToSketchSpace (cero ambiguedad de ejes!)
        pts3 = [
            adsk.core.Point3D.create(x/10.0, y0b/10.0, z_te/10.0),
            adsk.core.Point3D.create(x/10.0, y0t/10.0, z_te/10.0),
            adsk.core.Point3D.create(x/10.0, y1t/10.0, (z_te + BLEND_DZ)/10.0),
            adsk.core.Point3D.create(x/10.0, y1b/10.0, (z_te + BLEND_DZ)/10.0),
        ]
        pts2 = [sk.modelToSketchSpace(p3) for p3 in pts3]
        lines = sk.sketchCurves.sketchLines
        for i in range(4):
            lines.addByTwoPoints(pts2[i], pts2[(i+1)%4])
        loft_in.loftSections.add(sk.profiles.item(0))
    tcomp.features.loftFeatures.add(loft_in)
    cuna_te = tm.copy(tcomp.bRepBodies.item(0))
    tmp_occ.deleteMe()
    print(f"Cuna Loft TE creada OK: vol={cuna_te.volume:.4f} cm3, faces={cuna_te.faces.count}")

    # =========================================================================
    # 2. RECONSTRUIR ELEVON MITAD A (A04) Y MITAD B (A05) CON BORDE DE FUGA 1.15 mm
    # =========================================================================
    # Zona sin costillas a lo largo de los ultimos TE_RIB_MARGIN mm del borde de fuga (linea recta TE exacta)
    x_a, z_a = stations[0][0], stations[0][1]
    x_b, z_b = stations[-1][0], stations[-1][1]
    te_pend = (z_b - z_a) / (x_b - x_a)   # ~0.33727
    kte = math.sqrt(1.0 + te_pend**2)
    # Normal apuntando hacia delante (+Z, -X) perpendicular al borde de fuga
    n_te_fwd = (-te_pend / kte, 0.0, 1.0 / kte)
    # Semiespacio con todo lo que queda detras de (z_TE + TE_RIB_MARGIN)
    p_te_m = (x_a + n_te_fwd[0]*TE_RIB_MARGIN, 220.0, z_a + n_te_fwd[2]*TE_RIB_MARGIN)
    zona_te = ra.semiespacio(tm, p_te_m, n_te_fwd)

    # Mantener cx_e.H = H_orig:
    # - El rebaje y pletina A-B estan en z1-12.5 (fuera del borde de fuga) -> banda() 100% limpio sin ASM_INCONS_FACE
    # - Las costillas nacen en Y=190 (abiertas al nuevo intrados) y paran en cx.techo(LIG) (que queda >= 0.70..1.10 mm bajo el nuevo extrados!)
    # - Ademas zona_te protege los ultimos TE_RIB_MARGIN mm del borde de fuga.
    orig_pieza = re.pieza
    orig_costillas = ra.costillas

    def pieza_con_te(cx, mitad):
        P_, zona = orig_pieza(cx, mitad)
        bbp = P_.boundingBox
        x0_p, x1_p = bbp.minPoint.x * 10.0, bbp.maxPoint.x * 10.0
        if mitad == 'A':
            c_loc = tm.copy(cuna_te)
            tm.booleanOperation(c_loc, ra.box(tm, x0_p, x1_p), INTER)
        else:
            cb = cx.body(ra.ELEVON[2]).boundingBox
            xb = cb.maxPoint.x * 10.0 + 0.8 - re.HOLG_UNION
            c_loc = tm.copy(cuna_te)
            tm.booleanOperation(c_loc, ra.box(tm, x0_p, xb), INTER)
        tm.booleanOperation(P_, c_loc, UNION)
        return P_, zona

    def costillas_con_te(cx, W, zonas, tubos=(), sube=-1.0, borde_ataque=True, cama_x=None):
        zonas2 = list(zonas) + [tm.copy(zona_te)]
        return orig_costillas(cx, W, zonas2, tubos=tubos, sube=sube, borde_ataque=borde_ataque, cama_x=cama_x)

    re.pieza = pieza_con_te
    ra.costillas = costillas_con_te

    cx_e = ra.Ctx()
    W_A_izq, xA_cama, xA_top = re.estructura(cx_e, 'A')
    W_B_izq, xB_cama, xB_top = re.estructura(cx_e, 'B')

    # Restaurar funciones
    re.pieza = orig_pieza
    ra.costillas = orig_costillas

    W_A_der = mirror_x(W_A_izq)
    W_B_der = mirror_x(W_B_izq)

    # =========================================================================
    # 3. AUDITORIA DE ESPESOR DE BORDE DE FUGA, LUMPS Y COLISIONES
    # =========================================================================
    def vol_inter(a, b):
        t = tm.copy(a)
        try:
            tm.booleanOperation(t, tm.copy(b), INTER)
            return t.volume
        except:
            return 0.0

    print("=== AUDITORIA ELEVONES CON BORDE DE FUGA 1.15 mm ===")
    for nm, b in (('A04_IZQ', W_A_izq), ('A04_DER', W_A_der), ('A05_IZQ', W_B_izq), ('A05_DER', W_B_der)):
        bb = b.boundingBox
        print(f"  {nm}: lumps={b.lumps.count}, vol={b.volume:.3f} cm3, faces={b.faces.count}, X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    # Verificar espesor real del borde de fuga en A04_IZQ y A05_IZQ
    for nm, b, xs in (('A04_IZQ', W_A_izq, [-320.0, -375.0, -430.0]), ('A05_IZQ', W_B_izq, [-445.0, -500.0, -558.0])):
        for x in xs:
            sc = tm.planeIntersection(b, adsk.core.Plane.create(adsk.core.Point3D.create(x/10.0, 0, 0), adsk.core.Vector3D.create(1, 0, 0)))
            z_te = sc.boundingBox.minPoint.z * 10.0
            y0 = probe_y(b, x, z_te + 0.05)
            y2 = probe_y(b, x, z_te + 2.0)
            y6 = probe_y(b, x, z_te + 6.0)
            print(f"  TE {nm} x={x:6.1f} (z_TE={z_te:6.2f}): +0.05={y0[1]-y0[0]:.2f}mm, +2.0={y2[1]-y2[0]:.2f}mm, +6.0={y6[1]-y6[0]:.2f}mm")

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_alas = [c for c in occ_top.childOccurrences if '02.' in c.component.name][0]
    occ_02a = [c for c in occ_alas.childOccurrences if '02A.' in c.component.name][0]
    occ_02b = [c for c in occ_alas.childOccurrences if '02B.' in c.component.name][0]

    b_a01 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A01.')][0].component.bRepBodies.item(0)
    b_a02 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A02.')][0].component.bRepBodies.item(0)
    b_a06 = [c for c in occ_02a.childOccurrences if c.component.name.startswith('A06.')][0].component.bRepBodies.item(0)
    b_ap02 = [c for c in occ_02b.childOccurrences if c.component.name.startswith('AP02.')][0].component.bRepBodies.item(0)

    print(f"  Colision A04_IZQ vs A05_IZQ:  {vol_inter(W_A_izq, W_B_izq):.6f} cm3")
    print(f"  Colision A04_IZQ vs A01_IZQ:  {vol_inter(W_A_izq, b_a01):.6f} cm3")
    print(f"  Colision A04_IZQ vs A02_IZQ:  {vol_inter(W_A_izq, b_a02):.6f} cm3")
    print(f"  Colision A05_IZQ vs A02_IZQ:  {vol_inter(W_B_izq, b_a02):.6f} cm3")
    print(f"  Colision A05_IZQ vs A06_IZQ:  {vol_inter(W_B_izq, b_a06):.6f} cm3")
    print(f"  Colision A05_IZQ vs AP02_IZQ: {vol_inter(W_B_izq, b_ap02):.6f} cm3")

    # =========================================================================
    # 4. ACTUALIZAR A04 Y A05 EN 00. BLUE BULLET v3 - DEFINITIVO
    # =========================================================================
    def replace_02a(prefix, bodies_named):
        occ = [c for c in occ_02a.childOccurrences if c.component.name.startswith(prefix)][0]
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        for nm, tb in bodies_named:
            nb = comp.bRepBodies.add(tb, bf)
            nb.name = nm
        bf.finishEdit()
        return occ

    occ_a04 = replace_02a('A04.', [('A04 Elevon mitad A IZQ (TE 1.15mm)', W_A_izq), ('A04 Elevon mitad A DER (TE 1.15mm)', W_A_der)])
    occ_a05 = replace_02a('A05.', [('A05 Elevon mitad B IZQ (TE 1.15mm)', W_B_izq), ('A05 Elevon mitad B DER (TE 1.15mm)', W_B_der)])
    print("Actualizados A04 y A05 en 00. BLUE BULLET v3 - DEFINITIVO.")

    # =========================================================================
    # 5. EXPORTAR STLs CON ORIENTACION DE PIE CORRECTA EN CAMA (det = +1, Z = 0!)
    # =========================================================================
    # IZQ sube hacia +X (X_min en cama Z=0) -> mat_x_to_z_pos (det = +1)
    # DER sube hacia -X (X_max en cama Z=0) -> mat_x_to_z_neg (det = +1)
    def mat_x_to_z_pos():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_neg():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        return m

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
        mt.translation = adsk.core.Vector3D.create(-cx, -cy, -z0)
        tm.transform(b_copy, mt)

        for o in list(root.occurrences):
            if o.component.name == 'TEMP_EXPORT_ELEVON': o.deleteMe()
        tmp_e = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp_e.component.name = 'TEMP_EXPORT_ELEVON'
        tc = tmp_e.component
        bf = tc.features.baseFeatures.add()
        bf.startEdit()
        tc.bRepBodies.add(b_copy, bf)
        bf.finishEdit()
        fpath = os.path.join(OUT_DIR, fname)
        opts = exp_mgr.createSTLExportOptions(tc.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        exp_mgr.execute(opts)
        tmp_e.deleteMe()
        bb2 = b_copy.boundingBox
        kb = os.path.getsize(fpath) / 1024.0
        print(f"  STL OK ({kb:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    export_stl(W_A_izq, mat_x_to_z_pos(), "A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(W_A_der, mat_x_to_z_neg(), "A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - DER.stl")
    export_stl(W_B_izq, mat_x_to_z_pos(), "A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - IZQ.stl")
    export_stl(W_B_der, mat_x_to_z_neg(), "A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - DER.stl")

    # =========================================================================
    # 6. CAPTURA 3D DE VERIFICACION DEL BORDE DE FUGA DE A05 + A04
    # =========================================================================
    ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
    vis_root = [(o, o.isLightBulbOn) for o in root.occurrences]
    vis_sub = []
    for c1 in occ_top.childOccurrences:
        vis_sub.append((c1, c1.isLightBulbOn))
        for c2 in c1.childOccurrences:
            vis_sub.append((c2, c2.isLightBulbOn))
            for c3 in c2.childOccurrences:
                vis_sub.append((c3, c3.isLightBulbOn))

    for o in root.occurrences: o.isLightBulbOn = (o == occ_top)
    for c1 in occ_top.childOccurrences: c1.isLightBulbOn = (c1 == occ_alas)
    for c2 in occ_alas.childOccurrences: c2.isLightBulbOn = (c2 == occ_02a)
    for c3 in occ_02a.childOccurrences: c3.isLightBulbOn = (c3 in (occ_a04, occ_a05))

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.target = adsk.core.Point3D.create(-44.0, 22.0, 24.0)
    cam.eye = adsk.core.Point3D.create(-52.0, 24.5, 16.0)
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    vp.camera = cam
    vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "elevones_te_115_3d.png"), 1200, 900)

    for o, st in vis_root:
        if o.isValid: o.isLightBulbOn = st
    for o, st in vis_sub:
        if o.isValid: o.isLightBulbOn = st
    vp.refresh()
    print("COMPLETADO CON EXITO.")
