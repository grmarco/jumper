"""Contrasta reglas contextuales candidatas contra la anotación observada."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad

jm = evalkit.load_jumper('lab/jumper_v2.py')
DET = {'el','la','lo','los','las','un','una','unos','unas','mi','tu','su','mis','tus','sus',
       'nuestro','nuestra','vuestro','vuestra','este','esta','ese','esa','aquel','aquella','cuyo','cuya'}

def recoger(name):
    corpus = evalkit.CORPUS_LOADERS[name]()
    out = []
    for verso, gold in corpus:
        if not gold: continue
        al = tonicidad.analisis_alineado(jm, verso, gold)
        if al is None: continue
        lex = tonicidad.acentos_lexicos(jm, al[0], al[1])
        rec = collections.Counter(p for _, p, _, _ in lex)
        pal = [jm.sin_marcas(p) for p, _, _, _ in lex]
        for j, (palabra, pos, i, n) in enumerate(lex):
            if i == n-1 or rec[pos] > 1: continue
            out.append((jm.sin_marcas(palabra), pos in set(gold), j, pal))
    return out

datos = {n: recoger(n) for n in ['adso100','adso','carvajal']}

REGLAS = [
    ("aun + 'no'          ", lambda w,j,p: w=='aun' and j+1<len(p) and p[j+1]=='no'),
    ("aun (resto)         ", lambda w,j,p: w=='aun' and not (j+1<len(p) and p[j+1]=='no')),
    ("bajo + determinante ", lambda w,j,p: w=='bajo' and j+1<len(p) and p[j+1] in DET),
    ("bajo (resto)        ", lambda w,j,p: w=='bajo' and not (j+1<len(p) and p[j+1] in DET)),
    ("puesto + 'que'      ", lambda w,j,p: w=='puesto' and j+1<len(p) and p[j+1]=='que'),
    ("puesto (resto)      ", lambda w,j,p: w=='puesto' and not (j+1<len(p) and p[j+1]=='que')),
    ("o en inicio de verso", lambda w,j,p: w=='o' and j==0),
    ("o (resto)           ", lambda w,j,p: w=='o' and j>0),
    ("luego + coma/final  ", lambda w,j,p: w=='luego' and j==0),
    ("luego (resto)       ", lambda w,j,p: w=='luego' and j>0),
    ("cabe (siempre)      ", lambda w,j,p: w=='cabe'),
    ("gran + sustantivo   ", lambda w,j,p: w=='gran'),
]
print(f"{'regla':22s} " + ' | '.join(f"{n:>20s}" for n in datos))
for etiqueta, f in REGLAS:
    celdas = []
    for name, filas in datos.items():
        sel = [t for w,t,j,p in filas if f(w,j,p)]
        celdas.append(f"{(sum(sel)/len(sel) if sel else float('nan')):.2f} (n={len(sel)})".rjust(20)
                      if sel else f"{'—':>20s}")
    print(f"{etiqueta:22s} " + ' | '.join(celdas))
