# -*- coding: utf-8 -*-
"""Genera `jumper.py`: un solo fichero, sin dependencias, con las tablas dentro.

Jumper se distribuye como un fichero que se descarga y funciona — el notebook de
reproducibilidad del artículo hace literalmente `wget jumper.py`. El desarrollo,
en cambio, es más cómodo con módulos separados. Este guion junta las dos cosas:
toma `jumper_v2.py` y sus módulos hermanos, inserta las tablas medidas como
literales de Python y escribe el fichero único.

    python3 construir.py [destino [destino_de_las_pruebas]]

Sin argumentos escribe `jumper.py` junto a este guion; con ellos, donde se le
diga (en el repositorio, `python3 research/construir.py jumper.py test_jumper.py`).

Con el segundo argumento escribe además la versión publicable de las pruebas:
las mismas, pero importando `jumper` en vez de cargarlo desde el laboratorio y
sin la prueba de regresión de precisión, que necesita los corpus anotados y no
se distribuyen. Se generaba a mano y se quedaba atrás.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DESTINO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, 'jumper.py')
DESTINO_PRUEBAS = sys.argv[2] if len(sys.argv) > 2 else None

CABECERA_PRUEBAS = '''# -*- coding: utf-8 -*-
"""Pruebas de Jumper. Sólo biblioteca estándar.

    python3 -m unittest test_jumper -v

GENERADO por construir.py desde el test_jumper.py que tiene al lado — no
editar a mano: los cambios se hacen allí y se regenera.
"""
import unittest

import jumper as jm
'''

CABECERA = '''# -*- coding: utf-8 -*-
"""Jumper — análisis métrico de poesía en español.

Un solo fichero, sin dependencias fuera de la biblioteca estándar.

    import jumper
    jumper.escandir_verso('Cuando la alegre y dulce primavera')
    jumper.escandir_texto(poema)

GENERADO por lab/construir.py — no editar a mano: los cambios se hacen en
lab/jumper_v2.py y en sus módulos, y se regenera.
"""
'''


def cuerpo(ruta, quitar_cabecera=True):
    """Código de un módulo, sin su docstring, sus imports ni su bloque __main__."""
    src = open(ruta, encoding='utf-8').read()
    src = re.sub(r"^# -\*- coding.*?\n", "", src)
    if quitar_cabecera:
        src = re.sub(r'^"""(?:[^"]|"(?!""))*"""\n', "", src, count=1, flags=re.S)
    src = re.sub(r"^(import|from) .*\n", "", src, flags=re.M)
    src = re.sub(r"\nif __name__ == '__main__':\n(?:.|\n)*$", "\n", src)
    src = re.sub(r"^sys\.path\.insert.*\n", "", src, flags=re.M)
    src = re.sub(r"^AQUI = .*\n", "", src, flags=re.M)
    return src.strip('\n')


def literal(nombre, ruta, comentario):
    datos = json.load(open(ruta, encoding='utf-8'))
    return f"# {comentario}\n{nombre} = {datos!r}\n"


def main():
    nucleo = open(os.path.join(AQUI, 'jumper_v2.py'), encoding='utf-8').read()

    # El envoltorio `es_atona` del núcleo sólo existe para delegar en el módulo
    # de la norma; con la norma ya dentro se llamaría a sí mismo. Se suprime
    # ANTES de quitar los prefijos, y su sitio lo ocupa la función inlineada.
    nucleo = re.sub(r"\ndef es_atona\(palabra, i=0, palabras=None, ctx=None\):\n"
                    r'    """¿Es átona esta aparición de la palabra\?\n(?:.|\n)*?'
                    r"    return palabra in atonas\n", "\n", nucleo)

    # los módulos hermanos pasan a ser secciones del mismo fichero
    nucleo = re.sub(r"try:\n    import (tonicidad_norma as _norma|rasgos as _rasgos|"
                    r"patrones as _patrones|rima as _rima)\nexcept ImportError:\n    _\w+ = None\n",
                    "", nucleo)
    # las guardas de "¿está el módulo?" sobran cuando ya está dentro, sea cual
    # sea el valor vacío que devuelvan
    nucleo = re.sub(r"    if _rima is None:\n        return [^\n]+\n", "", nucleo)
    for prefijo in ('_norma.', '_rasgos.', '_patrones.', '_rima.'):
        nucleo = nucleo.replace(prefijo, '')
    # las comprobaciones de "¿está el módulo?" sobran cuando ya está dentro
    nucleo = nucleo.replace('_norma is not None', 'True')
    nucleo = nucleo.replace('_rasgos is None or ', '')
    nucleo = nucleo.replace('_patrones is None or ', '')

    # la carga por defecto sale de los literales embebidos, no de ficheros.
    # Se borran por separado la definición y la llamada final: están en extremos
    # opuestos del fichero y un patrón que abarcase de una a otra se llevaría
    # por delante todo el módulo.
    nucleo = re.sub(r"\ndef _cargar_por_defecto\(\):\n(?:    .*\n|\n)*", "\n\n", nucleo)
    nucleo = re.sub(r"\n# Se cargan al final.*\n_cargar_por_defecto\(\)\n", "\n", nucleo)
    nucleo = re.sub(r"^_AQUI = .*\n", "", nucleo, flags=re.M)
    # los imports del núcleo se unifican con los de la cabecera
    nucleo = re.sub(r"^import (os|math|itertools|json|collections)\n", "", nucleo, flags=re.M)

    partes = [
        CABECERA,
        'import collections',
        'import itertools',
        'import json',
        'import math',
        '',
        "# " + "=" * 74,
        "# NORMA DE TONICIDAD  (ver CRITERIO-TONICIDAD.md)",
        "# " + "=" * 74,
        cuerpo(os.path.join(AQUI, 'tonicidad_norma.py')),
        '',
        "# " + "=" * 74,
        "# CONTEXTO DE LAS LICENCIAS MÉTRICAS",
        "# " + "=" * 74,
        cuerpo(os.path.join(AQUI, 'rasgos.py')),
        '',
        "# " + "=" * 74,
        "# LA TRADICIÓN MÉTRICA, MEDIDA",
        "# " + "=" * 74,
        cuerpo(os.path.join(AQUI, 'patrones.py')),
        '',
        "# " + "=" * 74,
        "# ANÁLISIS DE RIMA",
        "# " + "=" * 74,
        cuerpo(os.path.join(AQUI, 'rima.py')),
        '',
        "# " + "=" * 74,
        "# TABLAS MEDIDAS  (generadas por estimar_pesos.py y patrones.py)",
        "# " + "=" * 74,
        literal('_PESOS_EMBEBIDOS', os.path.join(AQUI, 'pesos-agrupado-dev.json'),
                'log-odds de P(licencia | contexto), medidos sobre la partición de desarrollo'),
        literal('_PATRONES_EMBEBIDOS', os.path.join(AQUI, 'patrones-dev.json'),
                'frecuencia de cada patrón acentual y respaldos por posición'),
        '',
        "# " + "=" * 74,
        "# ESCANDIDOR",
        "# " + "=" * 74,
        nucleo.strip('\n'),
        '',
        '',
        'PESOS = {k: v["log_odds"] for k, v in _PESOS_EMBEBIDOS.items()}',
        'MODELO_PATRONES = desde_dict(_PATRONES_EMBEBIDOS)',
        '',
    ]
    open(DESTINO, 'w', encoding='utf-8').write('\n'.join(partes))
    print(f"escrito {DESTINO} ({len(open(DESTINO, encoding='utf-8').read().splitlines())} líneas)")
    if DESTINO_PRUEBAS:
        pruebas()
    comprobar()


