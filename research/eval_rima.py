# -*- coding: utf-8 -*-
"""Evalúa el esquema de rima contra la anotación de Carvajal."""
import sys, os, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, rima

jm = evalkit.load_jumper('lab/jumper_v2.py')

def canonico(esq):
    """Reetiqueta por orden de aparición: ABBA y BAAB son el mismo esquema."""
    mapa, salida, gen = {}, [], iter('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    for c in esq:
        if c == '-':
            salida.append('-'); continue
        base = c.upper()
        if base not in mapa:
            mapa[base] = next(gen)
        salida.append(mapa[base] if c.isupper() else mapa[base].lower())
    return ''.join(salida)

def main():
    filas = list(csv.DictReader(open('analisis-errores/carvajal.csv')))
    obras = collections.defaultdict(list)
    for f in filas:
        obras[(f['Ensemble'], f['Opus'])].append(f)

    completas = [(k, v) for k, v in obras.items()
                 if all(x['Rhyme'].strip() for x in v) and len(v) >= 4]

    exactos = versos_ok = versos_tot = poemas = 0
    fallos = []
    for k, v in completas:
        gold = ''.join(x['Rhyme'].strip() for x in v)
        versos = [x['Verses'].rstrip() for x in v]
        medidas = [int(float(x['Length'])) for x in v]
        mio, _ = rima.esquema_de_rima(jm, versos, medidas)
        if len(mio) != len(gold):
            continue
        poemas += 1
        g, m = canonico(gold), canonico(mio)
        exactos += (g == m)
        versos_ok += sum(1 for a, b in zip(g, m) if a == b)
        versos_tot += len(g)
        if g != m:
            fallos.append((k[1], g, m, versos))

    print(f"poemas con esquema completo evaluados: {poemas}")
    print(f"  esquema COMPLETO exacto : {exactos}/{poemas} = {exactos/poemas:.3f}")
    print(f"  etiquetas verso a verso : {versos_ok}/{versos_tot} = {versos_ok/versos_tot:.4f}")
    print("\n--- discrepancias ---")
    for nombre, g, m, versos in fallos[:8]:
        print(f"\n  {nombre[:44]}")
        print(f"     gold  {g}")
        print(f"     mío   {m}")
        for i, (a, b) in enumerate(zip(g, m)):
            if a != b:
                print(f"        v{i+1} gold={a} mío={b}  ...{versos[i].strip()[-28:]}")


if __name__ == '__main__':
    main()
