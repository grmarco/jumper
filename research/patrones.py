# -*- coding: utf-8 -*-
"""La tradición métrica, medida en vez de enumerada.

`clasificar` compara el verso con una lista de patrones canónicos escrita a mano
y devuelve un ratio de solapamiento. Aquí se sustituye por la probabilidad
observada del patrón acentual, con respaldo en un modelo por posición para los
patrones que no se han visto:

    P(patrón) = [ conteo(patrón) + a * q(patrón) ] / [ N + a ]
    q(patrón) = Π_p  f_p  si p lleva acento,  (1 - f_p) si no

donde f_p es la frecuencia de acento en la posición p para versos de esa medida.
Es el conocimiento estadístico de la tradición, estimado, no postulado.
"""
import math, collections, json

ALFA = 5.0
BETA = 25.0   # fuerza del respaldo agrupado por distancia al final


def hemistiquios(patron, medida):
    """Parte un patrón de verso compuesto en sus dos hemistiquios.

    La tradición no describe el alejandrino como un patrón de 14 posiciones sino
    como dos heptasílabos (2-6 / 2-6, 3-6 / 1-4-6...). Modelarlo entero fragmenta
    los conteos; modelarlo por hemistiquios los agrupa y además permite que los
    dos hemistiquios se refuercen entre sí, porque son la misma unidad métrica.
    """
    if medida <= 11 or medida % 2:
        return None
    h = medida // 2
    a = tuple(p for p in patron if p <= h)
    b = tuple(p - h for p in patron if p > h)
    return h, a, b


def estimar(corpus):
    """Devuelve el modelo: conteos de patrón y frecuencias por posición, por medida."""
    conteo = collections.defaultdict(collections.Counter)
    total = collections.Counter()
    pos = collections.defaultdict(collections.Counter)
    # respaldo agrupado por distancia al final: el ritmo del verso español se
    # ancla en el acento final, así que las medidas raras pueden aprender de las
    # frecuentes si las posiciones se cuentan desde el final y no desde el principio
    pos_fin = collections.Counter()
    tot_fin = collections.Counter()
    for _verso, gold in corpus:
        if not gold:
            continue
        m = gold[-1] + 1
        conteo[m][tuple(gold)] += 1
        total[m] += 1
        for p in range(1, m):
            pos[m][p] += (p in gold)
            pos_fin[m - p] += (p in gold)
            tot_fin[m - p] += 1
        # los versos compuestos alimentan además el modelo de hemistiquio, donde
        # ambas mitades cuentan como ejemplos de la misma unidad métrica
        hem = hemistiquios(gold, m)
        if hem:
            h, a, b = hem
            for mitad in (a, b):
                conteo[('hemi', h)][mitad] += 1
                total[('hemi', h)] += 1
                for p in range(1, h + 1):
                    pos[('hemi', h)][p] += (p in mitad)
    return {'conteo': conteo, 'total': total, 'pos': pos,
            'pos_fin': pos_fin, 'tot_fin': tot_fin}


def log_prob(modelo, patron, medida):
    """log P(patrón | medida) con respaldo por posición.

    En versos compuestos se factoriza por hemistiquios si hay datos suficientes.
    """
    if not patron:
        return -20.0
    hem = hemistiquios(patron, medida)
    if hem:
        h, a, b = hem
        if modelo['total'].get(('hemi', h), 0) >= 200:
            return (_log_prob_simple(modelo, a, h + 1, ('hemi', h))
                    + _log_prob_simple(modelo, b, h + 1, ('hemi', h)))
    return _log_prob_simple(modelo, patron, medida, medida)


def _log_prob_simple(modelo, patron, medida, clave_modelo):
    total = modelo['total'].get(clave_modelo, 0)
    # respaldo independiente por posición
    q = 0.0
    fp = modelo['pos'].get(clave_modelo)
    pf, tf = modelo.get('pos_fin'), modelo.get('tot_fin')
    for p in range(1, medida):
        d = medida - p
        # interpolación: la frecuencia propia de la medida, respaldada por la
        # frecuencia agrupada a esa misma distancia del final
        f_g = ((pf[d] + 0.5) / (tf[d] + 1.0)) if (pf and tf.get(d)) else 0.5
        n_p = fp[p] if fp else 0
        f = (n_p + BETA * f_g) / (total + BETA)
        q += math.log(min(max(f, 1e-6), 1 - 1e-6) if p in patron
                      else min(max(1.0 - f, 1e-6), 1 - 1e-6))
    n = modelo['conteo'][clave_modelo][tuple(patron)] if total else 0
    return math.log((n + ALFA * math.exp(q)) / (total + ALFA)) if total else q


def guardar(modelo, ruta):
    def cl(m):
        return f'hemi{m[1]}' if isinstance(m, tuple) else str(m)
    json.dump({'total': {cl(k): v for k, v in modelo['total'].items()},
               'conteo': {cl(m): {'-'.join(map(str, k)) or '': v for k, v in c.items()}
                          for m, c in modelo['conteo'].items()},
               'pos': {cl(m): dict(c) for m, c in modelo['pos'].items()},
               'pos_fin': dict(modelo['pos_fin']), 'tot_fin': dict(modelo['tot_fin'])},
              open(ruta, 'w'), ensure_ascii=False)



def log_prob_medida(modelo, medida, plano=False):
    """log P(medida): cuán frecuente es esa medida en la tradición.

    Con `plano=True` se usa una distribución uniforme, para escandir sin ningún
    supuesto sobre qué metro es más común.
    """
    medidas = [k for k in modelo['total'] if not isinstance(k, tuple)]
    if plano:
        return -math.log(max(len(medidas), 1))
    n = modelo['total'].get(medida, 0)
    tot = sum(modelo['total'][k] for k in medidas)
    return math.log((n + 1.0) / (tot + len(medidas) + 1.0))


def cargar(ruta):
    """Carga el modelo desde un JSON generado por `guardar`."""
    return desde_dict(json.load(open(ruta, encoding='utf-8')))


def desde_dict(d):
    """Reconstruye el modelo desde su forma serializable."""
    def dcl(k):
        return ('hemi', int(k[4:])) if k.startswith('hemi') else int(k)
    conteo = collections.defaultdict(collections.Counter)
    for m, c in d['conteo'].items():
        for k, v in c.items():
            conteo[dcl(m)][tuple(int(x) for x in k.split('-')) if k else ()] = v
    pos = collections.defaultdict(collections.Counter)
    for m, c in d['pos'].items():
        for p, v in c.items():
            pos[dcl(m)][int(p)] = v
    return {'conteo': conteo,
            'total': collections.Counter({dcl(k): v for k, v in d['total'].items()}),
            'pos': pos,
            'pos_fin': collections.Counter({int(k): v for k, v in d.get('pos_fin', {}).items()}),
            'tot_fin': collections.Counter({int(k): v for k, v in d.get('tot_fin', {}).items()})}

if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import evalkit, particiones
    dev, _ = particiones.agrupadas()
    m = estimar(dev)
    guardar(m, 'lab/patrones-dev.json')
    for medida in (11, 14):
        c = m['conteo'][medida]
        print(f"\n=== medida {medida} — {m['total'][medida]} versos, {len(c)} patrones distintos ===")
        print("  los 10 más frecuentes:")
        for k, v in c.most_common(10):
            print(f"    {str(list(k)):26s} {v:5d}  {v/m['total'][medida]*100:5.2f}%")
        acum = sum(v for _, v in c.most_common(20))
        print(f"  los 20 más frecuentes cubren el {acum/m['total'][medida]*100:.1f}% del corpus")
