"""¿Cuánto del acierto viene del contexto del poema y cuánto del verso solo?"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit
jm = evalkit.load_jumper('lab/jumper_v2.py')

print(f"{'':34s} {'adso100':>9s} {'adso':>9s} {'carvajal':>9s}")
res = {}
for modo in ('con contexto (actual)', 'verso solo, sin desambiguar'):
    fila = []
    for name in ['adso100', 'adso', 'carvajal']:
        corpus = evalkit.CORPUS_LOADERS[name]()
        if modo.startswith('con contexto'):
            acc = evalkit.evaluate(jm, corpus)[0]
        else:
            ok = sum(1 for v, g in corpus
                     if jm.verso_silabas_acentos_tipo(v, 0, 0)[2] == g)
            acc = ok / len(corpus)
        fila.append(acc)
    res[modo] = fila
    print(f"{modo:34s} " + ' '.join(f"{a:9.4f}" for a in fila))
print(f"{'aporte del contexto':34s} " +
      ' '.join(f"{a-b:+9.4f}" for a, b in zip(res['con contexto (actual)'],
                                              res['verso solo, sin desambiguar'])))

print()
for etiqueta, plano in (('verso solo, probabilístico', False),
                        ('verso solo, prior de medida plano', True)):
    jm.PRIOR_MEDIDA_PLANO = plano
    fila = []
    for name in ['adso100', 'adso', 'carvajal']:
        corpus = evalkit.CORPUS_LOADERS[name]()
        ok = sum(1 for v, g in corpus if jm.escandir_verso(v)[3] == g)
        fila.append(ok / len(corpus))
    print(f"{etiqueta:34s} " + ' '.join(f"{a:9.4f}" for a in fila))
