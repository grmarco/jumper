"""Descomposición completa del camino hasta el 100 %.

Para cada verso fallado se pregunta, en cascada:
  B) ¿existe un candidato con EXACTAMENTE el patrón del gold?      -> falla el desambiguador
  C) ¿existe uno con la medida correcta y en el que cada acento del
     gold caiga en la sílaba tónica de alguna palabra?             -> falla la TONICIDAD
  D) ¿existe uno con la medida correcta, pero el gold acentúa una
     sílaba que ninguna palabra puede acentuar?                    -> acentuación interna de palabra
  E) ¿ni siquiera se alcanza la medida?                            -> silabeo / licencias
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

jm = evalkit.load_jumper('lab/jumper_v2.py')


def posiciones_licenciadas(cand, arte):
    """Sílabas que ALGUNA palabra del verso puede acentuar (incluye -mente)."""
    verso_op = [p for p in jm.quitar_puntuacion(cand.lower()).strip().split(' ')]
    num = 0
    pos = set()
    for i, palabra in enumerate(verso_op):
        if not palabra:
            continue
        silabas, acento, factor = jm.palabra_silabas_acentos(palabra)
        sig = None if i == len(verso_op) - 1 else verso_op[i + 1]
        num += silabas
        # una palabra sin vocales no aporta posición acentual
        if acento is not None:
            pos.add(num - (silabas - acento))
        # acento secundario de los adverbios en -mente
        if palabra[-5:] == 'mente' and len(palabra) > 5:
            base = palabra.replace('mente', '')
            sb, ab, _ = jm.palabra_silabas_acentos(base)
            pos.add(num - (sb - ab) - 2)
        if sig and jm.termina_por_vocal(palabra) and jm.empieza_por_vocal(sig) \
                and not jm.en_hemistiquio(num, factor, arte) and not jm.yeye(sig):
            num -= 1
        if arte > 0 and palabra not in jm.atonas and jm.en_hemistiquio(num, factor, arte):
            num += factor
    return pos


def main():
    print(f"{'corpus':10s} {'A acierta':>11s} {'B desamb.':>11s} {'C tonicidad':>13s} "
          f"{'D acento palabra':>18s} {'E silabeo':>11s} | {'TECHO A+B+C':>13s}")
    for name in ['adso100', 'adso', 'carvajal']:
        corpus = evalkit.CORPUS_LOADERS[name]()
        acc, rows, _ = evalkit.evaluate(jm, corpus)
        c = collections.Counter()
        ejemplos = collections.defaultdict(list)
        for verso, gold, pred, silabas, etiq, good in rows:
            if good:
                c['A'] += 1; continue
            if not gold:
                c['E'] += 1; continue
            medida = gold[-1]
            arte = 0 if medida <= 11 else medida + 1
            cands = jm.generar_candidatos(verso, arte)
            exacto = medida_ok = tonicidad_ok = False
            for cand, k in cands:
                _, sil, ac, _ = jm.verso_silabas_acentos_tipo(cand, arte, 0)
                if not ac or ac[-1] != medida:
                    continue
                medida_ok = True
                if ac == gold:
                    exacto = True; break
                if set(gold) <= posiciones_licenciadas(cand, arte):
                    tonicidad_ok = True
            if exacto:      c['B'] += 1
            elif tonicidad_ok: c['C'] += 1
            elif medida_ok:
                c['D'] += 1
                if len(ejemplos['D']) < 6: ejemplos['D'].append((verso, gold, pred))
            else:
                c['E'] += 1
                if len(ejemplos['E']) < 6: ejemplos['E'].append((verso, gold, pred))
        N = len(corpus)
        techo = (c['A'] + c['B'] + c['C']) / N
        print(f"{name:10s} {c['A']/N*100:10.2f}% {c['B']/N*100:10.2f}% {c['C']/N*100:12.2f}% "
              f"{c['D']/N*100:17.2f}% {c['E']/N*100:10.2f}% | {techo*100:12.2f}%")
        for k in ('D', 'E'):
            for v, g, p in ejemplos[k]:
                print(f"     [{k}] {v.strip()[:56]:58s} gold={g}")
    print()


if __name__ == '__main__':
    main()
