import adsk.core, adsk.fusion, os

def export_group(group_prefix):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()
    exp_mgr = des.exportManager

    OUT_ROOT = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3"

    def mat_id():
        return adsk.core.Matrix3D.create()
    def mat_flip_z():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([1, 0, 0, 0,  0, -1, 0, 0,  0, 0, -1, 0,  0, 0, 0, 1])
        return m
    def mat_y_to_z():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([1, 0, 0, 0,  0, 0, -1, 0,  0, 1, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_pos():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, -1, 0,  0, 1, 0, 0,  1, 0, 0, 0,  0, 0, 0, 1])
        return m
    def mat_x_to_z_neg():
        m = adsk.core.Matrix3D.create()
        m.setWithArray([0, 0, 1, 0,  0, 1, 0, 0,  -1, 0, 0, 0,  0, 0, 0, 1])
        return m

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    comps = []
    for c1 in occ_top.childOccurrences:
        if group_prefix and not c1.component.name.startswith(group_prefix):
            continue
        for c2 in c1.childOccurrences:
            if '02C.' in c2.component.name:
                continue
            rel = os.path.join(c1.component.name, c2.component.name)
            for c3 in c2.childOccurrences:
                comps.append((c3.component.name, rel, [b for b in c3.component.bRepBodies]))

    def choose_matrix(cname, idx):
        if cname.startswith(('F01.', 'F02.', 'F03.', 'F04.', 'F05.')):
            return mat_flip_z()
        if cname.startswith(('FP01.', 'FP03.', 'FP04.')):
            return mat_id()
        if cname.startswith('FP13.'):
            return mat_flip_z()
        if cname.startswith('FP02.'):
            return mat_x_to_z_neg() if idx == 0 else mat_x_to_z_pos()
        if cname.startswith(('FP05.', 'FP07.')):
            return mat_x_to_z_neg()
        if cname.startswith(('FP06.', 'FP08.', 'FP09.', 'FP10.', 'FP11.', 'FP12.', 'FP16.', 'FP17.')):
            return mat_y_to_z()
        if cname.startswith(('A03.', 'AP03.', 'AP05.')):
            return mat_y_to_z()
        return mat_x_to_z_neg() if idx == 0 else mat_x_to_z_pos()

    for o in list(root.occurrences):
        if o.component.name == 'TEMP_EXPORT_STL_V3':
            o.deleteMe()

    exported = []
    for cname, rel_dir, blist in comps:
        out_dir = os.path.join(OUT_ROOT, rel_dir)
        os.makedirs(out_dir, exist_ok=True)
        n = len(blist)
        for idx, b in enumerate(blist):
            b_copy = tm.copy(b)
            tm.transform(b_copy, choose_matrix(cname, idx))
            bb = b_copy.boundingBox
            cx = (bb.minPoint.x + bb.maxPoint.x) / 2.0
            cy = (bb.minPoint.y + bb.maxPoint.y) / 2.0
            z0 = bb.minPoint.z
            mt = adsk.core.Matrix3D.create()
            mt.translation = adsk.core.Vector3D.create(-cx, -cy, -z0)
            tm.transform(b_copy, mt)

            base_nm = cname.replace('/', '-').replace(':', '')
            if n == 2:
                bb_orig = b.boundingBox
                xm_mm = (bb_orig.minPoint.x + bb_orig.maxPoint.x) * 5.0
                # Convencion aeronautica (mirando desde atras hacia +Z): X > 38.38 = IZQ (babor), X < 38.38 = DER (estribor)
                side = 'IZQ' if xm_mm > 38.38 else 'DER'
                fname = base_nm + f' - {side}.stl'
            else:
                fname = base_nm + '.stl'
            fpath = os.path.join(out_dir, fname)

            tmp_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            tmp_occ.component.name = 'TEMP_EXPORT_STL_V3'
            tmp_comp = tmp_occ.component
            bf = tmp_comp.features.baseFeatures.add()
            bf.startEdit()
            tmp_comp.bRepBodies.add(b_copy, bf)
            bf.finishEdit()
            b_exp = tmp_comp.bRepBodies.item(0)

            opts = exp_mgr.createSTLExportOptions(b_exp, fpath)
            opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            opts.sendToPrintUtility = False
            exp_mgr.execute(opts)
            tmp_occ.deleteMe()

            kb = os.path.getsize(fpath) / 1024.0 if os.path.exists(fpath) else 0.0
            bb2 = b_copy.boundingBox
            dims = f"{(bb2.maxPoint.x-bb2.minPoint.x)*10:.1f}x{(bb2.maxPoint.y-bb2.minPoint.y)*10:.1f}x{(bb2.maxPoint.z-bb2.minPoint.z)*10:.1f} mm"
            exported.append((os.path.join(rel_dir, fname), dims, kb))

    print(f"GRUPO '{group_prefix}': {len(exported)} STLs exportados")
    for p, d, kb in exported:
        print(f"  OK ({kb:7.1f} KB) [{d}]  {p}")

def run(_context):
    export_group('01.')
    export_group('02.')
