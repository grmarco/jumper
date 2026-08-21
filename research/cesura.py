# -*- coding: utf-8 -*-
"""¿Dónde cae realmente la cesura? Búsqueda frente a imposición.

El algoritmo la sitúa en arte/2. La métrica clásica dice otra cosa: el
tridecasílabo es 7+6, el pentadecasílabo 8+7, el dodecasílabo admite 6+6, 7+5 y
8+4. Aquí se prueban TODAS las fronteras de palabra como cesura posible y se ve
cuál reproduce la medida anotada.
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit
jm = evalkit.load_jumper('lab/jumper_v2.py')


def particiones_en_cesura(verso):
    """(h1, h2, corte) para cada frontera de palabra tomada como cesura.

    Cada hemistiquio se cuenta como verso independiente: lleva su propio ajuste
    final (aguda +1, llana 0, esdrújula -1) y la sinalefa no cruza la cesura.
    """
    pal = [p for p in jm.quitar_puntuacion(verso.lower()).strip().split(' ') if p]
    salida = []
    for corte in range(1, len(pal)):
        medidas = []
        for trozo in (pal[:corte], pal[corte:]):
            n = 0
            for i, p in enumerate(trozo):
                s, a, f = jm.palabra_silabas_acentos(p)
                n += s
                sig = trozo[i + 1] if i + 1 < len(trozo) else None
                if sig and jm.termina_por_vocal(p) and jm.empieza_por_vocal(sig) \
                        and not jm.yeye(sig):
                    n -= 1
            n += jm.palabra_silabas_acentos(trozo[-1])[2]
            medidas.append(n)
        salida.append((medidas[0], medidas[1], corte))
    return salida


if __name__ == '__main__':
    corpus = evalkit.load_carvajal()
    stats = collections.defaultdict(collections.Counter)
    for verso, gold in corpus:
        if not gold:
            continue
        mg = gold[-1] + 1
        if mg <= 11:
            continue
        parts = particiones_en_cesura(verso)
        # ¿alguna partición suma la medida anotada, con hemistiquios plausibles?
        buenas = [(a, b) for a, b, _ in parts if a + b == mg and 4 <= a <= 11 and 4 <= b <= 11]
        stats[mg]['n'] += 1
        stats[mg]['con partición'] += bool(buenas)
        for a, b in buenas:
            stats[mg][f'{a}+{b}'] += 1
    print(f"{'medida':>7s} {'versos':>7s} {'con partición válida':>21s}   particiones más frecuentes")
    for m in sorted(stats):
        s = stats[m]
        if s['n'] < 5: continue
        top = [f'{k}({v})' for k, v in s.most_common() if '+' in k][:4]
        print(f"{m:7d} {s['n']:7d} {s['con partición']:12d} ({s['con partición']/s['n']*100:3.0f}%)   " + '  '.join(top))
