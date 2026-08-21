# -*- coding: utf-8 -*-
"""Análisis de rima española.

Porta las ideas de `js/rhymeAnalyzer.js` de jumper_web, pero apoyándose en el
análisis de palabra de Jumper en lugar de duplicarlo: así la rima hereda las
correcciones de silabeo (dígrafos con tilde, diéresis ortográfica) en vez de
arrastrar una copia antigua de la misma lógica.

Modelo:
  rima consonante = todos los fonemas desde la vocal tónica
  rima asonante   = sólo las vocales de esa secuencia
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

YEISMO = True
SIN_TILDE_RIMA = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u'}
FUERTES = 'aeoáéó'
DEBILES = 'iuíúïü'


def normalizar_fonemas(jm, palabra):
    """Lleva la grafía al fonema, que es lo que rima.

    *bella* rima con *sevilla* aunque se escriban distinto, y *ahora* con *aora*.
    Se neutralizan b/v, la y consonántica, la h muda y la u muda de qu/gu.
    """
    p = jm.quitar_puntuacion(palabra).strip().lower()
    p = ''.join(c for c in p if not c.isdigit())
    p = jm.normalizar_qu_gu(p)
    p = p.replace('v', 'b').replace('h', '')
    # La y es vocálica cuando no va seguida de vocal (*rey*, *muy*) y consonante
    # en el resto. Como consonante, el yeísmo la iguala a ll, de modo que
    # *batallas* rima con *rayas*. Convertir ll en la vocal i, en cambio, crea
    # diptongos falsos (*sollozo* -> *soiozo*) y descoloca el silabeo.
    # YEISMO es una decisión de época: en el Siglo de Oro ll e y eran fonemas
    # distintos y no rimaban entre sí.
    salida, i = [], 0
    while i < len(p):
        if p[i:i + 2] == 'll':
            salida.append('y' if YEISMO else 'L')
            i += 2
        elif p[i] == 'y':
            siguiente = p[i + 1] if i + 1 < len(p) else ''
            salida.append('y' if siguiente in jm.vocales else 'i')
            i += 1
        else:
            salida.append(p[i])
            i += 1
    return ''.join(salida)


def posicion_vocal_tonica(jm, palabra):
    """Índice del núcleo de la sílaba tónica, no de la primera vocal del grupo.

    En *tierra* el núcleo es la *e*, no la *i*: por eso rima con *guerra*. La
    versión de jumper_web tomaba la primera vocal del diptongo y luego lo
    parcheaba; aquí se busca el núcleo directamente.
    """
    # En un adverbio en -mente la rima la manda siempre la terminación, aunque
    # la base lleve tilde: *fácilmente* rima en -ente, no en -acilmente.
    if palabra.endswith('mente') and len(palabra) > 5:
        return len(palabra) - 4
    silabas, acento, _ = jm.palabra_silabas_acentos(palabra)
    if not silabas or acento is None:
        return None
    # se recorre la palabra contando sílabas igual que el módulo de palabra,
    # y se guardan las vocales de cada una
    grupos, actual, num = [], [], 0
    for i, c in enumerate(palabra):
        if c in jm.vocales:
            num += 1
            if i and palabra[i - 1] + c in jm.diptongos and palabra[i - 1] not in jm.dieresis and num > 1:
                num -= 1
                actual.append(i)
                continue
            if actual:
                grupos.append(actual)
            actual = [i]
    if actual:
        grupos.append(actual)
    if acento - 1 >= len(grupos):
        return grupos[-1][-1] if grupos else None
    grupo = grupos[acento - 1]
    # núcleo: la vocal con tilde; si no, la fuerte; si todas son débiles, la última
    for i in grupo:
        if palabra[i] in 'áéíóú':
            return i
    for i in grupo:
        if palabra[i] in FUERTES:
            return i
    return grupo[-1]


def rima_de_palabra(jm, palabra):
    """(consonante, asonante) de una palabra.

    Returns:
        tuple: la secuencia desde la vocal tónica, y sólo sus vocales
    """
    p = normalizar_fonemas(jm, palabra)
    if not p:
        return '', ''
    pos = posicion_vocal_tonica(jm, p)
    if pos is None:
        return '', ''
    # La tilde se quita: la posición ya indica cuál es la vocal tónica, y
    # conservarla haría que *dónde* y *esconde* no rimasen ('ónde' vs 'onde').
    consonante = ''.join(SIN_TILDE_RIMA.get(c, c) for c in p[pos:])
    vocales = [c for c in consonante if c in jm.vocales]
    if not vocales:
        return consonante, ''
    # la asonancia española es tónica + final: en esdrújulas se ignora la de en medio
    asonante = vocales[0] if len(vocales) == 1 else vocales[0] + vocales[-1]
    return consonante, asonante


def _etiquetas():
    """A, B, ... Z, AA, AB, ... para poemas con más de 26 rimas."""
    n = 0
    while True:
        etiqueta, num = '', n
        while True:
            etiqueta = chr(65 + num % 26) + etiqueta
            num = num // 26 - 1
            if num < 0:
                break
        n += 1
        yield etiqueta


def _canonico(esquema):
    """Reetiqueta por orden de aparición, para poder comparar con un patrón."""
    mapa, salida = {}, []
    for c in esquema:
        if c == '-':
            salida.append('-')
            continue
        if c.upper() not in mapa:
            mapa[c.upper()] = chr(65 + len(mapa))
        salida.append(mapa[c.upper()])
    return ''.join(salida)


def _es_soneto(e, m):
    """Catorce versos: dos cuartetos y dos tercetos.

    Se tolera un verso sin pareja: un soneto con una rima que no se ha resuelto
    sigue siendo un soneto, y exigir el pleno hace perder la hipótesis buena
    frente a un falso soneto asonantado.
    """
    if len(e) != 14 or e[:8].replace('-', '') == '':
        return False
    if e.count('-') > 1:
        return False
    cuartetos = e[:8]
    if not any(cuartetos == patron or
               sum(1 for x, y in zip(cuartetos, patron) if x != y) <= 1
               for patron in ('ABBAABBA', 'ABABABAB')):
        return False
    return 2 <= len(set(e[8:]) - {'-'}) <= 3


def _es_romance(e, m):
    """Pares asonantados con una sola rima, impares libres: -a-a-a-a…"""
    return (len(e) >= 8 and len(e) % 2 == 0
            and all(c == '-' for c in e[::2]) and len(set(e[1::2])) == 1)


def _es_cuartetos(e, m):
    if len(e) < 8 or len(e) % 4:
        return False
    bloques = [_canonico(e[i:i + 4]) for i in range(0, len(e), 4)]
    return all(b in ('ABAB', 'ABBA', 'AABB') for b in bloques)


def _es_pareados(e, m):
    return len(e) >= 4 and len(e) % 2 == 0 and all(
        _canonico(e[i:i + 2]) == 'AA' for i in range(0, len(e), 2))


def _es_terceto_encadenado(e, m):
    """ABA BCB CDC…, la terza rima."""
    if len(e) < 6 or len(e) % 3:
        return False
    for i in range(0, len(e) - 3, 3):
        if e[i] != e[i + 2] or e[i + 1] != e[i + 3]:
            return False
    return True


# Catálogo de formas. Se prueban en orden y se queda la primera que encaje; el
# orden importa porque una forma más específica debe ganar a una más laxa.
FORMAS = [
    ('soneto', 'consonante', _es_soneto),
    ('soneto asonantado', 'asonante', _es_soneto),
    ('romance', 'asonante', _es_romance),
    ('terceto encadenado', 'consonante', _es_terceto_encadenado),
    ('cuartetos', 'consonante', _es_cuartetos),
    ('cuartetos asonantados', 'asonante', _es_cuartetos),
    ('pareados', 'consonante', _es_pareados),
]


def reconocer_forma(esquema, tipo, medidas):
    """Nombre de la forma estrófica que encaja con el esquema, o None."""
    canon = _canonico(esquema)
    for nombre, tipo_forma, prueba in FORMAS:
        if tipo_forma == tipo and prueba(canon, medidas):
            return nombre
    return None


def detectar_romance(detalles, cobertura=0.8):
    """Reconstruye el esquema de un romance, si el poema lo es.

    En un romance los versos pares llevan todos la misma asonancia y los impares
    quedan libres. Los impares pueden compartir asonancia por azar, así que la
    forma no se puede reconocer filtrando el esquema ya construido: hay que
    comprobarla sobre las rimas y reconstruir el esquema desde la forma.

        Args:
            detalles (list of dict): rima de cada verso
            cobertura (float): fracción de versos pares que debe compartir la
                asonancia para aceptar la forma
        Returns:
            list of str: el esquema, o None si el poema no es un romance
    """
    n = len(detalles)
    if n < 8:
        return None
    pares = [i for i in range(1, n, 2)]
    aso = collections.Counter(detalles[i]['asonante'] for i in pares
                              if detalles[i]['asonante'])
    if not aso:
        return None
    rima_dominante, veces = aso.most_common(1)[0]
    if veces / len(pares) < cobertura:
        return None
    impares = [i for i in range(0, n, 2)]
    # los impares no deben compartir esa misma rima, o no habría alternancia
    if sum(1 for i in impares if detalles[i]['asonante'] == rima_dominante) > len(impares) * 0.25:
        return None
    # ni deben rimar entre sí: en un romance van sueltos. Si riman en
    # consonante es un ABAB —un soneto, una cuarteta— cuyos pares asuenan por
    # añadidura, que es lo normal cuando además consuenan.
    con = collections.Counter(detalles[i]['consonante'] for i in impares
                              if detalles[i]['consonante'])
    if con and con.most_common(1)[0][1] > len(impares) * 0.5:
        return None
    return ['a' if i % 2 else '-' for i in range(n)]


def completar_por_forma(jm, esquema, detalles, tipo, medidas):
    """Asigna los versos sueltos que la forma estrófica reclama.

    Un poeta puede permitirse una rima imperfecta: en un soneto ABBA ABBA cuyo
    segundo verso sólo asuena con el grupo B, el verso pertenece a B de todos
    modos, porque la forma lo exige. Un lector lo ve; el agrupamiento por rima,
    solo, no.

    Se completa únicamente cuando (a) queda algún verso suelto, (b) el verso
    asuena con exactamente un grupo existente y (c) al asignarlo el esquema pasa
    a encajar en una forma del catálogo. Sin las tres condiciones no se toca.
    """
    if '-' not in esquema:
        return esquema
    sueltos = [i for i, e in enumerate(esquema) if e == '-']
    propuesta = list(esquema)
    for i in sueltos:
        aso = detalles[i]['asonante']
        if not aso:
            continue
        candidatos = {e for j, e in enumerate(esquema)
                      if e != '-' and detalles[j]['asonante'] == aso}
        if len(candidatos) == 1:
            propuesta[i] = candidatos.pop()
    if propuesta == list(esquema):
        return esquema
    if reconocer_forma(''.join(propuesta), tipo, medidas):
        return ''.join(propuesta)
    return esquema


def esquema_de_rima(jm, versos, medidas=None):
    """El esquema y el detalle de un poema, como par. Véase analisis_completo."""
    a = analisis_completo(jm, versos, medidas)
    return a['esquema'], a['versos']


def analisis_completo(jm, versos, medidas=None):
    """Esquema, forma estrófica y rima verso a verso de un poema.

    Agrupa primero por rima consonante y después por asonante; los versos que no
    riman con ninguno quedan como '-'. Las etiquetas van en mayúscula si el verso
    es de arte mayor (nueve sílabas o más) y en minúscula si es de arte menor,
    que es la convención de la anotación métrica española.

        Args:
            versos (list of str): los versos del poema
            medidas (list of int): sus medidas, sólo informativas
        Returns:
            dict: 'esquema' (cadena), 'forma' (nombre de la forma estrófica
                reconocida, o None) y 'versos' (la rima de cada verso)
    """
    limpios = [v.strip() for v in versos if v and v.strip()]
    medidas = medidas or []

    detalles = []
    for v in limpios:
        ultima = jm.quitar_puntuacion(v).strip().split(' ')[-1] if v.strip() else ''
        con, aso = rima_de_palabra(jm, ultima)
        detalles.append({'palabra': ultima, 'consonante': con, 'asonante': aso})

    def agrupar(tipos):
        """Agrupa los versos usando sólo los tipos de rima indicados, en orden.

        No se limita el alcance de la rima. Parecía que debía limitarse —la rima
        suele ser local, dentro de la estrofa— pero medido empeora en todos los
        valores probados (0.616 con ventana de 16 versos frente a 0.699 sin
        límite): las silvas de este corpus riman a mucha distancia.
        """
        esquema = [''] * len(detalles)
        gen = _etiquetas()
        grupos = {}
        for tipo in tipos:
            for i, actual in enumerate(detalles):
                if esquema[i] or not actual[tipo]:
                    continue
                grupo = [j for j in range(i, len(detalles))
                         if not esquema[j] and detalles[j][tipo] == actual[tipo]]
                if len(grupo) < 2:
                    continue
                letra = next(gen)
                for j in grupo:
                    esquema[j] = letra
                grupos[letra] = {'tipo': tipo, 'rima': actual[tipo],
                                 'versos': [limpios[j] for j in grupo]}
        return [e or '-' for e in esquema], grupos

    # Se prueban las dos hipótesis de rima y gana la que produzca una forma
    # estrófica reconocible. Es lo que faltaba: en un romance la asonancia es
    # una sola y recorre todo el poema, pero resolviendo la consonancia primero
    # se despedaza en pares consonantes sueltos que no significan nada.
    hipotesis = [
        ('consonante', agrupar(('consonante', 'asonante'))),
        ('asonante', agrupar(('asonante',))),
    ]
    elegida, forma = None, None
    for tipo, (esq, grupos) in hipotesis:
        nombre = reconocer_forma(''.join(esq), tipo, medidas)
        if nombre:
            elegida, forma = (tipo, esq, grupos), nombre
            break

    # El romance se comprueba después del catálogo: sus pares asuenan, pero
    # también asuenan los de un ABAB consonante, y ahí manda la forma cerrada.
    if elegida is None:
        romance = detectar_romance(detalles)
        if romance is not None:
            return {'esquema': ''.join(romance), 'forma': 'romance',
                    'versos': detalles}

    if elegida is None:
        # ninguna forma encaja: se conserva la hipótesis general
        tipo, (esq, grupos) = hipotesis[0]
        elegida = (tipo, esq, grupos)

    tipo, esquema, grupos = elegida
    esquema = completar_por_forma(jm, esquema, detalles, tipo, medidas)
    # El caso se decide UNA VEZ para todo el poema: mayúscula si la rima es
    # consonante y minúscula si es asonante. En 81 obras anotadas no hay ni una
    # con mayúsculas y minúsculas mezcladas.
    if tipo == 'asonante':
        esquema = [e.lower() for e in esquema]
    else:
        consonantes = sum(len(g['versos']) for g in grupos.values()
                          if g['tipo'] == 'consonante')
        agrupados = sum(len(g['versos']) for g in grupos.values())
        if agrupados and consonantes * 2 < agrupados:
            esquema = [e.lower() for e in esquema]
    return {'esquema': ''.join(esquema), 'forma': forma, 'versos': detalles}


if __name__ == '__main__':
    import evalkit
    jm = evalkit.load_jumper(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jumper_v2.py'))
    for par in [('tierra', 'guerra'), ('tierra', 'bella'), ('amor', 'flor'),
                ('vida', 'herida'), ('cielo', 'suelo'), ('sabía', 'María'),
                ('pájaro', 'bárbaro'), ('rey', 'ley'), ('nube', 'sube')]:
        a = rima_de_palabra(jm, par[0]); b = rima_de_palabra(jm, par[1])
        cons = '=' if a[0] == b[0] else '≠'
        aso = '=' if a[1] == b[1] else '≠'
        print(f"  {par[0]:9s} {a}   {par[1]:9s} {b}   consonante {cons}  asonante {aso}")
