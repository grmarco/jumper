# -*- coding: utf-8 -*-
"""Estima P(licencia | contexto) sobre una partición de desarrollo.

Para cada punto de decisión de cada verso se mira si el análisis correcto usó o
no la licencia, y se agrega por contexto. El peso del desambiguador será el
log-odds de esa probabilidad: no es un parámetro ajustado, es una frecuencia
observada, publicable con su n.
"""
import sys, os, json, csv, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, rasgos, tonicidad

AQUI = os.path.dirname(os.path.abspath(__file__))


def descomponer(jm, cand):
    """Del candidato: dialefas (índices de palabra) y forma elegida de cada palabra."""
    toks = cand.split(' ')
    dialefas, formas, idx = set(), [], -1
    for t in toks:
        if t == '':
            dialefas.add(idx)
        else:
            idx += 1
            formas.append(t)
    return dialefas, formas


def observaciones(jm, corpus):
    """(contexto, usada) para cada punto de decisión de cada verso."""
    obs = []
    for verso, gold in corpus:
        if not gold:
            continue
        al = tonicidad.analisis_alineado(jm, verso, gold)
        if al is None:
            continue
        cand, arte = al
        dialefas, formas = descomponer(jm, cand)
        base = [p for p in jm.quitar_puntuacion(verso.lower()).strip().split(' ') if p]
        if len(formas) != len(base):
            continue
        pausa = jm.contexto_verso(verso)['pausa']
        contactos, alternativas = jm.puntos_de_decision(base, arte)
        for i in contactos:
            p = pausa[i] if i < len(pausa) else False
            obs.append((rasgos.ctx_dialefa(jm, base, i, p), i in dialefas))
        for j, alts in alternativas.items():
            ultima = (j == len(base) - 1)
            for v in alts[1:]:
                if '~' in v:
                    ctx = rasgos.ctx_dieresis(jm, v, ultima)
                elif '#' in v:
                    ctx = rasgos.ctx_sineresis(jm, v, ultima)
                else:
                    continue
                obs.append((ctx, formas[j] == v))
    return obs


def tabla(obs, alfa=1.0):
    """P(licencia | factor) con suavizado de Laplace, y su log-odds.

    Cada observación alimenta la casilla base de su tipo y una casilla por cada
    factor, de modo que todos los factores se estiman sobre el total de los
    datos y no sobre una celda cruzada escasa.
    """
    cont = collections.defaultdict(lambda: [0, 0])
    for ctx, usada in obs:
        for k in rasgos.claves(ctx):
            cont[k][0] += 1
            cont[k][1] += usada
    out = {}
    for k, (n, u) in sorted(cont.items()):
        p = (u + alfa) / (n + 2 * alfa)
        out[k] = {'n': n, 'usada': u, 'p': round(p, 5),
                  'log_odds': round(math.log(p / (1 - p)), 4)}
    return out


def autores_adso():
    d = json.load(open(os.path.join(evalkit.CORPORA, 'adso.json')))
    return [x.get('author', '?') for x in d if x.get('manually_checked') is True]


def particion_por_autor(corpus, autores, mitad=0):
    """Reparte por autor (no por verso): los versos de un autor no se dividen."""
    nombres = sorted(set(autores))
    dev = {a for i, a in enumerate(nombres) if i % 2 == mitad}
    return ([c for c, a in zip(corpus, autores) if a in dev],
            [c for c, a in zip(corpus, autores) if a not in dev])


if __name__ == '__main__':
    jm = evalkit.load_jumper(os.path.join(AQUI, 'jumper_v2.py'))
    adso = evalkit.load_adso()
    aut = autores_adso()
    dev, test = particion_por_autor(adso, aut)
    carv = evalkit.load_carvajal()
    conjuntos = {
        'adso-dev':   dev,
        'adso-full':  adso,
        'carvajal':   carv,
    }
    for nombre, c in conjuntos.items():
        t = tabla(observaciones(jm, c))
        json.dump(t, open(os.path.join(AQUI, f'pesos-{nombre}.json'), 'w'),
                  ensure_ascii=False, indent=1)
        print(f"\n=== {nombre} ({len(c)} versos) ===")
        print(f"  {'contexto':38s} {'n':>6s} {'usada':>6s} {'P':>7s} {'log-odds':>9s}")
        for k, v in sorted(t.items()):
            if v['n'] < 15 and not k.endswith('BASE'):
                continue
            print(f"  {k:38s} {v['n']:6d} {v['usada']:6d} {v['p']:7.3f} {v['log_odds']:9.3f}")
    print(f"\nautores en ADSO: {len(set(aut))}  ->  dev {len(dev)} versos / test {len(test)} versos")
