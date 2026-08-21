# -*- coding: utf-8 -*-
"""Norma de tonicidad para la escansión automática del español.

Léxico y reglas derivados del uso mayoritario observado en ADSO, ADSO100 y la
antología anotada por Antonio Carvajal, y contrastados con la descripción
fonológica estándar (Navarro Tomás, *Métrica española*; RAE, *NGLE* §§ 1.4, 19).

El criterio completo, con la evidencia y las divergencias declaradas, está en
`CRITERIO-TONICIDAD.md`. Este módulo es su forma ejecutable.
"""

# ---------------------------------------------------------------------------
# 1. CLASES ÁTONAS  (consenso de los tres corpus: <= 0.05 de apariciones tónicas)
# ---------------------------------------------------------------------------
ARTICULO_DETERMINADO = ['el', 'la', 'lo', 'los', 'las']

PREPOSICIONES = ['a', 'ante', 'con', 'contra', 'de', 'desde', 'durante', 'en', 'entre',
                 'hacia', 'hasta', 'mediante', 'para', 'por', 'sin', 'so', 'sobre', 'tras',
                 'excepto', 'salvo', 'versus']

CONJUNCIONES = ['y', 'e', 'ni', 'o', 'u', 'que', 'si', 'pero', 'mas', 'sino', 'pues',
                'porque', 'aunque', 'conque', 'como', 'cuando', 'mientras', 'aun']

PRONOMBRES_CLITICOS = ['me', 'te', 'se', 'nos', 'os', 'le', 'les']

POSESIVOS_ANTEPUESTOS = ['mi', 'mis', 'tu', 'tus', 'su', 'sus',
                         'nuestro', 'nuestra', 'nuestros', 'nuestras',
                         'vuestro', 'vuestra', 'vuestros', 'vuestras']

RELATIVOS = ['que', 'quien', 'quienes', 'cual', 'cuales', 'cuyo', 'cuya', 'cuyos', 'cuyas',
             'donde', 'adonde', 'do', 'cuanto', 'cuanta', 'cuantos', 'cuantas', 'cuan', 'tan']

TRATAMIENTOS = ['don', 'doña', 'fray', 'frey', 'san', 'sor']

CONTRACCIONES = ['al', 'del']

ATONAS = sorted(set(ARTICULO_DETERMINADO + PREPOSICIONES + CONJUNCIONES +
                    PRONOMBRES_CLITICOS + POSESIVOS_ANTEPUESTOS + RELATIVOS +
                    TRATAMIENTOS + CONTRACCIONES))

# ---------------------------------------------------------------------------
# 2. EXCEPCIONES LÉXICAS  (formas homógrafas que NO son la palabra átona)
# ---------------------------------------------------------------------------
# 'cabe' es el verbo caber en todo el material examinado (n=11, 100% tónica),
# nunca la preposición arcaica. 'incluso' y 'según' son adverbio y preposición
# tónica respectivamente.
TONICAS_SIEMPRE = ['cabe', 'incluso', 'según', 'segun']

# ---------------------------------------------------------------------------
# 3. REGLAS CONTEXTUALES  (homógrafos que sí alternan; todas contrastadas)
# ---------------------------------------------------------------------------
DETERMINANTES = set(ARTICULO_DETERMINADO + POSESIVOS_ANTEPUESTOS + [
    'un', 'una', 'unos', 'unas', 'este', 'esta', 'estos', 'estas',
    'ese', 'esa', 'esos', 'esas', 'aquel', 'aquella', 'aquellos', 'aquellas'])


def _siguiente(palabras, i):
    return palabras[i + 1] if i + 1 < len(palabras) else ''


def es_atona(palabra, i=0, palabras=None, ctx=None):
    """¿Es átona esta aparición de la palabra?

    Args:
        palabra (str): la palabra, ya normalizada (minúsculas, sin puntuación)
        i (int): su posición en el verso
        palabras (list): el verso completo, para las reglas contextuales
        ctx (dict): contexto del verso original ('interrogativo', 'pausa')
    Returns:
        bool
    """
    palabras = palabras if palabras is not None else [palabra]
    ctx = ctx or {}
    sig = _siguiente(palabras, i)

    # 'do' relativo (= donde) es átono; 'dó' interrogativo es tónico. Los textos
    # áureos no siempre escriben la tilde, pero el signo de interrogación del
    # verso la delata: 0.79 de apariciones tónicas frente a 0.065 en el resto.
    if palabra == 'do':
        return not ctx.get('interrogativo', False)

    if palabra in TONICAS_SIEMPRE:
        return False

    # 'aun' (= incluso) es átona; 'aún' (= todavía) es tónica. Los corpus no
    # siempre escriben la tilde: ante negación la lectura es siempre 'todavía'.
    if palabra == 'aun':
        return sig != 'no'
    if palabra == 'aún':
        return False

    # 'bajo': preposición ante determinante; adjetivo o verbo en los demás casos.
    if palabra == 'bajo':
        return sig in DETERMINANTES

    # 'puesto que' es locución conjuntiva; 'puesto' solo es sustantivo/participio.
    if palabra == 'puesto':
        return sig == 'que'

    # 'luego' conjunción ilativa (átona) sólo en posición inicial absoluta;
    # adverbio temporal (tónico) en el resto. Contraste 0.50 vs 0.97.
    if palabra == 'luego':
        return i == 0

    return palabra in ATONAS


# ---------------------------------------------------------------------------
# 4. DIVERGENCIAS DECLARADAS  (los corpus no coinciden; se fija criterio)
# ---------------------------------------------------------------------------
# palabra -> (criterio adoptado, corpus que se aparta, motivo)
DIVERGENCIAS = {
    'tan':       ('átona',  'Carvajal (0.80)',  'cuantificador proclítico; ADSO n=329 al 0.01'),
    'nuestro*':  ('átona',  'Carvajal (0.86-1.00)', 'posesivo antepuesto = proclítico'),
    'vuestro*':  ('átona',  'ADSO (0.12-0.20)', 'misma clase que nuestro*'),
    'mientras':  ('átona',  'Carvajal (0.75)',  'conjunción'),
    'cuando':    ('átona',  'Carvajal (0.29)',  'conjunción/relativo'),
    'donde':     ('átona',  'Carvajal (0.28)',  'relativo'),
    'cual':      ('átona',  'Carvajal (0.56)',  'relativo'),
    'cuanto':    ('átona',  'Carvajal (0.55)',  'relativo'),
    'cuyo*':     ('átona',  'Carvajal (0.50-1.00)', 'relativo posesivo'),
    'no':        ('tónica', 'Carvajal (0.75)',  'adverbio con acento propio; ADSO n=908 al 1.00'),
    'un/una':    ('tónica', 'Carvajal (0.73/0.89)', 'ADSO n=429 al 1.00'),
    'ti':        ('tónica', 'Carvajal (0.57)',  'pronombre tónico por definición'),
    'cada':      ('tónica', 'Carvajal (0.41)',  'ADSO n=40 al 1.00'),
    'oh':        ('tónica', 'ADSO100 (0.00)',   'SIN RESOLVER: ADSO 0.60, Carvajal 0.63, '
                                                'ADSO100 0.00 uniforme. Ver el criterio.'),
}
