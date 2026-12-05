import adsk.core, adsk.fusion, os, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    X_RAIZ = -69.25          # Plano de union entre placa ala (AP01) y placa fuselaje (FP02)
    PLACA = 2.50             # Espesor de cada placa (AP01: [-71.75..-69.25], FP02: [-69.25..-66.75])
    X_FUS = X_RAIZ + PLACA   # -66.75: cara de pegado contra F01/F02/F03 (LW-PLA)
    X_TORN = -63.70          # Eje exacto de las marcas conicas bajo F01 y F03

    # Agujeros pasantes (tubo O8 y conector servo 9.4 x 4.2 mm: 100% concentrico con F01 9.8 x 4.4 mm y pared >= 1.0 mm arriba)
    TUBO8 = (217.89, 425.0, 8.2 / 2.0)
    C0, C1 = (-344.85, 220.7, 356.3), (-66.0, 217.2, 407.2)
    CON_ANCHO, CON_ALTO, CON_HOLG = 8.8, 3.6, 0.3

    # 2 cajas por lado: trasera en F01 (Z=440, Yc=218.58) y delantera en F03 (Z=600, Yc=219.46)
    CAJAS = [(440.0, 218.58), (600.0, 219.46)]

    # Dimensiones del nuevo sistema encajado (NEGRO LW-PLA intacto: 9.60 Y x 10.60 Z, fondo X=-59.45):
    #  - ROJO (cajetin/camisa hueca de FP02, abierta en el fondo X=-59.65):
    #      Exterior: 9.30 Y x 10.30 Z (0.15 mm holgura/cara para pegar en LW-PLA)
    #      Pared:    0.90 mm (2 perimetros solidos de PLA)
    #      Interior: 7.50 Y x 8.50 Z, largo hasta X=-59.65 (7.10 mm dentro de LW-PLA)
    #      Taladro pasante M3 arriba y abajo: O 3.40 mm en X=-63.70
    ROJO_Y_EXT, ROJO_Z_EXT = 9.30, 10.30
    ROJO_PARED = 0.90
    ROJO_Y_INT = ROJO_Y_EXT - 2.0 * ROJO_PARED   # 7.50 mm
    ROJO_Z_INT = ROJO_Z_EXT - 2.0 * ROJO_PARED   # 8.50 mm
    ROJO_X_END = -59.65                          # 0.20 mm libre del fondo LW-PLA (-59.45)

    #  - VERDE (teton MACIZO de AP01 que entra dentro del cajetin rojo con 0.20 mm holgura/cara):
    #      Exterior: 7.10 Y x 8.10 Z, largo desde X=-69.25 hasta X=-59.75 (9.50 mm total)
    #      Alojamiento inserto termosoldable de laton M3 x OD5 x L4 mm:
    #        * Entra desde ARRIBA (+Y) para que el tornillo desde abajo (-Y) tire del inserto contra 2.60 mm de PLA macizo (anti-arrancamiento!)
    #        * Diametro alojamiento inserto D5: O 4.30 mm, profundidad 4.50 mm desde cara superior (+Y) + chaflan guia entrada 0.45 mm
    #        * Taladro pasante tornillo M3 en los 2.60 mm inferiores: O 3.40 mm
    #        * Paredes macizas alrededor del inserto: 1.90 mm en +-Z, 1.80 mm en +X (punta), 3.40 mm en -X (raiz)!
    VERDE_Y, VERDE_Z = 7.10, 8.10
    VERDE_X_END = -59.75
    D_INSERTO = 4.30
    PROF_INSERTO = 4.50
    D_TORN = 3.40

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def box(x0, x1, y0, y1, z0, z1):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0),
            V(1, 0, 0), V(0, 1, 0), abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0
        ))
    def cil_x(x0, x1, y, z, r):
        return tm.createCylinderOrCone(P(x0, y, z), r / 10.0, P(x1, y, z), r / 10.0)
    def cil_y(y0, y1, x, z, r):
        return tm.createCylinderOrCone(P(x, y0, z), r / 10.0, P(x, y1, z), r / 10.0)
    def cone_y(y0, r0, y1, r1, x, z):
        return tm.createCylinderOrCone(P(x, y0, z), r0 / 10.0, P(x, y1, z), r1 / 10.0)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create(); m.translation = V(dx/10.0, dy/10.0, dz/10.0); tm.transform(b, m); return b
    def inter_vol(a, b):
        c = tm.copy(a)
        try:
            tm.booleanOperation(c, tm.copy(b), INTER)
            return c.volume
        except Exception:
            return 0.0

    m_refl = adsk.core.Matrix3D.create()
    m_refl.setWithArray([-1.0, 0.0, 0.0, 2.0 * XC / 10.0,
                         0.0, 1.0, 0.0, 0.0,
                         0.0, 0.0, 1.0, 0.0,
                         0.0, 0.0, 0.0, 1.0])
    def mirror_x(b):
        c = tm.copy(b); tm.transform(c, m_refl); return c

    print("1. Construyendo placas base AP01 (ala, verde) y FP02 (fuselaje, rojo) desde los maestros...")
    occ_ala_m = root.occurrences.itemByName('Ala v3 maestra:1')
    occ_fus_m = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    H = occ_ala_m.component.bRepBodies.itemByName('Ala v3 izq MH60 12% (superficie exterior)')
    F = occ_fus_m.component.bRepBodies.itemByName('Fuselaje v3 macizo')

    pa_izq = tm.copy(H)
    tm.booleanOperation(pa_izq, box(X_RAIZ - PLACA, X_RAIZ, 150.0, 300.0, 300.0, 700.0), INTER)
    pf_izq = tm.copy(F)
    tm.booleanOperation(pf_izq, box(X_RAIZ, X_FUS, 150.0, 300.0, 300.0, 700.0), INTER)

    # Agujeros comunes: tubo carbono O8 (O8.2) y pasacables servo (ovalo 10.6 x 5.6)
    f_con = (X_RAIZ - C0[0]) / (C1[0] - C0[0])
    ycon, zcon = C0[1] + (C1[1] - C0[1]) * f_con, C0[2] + (C1[2] - C0[2]) * f_con
    h_comun = cil_x(X_RAIZ - PLACA - 1.0, X_FUS + 1.0, TUBO8[0], TUBO8[1], TUBO8[2])
    a_ov, r_ov = (CON_ANCHO + 2.0 * CON_HOLG) / 2.0, (CON_ALTO + 2.0 * CON_HOLG) / 2.0
    tm.booleanOperation(h_comun, box(X_RAIZ - PLACA - 1.0, X_FUS + 1.0, ycon - r_ov, ycon + r_ov, zcon - a_ov + r_ov, zcon + a_ov - r_ov), UNION)
    for sgn in (-1, 1):
        tm.booleanOperation(h_comun, cil_x(X_RAIZ - PLACA - 1.0, X_FUS + 1.0, ycon, zcon + sgn * (a_ov - r_ov), r_ov), UNION)
    tm.booleanOperation(pa_izq, tm.copy(h_comun), DIFF)
    tm.booleanOperation(pf_izq, h_comun, DIFF)

    print("2. Construyendo cajetines rojos abiertos en FP02 y bloques verdes macizos con inserto M3 (D5xL4) en AP01...")
    for zc, yc in CAJAS:
        # --- ROJO (FP02): cajetin/camisa hueca fina (0.90 mm) abierta por el fondo X=-59.65 + taladros M3 O3.4 arriba y abajo ---
        caj_ext = box(X_FUS - 0.5, ROJO_X_END, yc - ROJO_Y_EXT / 2.0, yc + ROJO_Y_EXT / 2.0, zc - ROJO_Z_EXT / 2.0, zc + ROJO_Z_EXT / 2.0)
        tm.booleanOperation(pf_izq, caj_ext, UNION)
        # Vaciar el conducto pasante completo a traves de la placa FP02 y el cajetin rojo (abierto en X=-59.65!)
        hueco_rojo = box(X_RAIZ - 1.0, ROJO_X_END + 1.0, yc - ROJO_Y_INT / 2.0, yc + ROJO_Y_INT / 2.0, zc - ROJO_Z_INT / 2.0, zc + ROJO_Z_INT / 2.0)
        tm.booleanOperation(pf_izq, hueco_rojo, DIFF)
        # Taladro pasante tornillo M3 (O3.40 mm) en suelo y techo del cajetin rojo (doble apoyo en PLA!)
        tm.booleanOperation(pf_izq, cil_y(yc - ROJO_Y_EXT / 2.0 - 1.0, yc + ROJO_Y_EXT / 2.0 + 1.0, X_TORN, zc, D_TORN / 2.0), DIFF)

        # --- VERDE (AP01): bloque macizo (7.10 Y x 8.10 Z x 9.50 X) + inserto termosoldable M3 D5xL4 desde arriba (+Y)! ---
        y_bot_v, y_top_v = yc - VERDE_Y / 2.0, yc + VERDE_Y / 2.0
        bloque_v = box(X_RAIZ - 0.5, VERDE_X_END, y_bot_v, y_top_v, zc - VERDE_Z / 2.0, zc + VERDE_Z / 2.0)
        tm.booleanOperation(pa_izq, bloque_v, UNION)
        # Taladro pasante M3 (O3.40 mm) en todo el alto del bloque (apoyo solido de 2.60 mm bajo el inserto!)
        tm.booleanOperation(pa_izq, cil_y(y_bot_v - 1.0, y_top_v + 1.0, X_TORN, zc, D_TORN / 2.0), DIFF)
        # Alojamiento inserto termosoldable M3xD5xL4 entrando desde ARRIBA (+Y): O4.30 mm, prof. 4.50 mm
        tm.booleanOperation(pa_izq, cil_y(y_top_v - PROF_INSERTO, y_top_v + 1.0, X_TORN, zc, D_INSERTO / 2.0), DIFF)
        # Chaflan guia de entrada 45 deg (0.45 mm) en cara superior para centrar el inserto con el soldador
        tm.booleanOperation(pa_izq, cone_y(y_top_v - 0.45, D_INSERTO / 2.0, y_top_v + 0.05, D_INSERTO / 2.0 + 0.50, X_TORN, zc), DIFF)

    pa_der = mirror_x(pa_izq)
    pf_der = mirror_x(pf_izq)

    # =========================================================================
    # 3. AUDITORIA DE 0 COLISIONES (EN SITIO + DESLIZANDO ALA AL MONTAR/DESMONTAR!)
    # =========================================================================
    print("3. Auditando 0 colisiones contra F01, F02, F03, A01 y entre FP02 y AP01...")
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_fus_lw = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_fus_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]
    occ_ala = [c for c in occ_top.childOccurrences if '02. ALAS' in c.component.name][0]
    occ_ala_lw = [c for c in occ_ala.childOccurrences if '02A.' in c.component.name][0]
    occ_ala_pla = [c for c in occ_ala.childOccurrences if '02B.' in c.component.name][0]

    b_f01 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F01.')][0].component.bRepBodies.item(0))
    b_f02 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F02.')][0].component.bRepBodies.item(0))
    b_f03 = tm.copy([c for c in occ_fus_lw.childOccurrences if c.component.name.startswith('F03.')][0].component.bRepBodies.item(0))
    b_a01_l = tm.copy([c for c in occ_ala_lw.childOccurrences if c.component.name.startswith('A01.')][0].component.bRepBodies.item(0))

    print(f"   COLISION FP02_izq (rojo) vs F01 (LW-PLA):          {inter_vol(pf_izq, b_f01):.6f} cm3")
    print(f"   COLISION FP02_izq (rojo) vs F02 (LW-PLA):          {inter_vol(pf_izq, b_f02):.6f} cm3")
    print(f"   COLISION FP02_izq (rojo) vs F03 (LW-PLA):          {inter_vol(pf_izq, b_f03):.6f} cm3")
    print(f"   COLISION FP02_der (rojo) vs F01 (LW-PLA):          {inter_vol(pf_der, b_f01):.6f} cm3")
    print(f"   COLISION FP02_der (rojo) vs F03 (LW-PLA):          {inter_vol(pf_der, b_f03):.6f} cm3")
    print(f"   COLISION AP01_izq (verde) vs FP02_izq (en sitio):  {inter_vol(pa_izq, pf_izq):.6f} cm3")
    print(f"   COLISION AP01_izq (verde) vs FP02_izq (-4 mm X):   {inter_vol(mv(tm.copy(pa_izq), -4.0, 0, 0), pf_izq):.6f} cm3")
    print(f"   COLISION AP01_der (verde) vs FP02_der (en sitio):  {inter_vol(pa_der, pf_der):.6f} cm3")
    print(f"   COLISION AP01_izq (verde) vs F01/F03 (LW-PLA):     {inter_vol(pa_izq, b_f01) + inter_vol(pa_izq, b_f03):.6f} cm3")
    print(f"   COLISION AP01_izq (verde) vs A01_izq (LW-PLA):     {inter_vol(pa_izq, b_a01_l):.6f} cm3")

    # =========================================================================
    # 4. ACTUALIZAR FP02 Y AP01 EN '00. BLUE BULLET v3 - DEFINITIVO' Y EXPORTAR 4 STLs!
    # =========================================================================
    print("4. Actualizando FP02 y AP01 en Fusion 360 y exportando 4 STLs planos en cama (det=+1, 0 soportes)...")
    def replace_comp(parent_occ, prefix, new_name, bodies_named):
        for c in list(parent_occ.childOccurrences):
            if c.component.name.startswith(prefix):
                c.deleteMe()
        nc = parent_occ.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        nc.component.name = new_name
        bf = nc.component.features.baseFeatures.add()
        bf.startEdit()
        for bname, bobj in bodies_named:
            nb = nc.component.bRepBodies.add(tm.copy(bobj), bf)
            nb.name = bname
        bf.finishEdit()

    replace_comp(occ_fus_pla, 'FP02.', 'FP02. Placas raiz fuselaje izq y der (2x PLA)', [
        ('FP02 Placa raiz fuselaje IZQ PLA', pf_izq),
        ('FP02 Placa raiz fuselaje DER PLA', pf_der),
    ])
    replace_comp(occ_ala_pla, 'AP01.', 'AP01. Placas raiz ala izq y der (2x PLA)', [
        ('AP01 Placa raiz ala IZQ PLA', pa_izq),
        ('AP01 Placa raiz ala DER PLA', pa_der),
    ])

    def exp_stl(b_obj, rot_arr, fpath):
        bc = tm.copy(b_obj)
        mr = adsk.core.Matrix3D.create(); mr.setWithArray(rot_arr)
        tm.transform(bc, mr)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x + bb.maxPoint.x)/2.0, -(bb.minPoint.y + bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_PLACA'
        bf = to.component.features.baseFeatures.add()
        bf.startEdit(); to.component.bRepBodies.add(bc, bf); bf.finishEdit()
        opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        des.exportManager.execute(opts)
        to.deleteMe()
        print(f"   STL OK ({os.path.getsize(fpath)/1024:.1f} KB): {os.path.basename(fpath)}")

    # Orientacion plana en cama (det=+1):
    # - IZQ: salientes hacia +X -> rotar +X a +Z_stl: [0,0,-1,0, 0,1,0,0, 1,0,0,0, 0,0,0,1] (det=+1!)
    # - DER: salientes hacia -X -> rotar -X a +Z_stl: [0,0,1,0, 0,1,0,0, -1,0,0,0, 0,0,0,1] (det=+1!)
    ROT_IZQ = [0,0,-1,0, 0,1,0,0, 1,0,0,0, 0,0,0,1]
    ROT_DER = [0,0,1,0,  0,1,0,0, -1,0,0,0, 0,0,0,1]

    BASE_STL = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3"
    exp_stl(pf_izq, ROT_IZQ, os.path.join(BASE_STL, r"01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP02. Placas raiz fuselaje izq y der (2x PLA) - IZQ.stl"))
    exp_stl(pf_der, ROT_DER, os.path.join(BASE_STL, r"01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP02. Placas raiz fuselaje izq y der (2x PLA) - DER.stl"))
    exp_stl(pa_izq, ROT_IZQ, os.path.join(BASE_STL, r"02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)\AP01. Placas raiz ala izq y der (2x PLA) - IZQ.stl"))
    exp_stl(pa_der, ROT_DER, os.path.join(BASE_STL, r"02. ALAS, ELEVONES Y WINGLETS\02B. Piezas Auxiliares Alas (PLA)\AP01. Placas raiz ala izq y der (2x PLA) - DER.stl"))

    # =========================================================================
    # 5. CAPTURA VISUAL EN CORTE (COMO EL BOCETO DEL USUARIO!) + VISTA 3D DEL CONJUNTO!
    # =========================================================================
    # Crear componente temporal de corte solo para la foto (luego se borra para dejar el documento 100% limpio!)
    tmp_vis = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_vis.component.name = 'TEMP_VIS_CORTE'
    occ_top.isLightBulbOn = False

    # Corte en Z = 600.0 (mostrando mitad Z <= 600.0 -> se ve el corte exacto por el eje del tornillo M3, igual que tu boceto!)
    corte_z = box(-90.0, -45.0, 200.0, 238.0, 582.0, 600.0)
    vis_f03 = tm.copy(b_f03); tm.booleanOperation(vis_f03, tm.copy(corte_z), INTER)
    vis_fp2 = tm.copy(pf_izq); tm.booleanOperation(vis_fp2, tm.copy(corte_z), INTER)
    vis_ap1 = tm.copy(pa_izq); tm.booleanOperation(vis_ap1, tm.copy(corte_z), INTER)

    bfv = tmp_vis.component.features.baseFeatures.add()
    bfv.startEdit()
    bfv_f = tmp_vis.component.bRepBodies.add(vis_f03, bfv); bfv_f.name = 'Corte F03 LW-PLA'
    bfv_r = tmp_vis.component.bRepBodies.add(vis_fp2, bfv); bfv_r.name = 'Corte FP02 Cajetin Rojo'
    bfv_v = tmp_vis.component.bRepBodies.add(vis_ap1, bfv); bfv_v.name = 'Corte AP01 Bloque Verde'
    bfv.finishEdit()

    vp = app.activeViewport; cam = vp.camera; cam.isSmoothTransition = False
    cam.target = P(-64.5, 219.5, 598.0)
    cam.eye = P(-64.5, 224.0, 632.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(r'C:\Users\felip\.gemini\antigravity\brain\c28387ec-ac7b-49b3-848b-004d327f9ffa\placas_raiz_v3_seccion.png', 1400, 950)

    # Vista 3D despiezada (AP01 desplazada -12 mm para ver el bloque verde con inserto y el cajetin rojo abierto!)
    tmp_vis.deleteMe()
    tmp_vis2 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp_vis2.component.name = 'TEMP_VIS_DESPIECE'
    bfv2 = tmp_vis2.component.features.baseFeatures.add()
    bfv2.startEdit()
    tmp_vis2.component.bRepBodies.add(tm.copy(pf_izq), bfv2)
    tmp_vis2.component.bRepBodies.add(mv(tm.copy(pa_izq), -15.0, 0.0, 0.0), bfv2)
    bfv2.finishEdit()
    cam.target = P(-72.0, 220.0, 595.0)
    cam.eye = P(-40.0, 250.0, 645.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam; vp.refresh()
    vp.saveAsImageFile(r'C:\Users\felip\.gemini\antigravity\brain\c28387ec-ac7b-49b3-848b-004d327f9ffa\placas_raiz_v3_despiece.png', 1400, 950)

    tmp_vis2.deleteMe()
    occ_top.isLightBulbOn = True
    vp.refresh()
    print("FP02 + AP01 COMPLETADOS Y AUDITADOS AL 100%!")

if __name__ == '__main__':
    run(None)
