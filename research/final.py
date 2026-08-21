import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit, particiones
AQUI = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(AQUI, 'jumper_v2.py')
_, ad_test = particiones.adso(); _, cv_test = particiones.carvajal()
CONJ = {'adso100': evalkit.load_adso100(), 'ADSO test*': ad_test, 'Carv test*': cv_test,
        'adso': evalkit.load_adso(), 'carvajal': evalkit.load_carvajal()}
def perfil(patch=None):
    jm = evalkit.load_jumper(V2)
    if patch: patch(jm)
    return {n: evalkit.evaluate(jm, c)[:2] for n, c in CONJ.items()}
def orig(jm): jm.MEJORAS['politica'] = 'original'
ref = perfil(orig)
cur = perfil(None)
print(f"{'':22s}" + ''.join(f"{n:>22s}" for n in CONJ))
print(f"{'heurística original':22s}" + ''.join(f"{ref[n][0]:>22.4f}" for n in CONJ))
line = f"{'patrón medido':22s}"
for n in CONJ:
    f = sum(1 for a,b in zip(ref[n][1],cur[n][1]) if b[5] and not a[5])
    b_ = sum(1 for a,b in zip(ref[n][1],cur[n][1]) if a[5] and not b[5])
    line += f"{cur[n][0]:.4f} {cur[n][0]-ref[n][0]:+.4f} +{f}/-{b_}".rjust(22)
print(line)
print("\n* conjuntos reservados: los pesos y los patrones se estimaron sólo en la mitad de desarrollo")
