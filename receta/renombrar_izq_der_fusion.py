import adsk.core, adsk.fusion

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]

    # Convencion aeronautica (mirando desde atras hacia +Z, con +Y arriba):
    # X > 38.38 mm = IZQ (babor), X < 38.38 mm = DER (estribor)
    XC = 38.38
    labels = {
        'FP02': 'FP02 Placa raiz fuselaje {S} PLA',
        'FP08': 'FP08 Soporte Inserto M3 {S}',
        'FP09': 'FP09 Refuerzo Conico {S}',
        'FP14': 'FP14 Vaina antena {s} PLA',
        'A01':  'A01 Ala tramo raiz {S} (TE 1.15mm)',
        'A02':  'A02 Ala tramo punta {S}',
        'A04':  'A04 Elevon mitad A {S} (TE 1.15 + rebaje patilla)',
        'A05':  'A05 Elevon mitad B {S} (TE 1.15mm)',
        'A06':  'A06 Winglet mitad raiz {S} (macho curvo NURBS)',
        'A07':  'A07 Winglet mitad punta {S} (costillado piel a piel 42 deg)',
        'AP01': 'AP01 Placa raiz ala {S} PLA',
        'AP02': 'AP02 Clip central elevon {S} PLA',
        'AP03': 'AP03 Pletinas union winglet {S} PLA',
        'AP04': 'AP04 Patilla elevon {S} PLA',
        'AP05': 'AP05 Tapa servo ala {S} PLA',
        'C02':  'C02 Pernos bisagra elevon {S}',
    }

    renamed = 0
    for grp in occ_top.childOccurrences:
        for sub in grp.childOccurrences:
            for leaf in sub.childOccurrences:
                comp = leaf.component
                key = comp.name.split('.')[0]
                if comp.bRepBodies.count == 2 and key in labels:
                    tpl = labels[key]
                    for i in range(2):
                        comp.bRepBodies.item(i).name = f"__TMP_{key}_{i}__"
                    for i in range(2):
                        b = comp.bRepBodies.item(i)
                        bb = b.boundingBox
                        xm = (bb.minPoint.x + bb.maxPoint.x) * 5.0
                        side = 'IZQ' if xm > XC else 'DER'
                        b.name = tpl.format(S=side, s=side.lower())
                        renamed += 1
    print(f"Cuerpos renombrados a convencion aeronautica real: {renamed}")