def pruebas():
    """Escribe la versión publicable de test_jumper.py."""
    src = open(os.path.join(AQUI, 'test_jumper.py'), encoding='utf-8').read()
    # la cabecera del laboratorio carga el módulo desde una ruta; la publicada
    # importa el fichero único, que es lo que tiene delante quien lo descarga
    cuerpo_pruebas = src.split("jm = evalkit.load_jumper(RUTA)\n", 1)[1]
    # la regresión de precisión necesita los corpus anotados, que no se distribuyen
    cuerpo_pruebas = re.sub(r"class PruebaRegresionPrecision(?:.|\n)*?(?=\nif __name__)",
                            "", cuerpo_pruebas)
    salida = CABECERA_PRUEBAS + cuerpo_pruebas
    open(DESTINO_PRUEBAS, 'w', encoding='utf-8').write(salida)
    n = len(re.findall(r'^    def test_', salida, re.M))
    print(f"escrito {DESTINO_PRUEBAS} ({n} pruebas, sin las que necesitan corpus)")


def comprobar():
    """Pasa la batería de pruebas sobre el fichero recién escrito.

    Pegar módulos en uno solo puede romper lo que en el fuente funciona: dos
    funciones de módulos distintos que comparten nombre pasan a pisarse, y un
    envoltorio que delegaba en su módulo se llama a sí mismo. Ha ocurrido ya
    tres veces, y siempre con las pruebas del fuente en verde. Así que la
    construcción no termina hasta que el resultado pasa las pruebas.
    """
    import subprocess
    # se comprueba con las pruebas recién escritas si se han escrito, y si no
    # con las del laboratorio. En los dos casos, contra el fichero recién hecho.
    donde = os.path.dirname(os.path.abspath(DESTINO_PRUEBAS)) if DESTINO_PRUEBAS else AQUI
    entorno = dict(os.environ, JUMPER=os.path.abspath(DESTINO),
                   PYTHONPATH=os.path.dirname(os.path.abspath(DESTINO)))
    r = subprocess.run([sys.executable, '-m', 'unittest', 'test_jumper', '-q'],
                       cwd=donde, env=entorno, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout + r.stderr, file=sys.stderr)
        raise SystemExit(f"{DESTINO} no pasa las pruebas: no se publica así")
    resumen = next((l for l in r.stderr.splitlines() if l.startswith('Ran ')), 'pruebas')
    print(f'  {resumen.strip()}, sobre el fichero generado: OK')


main()
