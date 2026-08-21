"""¿Por qué el desambiguador elige mal cuando el candidato correcto existe?

Descompone la puntuación de los dos candidatos —el elegido y el correcto— en sus
dos términos, para ver cuál de los dos manda en la decisión equivocada.
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, patrones as P

jm = evalkit.load_jumper('lab/jumper_v2.py')

def analizar(name, mostrar=0):
    corpus = evalkit.CORPUS_LOADERS[name]()
    acc, rows, _ = evalkit.evaluate(jm, corpus)
    causas = collections.Counter()
    ejemplos = []
    for verso, gold, pred, sil, etiq, good in rows:
        if good or not gold:
            continue
        medida = gold[-1] + 1
        arte = 0 if medida <= 12 else medida
        ctx = jm.contexto_verso(verso)
        bien = elegido = None
        for cand, k in jm.generar_candidatos(verso, arte):
            _, s, a, _ = jm.verso_silabas_acentos_tipo(cand, arte, 0, ctx)
            if not a or a[-1] != gold[-1]:
                continue
            lp = P.log_prob(jm.MODELO_PATRONES, a, s)
            ll = jm.log_odds_licencias(cand, verso)
            fila = (lp + ll, lp, ll, cand, a, k)
            if a == gold and bien is None:
                bien = fila
            if elegido is None or fila[0] > elegido[0]:
                elegido = fila
        if bien is None or elegido is None or elegido[4] == gold:
            continue          # no es del cajón B según este cauce
        d_total = elegido[0] - bien[0]
        d_patron = elegido[1] - bien[1]
        d_lic = elegido[2] - bien[2]
        if abs(d_patron) > abs(d_lic):
            causas['manda el modelo de PATRONES'] += 1
        else:
            causas['mandan los pesos de LICENCIAS'] += 1
        if elegido[5] < bien[5]:
            causas['  (el correcto usa MÁS licencias)'] += 1
        elif elegido[5] > bien[5]:
            causas['  (el correcto usa MENOS licencias)'] += 1
        ejemplos.append((d_total, d_patron, d_lic, verso, gold, elegido, bien))
    print(f"\n=== {name} ===  {len(ejemplos)} versos del cajón B por este cauce")
    for k, v in causas.most_common():
        print(f"   {v:4d}  {k}")
    ejemplos.sort(key=lambda e: e[0])
    for d, dp, dl, verso, gold, el, bi in ejemplos[:mostrar]:
        print(f"\n  {verso.strip()[:56]}")
        print(f"     gold     {str(gold):26s}")
        print(f"     elegido  {str(el[4]):26s} patrón {el[1]:7.2f}  licencias {el[2]:7.2f}  = {el[0]:7.2f}   {el[3]!r}")
        print(f"     correcto {str(bi[4]):26s} patrón {bi[1]:7.2f}  licencias {bi[2]:7.2f}  = {bi[0]:7.2f}   {bi[3]!r}")
        print(f"     margen {d:.2f}  (patrón {dp:+.2f} · licencias {dl:+.2f})")

for n in ['adso', 'carvajal']:
    analizar(n, mostrar=6 if n == 'adso' else 4)
