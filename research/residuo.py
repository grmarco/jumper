"""¿Qué queda fuera del alcance del generador y por qué?

Para cada verso irrecuperable distingue:
  - MEDIDA: ningún candidato alcanza siquiera la medida correcta -> falla el silabeo
  - TONICIDAD: hay candidatos con la medida correcta, pero ninguno con los acentos
               correctos -> falla la asignación de acento léxico
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

def main(path, name):
    jm = evalkit.load_jumper(path)
    jm.MAX_LICENCIAS = 2
    corpus = evalkit.CORPUS_LOADERS[name]()
    acc, rows, _ = evalkit.evaluate(jm, corpus)
    cat = collections.Counter()
    ejemplos = collections.defaultdict(list)
    difs = collections.Counter()
    for verso, gold, pred, silabas, etiq, good in rows:
        if good:
            cat['acertado'] += 1; continue
        arte = 0 if gold[-1] <= 11 else gold[-1] + 1
        cands = [c for c, _ in jm.generar_candidatos(verso, arte)]
        analisis = [jm.verso_silabas_acentos_tipo(c, arte, 0) for c in cands]
        if any(a[2] == gold for a in analisis):
            cat['recuperable (fallo del desambiguador)'] += 1
        elif any(a[2] and a[2][-1] == gold[-1] for a in analisis):
            cat['IRRECUPERABLE: tonicidad'] += 1
            if len(ejemplos['ton']) < 10: ejemplos['ton'].append((verso, gold, pred))
            # ¿qué acentos se desvían?
            mejor = min((a for a in analisis if a[2] and a[2][-1] == gold[-1]),
                        key=lambda a: len(set(a[2]) ^ set(gold)))
            for p in set(mejor[2]) - set(gold): difs[('sobra', p - gold[-1])] += 1
            for p in set(gold) - set(mejor[2]): difs[('falta', p - gold[-1])] += 1
        else:
            cat['IRRECUPERABLE: medida/silabeo'] += 1
            if len(ejemplos['med']) < 10: ejemplos['med'].append((verso, gold, pred))
    N = len(corpus)
    print(f"== {name} ==  acc={acc:.4f}")
    for k, v in cat.most_common():
        print(f"  {v:6d}  {v/N*100:6.2f}%  {k}")
    print("\n  ejemplos TONICIDAD:")
    for v, g, p in ejemplos['ton']: print(f"    {v.strip()[:55]:57s} gold={g} pred={p}")
    print("\n  ejemplos MEDIDA:")
    for v, g, p in ejemplos['med']: print(f"    {v.strip()[:55]:57s} gold={g} pred={p}")

main(sys.argv[1], sys.argv[2])
