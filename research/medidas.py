# -*- coding: utf-8 -*-
"""Estudio de los versos de Carvajal cuya medida no se alcanza.

Para cada uno se comprueba: qué medidas puede producir el algoritmo, cuál pide
el gold, y si la columna `Length` del CSV concuerda con el patrón anotado. Una
`Length` que no cuadra con su propio patrón es un error del fichero, no nuestro.
"""
import sys, os, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

jm = evalkit.load_jumper('lab/jumper_v2.py')

filas = list(csv.DictReader(open('analisis-errores/carvajal.csv')))
corpus = evalkit.load_carvajal()
acc, rows, _ = evalkit.evaluate(jm, corpus)

clases = collections.Counter()
casos = collections.defaultdict(list)

for (verso, gold, pred, sil, etiq, good), fila in zip(rows, filas):
    if good or not gold:
        continue
    medida_gold = gold[-1] + 1
    arte = 0 if medida_gold <= 12 else medida_gold
    alcanzables = set()
    for cand, k in jm.generar_candidatos(verso, arte):
        _, s, a, _ = jm.verso_silabas_acentos_tipo(cand, arte, 0)
        if a:
            alcanzables.add(s)
    if medida_gold in alcanzables:
        continue                      # la medida sí se alcanza: no es este problema

    length_csv = int(float(fila['Length']))
    metrica = fila['Metric'].strip()
    # ¿el patrón anotado cabe en la Length declarada?
    tope = max(int(x) for h in metrica.split('/') for x in h.split('-') if x.isdigit())
    coherente = (medida_gold == length_csv)
    truncado = verso.rstrip().endswith('-') or '//' in verso
    cerca = any(abs(m - medida_gold) <= 1 for m in alcanzables)

    if truncado:
        c = 'verso truncado en el fichero'
    elif not coherente:
        c = f'Length del CSV ({length_csv}) no cuadra con su patrón ({medida_gold})'
    elif cerca:
        c = 'medida alcanzable a ±1 sílaba'
    else:
        c = 'medida lejos de lo alcanzable'
    clases[c] += 1
    if len(casos[c]) < 6:
        casos[c].append((verso.strip(), gold, medida_gold, sorted(alcanzables)[:6], length_csv, metrica))

total = sum(clases.values())
print(f"versos de Carvajal cuya medida NO se alcanza: {total} ({total/len(corpus)*100:.2f}% del corpus)\n")
for c, n in clases.most_common():
    print(f"  {n:4d}  {n/total*100:5.1f}%  {c}")
for c, _ in clases.most_common():
    print(f"\n--- {c} ---")
    for v, g, mg, alc, lc, met in casos[c]:
        print(f"   {v[:60]}")
        print(f"      gold {g} -> medida {mg}   Length={lc}  Metric={met}   alcanzables {alc}")
