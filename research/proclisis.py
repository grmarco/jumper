"""¿Depende la dialefa de la cohesión sintáctica del contacto?

Hipótesis: la sinalefa entre un proclítico y su núcleo (artículo + sustantivo,
preposición + término, conjunción + lo que siga) es casi obligatoria, mientras
que entre dos palabras plenas se deshace con más facilidad.
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad, rasgos
jm = evalkit.load_jumper('lab/jumper_v2.py')
import tonicidad_norma as norma

def clase(palabra, i, palabras):
    return 'átona' if norma.es_atona(palabra, i, palabras) else 'tónica'

tab = collections.defaultdict(lambda: [0, 0])
for name in ['adso', 'carvajal']:
    for verso, gold in evalkit.CORPUS_LOADERS[name]():
        if not gold: continue
        al = tonicidad.analisis_alineado(jm, verso, gold)
        if al is None: continue
        cand, arte = al
        toks = cand.split(' '); dial = set(); k = -1
        for t in toks:
            if t == '': dial.add(k)
            else: k += 1
        base = [p for p in jm.quitar_puntuacion(verso.lower()).strip().split(' ') if p]
        pausa = jm.contexto_verso(verso)['pausa']
        num = 0
        for i, pal in enumerate(base):
            sil, ac, fac = jm.palabra_silabas_acentos(pal)
            sig = base[i+1] if i+1 < len(base) else None
            num += sil
            if sig and jm.termina_por_vocal(pal) and jm.empieza_por_vocal(sig) \
               and not jm.en_hemistiquio(num, fac, arte) and not jm.yeye(sig):
                num -= 1
                izq = clase(pal, i, base)
                der = clase(sig, i+1, base)
                p = pausa[i] if i < len(pausa) else False
                fon = rasgos.clase_fonica(jm._api(), pal, sig)
                for k_ in [f'izquierda {izq}', f'derecha {der}',
                           f'{izq} + {der}', f'{izq} + {der} · {fon}']:
                    tab[k_][0] += 1; tab[k_][1] += (i in dial)

print(f"{'contexto':34s} {'n':>7s} {'P(dialefa)':>11s}")
base_n = tab['izquierda átona'][0] + tab['izquierda tónica'][0]
base_d = tab['izquierda átona'][1] + tab['izquierda tónica'][1]
print(f"{'(media)':34s} {base_n:7d} {base_d/base_n:11.3f}\n")
for k in sorted(tab, key=lambda x: (x.count('+'), x)):
    n, d = tab[k]
    if n >= 60 and '·' not in k:
        print(f"{k:34s} {n:7d} {d/n:11.3f}   x{(d/n)/(base_d/base_n):.2f}")
