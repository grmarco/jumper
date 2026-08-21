"""Genera la lista de posiciones a revisar: exactamente aquellas donde el corpus
se contradice a sí mismo (una palabra anotada contra su propio uso mayoritario).

Salida: lab/reanotar-<corpus>.csv con verso, palabra, sílaba, lo que dice el gold
y lo que dice el uso mayoritario del propio corpus.
"""
import sys, os, collections, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad

jm = evalkit.load_jumper('lab/jumper_v2.py')

for name in ['adso100', 'adso', 'carvajal']:
    corpus = evalkit.CORPUS_LOADERS[name]()
    filas = []
    for verso, gold in corpus:
        al = tonicidad.analisis_alineado(jm, verso, gold) if gold else None
        filas.append((verso, gold, al))
    tab = collections.defaultdict(lambda: [0, 0])
    for verso, gold, al in filas:
        if not al: continue
        lex = tonicidad.acentos_lexicos(jm, al[0], al[1])
        rec = collections.Counter(p for _, p, _, _ in lex)
        for palabra, pos, i, n in lex:
            if i == n-1 or rec[pos] > 1: continue
            w = jm.sin_marcas(palabra); tab[w][0] += 1; tab[w][1] += pos in set(gold)

    salida = []
    for verso, gold, al in filas:
        if not al: continue
        lex = tonicidad.acentos_lexicos(jm, al[0], al[1])
        rec = collections.Counter(p for _, p, _, _ in lex)
        g = set(gold)
        for palabra, pos, i, n in lex:
            if i == n-1 or rec[pos] > 1: continue
            w = jm.sin_marcas(palabra)
            occ, ton = tab[w]
            tasa = ton / occ
            gold_dice = pos in g
            if gold_dice != (tasa >= 0.5) and occ >= 3:
                salida.append({
                    'verso': verso.strip(), 'palabra': w, 'silaba': pos,
                    'gold': 'tónica' if gold_dice else 'átona',
                    'uso_mayoritario': 'tónica' if tasa >= 0.5 else 'átona',
                    'n_apariciones': occ, 'tasa_tonica': f'{tasa:.2f}',
                    'patron_gold': '-'.join(map(str, gold)),
                })
    ruta = f'lab/reanotar-{name}.csv'
    with open(ruta, 'w', newline='', encoding='utf-8') as f:
        wr = csv.DictWriter(f, fieldnames=list(salida[0].keys()))
        wr.writeheader(); wr.writerows(salida)
    versos = len({s['verso'] for s in salida})
    print(f"{name:9s} {len(salida):4d} posiciones a revisar en {versos:4d} versos "
          f"({versos/len(corpus)*100:4.1f}% del corpus)  -> {ruta}")
