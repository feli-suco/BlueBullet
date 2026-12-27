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

    # Localizar FP10, FP13, F03, F04 y referencias
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01.' in c.component.name][0]
    occ_01a = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_01b = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    def get_body(prefix):
        for par in (occ_01a, occ_01b):
            for c in par.childOccurrences:
                if c.component.name.startswith(prefix):
                    return c, c.component.bRepBodies.item(0)
        raise RuntimeError(f"No encontrado {prefix}")

    occ_f03,  b_f03  = get_body('F03.')
    occ_f04,  b_f04  = get_body('F04.')
    occ_fp10, b_fp10_cur = get_body('FP10.')
    occ_fp13, b_fp13 = get_body('FP13.')
    occ_fp11, b_fp11 = get_body('FP11.')
    occ_fp15, b_fp15 = get_body('FP15.')
    occ_fp16, b_fp16 = get_body('FP16.')
    occ_fp20, b_fp20 = get_body('FP20.')
    occ_fp21, b_fp21 = get_body('FP21.')

    # Envolvente maestra del morro (para comprobar piel real 0.60 mm de F04!)
    occ_f = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F_full = tm.copy(occ_f.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    f_pad = tm.copy(F_full)
    tm.booleanOperation(f_pad, box(-40.0, 120.0, 170.0, 260.0, 705.0, 742.0), INTER)
    f04_belly_shell = tm.copy(f_pad)
    tm.booleanOperation(f04_belly_shell, mv(tm.copy(f_pad), 0.0, +0.60, 0.0), DIFF)

    # =========================================================================
    # FP10 v2 OPTIMIZADO PARA DJI O4 AIR UNIT PRO:
    # 1. Separar base plana (Y <= 203.20) y paredes verticales de camara (Y > 203.20)
    # 2. Adelantar paredes de camara +1.50 mm en +Z (Z: 708.0..732.8 -> 709.5..734.3):
    #    - Elimina el roce de 0.25 mm con la DJI O4 Air Unit Pro (Z_max=708.25 -> +1.25 mm libre!)
    #    - Adelanta los taladros M2 de camara de Z=726.0 -> 727.5 mm (+1.50 mm):
    #      la lente O4 Pro pasa a Z=744.05 (0.75 mm protegida tras FP13 en Z=744.80)
    #      y deja 0% viñeteo incluso en 155 deg Ultra-Wide bruto!
    # 3. Base plana prolongada hasta Z = 737.40 (tope a 0.10 mm contra FP13 en Z=737.50)
    #    con soporte 100% solido bajo las paredes adelantadas (chaflan 45 deg desde Z=734.30!)
    # =========================================================================
    # Detectar si las paredes ya estaban en 708.0 o 709.5 (idempotente!)
    walls = tm.copy(b_fp10_cur)
    tm.booleanOperation(walls, box(0.0, 80.0, 203.20, 240.0, 700.0, 740.0), INTER)
    z_wall_cur = walls.boundingBox.minPoint.z * 10.0
    dz_shift = 709.50 - z_wall_cur   # +1.50 mm si venia de 708.00, 0.00 mm si se re-ejecuta!
    print(f"  Paredes actuales en Z_min={z_wall_cur:.2f} -> desplazamiento aplicado dZ={dz_shift:+.2f} mm")
    if abs(dz_shift) > 1e-4:
        mv(walls, 0.0, 0.0, dz_shift)
    # Extender la raiz de las paredes 0.5 mm hacia abajo (Y=202.70) para union booleana limpia con la base
    walls_root = box(25.38, 28.18, 202.70, 203.70, 709.50, 734.30)
    walls_root_r = box(48.58, 51.38, 202.70, 203.70, 709.50, 734.30)

    # Extraer base limpia (Y <= 203.20) y reconstruir tramo delantero completo Z=730..737.40
    base_only = tm.copy(b_fp10_cur)
    tm.booleanOperation(base_only, box(0.0, 80.0, 198.0, 203.20, 660.0, 731.0), INTER)

    Z_EXT_0 = 730.00
    Z_EXT_1 = 737.40   # tope a 0.10 mm de FP13 (Z = 737.50)
    X_DECK_0, X_DECK_1 = 25.38, 51.38
    Y_DECK_0, Y_DECK_1 = 200.20, 203.20
    Z_CHAMF_START = 734.30  # justo al frente de las paredes adelantadas -> 100% apoyo solido!

    ext_tray = box(X_DECK_0, X_DECK_1, Y_DECK_0, Y_DECK_1, Z_EXT_0, Z_EXT_1)
    tm.booleanOperation(ext_tray, semi((X_DECK_0, 201.7, Z_CHAMF_START), (-K, 0.0, K)), DIFF)
    tm.booleanOperation(ext_tray, semi((X_DECK_1, 201.7, Z_CHAMF_START), ( K, 0.0, K)), DIFF)

    fp10_new = tm.copy(base_only)
    tm.booleanOperation(fp10_new, ext_tray, UNION)
    # 4. Ensanchar aletas laterales de la base (51.60 -> 52.20 mm, X=[12.28, 64.48]) para ajuste firme a presion en FP21 (52.36 mm -> 0.08 mm/lado)!
    wing_probe = tm.copy(base_only)
    tm.booleanOperation(wing_probe, box(0.0, 15.0, 199.0, 204.0, 660.0, 720.0), INTER)
    wb = wing_probe.boundingBox
    z_w0, z_w1 = wb.minPoint.z * 10.0, wb.maxPoint.z * 10.0
    print(f"  Aletas actuales: X_min={wb.minPoint.x*10:.2f}, Z=[{z_w0:.2f}, {z_w1:.2f}] -> ensanchando a X=[12.28, 64.48] (52.20 mm)")
    wing_l = box(12.28, 13.50, Y_DECK_0, Y_DECK_1, z_w0, z_w1)
    wing_r = box(2.0*XC - 13.50, 2.0*XC - 12.28, Y_DECK_0, Y_DECK_1, z_w0, z_w1)
    # Chaflan guia delantero 0.50 mm a 45 deg para entrada suave a presion
    tm.booleanOperation(wing_l, semi((12.78, 201.7, z_w1), (-K, 0.0, K)), DIFF)
    tm.booleanOperation(wing_r, semi((2.0*XC - 12.78, 201.7, z_w1), (K, 0.0, K)), DIFF)
    tm.booleanOperation(fp10_new, wing_l, UNION)
    tm.booleanOperation(fp10_new, wing_r, UNION)
    # 5. Prolongar la trasera de la base hasta Z = 662.70 mm (tope axial a 0.20 mm contra FP20 en Z=662.50,
    #    triplicando ademas el apoyo en los carriles de FP21 de 1.8 mm a 5.8 mm!)
    rear_ext = box(12.28, 2.0*XC - 12.28, Y_DECK_0, Y_DECK_1, 662.70, 667.20)
    tm.booleanOperation(fp10_new, rear_ext, UNION)
    tm.booleanOperation(fp10_new, walls_root, UNION)
    tm.booleanOperation(fp10_new, walls_root_r, UNION)
    tm.booleanOperation(fp10_new, walls, UNION)

    # =========================================================================
    # AUDITORIA DE LUMPS, VOLUMEN Y COLISIONES
    # =========================================================================
    bb = fp10_new.boundingBox
    print("=== AUDITORIA FP10 v2 (TOPE FP13 + CAMARA +1.50mm O4 PRO) ===")
    print(f"  FP10_new: lumps={fp10_new.lumps.count}, solid={fp10_new.isSolid}, vol={fp10_new.volume:.4f} cm3 (~{fp10_new.volume*1.24:.2f} g PLA)")
    print(f"  BBox: X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")

    checks = [
        ('FP10 vs FP21 (ajuste 0.08mm)', fp10_new, b_fp21),
        ('FP10 vs FP20 (tope 0.20mm)',   fp10_new, b_fp20),
        ('FP10 vs FP13 (tope 0.10mm)',   fp10_new, b_fp13),
        ('FP10 vs FP16 (Matek +3.0mm)',  fp10_new, b_fp16),
        ('FP10 vs F03 (tope trasero)',   fp10_new, b_f03),
        ('FP10 vs F04_belly_0.60mm',     fp10_new, f04_belly_shell),
        ('FP10 vs FP11 (rejilla)',       fp10_new, b_fp11),
        ('FP10 vs FP15 (pestana)',       fp10_new, b_fp15),
    ]
    for lbl, ba, bb_ref in checks:
        v = vol_inter(ba, bb_ref)
        print(f"  Colision {lbl:28s}: {v:.6f} cm3")
        if v > 1e-4:
            raise RuntimeError(f"Colision inesperada en {lbl}: {v}")

    # Actualizar FP10 en 00. BLUE BULLET v3 - DEFINITIVO
    comp_fp10 = occ_fp10.component
    for bf in list(comp_fp10.features.baseFeatures): bf.deleteMe()
    for b in list(comp_fp10.bRepBodies): b.deleteMe()
    bf = comp_fp10.features.baseFeatures.add()
    bf.startEdit()
    nb = comp_fp10.bRepBodies.add(fp10_new, bf)
    nb.name = 'FP10 Trineo FPV DJI O4 Pro PLA'
    bf.finishEdit()
    nb.opacity = 1.0
    print("Actualizado FP10 en 00. BLUE BULLET v3 - DEFINITIVO.")

    # Exportar STL apoyado plano sobre Y=200.20 -> Z_bed=0 (+Y -> +Z_bed, det = +1!)
    m_rot = adsk.core.Matrix3D.create()
    m_rot.setWithArray([1,0,0,0, 0,0,-1,0, 0,1,0,0, 0,0,0,1])
    bc = tm.copy(fp10_new)
    tm.transform(bc, m_rot)
    bb_e = bc.boundingBox
    mt = adsk.core.Matrix3D.create()
    mt.translation = V(-(bb_e.minPoint.x+bb_e.maxPoint.x)/2.0, -(bb_e.minPoint.y+bb_e.maxPoint.y)/2.0, -bb_e.minPoint.z)
    tm.transform(bc, mt)
    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXP_FP10': o.deleteMe()
    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_FP10'
    bf2 = to.component.features.baseFeatures.add()
    bf2.startEdit(); to.component.bRepBodies.add(bc, bf2); bf2.finishEdit()
    fpath = os.path.join(OUT_01B, "FP10. Trineo FPV DJI O4 Pro unificado (PLA).stl")
    opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    to.deleteMe()
    bb2 = bc.boundingBox
    print(f"  STL OK ({os.path.getsize(fpath)/1024:6.1f} KB) [{(bb2.maxPoint.x-bb2.minPoint.x)*10:.2f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.2f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.2f} mm]  FP10.stl")
    print("COMPLETADO CON EXITO.")
