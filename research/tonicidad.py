"""Estudio sistemático de la tonicidad tal y como la anotan los corpus.

Para cada aparición de cada palabra: se localiza la sílaba donde caería su
acento léxico dentro del análisis CORRECTO del verso (el candidato cuya medida
coincide con la del gold y cuyos acentos más se le parecen) y se comprueba si el
gold marca acento ahí. Así se obtiene, por tipo de palabra, la proporción de
veces que el anotador la considera tónica.
"""
import sys, os, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit


def analisis_alineado(jm, verso, gold):
    """Devuelve el candidato cuya medida coincide con el gold y mejor lo aproxima."""
    medida = gold[-1]
    arte = 0 if medida <= 11 else medida + 1
    mejor, mejor_d = None, None
    for cand, k in jm.generar_candidatos(verso, arte):
        _, sil, ac, _ = jm.verso_silabas_acentos_tipo(cand, arte, 0)
        if not ac or ac[-1] != medida:
            continue
        d = (len(set(ac) ^ set(gold)), k)
        if mejor_d is None or d < mejor_d:
            mejor_d, mejor = d, (cand, arte)
    return mejor


def acentos_lexicos(jm, cand, arte):
    """(palabra, sílaba del acento léxico) replicando el cómputo de jumper."""
    verso_op = [p for p in jm.quitar_puntuacion(cand.lower()).strip().split(' ')]
    num = 0
    out = []
    for i, palabra in enumerate(verso_op):
        if not palabra:
            continue
        silabas, acento, factor = jm.palabra_silabas_acentos(palabra)
        sig = None if i == len(verso_op) - 1 else verso_op[i + 1]
        num += silabas
        if acento is not None:
            out.append((palabra, num - (silabas - acento), i, len([p for p in verso_op if p])))
        if sig and jm.termina_por_vocal(palabra) and jm.empieza_por_vocal(sig) \
                and not jm.en_hemistiquio(num, factor, arte) and not jm.yeye(sig):
            num -= 1
        if arte > 0 and palabra not in jm.atonas and jm.en_hemistiquio(num, factor, arte):
            num += factor
    return out


def recoger(jm, name):
    corpus = evalkit.CORPUS_LOADERS[name]()
    datos = []          # (palabra, tonica_en_gold, indice, n_palabras, gold, cand)
    saltados = 0
    for verso, gold in corpus:
        if not gold:
            saltados += 1; continue
        al = analisis_alineado(jm, verso, gold)
        if al is None:
            saltados += 1; continue
        cand, arte = al
        lex = acentos_lexicos(jm, cand, arte)
        # una sílaba puede ser reclamada por dos palabras (sinalefa): en ese caso
        # no se puede saber a cuál pertenece el acento del gold, y se descarta.
        reclamos = collections.Counter(pos for _, pos, _, _ in lex)
        for palabra, pos, i, n in lex:
            if i == n - 1:      # la última palabra siempre lleva el acento final
                continue
            if reclamos[pos] > 1:
                continue
            # rasgos de contexto, todos calculables sin mirar el gold de ESTA palabra
            otros = {q for pp, q, jj, _ in lex if jj != i}
            rasgos = {
                'choque': int((pos - 1 in otros or pos + 1 in otros)
                              or (pos - 1 in gold or pos + 1 in gold)),
                'primera': int(i == 0),
                'mayus': int(any(w.lower().strip('¡¿(«"\'') == palabra and w[:1].isupper()
                                 for w in verso.split())),
                'pos_rel': round(pos / gold[-1], 2),
            }
            datos.append((jm.sin_marcas(palabra), pos in gold, i, n, rasgos))
    return datos, saltados, len(corpus)


if __name__ == '__main__':
    jm = evalkit.load_jumper('lab/jumper_v2.py')
    todo = {}
    for name in ['adso100', 'adso', 'carvajal']:
        datos, saltados, N = recoger(jm, name)
        todo[name] = datos
        tab = collections.defaultdict(lambda: [0, 0])
        for palabra, tonica, i, n, g in datos:
            tab[palabra][0] += 1
            tab[palabra][1] += tonica
        print(f"\n===== {name} =====  versos={N} (sin alinear: {saltados})  apariciones={len(datos)}  tipos={len(tab)}")
        # sistematicidad global: ¿cuántas decisiones caen en palabras que el gold trata de forma uniforme?
        tot = sis = 0
        for p, (n, t) in tab.items():
            tot += n
            r = t / n
            if r >= 0.95 or r <= 0.05:
                sis += n
        print(f"  decisiones de tonicidad en palabras tratadas de forma UNIFORME (>=95% o <=5%): {sis/tot*100:.2f}%")
        print(f"  --> masa ambigua: {100-sis/tot*100:.2f}%")
        # las palabras que más ambigüedad aportan
        amb = sorted(tab.items(), key=lambda kv: -(min(kv[1][1], kv[1][0]-kv[1][1])))
        print(f"  {'palabra':14s} {'n':>6s} {'tónicas':>8s} {'tasa':>7s}  {'coste minoritario':>18s}")
        for p, (n, t) in amb[:22]:
            print(f"  {p:14s} {n:6d} {t:8d} {t/n:7.2f}  {min(t, n-t):18d}")
    json.dump({k: [[d[0], d[1], d[2], d[3], d[4]] for d in v] for k, v in todo.items()},
              open('lab/tonicidad-datos.json', 'w'))
    print("\n(datos crudos en lab/tonicidad-datos.json)")
