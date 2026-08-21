"""¿Predice la puntuación la dialefa? El generador tira la puntuación ANTES de
construir los candidatos, así que el desambiguador no puede saberlo hoy."""
import sys, os, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, tonicidad
jm = evalkit.load_jumper('lab/jumper_v2.py')
SIGNOS = set(':,.;–()¿?!¡—»”“«-/')

for name in ['adso', 'carvajal']:
    corpus = evalkit.CORPUS_LOADERS[name]()
    tab = collections.Counter()
    for verso, gold in corpus:
        if not gold: continue
        al = tonicidad.analisis_alineado(jm, verso, gold)
        if al is None: continue
        cand, arte = al
        # tokens del candidato: '' marca dialefa entre la palabra previa y la siguiente
        toks = cand.split(' ')
        orig = [t for t in verso.strip().split(' ') if t]
        # contactos de sinalefa del análisis base, con su índice de palabra
        base = [p for p in jm.quitar_puntuacion(verso.lower()).strip().split(' ') if p]
        if len(base) != len(orig): continue
        # ¿en qué índices hay dialefa en el candidato elegido?
        dialefas, k = set(), -1
        for t in toks:
            if t == '': dialefas.add(k)
            else: k += 1
        num = 0
        for i, palabra in enumerate(base):
            sil, ac, fac = jm.palabra_silabas_acentos(palabra)
            sig = base[i+1] if i+1 < len(base) else None
            num += sil
            if sig and jm.termina_por_vocal(palabra) and jm.empieza_por_vocal(sig) \
                    and not jm.en_hemistiquio(num, fac, arte) and not jm.yeye(sig):
                num -= 1
                puntuado = any(c in SIGNOS for c in orig[i][-2:]) or \
                           any(c in SIGNOS for c in orig[i+1][:1])
                tab[(puntuado, i in dialefas)] += 1
    for punt in (False, True):
        n = tab[(punt, False)] + tab[(punt, True)]
        if n:
            print(f"{name:9s} contacto {'CON' if punt else 'sin'} puntuación: n={n:5d}  "
                  f"P(dialefa)={tab[(punt, True)]/n:.3f}")
    print()
