# -*- coding: utf-8 -*-
"""Validación independiente del módulo de rima sobre los sonetos de ADSO.

ADSO no trae anotación de rima, pero son sonetos: su estructura se conoce sin
anotarla. Es un conjunto de validación grande, de otra época y otro anotador, y
que no ha intervenido en ninguna decisión del módulo — a diferencia de Carvajal.

Se comprueba si el análisis recupera la forma: cuartetos ABBA ABBA o ABAB ABAB,
y tercetos con dos o tres rimas.
"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, rima


def sonetos():
    datos = [x for x in json.load(open(os.path.join(evalkit.CORPORA, 'adso.json')))
             if x.get('manually_checked')]
    poemas = collections.defaultdict(list)
    for x in datos:
        poemas[(x.get('author'), x.get('poem_title'))].append(x)
    return [[evalkit.clean_text(x['line_text']) for x in v]
            for v in poemas.values() if len(v) == 14]


def diagnostico(esq):
    """Qué parte de la forma del soneto recupera el esquema."""
    e = ''.join(esq).upper()
    cuartetos, tercetos = e[:8], e[8:]
    abba = cuartetos[0] == cuartetos[3] == cuartetos[4] == cuartetos[7] and \
           cuartetos[1] == cuartetos[2] == cuartetos[5] == cuartetos[6] and \
           cuartetos[0] != cuartetos[1] and '-' not in cuartetos
    abab = cuartetos[0] == cuartetos[2] == cuartetos[4] == cuartetos[6] and \
           cuartetos[1] == cuartetos[3] == cuartetos[5] == cuartetos[7] and \
           cuartetos[0] != cuartetos[1] and '-' not in cuartetos
    ter_ok = '-' not in tercetos and 2 <= len(set(tercetos)) <= 3
    return abba or abab, ter_ok


if __name__ == '__main__':
    jm = evalkit.load_jumper('lab/jumper_v2.py')
    poemas = sonetos()
    print(f"sonetos de ADSO evaluados: {len(poemas)}\n")
    for etiqueta, yeismo in (('con yeísmo (ll = y)', True), ('sin yeísmo (ll ≠ y)', False)):
        rima.YEISMO = yeismo
        c = t = ambos = 0
        for versos in poemas:
            esq, _ = rima.esquema_de_rima(jm, versos)
            a, b = diagnostico(esq)
            c += a; t += b; ambos += (a and b)
        n = len(poemas)
        print(f"  {etiqueta:24s} cuartetos {c/n:.3f}   tercetos {t/n:.3f}   soneto completo {ambos/n:.3f}")
