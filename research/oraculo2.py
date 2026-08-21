"""Techo de cristal usando el generador de candidatos del propio módulo."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

def candidatos_legacy(jm, verso, arte):
    """Generador antiguo: ambigüedades sueltas + combinar_ambiguedades(todo)."""
    verso_op = jm.quitar_puntuacion(verso.lower()).strip().split(' ')
    versos_amb, num_silabas = [], 0
    for i, palabra in enumerate(verso_op):
        if not palabra: continue
        silabas, acento, factor = jm.palabra_silabas_acentos(palabra)
        sig = None if i == len(verso_op)-1 else verso_op[i+1]
        num_silabas += silabas
        if sig and jm.termina_por_vocal(palabra) and jm.empieza_por_vocal(sig) \
                and not jm.en_hemistiquio(num_silabas, factor, arte) and not jm.yeye(sig):
            num_silabas -= 1
            v = verso_op[:]; v.insert(i+1, ' '); versos_amb.append(' '.join(v))
        if jm.hay_hiato(palabra):
            v = verso_op[:]; v.pop(i); v.insert(i, jm.quitar_hiato(palabra)); versos_amb.append(' '.join(v))
        if jm.hay_diptongo(palabra):
            v = verso_op[:]; v.pop(i); v.insert(i, jm.separar_diptongo(palabra)); versos_amb.append(' '.join(v))
    return [verso] + jm.combinar_ambiguedades(versos_amb, True, True, True)

def techo(jm, name, modo='producto', limite=0):
    corpus = evalkit.CORPUS_LOADERS[name]()
    if limite: corpus = corpus[:limite]
    acc, rows, _ = evalkit.evaluate(jm, corpus)
    ok = alcanzable = 0
    ncand = 0
    perdidos = []
    for verso, gold, pred, silabas, etiq, good in rows:
        ok += good
        if good:
            alcanzable += 1; continue
        arte = 0 if gold[-1] <= 11 else gold[-1] + 1
        if modo == 'producto':
            cands = [c for c, _ in jm.generar_candidatos(verso, arte)]
        else:
            cands = candidatos_legacy(jm, verso, arte)
        ncand += len(cands)
        found = False
        for c in cands:
            _, s, a, _ = jm.verso_silabas_acentos_tipo(c, arte, 0)
            if a == gold:
                found = True; break
        alcanzable += found
        if not found:
            perdidos.append((verso, gold, pred))
    N = len(corpus)
    return acc, alcanzable/N, ncand/max(1, N-ok), perdidos

if __name__ == '__main__':
    jm = evalkit.load_jumper(sys.argv[1])
    modo = sys.argv[2] if len(sys.argv) > 2 else 'producto'
    for name in (sys.argv[3:] or ['adso100', 'carvajal']):
        acc, tech, nc, perdidos = techo(jm, name, modo)
        print(f"{name:9s} [{modo:8s}] sistema={acc:.4f}  TECHO={tech:.4f}  "
              f"irrecuperable={1-tech:.4f}  candidatos/verso fallado={nc:.1f}")
