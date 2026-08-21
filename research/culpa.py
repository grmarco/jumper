"""¿De quién es la culpa de cada verso que aún falla: del algoritmo o del gold?

  ALGORITMO  el análisis correcto es alcanzable y la anotación de ese verso es
             coherente con el uso mayoritario del propio corpus -> deberíamos acertarlo
  GOLD       la anotación de ese verso contradice el uso mayoritario del corpus
             en alguna de sus palabras -> no es aprendible
"""
import sys, os, collections, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad, techo_total as tt

jm = evalkit.load_jumper('lab/jumper_v2.py')

# marcas de verso no castellano (latín / portugués) presentes en ADSO
NO_CASTELLANO = re.compile(r'\b(in|ad|per|sit|hace|dies|est|non|qui|quod|et|cum|de[cs]ejadas|'
                           r'hoje|celebraon|nao|coram|vobis|requiescant|reqüiescant|hymene|sancte)\b', re.I)

def mayorias(name):
    datos = json.load(open('lab/tonicidad-datos.json'))[name]
    t = collections.defaultdict(lambda: [0, 0])
    for palabra, tonica, i, n, rasgos in datos:
        t[palabra][0] += 1; t[palabra][1] += tonica
    return {w: (k / n >= 0.5) for w, (n, k) in t.items() if n >= 3}

def main():
    print(f"{'corpus':10s} {'fallos':>7s} | {'ALGORITMO':>10s} {'GOLD':>8s} {'otra lengua':>12s} "
          f"{'artefacto':>10s} | {'% del corpus que es culpa del algoritmo':>40s}")
    for name in ['adso100', 'adso', 'carvajal']:
        may = mayorias(name)
        corpus = evalkit.CORPUS_LOADERS[name]()
        acc, rows, _ = evalkit.evaluate(jm, corpus)
        c = collections.Counter(); ej = collections.defaultdict(list)
        for verso, gold, pred, sil, etiq, good in rows:
            if good: continue
            if not gold:
                c['artefacto'] += 1; continue
            medida = gold[-1]; arte = 0 if medida <= 11 else medida + 1
            cands = jm.generar_candidatos(verso, arte)
            exacto = None; tonico = None; medida_ok = False
            for cand, k in cands:
                _, s, ac, _ = jm.verso_silabas_acentos_tipo(cand, arte, 0)
                if not ac or ac[-1] != medida: continue
                medida_ok = True
                if ac == gold: exacto = (cand, arte); break
                if tonico is None and set(gold) <= tt.posiciones_licenciadas(cand, arte):
                    tonico = (cand, arte)
            if exacto:
                c['ALGORITMO'] += 1   # el candidato correcto existe y no se eligió
                if len(ej['ALGORITMO']) < 4: ej['ALGORITMO'].append(verso)
                continue
            if not medida_ok:
                if NO_CASTELLANO.search(verso): c['otra lengua'] += 1
                else: c['artefacto'] += 1
                continue
            if tonico is None:
                if NO_CASTELLANO.search(verso): c['otra lengua'] += 1
                else: c['artefacto'] += 1
                continue
            # categoría C: ¿la anotación de este verso respeta el uso mayoritario?
            cand, ar = tonico
            lex = tonicidad.acentos_lexicos(jm, cand, ar)
            rec = collections.Counter(p for _, p, _, _ in lex)
            g = set(gold); anomalo = False
            for palabra, pos, i, n in lex:
                if i == n - 1 or rec[pos] > 1: continue
                w = jm.sin_marcas(palabra)
                if w in may and may[w] != (pos in g):
                    anomalo = True; break
            if anomalo:
                c['GOLD'] += 1
                if len(ej['GOLD']) < 4: ej['GOLD'].append(verso)
            else:
                c['ALGORITMO'] += 1
                if len(ej['ALGORITMO']) < 4: ej['ALGORITMO'].append(verso)
        N = len(corpus); fallos = N - int(round(acc * N))
        print(f"{name:10s} {sum(c.values()):7d} | {c['ALGORITMO']:10d} {c['GOLD']:8d} "
              f"{c['otra lengua']:12d} {c['artefacto']:10d} | {c['ALGORITMO']/N*100:39.2f}%")
    print()

main()
