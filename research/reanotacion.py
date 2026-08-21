"""¿Cuánto ganaría el algoritmo si la anotación fuese internamente consistente?

Construye un gold "regularizado": para cada tipo de palabra se fija su tonicidad
a la MAYORITARIA en el propio corpus (no se importa ningún criterio externo, sólo
se elimina la contradicción interna) y se reevalúa el sistema sin tocarlo.
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad

jm = evalkit.load_jumper('lab/jumper_v2.py')

def alinear(name):
    corpus = evalkit.CORPUS_LOADERS[name]()
    filas = []
    for verso, gold in corpus:
        if not gold:
            filas.append((verso, gold, None)); continue
        al = tonicidad.analisis_alineado(jm, verso, gold)
        if al is None:
            filas.append((verso, gold, None)); continue
        cand, arte = al
        lex = tonicidad.acentos_lexicos(jm, cand, arte)
        reclamos = collections.Counter(p for _, p, _, _ in lex)
        filas.append((verso, gold, (lex, reclamos)))
    return corpus, filas

for name in ['adso100', 'adso', 'carvajal']:
    corpus, filas = alinear(name)
    # tasa de tonicidad por tipo de palabra
    tab = collections.defaultdict(lambda: [0, 0])
    for verso, gold, al in filas:
        if not al: continue
        lex, reclamos = al
        for palabra, pos, i, n in lex:
            if i == n-1 or reclamos[pos] > 1: continue
            w = jm.sin_marcas(palabra)
            tab[w][0] += 1
            tab[w][1] += pos in set(gold)
    mayoria = {w: (k/n >= 0.5) for w, (n, k) in tab.items()}

    gold_reg, cambios = [], 0
    for verso, gold, al in filas:
        if not al:
            gold_reg.append(gold); continue
        lex, reclamos = al
        g = set(gold)
        for palabra, pos, i, n in lex:
            if i == n-1 or reclamos[pos] > 1: continue
            w = jm.sin_marcas(palabra)
            quiere = mayoria[w]
            if quiere and pos not in g:
                g.add(pos); cambios += 1
            elif not quiere and pos in g:
                g.discard(pos); cambios += 1
        gold_reg.append(sorted(g))

    acc0, rows, _ = evalkit.evaluate(jm, corpus)
    acc1 = sum(1 for r, gr in zip(rows, gold_reg) if r[2] == gr) / len(corpus)
    n_versos_tocados = sum(1 for (v, g, _), gr in zip(filas, gold_reg) if list(g) != list(gr))
    print(f"{name:9s} acc contra gold ORIGINAL     = {acc0:.4f}")
    print(f"{name:9s} acc contra gold REGULARIZADO = {acc1:.4f}   ({acc1-acc0:+.4f})")
    print(f"          {cambios} acentos cambiados en {n_versos_tocados} versos "
          f"({n_versos_tocados/len(corpus)*100:.1f}% del corpus)\n")
