# -*- coding: utf-8 -*-
"""Clasificación del contexto de cada licencia métrica.

Un único módulo define los contextos, y lo usan tanto el estimador de pesos
(`estimar_pesos.py`) como el puntuador del desambiguador. Así es imposible que
se desincronicen: el peso que se aplica en tiempo de análisis es exactamente la
probabilidad medida para ese mismo contexto.
"""

SIN_TILDE = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ï': 'i', 'ü': 'u'}


def _base(c):
    return SIN_TILDE.get(c, c)


def vocales_de_contacto(jm, palabra, inicio):
    """Secuencia vocálica del extremo de la palabra que participa en la sinalefa."""
    p = jm.sin_marcas(palabra)
    if not p:
        return ''
    if inicio:
        if p[0] == 'h':
            p = p[1:]
        seq = ''
        for c in p:
            if c in jm.vocales_y:
                seq += c
            else:
                break
        return seq
    if p[-1] == 'h':
        p = p[:-1]
    seq = ''
    for c in reversed(p):
        if c in jm.vocales_y:
            seq = c + seq
        else:
            break
    return seq


def clase_fonica(jm, izq, der):
    """Clase fónica del contacto entre dos palabras. Excluyentes entre sí.

    Medido sobre 16 848 contactos: 'iguales' hace la dialefa la MITAD de probable
    (dos vocales idénticas se funden trivialmente), mientras que 'triple' y
    'tonica' la casi duplican.
    """
    vi = vocales_de_contacto(jm, izq, inicio=False)
    vd = vocales_de_contacto(jm, der, inicio=True)
    if not vi or not vd:
        return 'otro'
    if _base(vi[-1]) == _base(vd[0]):
        return 'iguales'
    if len(vi) + len(vd) >= 3:
        return 'triple'
    if vi[-1] in jm.vocales_acentuadas or vd[0] in jm.vocales_acentuadas:
        return 'tonica'
    return 'distintas'


def cohesion(jm, palabras, i):
    """Cohesión sintáctica del contacto, en términos de tonicidad.

    La sinalefa entre un proclítico y su núcleo (*la hermosa*, *y en*) es casi
    obligatoria: deshacerla partiría un grupo fónico. Entre dos palabras plenas,
    en cambio, hay frontera de palabra prosódica y la dialefa es corriente.

    Medido sobre 16 847 contactos, es el rasgo de mayor rango de los tres:
    átona+átona 0.013, átona+tónica 0.047, tónica+tónica 0.070, tónica+átona
    0.099 — un factor 7.6 entre extremos.
    """
    der = palabras[i + 1] if i + 1 < len(palabras) else ''
    izq_atona = jm.es_atona(sin_marcas_de(jm, palabras[i]), i, palabras)
    der_atona = jm.es_atona(sin_marcas_de(jm, der), i + 1, palabras)
    return ('átona' if izq_atona else 'tónica') + '+' + ('átona' if der_atona else 'tónica')


def sin_marcas_de(jm, palabra):
    return jm.sin_marcas(palabra)


def ctx_dialefa(jm, palabras, i, pausa):
    """Factores de una dialefa entre palabras[i] y palabras[i+1].

    Se devuelven por separado en vez de cruzados. Cruzar tres rasgos daba 30
    celdas para 7 727 contactos y el ruido de estimación se comía la señal;
    estimados por separado, cada uno usa todos los datos y se combinan sumando
    sus log-odds (supuesto de independencia condicional).
    """
    der = palabras[i + 1] if i + 1 < len(palabras) else ''
    return ('dialefa', [
        'fon|' + clase_fonica(jm, palabras[i], der),
        'pausa|' + ('sí' if pausa else 'no'),
        'coh|' + cohesion(jm, palabras, i),
    ])


def par_vocalico(palabra, marca):
    """Las dos vocales que la licencia separa o funde.

    No todos los encuentros vocálicos ceden igual: el diptongo de *Diana* se
    deshace con naturalidad y el de *cielo* casi nunca. Como par es una tabla
    diminuta, se estima con muchos datos y no sobreajusta a palabras concretas.
    """
    j = palabra.find(marca)
    if j < 0:
        return '?'
    izq = palabra[j - 1] if j else ''
    der = palabra[j + 1] if j + 1 < len(palabra) else ''
    return (SIN_TILDE.get(izq, izq) + SIN_TILDE.get(der, der)) or '?'


def ctx_dieresis(jm, palabra, es_ultima):
    return ('dieresis', ['pos|' + _posicion_marca(palabra, '~'),
                         'final|' + ('sí' if es_ultima else 'no'),
                         'voc|' + par_vocalico(palabra, '~')])


def ctx_sineresis(jm, palabra, es_ultima):
    # sin rasgo de par vocálico: la sinéresis BORRA una de las dos vocales al
    # fundirlas, así que en la forma marcada ya no se puede recuperar cuál era
    return ('sineresis', ['pos|' + _posicion_marca(palabra, '#'),
                          'final|' + ('sí' if es_ultima else 'no')])


def _posicion_marca(palabra, marca):
    """Dónde cae la marca dentro de la palabra: al principio, en medio o al final."""
    j = palabra.find(marca)
    if j <= 1:
        return 'inicio'
    if j >= len(palabra) - 2:
        return 'final'
    return 'medio'




def licencias_del_candidato(jm, cand, verso):
    """Contextos de todas las licencias que usa un candidato.

    El candidato es la cadena que produce `generar_candidatos`: una cadena vacía
    entre dos tokens marca dialefa, '~' diéresis y '#' sinéresis.
    """
    pausa = jm.contexto_verso(verso)['pausa']
    toks = cand.split(' ')
    palabras = [t for t in toks if t]
    fuera = []
    idx = -1
    for t in toks:
        if t == '':
            p = pausa[idx] if 0 <= idx < len(pausa) else False
            fuera.append(ctx_dialefa(jm, palabras, idx, p))
        else:
            idx += 1
            if '~' in t:
                fuera.append(ctx_dieresis(jm, t, idx == len(palabras) - 1))
            if '#' in t:
                fuera.append(ctx_sineresis(jm, t, idx == len(palabras) - 1))
    return fuera


def claves(ctx):
    """Claves de tabla de un contexto: la base del tipo y cada factor."""
    tipo, factores = ctx
    return [tipo + '|BASE'] + [tipo + '|' + f for f in factores]
