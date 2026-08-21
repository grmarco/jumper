# -*- coding: utf-8 -*-
"""Ranker lineal aprendido — REFERENCIA, no entra en el sistema.

Su única función es cuantificar cuánto rendimiento se deja sobre la mesa por
usar pesos medidos e interpretables en lugar de pesos ajustados. Perceptrón
promediado sobre pares de candidatos del mismo verso; sin dependencias.
"""
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, rasgos, patrones

AQUI = os.path.dirname(os.path.abspath(__file__))


def vector(jm, modelo, cand, k, verso, arte, silabas, acentos):
    f = collections.Counter()
    f['logP_patron'] = patrones.log_prob(modelo, acentos, silabas)
    f['ratio'] = jm.clasificar(silabas, acentos)[2]
    f['n_licencias'] = k
    for ctx in rasgos.licencias_del_candidato(jm._api(), cand, verso):
        for k in rasgos.claves(ctx):
            f[k] += 1
    f['sesgo'] = 1.0
    return f


def ejemplos(jm, modelo, corpus):
    """(vector_correcto, [vectores_incorrectos]) por verso ambiguo resoluble."""
    out = []
    for verso, gold in corpus:
        if not gold:
            continue
        medida = gold[-1] + 1
        arte = 0 if medida <= 12 else medida
        bien, mal = None, []
        for cand, k in jm.generar_candidatos(verso, arte):
            _, sil, ac, _ = jm.verso_silabas_acentos_tipo(cand, arte, 0)
            if not ac or ac[-1] != gold[-1]:
                continue
            v = vector(jm, modelo, cand, k, verso, arte, sil, ac)
            (mal.append(v) if ac != gold else bien) if ac != gold else None
            if ac == gold and bien is None:
                bien = v
        if bien is not None and mal:
            out.append((bien, mal))
    return out


def entrenar(datos, epocas=12, semilla=7):
    w = collections.defaultdict(float)
    acum = collections.defaultdict(float)
    n = 0
    rnd = random.Random(semilla)
    for _ in range(epocas):
        rnd.shuffle(datos)
        for bien, mal in datos:
            peor = max(mal, key=lambda v: sum(w[k] * x for k, x in v.items()))
            s_b = sum(w[k] * x for k, x in bien.items())
            s_m = sum(w[k] * x for k, x in peor.items())
            if s_b <= s_m:
                for k, x in bien.items():
                    w[k] += x
                for k, x in peor.items():
                    w[k] -= x
            for k in set(w):
                acum[k] += w[k]
            n += 1
    return {k: v / n for k, v in acum.items() if abs(v / n) > 1e-9}


def evaluar(w, datos):
    """Precisión del ranker: ¿puntúa el candidato correcto por encima de todos?"""
    ok = 0
    for bien, mal in datos:
        s_b = sum(w.get(k, 0.0) * x for k, x in bien.items())
        if all(s_b > sum(w.get(k, 0.0) * x for k, x in v.items()) for v in mal):
            ok += 1
    return ok / len(datos) if datos else float('nan')


def puntuar_medido(jm, modelo, datos):
    """Misma métrica para el puntuador interpretable, para poder comparar."""
    ok = 0
    for bien, mal in datos:
        def s(v):
            # mismo criterio que el sistema: base del tipo + aporte de cada factor
            total = v['logP_patron']
            for k, x in v.items():
                if '|' not in k or k.endswith('|BASE'):
                    continue
                tipo = k.split('|')[0]
                base = jm.PESOS.get(tipo + '|BASE', 0.0)
                total += x * jm.PESOS.get(k, base)
            for k, x in v.items():
                if k.endswith('|BASE'):
                    total += 0.0
            return total
        if s(bien) > max(s(v) for v in mal):
            ok += 1
    return ok / len(datos) if datos else float('nan')


if __name__ == '__main__':
    import particiones
    jm = evalkit.load_jumper(os.path.join(AQUI, 'jumper_v2.py'))
    modelo = patrones.cargar(os.path.join(AQUI, 'patrones-dev.json'))
    dev, test = particiones.agrupadas()
    d_dev = ejemplos(jm, modelo, dev)
    d_test = ejemplos(jm, modelo, test)
    print(f"versos ambiguos resolubles: {len(d_dev)} en desarrollo, {len(d_test)} en prueba")
    w = entrenar(d_dev)
    json.dump({k: round(v, 4) for k, v in sorted(w.items(), key=lambda x: -abs(x[1]))},
              open(os.path.join(AQUI, 'ranker.json'), 'w'), ensure_ascii=False, indent=1)
    print(f"\n{'':30s} {'desarrollo':>12s} {'PRUEBA':>10s}")
    print(f"{'puntuador medido (el del sistema)':30s} "
          f"{puntuar_medido(jm, modelo, d_dev):12.4f} {puntuar_medido(jm, modelo, d_test):10.4f}")
    print(f"{'ranker aprendido (referencia)':30s} "
          f"{evaluar(w, d_dev):12.4f} {evaluar(w, d_test):10.4f}")
    print("\npesos aprendidos de mayor magnitud:")
    for k, v in sorted(w.items(), key=lambda x: -abs(x[1]))[:14]:
        print(f"   {v:+9.3f}  {k}")
