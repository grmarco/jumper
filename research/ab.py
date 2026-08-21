"""A/B con recuento de versos arreglados/rotos por experimento."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

BASE = os.path.join(evalkit.ROOT, 'NewJumper', 'jumper.py')
NAMES = ['adso100', 'adso', 'carvajal']
CORPUS = {n: evalkit.CORPUS_LOADERS[n]() for n in NAMES}

def perfil(patch=None, base=BASE):
    jm = evalkit.load_jumper(base)
    if patch: patch(jm)
    out = {}
    for n in NAMES:
        acc, rows, _ = evalkit.evaluate(jm, CORPUS[n])
        out[n] = (acc, [r[5] for r in rows])
    return out

def comparar(experimentos, base=BASE):
    ref = perfil(None, base)
    print(f"{'experimento':40s}" + ''.join(f"{n:>26s}" for n in NAMES))
    print(f"{'BASE':40s}" + ''.join(f"{ref[n][0]:>26.4f}" for n in NAMES))
    for nombre, patch in experimentos:
        cur = perfil(patch, base)
        line = f"{nombre:40s}"
        for n in NAMES:
            fixed = sum(1 for a, b in zip(ref[n][1], cur[n][1]) if b and not a)
            broke = sum(1 for a, b in zip(ref[n][1], cur[n][1]) if a and not b)
            line += f"{cur[n][0]:>10.4f} {cur[n][0]-ref[n][0]:+.4f} +{fixed}/-{broke}".rjust(26)
        print(line)

def quitar_atonas(ws):
    ws = set(ws)
    return lambda jm: setattr(jm, 'atonas', [a for a in jm.atonas if a not in ws])

def anadir_atonas(ws):
    return lambda jm: setattr(jm, 'atonas', jm.atonas + list(ws))

if __name__ == '__main__':
    comparar([
        ('A +oh atona',            anadir_atonas(['oh'])),
        ('B +ay atona',            anadir_atonas(['ay'])),
        ('C +gran atona',          anadir_atonas(['gran'])),
        ('D +numerales atonos',    anadir_atonas(['dos','tres','cien','mil','cuatro','cinco','seis','siete','ocho','nueve','diez','treinta'])),
        ('E -vuestro/nuestro',     quitar_atonas(['vuestro','vuestra','vuestros','vuestras'])),
        ('F -nuestro*',            quitar_atonas(['nuestro','nuestra','nuestros','nuestras'])),
        ('G -do',                  quitar_atonas(['do'])),
        ('H -cuanto*',             quitar_atonas(['cuanto','cuanta','cuantos','cuantas','cuan'])),
        ('I sin doble acento -mente', lambda jm: None),
    ])
