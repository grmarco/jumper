# -*- coding: utf-8 -*-
"""Contrasta reglas para homógrafos cuya tilde falta en los textos áureos.

`o`/`¡oh!`, `do`/`dó`, `si`/`sí`: la ortografía moderna los distingue, los textos
del Siglo de Oro no siempre. Se busca un contexto observable que los separe.
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad

jm = evalkit.load_jumper('lab/jumper_v2.py')
DET = {'el','la','lo','los','las','un','una','unos','unas','mi','tu','su','mis','tus','sus',
       'nuestro','nuestra','vuestro','vuestra','este','esta','ese','esa','aquel','aquella'}
ABRE = set('¡¿"«(')

def recoger(name):
    corpus = evalkit.CORPUS_LOADERS[name]()
    filas = []
    for verso, gold in corpus:
        if not gold: continue
        al = tonicidad.analisis_alineado(jm, verso, gold)
        if al is None: continue
        lex = tonicidad.acentos_lexicos(jm, al[0], al[1])
        rec = collections.Counter(p for _, p, _, _ in lex)
        brutos = [t for t in verso.strip().split(' ') if t]
        pal = [jm.sin_marcas(p) for p, _, _, _ in lex]
        if len(brutos) != len(pal): continue
        for j, (palabra, pos, i, n) in enumerate(lex):
            if i == n-1 or rec[pos] > 1: continue
            filas.append({'w': jm.sin_marcas(palabra), 'tonica': pos in set(gold),
                          'j': j, 'pal': pal, 'brutos': brutos, 'verso': verso})
    return filas

DATOS = {n: recoger(n) for n in ['adso', 'carvajal']}

def prueba(objetivo, reglas):
    print(f"\n### '{objetivo}'")
    for etiqueta, f in reglas:
        for name, filas in DATOS.items():
            sel = [r for r in filas if r['w'] == objetivo and f(r)]
            if len(sel) >= 5:
                print(f"   {etiqueta:34s} {name:9s} n={len(sel):4d}  P(tónica)={sum(r['tonica'] for r in sel)/len(sel):.2f}")

def sig(r):  return r['pal'][r['j']+1] if r['j']+1 < len(r['pal']) else ''
def bruto_sig(r): return r['brutos'][r['j']+1] if r['j']+1 < len(r['brutos']) else ''
def tras_apertura(r):
    if r['j'] == 0: return r['brutos'][0][:1] in ABRE or True
    return bool(set(r['brutos'][r['j']][:1]) & ABRE)

prueba('o', [
    ('todas',                        lambda r: True),
    ('inicio de verso',              lambda r: r['j'] == 0),
    ('tras signo de apertura ¡ ¿',   lambda r: bool(set(r['brutos'][r['j']][:1]) & ABRE)),
    ('siguiente en mayúscula',       lambda r: bruto_sig(r)[:1].isupper()),
    ('siguiente es determinante',    lambda r: sig(r) in DET),
    ('NO determinante detrás',       lambda r: sig(r) not in DET),
])
prueba('do', [
    ('todas',                        lambda r: True),
    ('inicio de verso',              lambda r: r['j'] == 0),
    ('verso interrogativo',          lambda r: '?' in r['verso'] or '¿' in r['verso']),
    ('siguiente es determinante',    lambda r: sig(r) in DET),
    ('NO determinante detrás',       lambda r: sig(r) not in DET),
])
prueba('si', [
    ('todas',                        lambda r: True),
    ('inicio de verso',              lambda r: r['j'] == 0),
    ('tras coma',                    lambda r: r['brutos'][r['j']-1].endswith(',') if r['j'] else False),
    ('siguiente es determinante',    lambda r: sig(r) in DET),
])
