import adsk.core, adsk.fusion, math, os

ART_DIR = r"C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c"
OUT_01B = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)"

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

    def P(x, y, z): return adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx/10.0, ly/10.0, lz/10.0))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0+x1)/2.0, (y0+y1)/2.0, (z0+z1)/2.0), (1,0,0), (0,1,0), abs(x1-x0), abs(y1-y0), abs(z1-z0))
    def cil(a, b, r):
        return tm.createCylinderOrCone(P(*a), r/10.0, P(*b), r/10.0)
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx/10.0, dy/10.0, dz/10.0)
        tm.transform(b, m); return b
    def semi(pt, nrm, L=300.0):
        l = math.sqrt(sum(q*q for q in nrm))
        n = tuple(q/l for q in nrm)
        ref = (0,0,1) if abs(n[2]) < 0.9 else (1,0,0)
        u = (n[1]*ref[2]-n[2]*ref[1], n[2]*ref[0]-n[0]*ref[2], n[0]*ref[1]-n[1]*ref[0])
        lu = math.sqrt(sum(q*q for q in u))
        u = tuple(q/lu for q in u)
        return obox(tuple(pt[i]+n[i]*L/2.0 for i in range(3)), n, u, L, L, L)
    def vol_inter(a, b):
        c = tm.copy(a)
        try:
            ok = tm.booleanOperation(c, tm.copy(b), INTER)
            return c.volume if ok else 0.0
        except:
            return 0.0

    # Referencia maestra del fuselaje exterior (misma que costillar_f03 y costillar_f04!)
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_full = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    f_pad = tm.copy(F_full)
    tm.booleanOperation(f_pad, box(-40.0, 120.0, 200.0, 275.0, 655.0, 685.0), INTER)

    # Localizar componentes definitivos en 00. BLUE BULLET v3 - DEFINITIVO
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01.' in c.component.name][0]
    occ_01a = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_01b = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    def get_bodies(prefix):
        for par in (occ_01a, occ_01b):
            for c in par.childOccurrences:
                if c.component.name.startswith(prefix):
                    return c, [b for b in c.component.bRepBodies]
        raise RuntimeError(f"No encontrado {prefix}")

    occ_f03,  [b_f03]  = get_bodies('F03.')
    occ_f04,  [b_f04]  = get_bodies('F04.')
    occ_f05,  [b_f05]  = get_bodies('F05.')
    occ_fp04, [b_fp04_old] = get_bodies('FP04.')
    occ_fp06, [b_fp06] = get_bodies('FP06.')
    occ_fp07, [b_fp07] = get_bodies('FP07.')
    occ_fp08, b_fp08s  = get_bodies('FP08.')
    occ_fp10, [b_fp10] = get_bodies('FP10.')
    occ_fp11, [b_fp11] = get_bodies('FP11.')
    occ_fp12, [b_fp12_old] = get_bodies('FP12.')
    occ_fp16, [b_fp16] = get_bodies('FP16.')

    # =========================================================================
    # 1. RECONSTRUIR FP04 (ARO FRONTAL CIERRE TAPA, PLA) — 1 SOLIDO LIMPIO (lumps=1)
    #    - Arco superior subido de (Y_skin - 1.05 mm) -> (Y_skin - 0.58 mm):
    #      * Coincide a ras con el cuello macho de F03 (Y_skin - 0.60 mm)!
    #      * Deja 0.13 mm de ajuste firme dentro de la piel real de F04 (0.45 mm LW-PLA)
    #        en vez de los 0.60-0.80 mm de holgura floja anteriores!
    #    - Patas asentadas a Y = 234.05 mm (0.05 mm CA sobre repisa F03 en Y=234.00,
    #      eliminando la caida de 0.20 mm -> subida efectiva real = +0.62 mm!)
    #    - Eliminados los 2 retales flotantes legacy (antes lumps=3 -> ahora lumps=1!)
    # =========================================================================
    INSET_FP04 = 0.58   # 0.45 mm pared LW-PLA de F04 + 0.13 mm holgura deslizante exacta!
    Y_PIE_FP04 = 234.05 # Asiento exacto sobre repisa F03 (Y=234.00) con 0.05 mm para CA

    fp04_new = box(0.58, 76.18, Y_PIE_FP04, 260.0, 660.00, 666.50)
    # Recortar arco superior con el fuselaje maestro bajado exactamente INSET_FP04 = 0.58 mm
    tm.booleanOperation(fp04_new, mv(tm.copy(f_pad), 0.0, -INSET_FP04, 0.0), INTER)
    # Hueco inferior central de la bahia (X=6.18..70.58, Y<247.40 -> identico al original!)
    tm.booleanOperation(fp04_new, box(6.18, 70.58, 230.0, 247.40, 659.0, 667.5), DIFF)
    # Ranura central rectangular (agujero 2) para pestillo FP07 y nueva espiga FP12 (identica: X=31.98..44.78, Y=248.40..252.60!)
    SLOT_X0, SLOT_X1 = 31.98, 44.78
    SLOT_Y0, SLOT_Y1 = 248.40, 252.60
    tm.booleanOperation(fp04_new, box(SLOT_X0, SLOT_X1, SLOT_Y0, SLOT_Y1, 659.0, 667.5), DIFF)

    # =========================================================================
    # 2. RECONSTRUIR FP12 (OREJETA M2 REJILLA, PLA) CON ESPIGA TRASERA DE CENTRADO EN FP04 (1 -> 2)
    #    - Cuerpo M2 (Z = 667.00 .. 678.50): 100% identico al original bajo el rebaje 2.0 mm de F04
    #      y taladro rosca M2 O 1.85 mm en Z = 674.50!
    #    - Nueva espiga trasera (Z = 665.05 .. 667.00):
    #      * Entra 1.45 mm dentro del agujero (2) de FP04 (Z = 665.05..666.50)
    #      * Deja 0.25 mm libres frente a la punta del pestillo FP07 (Z_max = 664.80) -> CERO interferencia!
    #      * Seccion rectangular identica al agujero (2) con 0.15 mm de holgura por cara:
    #        X = [32.13, 44.63] (12.50 mm vs 12.80), Y = [248.55, 252.45] (3.90 mm vs 4.20)
    #      * Chaflan de entrada a 45 deg (0.40 mm) en los 4 bordes de Z = 665.05 para guiado suave!
    #      * Transicion lateral a 45 deg (Z = 668.05 -> 667.00) -> 0 soportes imprimiendo sobre Z=678.50!
    # =========================================================================
    PROF_REBAJE = 2.0
    z_m2_rej = 674.5

    # Cuerpo principal M2 (mismo contorno superior e inferior que costillar_f04_morro.py L347-351)
    fp12_body = box(XC - 5.2, XC + 5.2, 243.0, 258.0, 667.0, 678.5)
    tm.booleanOperation(fp12_body, mv(tm.copy(f_pad), 0.0, -PROF_REBAJE - 0.25, 0.0), INTER)
    tm.booleanOperation(fp12_body, mv(tm.copy(f_pad), 0.0, -6.25, 0.0), DIFF)

    # Espiga trasera rectangular + transicion a 45 deg desde cuerpo (10.40 -> 12.50 mm en 1.05 mm de Z -> 45 deg exacto!)
    HOLG_ESP = 0.15
    TX0, TX1 = SLOT_X0 + HOLG_ESP, SLOT_X1 - HOLG_ESP  # 32.13 .. 44.63 (12.50 mm)
    TY0, TY1 = SLOT_Y0 + HOLG_ESP, SLOT_Y1 - HOLG_ESP  # 248.55 .. 252.45 (3.90 mm)
    TZ0 = 665.05                                       # 1.45 mm dentro de FP04; 0.25 mm libre de FP07 (664.80)!
    CH  = 0.40                                         # chaflan entrada 45 deg en los 4 cantos traseros

    espiga = box(TX0, TX1, TY0, TY1, TZ0, 668.20)
    # Chaflanes de entrada a 45 deg en la punta trasera Z = TZ0 (guiado facil al montar F04!)
    tm.booleanOperation(espiga, semi((TX0 + CH, (TY0+TY1)/2.0, TZ0), (-K,  0, -K)), DIFF)
    tm.booleanOperation(espiga, semi((TX1 - CH, (TY0+TY1)/2.0, TZ0), ( K,  0, -K)), DIFF)
    tm.booleanOperation(espiga, semi((XC, TY0 + CH, TZ0),            ( 0, -K, -K)), DIFF)
    tm.booleanOperation(espiga, semi((XC, TY1 - CH, TZ0),            ( 0,  K, -K)), DIFF)
    # Transicion lateral a 45 deg hacia el cuerpo en Z = 667.00 -> 668.05 (imprimible sin soportes sobre Z=678.5!)
    tm.booleanOperation(espiga, semi((XC - 5.2, (TY0+TY1)/2.0, 668.05), (-K, 0, K)), DIFF)
    tm.booleanOperation(espiga, semi((XC + 5.2, (TY0+TY1)/2.0, 668.05), ( K, 0, K)), DIFF)
    # Evitar que la parte superior de la espiga en Z > 667.0 sobresalga del techo curvo del rebaje de F04
    tm.booleanOperation(espiga, mv(tm.copy(f_pad), 0.0, -PROF_REBAJE - 0.25, 0.0), INTER)

    fp12_new = tm.copy(fp12_body)
    tm.booleanOperation(fp12_new, espiga, UNION)
    tm.booleanOperation(fp12_new, tm.copy(b_fp11), DIFF)  # 0 colision matematica con FP11
    tm.booleanOperation(fp12_new, cil((XC, 245.0, z_m2_rej), (XC, 258.0, z_m2_rej), 0.925), DIFF)

    # =========================================================================
    # 3. AUDITORIA DE LUMPS, ALTURAS Y 0 COLISIONES
    # =========================================================================
    # Construir piel real 0.45 mm de F04 en Z=660..666.5 para auditar colision real de FP04 contra la pared impresa de F04!
    f04_shell = tm.copy(f_pad)
    tm.booleanOperation(f04_shell, box(-40.0, 120.0, 225.0, 270.0, 660.0, 666.5), INTER)
    tm.booleanOperation(f04_shell, mv(tm.copy(f_pad), 0.0, -0.45, 0.0), DIFF)

    # Verificar altura en X=0.60 y X=38.38 a Z=663.0
    def ymax_at(bd, x, z):
        t = tm.copy(bd)
        tm.booleanOperation(t, box(x-0.15, x+0.15, 230, 260, z-0.15, z+0.15), INTER)
        return t.boundingBox.maxPoint.y * 10.0 if t.volume > 0 else -1.0

    print("=== AUDITORIA FP04 (ARO) Y FP12 (OREJETA + ESPIGA) ===")
    print(f"  FP04_new: lumps={fp04_new.lumps.count} (antes 3!), vol={fp04_new.volume:.4f} cm3 (~{fp04_new.volume*1.24:.2f} g PLA)")
    print(f"    Z=663, X= 0.60: F03_neck(X=0)={ymax_at(b_f03,0.0,663):.2f} | FP04_new={ymax_at(fp04_new,0.6,663):.2f} | F04_ext={ymax_at(b_f04,0.6,663):.2f} (gap_int_0.45={ymax_at(b_f04,0.6,663)-0.45-ymax_at(fp04_new,0.6,663):.2f} mm)")
    print(f"    Z=663, X=38.38: FP04_new={ymax_at(fp04_new,38.38,663):.2f} | F04_ext={ymax_at(b_f04,38.38,663):.2f} (gap_int_0.45={ymax_at(b_f04,38.38,663)-0.45-ymax_at(fp04_new,38.38,663):.2f} mm)")
    print(f"  FP12_new: lumps={fp12_new.lumps.count}, vol={fp12_new.volume:.4f} cm3 (~{fp12_new.volume*1.24:.2f} g PLA), Z=[{fp12_new.boundingBox.minPoint.z*10:.2f},{fp12_new.boundingBox.maxPoint.z*10:.2f}]")

    checks = [
        ('FP04 vs F03', fp04_new, b_f03),
        ('FP04 vs F04_shell_0.45', fp04_new, f04_shell),
        ('FP04 vs F05', fp04_new, b_f05),
        ('FP04 vs FP06', fp04_new, b_fp06),
        ('FP04 vs FP07', fp04_new, b_fp07),
        ('FP04 vs FP08_0', fp04_new, b_fp08s[0]),
        ('FP04 vs FP08_1', fp04_new, b_fp08s[1]),
        ('FP04 vs FP11', fp04_new, b_fp11),
        ('FP04 vs FP12_new', fp04_new, fp12_new),
        ('FP04 vs FP16', fp04_new, b_fp16),
        ('FP12 vs FP07 (pestillo!)', fp12_new, b_fp07),
        ('FP12 vs FP11 (rejilla)', fp12_new, b_fp11),
        ('FP12 vs FP10 (trineo)', fp12_new, b_fp10),
        ('FP12 vs F03', fp12_new, b_f03),
    ]
    for lbl, ba, bb in checks:
        v = vol_inter(ba, bb)
        print(f"  Colision {lbl:26s}: {v:.6f} cm3")
        if v > 1e-4:
            raise RuntimeError(f"Colision inesperada en {lbl}: {v}")

    # =========================================================================
    # 4. ACTUALIZAR FP04 Y FP12 EN 00. BLUE BULLET v3 - DEFINITIVO
    # =========================================================================
    def update_comp(occ, bname, brep):
        comp = occ.component
        for bf in list(comp.features.baseFeatures): bf.deleteMe()
        for b in list(comp.bRepBodies): b.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        nb = comp.bRepBodies.add(brep, bf)
        nb.name = bname
        bf.finishEdit()
        nb.opacity = 1.0
        return nb

    nb_fp04 = update_comp(occ_fp04, 'FP04 Pletina frontal tapa PLA', fp04_new)
    nb_fp12 = update_comp(occ_fp12, 'FP12 Orejeta M2 rejilla + espiga PLA', fp12_new)
    print("Actualizados FP04 y FP12 en 00. BLUE BULLET v3 - DEFINITIVO.")

    # =========================================================================
    # 5. EXPORTAR STLs EN Z=0 (det = +1, APOYO 100% PLANO EN CAMA, 0 SOPORTES!)
    # =========================================================================
    def export_stl(brep, mat_arr, fname):
        m = adsk.core.Matrix3D.create(); m.setWithArray(mat_arr)
        bc = tm.copy(brep)
        tm.transform(bc, m)
        bb = bc.boundingBox
        mt = adsk.core.Matrix3D.create()
        mt.translation = V(-(bb.minPoint.x+bb.maxPoint.x)/2.0, -(bb.minPoint.y+bb.maxPoint.y)/2.0, -bb.minPoint.z)
        tm.transform(bc, mt)
        for o in list(root.occurrences):
            if o.component.name == 'TEMP_EXP_FP04_12': o.deleteMe()
        to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        to.component.name = 'TEMP_EXP_FP04_12'
        bf = to.component.features.baseFeatures.add()
        bf.startEdit(); to.component.bRepBodies.add(bc, bf); bf.finishEdit()
        fpath = os.path.join(OUT_01B, fname)
        opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.sendToPrintUtility = False
        des.exportManager.execute(opts)
        to.deleteMe()
        bb2 = bc.boundingBox
        print(f"  STL OK ({os.path.getsize(fpath)/1024:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  {fname}")

    # FP04: cara trasera plana Z=660.0 en cama Z_bed=0 -> identidad [1,0,0, 0,1,0, 0,0,1] (det=+1!)
    export_stl(fp04_new, [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1], "FP04. Pletina frontal cierre tapa (PLA).stl")
    # FP12: cara delantera plana Z=678.5 en cama Z_bed=0, espiga subiendo hacia +Z_bed (-Z) -> [1,0,0, 0,-1,0, 0,0,-1] (det=+1!)
    export_stl(fp12_new, [1,0,0,0, 0,-1,0,0, 0,0,-1,0, 0,0,0,1], "FP12. Orejeta rosca M2 rejilla (PLA).stl")

    # =========================================================================
    # 6. CAPTURAS 3D DE VERIFICACION (ANGULO USUARIO + SECCION LONGITUDINAL)
    # =========================================================================
    sec_states = [(des.analyses.item(i), des.analyses.item(i).isLightBulbOn) for i in range(des.analyses.count)]
    f04_vis = occ_f04.isLightBulbOn
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.isFitView = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.perspectiveAngle = 0.50

    # Vista 1: mismo angulo que la foto del usuario (F04 oculta, sin seccion)
    for a, _ in sec_states: a.isLightBulbOn = False
    occ_f04.isLightBulbOn = False
    cam.target = P(36.0, 250.0, 667.0)
    cam.eye    = P(72.0, 272.0, 692.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    adsk.doEvents(); vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp04_fp12_v2_encaje_3d.png"), 1200, 900)

    # Vista 2: seccion longitudinal en X=38.38 con F04 oculta para ver espiga FP12 dentro de FP04 + holgura con FP07!
    for a, _ in sec_states: a.isLightBulbOn = True
    cam.target = P(38.38, 250.5, 667.0)
    cam.eye    = P(8.0,   252.5, 670.0)
    cam.upVector = V(0, 1, 0)
    vp.camera = cam
    adsk.doEvents(); vp.refresh()
    vp.saveAsImageFile(os.path.join(ART_DIR, "fp04_fp12_v2_seccion_3d.png"), 1200, 900)

    # Restaurar estado previo
    occ_f04.isLightBulbOn = f04_vis
    for a, st in sec_states: a.isLightBulbOn = st
    vp.refresh()
    print("COMPLETADO CON EXITO.")
