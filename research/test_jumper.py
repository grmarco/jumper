# -*- coding: utf-8 -*-
"""Pruebas de Jumper. Sólo biblioteca estándar.

    python3 -m unittest discover -s lab -p 'test_*.py' -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

RUTA = os.environ.get('JUMPER', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jumper_v2.py'))
jm = evalkit.load_jumper(RUTA)


class PruebaPalabra(unittest.TestCase):
    """Cómputo de sílabas, acento y factor final de palabra suelta."""

    # palabra -> (sílabas, sílaba acentuada, factor: 1 aguda, 0 llana, -1 esdrújula)
    TABLA = {
        'casa': (2, 1, 0),
        'pájaro': (3, 1, -1),
        'camión': (2, 2, 1),
        'sol': (1, 1, 1),
        'transporte': (3, 2, 0),
        # sin tilde manda la regla ortográfica: acabada en -n es llana
        'camion': (2, 1, 0),
        # dígrafos: la u de qu/gu es muda y no cuenta
        'guerra': (2, 1, 0),
        'quien': (1, 1, 1),
        'guion': (1, 1, 1),
        # ...también cuando la vocal siguiente lleva tilde
        'sanguíneos': (4, 2, -1),
        'ungüento': (3, 2, 0),
        # diptongos y hiatos
        'ruido': (2, 1, 0),
        'cielo': (2, 1, 0),
        'poema': (3, 2, 0),
        'río': (2, 1, 0),
        'reíd': (2, 2, 1),
        # h intercalada, que no rompe el hiato
        'ahora': (3, 2, 0),
    }

    def test_tabla(self):
        for palabra, esperado in self.TABLA.items():
            with self.subTest(palabra=palabra):
                self.assertEqual(jm.palabra_silabas_acentos(palabra), esperado)

    def test_sin_vocales_no_inventa_acento(self):
        """Una palabra sin vocales no tiene sílaba tónica: el acento es None,
        nunca la posición 0, que no existe (las sílabas van desde 1)."""
        for palabra in ('psst', 'sh', 'crrr'):
            with self.subTest(palabra=palabra):
                silabas, acento, _ = jm.palabra_silabas_acentos(palabra)
                self.assertEqual(silabas, 0)
                self.assertIsNone(acento)


class PruebaSinalefa(unittest.TestCase):
    """Contactos vocálicos entre palabras."""

    def _hay(self, izq, der):
        return (jm.termina_por_vocal(izq) and jm.empieza_por_vocal(der)
                and not jm.yeye(der))

    def test_se_produce(self):
        for izq, der in [('de', 'amor'), ('la', 'hora'), ('verde', 'honor'),
                         ('que', 'ahora'), ('tuvo', 'un')]:
            with self.subTest(par=(izq, der)):
                self.assertTrue(self._hay(izq, der))

    def test_no_se_produce(self):
        # la y consonántica y los diptongos crecientes iniciales la bloquean
        for izq, der in [('de', 'yerro'), ('la', 'hierba'), ('de', 'hueso'),
                         ('sol', 'amor')]:
            with self.subTest(par=(izq, der)):
                self.assertFalse(self._hay(izq, der))


class PruebaNumeros(unittest.TestCase):
    """Cifras y romanos deben leerse como se pronuncian."""

    def test_cifras(self):
        self.assertEqual(jm.expandir_numeros('3 versos'), 'tres versos')
        self.assertEqual(jm.expandir_numeros('1492 años'),
                         'mil cuatrocientos noventa y dos años')
        self.assertEqual(jm.expandir_numeros('21 rosas'), 'veintiuno rosas')

    def test_romanos(self):
        self.assertEqual(jm.expandir_numeros('el siglo XVI'), 'el siglo dieciséis')
        self.assertEqual(jm.expandir_numeros('Felipe II'), 'Felipe segundo')

    def test_falsos_amigos(self):
        """Palabras españolas que parecen romanos no se tocan."""
        for verso in ('mi vida', 'di la verdad', 'mil rosas', 'vi la luz'):
            with self.subTest(verso=verso):
                self.assertEqual(jm.expandir_numeros(verso), verso)


class PruebaCasosLimite(unittest.TestCase):
    """Entradas degeneradas: nunca deben lanzar excepción."""

    ENTRADAS = ['', '   ', '...', '¿?', '\t', 'a', 'psst',
                'Verso  con   espacios   dobles', 'TODO EN MAYÚSCULAS',
                'guion-partido', "d'aquel tiempo", '—']

    def test_escandir_verso_no_revienta(self):
        for entrada in self.ENTRADAS:
            with self.subTest(entrada=entrada):
                r = jm.escandir_verso(entrada)
                self.assertEqual(len(r), 7)
                self.assertIsInstance(r[2], int)
                self.assertIsInstance(r[3], list)
                # ninguna posición acentual puede ser 0 ni negativa
                self.assertTrue(all(p >= 1 for p in r[3]), r[3])

    def test_escandir_texto_no_revienta(self):
        for texto in ['', '\n\n\n', 'un solo verso', 'línea\n\nlínea']:
            with self.subTest(texto=texto):
                self.assertIsInstance(jm.escandir_texto(texto), list)


class PruebaDeterminismo(unittest.TestCase):
    """El análisis de un verso no puede depender de lo analizado antes.

    Es la clase de fallo más dañina porque no se ve: el estado que sobrevive
    entre llamadas hace que el mismo verso dé resultados distintos.
    """

    A = '¿de qué proceden? ¿Son por ventura'
    B = 'Cuando la alegre y dulce primavera'

    def test_repetido(self):
        self.assertEqual(jm.escandir_verso(self.B), jm.escandir_verso(self.B))

    def test_no_arrastra_contexto(self):
        solo = jm.escandir_verso(self.B)
        jm.escandir_verso(self.A)
        despues = jm.escandir_verso(self.B)
        self.assertEqual(solo, despues)

    def test_verso_suelto_igual_que_en_poema_isometrico(self):
        """Un verso correcto no debe cambiar por estar en un poema."""
        poema = jm.escandir_texto('\n'.join([self.B] * 4))
        self.assertEqual(poema[0][3], jm.escandir_verso(self.B)[3])


class PruebaContratoPublico(unittest.TestCase):
    """Firmas que usan la app de escritorio y el notebook del paper."""

    def test_existen(self):
        for nombre in ('escandir_texto', 'escandir_lista_versos', 'most_frequent',
                       'escandir_verso', 'escandir_poema', 'rima_de', 'rima_del_poema'):
            self.assertTrue(callable(getattr(jm, nombre, None)), nombre)

    def test_forma_de_la_salida(self):
        fila = jm.escandir_lista_versos(['Cuando la alegre y dulce primavera'])[0]
        self.assertEqual(len(fila), 7)
        verso, etiquetado, silabas, acentos, ideales, tipo, ratio = fila
        self.assertIsInstance(silabas, int)
        self.assertIsInstance(acentos, list)
        self.assertIsInstance(tipo, str)

    def test_most_frequent_lista_vacia(self):
        self.assertEqual(jm.most_frequent([]), {})


class PruebaVersosGuia(unittest.TestCase):
    """Versos con su escansión verificada, uno por fenómeno métrico."""

    CASOS = [
        # (verso, sílabas, acentos, fenómeno)
        ('Cuando la alegre y dulce primavera', 11, [4, 6, 10], 'sinalefas'),
        ('a partir sus riquezas comenzaba,', 11, [3, 6, 10], 'sin licencias'),
        ('aquella estéril sequedad primera,', 11, [2, 4, 8, 10], 'sinalefa'),
        ('del verde honor privó a las verdes plantas,', 11, [2, 4, 6, 8, 10],
         'sinalefa ante h- (verde honor)'),
        ('Envuelto en seda y nardos, encajes y rubíes,', 14, [2, 4, 6, 9, 13],
         'alejandrino con cesura'),
        ('huye el tiempo; esqueleto', 7, [1, 3, 6], 'heptasílabo suelto'),
    ]

    def test_escandir_verso(self):
        for verso, silabas, acentos, fenomeno in self.CASOS:
            with self.subTest(fenomeno=fenomeno):
                r = jm.escandir_verso(verso)
                self.assertEqual((r[2], r[3]), (silabas, acentos))


class PruebaSalidaLegible(unittest.TestCase):
    """El verso etiquetado es lo que ve el usuario: debe conservar su texto."""

    def test_conserva_mayusculas_y_puntuacion(self):
        verso = '¡Oh, bella Clori!, tus pisadas santas'
        etiquetado = jm.escandir_verso(verso)[1]
        self.assertIn('Clori', etiquetado)
        self.assertIn('¡', etiquetado)


class PruebaSilabas(unittest.TestCase):
    """División silábica, la que se dibuja al mostrar la escansión."""

    TABLA = {
        'primavera': 'pri-ma-ve-ra', 'cuando': 'cuan-do', 'alegre': 'a-le-gre',
        'tierra': 'tie-rra', 'perro': 'pe-rro', 'muchacho': 'mu-cha-cho',
        'instante': 'ins-tan-te', 'abstracto': 'abs-trac-to', 'obstruir': 'obs-truir',
        'poema': 'po-e-ma', 'ahora': 'a-ho-ra', 'guerra': 'gue-rra',
        'transporte': 'trans-por-te', 'sanguíneos': 'san-guí-ne-os',
        'rüina': 'rü-i-na', 'almohada': 'al-mo-ha-da', 'aéreo': 'a-é-re-o',
    }

    def test_division(self):
        for palabra, esperado in self.TABLA.items():
            with self.subTest(palabra=palabra):
                self.assertEqual('-'.join(jm.silabas_de_palabra(palabra)), esperado)

    def test_coherencia_con_el_contador(self):
        """Dividir y contar no pueden discrepar: es el mismo recorrido."""
        for palabra in list(self.TABLA) + ['sobrehumana', 'desahucio', 'continuo', 'buey']:
            with self.subTest(palabra=palabra):
                self.assertEqual(len(jm.silabas_de_palabra(palabra)),
                                 jm.palabra_silabas_acentos(palabra)[0])


class PruebaEscansionDibujable(unittest.TestCase):
    """`silabas_del_verso`: lo que hace falta para dibujar la escansión."""

    def _pintar(self, verso):
        r = jm.silabas_del_verso(verso)
        return [(s['texto'], tuple(s['licencias'])) for s in r['silabas']], r

    def test_sinalefa(self):
        silabas, r = self._pintar('Cuando la alegre y dulce primavera')
        self.assertEqual(r['medida'], 11)
        self.assertIn(('la a', ('sinalefa',)), silabas)
        self.assertIn(('gre y', ('sinalefa',)), silabas)

    def test_dieresis_se_escribe_sobre_la_debil(self):
        self.assertEqual(jm._aplicar_dieresis('ru~ido'), 'rüido')
        self.assertEqual(jm._aplicar_dieresis('vi~uda'), 'vïuda')

    def test_sin_marcas_internas(self):
        """Ni virgulilla ni almohadilla asoman jamás al texto mostrado."""
        for verso in ('No fue el primero ardor el que ahora siento,',
                      'ni me viene del cielo esta rüina.',
                      'perdone el tiempo, lisonjee la Parca'):
            with self.subTest(verso=verso):
                texto = ' '.join(s['texto'] for s in jm.silabas_del_verso(verso)['silabas'])
                self.assertNotIn('~', texto)
                self.assertNotIn('#', texto)

    def test_conserva_el_texto_del_autor(self):
        r = jm.silabas_del_verso('¡Oh, bella Clori!, tus pisadas santas')
        texto = ''.join(s['texto'] for s in r['silabas']).replace(' ', '')
        self.assertEqual(texto, '¡Oh,bellaClori!,tuspisadassantas')

    def test_cesura_en_verso_compuesto(self):
        r = jm.silabas_del_verso('Envuelto en seda y nardos, encajes y rubíes,')
        self.assertEqual(r['medida'], 14)
        self.assertEqual(r['cesura'], 7)

    def test_verso_vacio(self):
        self.assertEqual(jm.silabas_del_verso('')['silabas'], [])


class PruebaAlternativas(unittest.TestCase):
    """Las lecturas rivales y por qué se descartaron."""

    def test_devuelve_la_elegida_primero(self):
        alts = jm.alternativas('la habla entre ventosas y entre ayuda,')
        self.assertTrue(alts)
        self.assertTrue(alts[0]['elegida'])

    def test_desglose_de_la_puntuacion(self):
        for a in jm.alternativas('Cuando la alegre y dulce primavera'):
            with self.subTest(acentos=a['acentos']):
                suma = a['patron'] + sum(d['peso'] for d in a['licencias'])
                self.assertAlmostEqual(a['puntuacion'], suma, places=2)

    def test_las_licencias_se_explican_en_castellano(self):
        alts = jm.alternativas('la habla entre ventosas y entre ayuda,')
        for a in alts:
            for d in a['licencias']:
                self.assertTrue(all(isinstance(x, str) and ' ' in x for x in d['porque']),
                                d['porque'])


class PruebaRima(unittest.TestCase):
    """Rima consonante y asonante de la palabra."""

    # (palabra A, palabra B, ¿consuenan?, ¿asuenan?)
    PARES = [
        ('tierra', 'guerra', True, True),      # el núcleo del diptongo es la e
        ('tierra', 'bella', False, True),      # sólo asonancia e-a
        ('dónde', 'esconde', True, True),      # la tilde no forma parte de la rima
        ('batallas', 'rayas', True, True),     # yeísmo: ll e y son el mismo fonema
        ('sollozo', 'pozo', True, True),
        ('pájaro', 'bárbaro', False, True),    # asonancia esdrújula á-o
        ('rey', 'ley', True, True),
        ('vida', 'herida', True, True),        # la h es muda
        ('amor', 'flor', True, True),
        ('cielo', 'suelo', True, True),
        ('bella', 'sevilla', False, False),
    ]

    def test_pares(self):
        for a, b, cons, aso in self.PARES:
            with self.subTest(par=(a, b)):
                ra, rb = jm.rima_de(a), jm.rima_de(b)
                self.assertEqual(ra[0] == rb[0], cons, f'consonante {ra} {rb}')
                self.assertEqual(ra[1] == rb[1], aso, f'asonante {ra} {rb}')

    def test_adverbios_en_mente(self):
        """La rima la manda la terminación, aunque la base lleve tilde."""
        for palabra in ('fácilmente', 'dulcemente', 'rápidamente'):
            with self.subTest(palabra=palabra):
                self.assertEqual(jm.rima_de(palabra), ('ente', 'ee'))

    def test_palabra_sin_rima(self):
        for entrada in ('', '   ', '...', 'psst'):
            with self.subTest(entrada=entrada):
                self.assertEqual(len(jm.rima_de(entrada)), 2)


class PruebaEsquemaDeRima(unittest.TestCase):
    """Esquema de rima del poema."""

    CUARTETO = ['Cuando la alegre y dulce primavera',
                'a partir sus riquezas comenzaba,',
                'y de los verdes campos desterraba',
                'aquella estéril sequedad primera,']

    ROMANCE = ['Que por mayo era por mayo',
               'cuando hace la calor,',
               'cuando los trigos encañan',
               'y están los campos en flor,',
               'cuando canta la calandria',
               'y responde el ruiseñor,',
               'cuando los enamorados',
               'van a servir al amor,']

    def test_cuarteto_abba(self):
        self.assertEqual(jm.rima_del_poema(self.CUARTETO)[0], 'ABBA')

    def test_romance(self):
        """Pares con una sola asonancia, impares libres, y en minúscula."""
        esquema = jm.rima_del_poema(self.ROMANCE)[0]
        self.assertEqual(esquema, '-a-a-a-a')

    def test_poema_vacio(self):
        self.assertEqual(jm.rima_del_poema([])[0], '')


class PruebaFidelidadDelTexto(unittest.TestCase):
    """El dibujo tiene que decir lo que el poeta escribió.

    El token de un candidato no sirve para dibujar: en el paso de verso
    compuesto llega sin puntuación ni mayúsculas, y la sinéresis le ha borrado
    la vocal que absorbe. Enseñaba «campón» donde Darío escribió «campeón».
    """

    SONETO = ["Es algo formidable que vio la vieja raza:",
              "robusto tronco de árbol al hombro de un campeón",
              "salvaje y aguerrido cuya fornida maza",
              "blandiera el brazo de Hércules, o el brazo de Sansón.",
              "Por casco sus cabellos, su pecho por coraza,",
              "pudiera tal guerrero, de Arauco en la región,",
              "lancero de los bosques, Nemrod que todo caza,",
              "desjarretar un toro, o estrangular un león.",
              "Anduvo, anduvo, anduvo. Le vio la luz del día,",
              "le vio la tarde pálida, le vio la noche fría,",
              "y siempre el tronco de árbol a cuestas del titán.",
              "El Toqui, el Toqui, clama la conmovida casta.",
              "Anduvo, anduvo, anduvo. La aurora dijo: Basta,",
              "e irguióse la alta frente del gran Caupolicán."]

    # la diéresis sí cambia el texto a propósito: *ruido* se escribe *rüido*
    SIN_DIERESIS = str.maketrans('ïüäëö', 'iuaeo')

    def reconstruido(self, dibujo):
        return ''.join(s['texto'] for s in dibujo['silabas']).replace(' ', '')

    def test_el_poema_entero_se_reproduce(self):
        for verso, d in zip(self.SONETO, jm.silabas_del_poema(self.SONETO)):
            with self.subTest(verso=verso):
                self.assertEqual(
                    self.reconstruido(d).translate(self.SIN_DIERESIS),
                    verso.replace(' ', '').translate(self.SIN_DIERESIS))

    def test_la_sineresis_no_se_come_una_vocal(self):
        """campeón se funde en cam-peón, no se convierte en campón."""
        d = dict(zip(self.SONETO, jm.silabas_del_poema(self.SONETO)))[self.SONETO[1]]
        textos = [s['texto'] for s in d['silabas']]
        self.assertIn('peón', textos)
        self.assertNotIn('pón', textos)

    def test_la_puntuacion_sobrevive(self):
        d = dict(zip(self.SONETO, jm.silabas_del_poema(self.SONETO)))[self.SONETO[7]]
        self.assertIn('ro,', [s['texto'] for s in d['silabas']])

    def test_verso_suelto_tambien(self):
        for verso in ['¡Oh, bella Clori! ¿Dónde vas?',
                      'No fue el primero ardor el que ahora siento,',
                      'Envuelto en seda y nardos, encajes y rubíes,']:
            with self.subTest(verso=verso):
                d = jm.silabas_del_verso(verso)
                self.assertEqual(
                    self.reconstruido(d).translate(self.SIN_DIERESIS),
                    verso.replace(' ', '').translate(self.SIN_DIERESIS))


class PruebaPosicionMetrica(unittest.TestCase):
    """Los acentos vienen en posiciones métricas, no en sílabas escritas.

    Con compensación de hemistiquio las dos numeraciones se separan, y aplicar
    los acentos sobre la sílaba escrita los corría de sitio: en «blandiera el
    brazo de Hércules, o el brazo de Sansón» marcaba *o el* y *San* —dos
    átonas— en vez de *brazo* y *Sansón*.
    """

    VERSO = 'blandiera el brazo de Hércules, o el brazo de Sansón.'

    def test_la_ultima_tonica_es_la_aguda_final(self):
        """Sansón es aguda: la tónica es la última sílaba escrita del verso."""
        d = jm.silabas_del_verso(self.VERSO)
        self.assertTrue(d['silabas'][-1]['tonica'],
                        f"{d['silabas'][-1]['texto']!r} debería ser tónica")
        self.assertFalse(d['silabas'][-2]['tonica'])

    def test_las_tonicas_son_las_que_son(self):
        d = jm.silabas_del_verso(self.VERSO)
        self.assertEqual([s['texto'] for s in d['silabas'] if s['tonica']],
                         ['die', 'bra', 'de Hér', 'bra', 'són.'])

    def test_la_silaba_descontada_no_tiene_posicion(self):
        """El hemistiquio esdrújulo descuenta su última sílaba escrita."""
        d = jm.silabas_del_verso(self.VERSO)
        descontada = d['silabas'][d['cesura'] - 1]
        self.assertIsNone(descontada['metrica'])
        self.assertEqual(descontada['texto'], 'les,')

    def test_sin_compensacion_coinciden(self):
        """Sin compensación, sílaba escrita y posición métrica son la misma."""
        for verso in ['Cuando la alegre y dulce primavera',
                      'Envuelto en seda y nardos, encajes y rubíes,']:
            with self.subTest(verso=verso):
                for s in jm.silabas_del_verso(verso)['silabas']:
                    self.assertEqual(s['metrica'], s['n'])

    def test_cada_acento_cae_en_una_silaba(self):
        for verso in ['Cuando la alegre y dulce primavera',
                      'blandiera el brazo de Hércules, o el brazo de Sansón.',
                      'Promete, oh muerte, esa tardanza a un rico;',
                      'bajaba entre los álamos su curso detenido']:
            with self.subTest(verso=verso):
                d = jm.silabas_del_verso(verso)
                metricas = {s['metrica'] for s in d['silabas']}
                self.assertTrue(set(d['acentos']) <= metricas,
                                f"{verso!r}: acentos huérfanos "
                                f"{sorted(set(d['acentos']) - metricas)}")


class PruebaCesuraDibujable(unittest.TestCase):
    """Dónde se dibuja la cesura.

    La cesura es una pausa: no puede caer dentro de una palabra. Y su sitio no
    es la mitad de la medida, porque el hemistiquio lleva su propio ajuste
    final: si acaba en esdrújula, tiene una sílaba escrita más que su medida.
    """

    # verso -> sílaba tras la cual va la cesura
    TABLA = {
        # 'Hércules' es esdrújula: el hemistiquio mide 7 con 8 sílabas escritas.
        # La mitad de la medida caía entre 'Hér-cu' y 'les', partiendo la palabra
        'blandiera el brazo de Hércules, o el brazo de Sansón.': 8,
        # 'álamos', lo mismo
        'bajaba entre los álamos su curso detenido': 8,
        # hemistiquio llano: aquí sí coinciden medida y sílabas escritas
        'Envuelto en seda y nardos, encajes y rubíes,': 7,
        'la tarde, como un río de música y de olvido,': 7,
    }

    def test_posicion(self):
        for verso, donde in self.TABLA.items():
            with self.subTest(verso=verso):
                self.assertEqual(jm.silabas_del_verso(verso)['cesura'], donde)

    def test_nunca_parte_una_palabra(self):
        """La sílaba anterior a la cesura tiene que cerrar una palabra.

        Se comprueba que su texto sea el final de alguna palabra del verso: si
        la cesura cayera dentro de «Hér-cu-les», la sílaba anterior sería 'cu',
        que no termina ninguna palabra.
        """
        for verso in self.TABLA:
            with self.subTest(verso=verso):
                d = jm.silabas_del_verso(verso)
                antes = jm.quitar_puntuacion(
                    d['silabas'][d['cesura'] - 1]['texto']).strip().lower()
                palabras = jm.quitar_puntuacion(verso).lower().split()
                self.assertTrue(any(p.endswith(antes) for p in palabras),
                                f'{verso!r}: la cesura deja {antes!r}, '
                                'que no cierra ninguna palabra')

    def test_la_sinalefa_no_cruza_la_cesura(self):
        """El hemistiquio no se funde con lo que viene detrás.

        Es lo que hace el cómputo de la medida, y el dibujo tiene que hacer lo
        mismo: en 'Promete, oh muerte, esa tardanza a un rico' la sinalefa
        'muerte esa' cruzaría la pausa, y al aplicarla el verso salía con una
        sílaba escrita menos de las que mide.
        """
        for verso in list(self.TABLA) + ['Promete, oh muerte, esa tardanza a un rico;']:
            with self.subTest(verso=verso):
                d = jm.silabas_del_verso(verso)
                ultima = d['silabas'][d['cesura'] - 1]
                self.assertNotIn('sinalefa', ultima['licencias'],
                                 f'{verso!r}: la sinalefa cruza la cesura en '
                                 f'{ultima["texto"]!r}')

    def test_el_dibujo_cuadra_con_la_medida(self):
        """Sílabas escritas + ajuste final + compensación = medida.

        Si el dibujo funde de más, sobra compensación que no corresponde a
        ninguna pausa real.
        """
        for verso in ['Promete, oh muerte, esa tardanza a un rico;',
                      'Envuelto en seda y nardos, encajes y rubíes,',
                      'Cuando la alegre y dulce primavera']:
            with self.subTest(verso=verso):
                d = jm.silabas_del_verso(verso)
                self.assertEqual(
                    len(d['silabas']) + d['ajuste_final'] + d['compensacion_cesura'],
                    d['medida'], verso)

    def test_arte_menor_sin_cesura(self):
        for verso in ['Que por mayo era, por mayo,', 'cuando hace la calor,',
                      'Cuando la alegre y dulce primavera']:
            self.assertIsNone(jm.silabas_del_verso(verso)['cesura'], verso)


class PruebaUnionesDeSilaba(unittest.TestCase):
    """Dónde se funden las vocales dentro de una sílaba.

    Marcar la fusión sobre la sílaba entera no señala nada: una sílaba fundida
    puede ser ancha —'que aho' son seis letras— y la marca acaba estirada sobre
    todo. Hace falta el punto exacto, y es el motor quien lo sabe.
    """

    def uniones(self, verso):
        return [(s['texto'], s['uniones']) for s in jm.silabas_del_verso(verso)['silabas']
                if s['uniones']]

    def test_sinalefa_marca_el_espacio(self):
        """La unión cae en el espacio que separaba las dos palabras."""
        for texto, uniones in self.uniones('Cuando la alegre y dulce primavera'):
            for u in uniones:
                self.assertEqual(texto[u], ' ', f'{texto!r} en {u}')

    def test_sinalefa_y_sineresis_a_la_vez(self):
        """'que ahora' funde entre palabras y dentro de la segunda."""
        uniones = dict(self.uniones('No fue el primero ardor el que ahora siento,'))
        self.assertEqual(uniones['que aho'], [3, 5])
        self.assertEqual('que aho'[3], ' ')      # la sinalefa
        self.assertEqual('que aho'[5], 'h')      # la sinéresis, entre la a y el ho

    def test_siempre_dentro_del_texto(self):
        versos = ['Cuando la alegre y dulce primavera',
                  'No fue el primero ardor el que ahora siento,',
                  'Envuelto en seda y nardos, encajes y rubíes,',
                  'de Amor la red y el lazo dulcemente',
                  'sobrehumana virtud, prohibido intento']
        for v in versos:
            for s in jm.silabas_del_verso(v)['silabas']:
                for u in s['uniones']:
                    self.assertTrue(0 < u < len(s['texto']),
                                    f'{v!r}: {s["texto"]!r} unión fuera en {u}')

    def test_sin_licencia_no_hay_uniones(self):
        for s in jm.silabas_del_verso('el perro come pan')['silabas']:
            self.assertEqual(s['uniones'], [])

    def test_una_union_por_fusion(self):
        """Tantas uniones como licencias de fusión lleve la sílaba."""
        for v in ['Cuando la alegre y dulce primavera',
                  'No fue el primero ardor el que ahora siento,']:
            for s in jm.silabas_del_verso(v)['silabas']:
                fusiones = sum(1 for l in s['licencias'] if l in ('sinalefa', 'sineresis'))
                self.assertEqual(len(s['uniones']), fusiones, f'{v!r}: {s["texto"]!r}')


class PruebaEscansionDelPoema(unittest.TestCase):
    """silabas_del_poema dibuja lo que decide escandir_poema, no otra cosa."""

    ROMANCE = ["Que por mayo era, por mayo,",
               "cuando hace la calor,",
               "cuando los trigos encañan",
               "y están los campos en flor,",
               "cuando canta la calandria",
               "y responde el ruiseñor,",
               "cuando los enamorados",
               "van a servir al amor,"]

    def test_impone_la_medida_del_poema(self):
        """Verso a verso dos de estos ocho se escapan; con el poema delante, no.

        Es la razón de que esta función exista: la medida que se evalúa contra
        los corpus es la del poema, y quien dibuje la escansión debe ver ésa.
        """
        self.assertEqual([d['medida'] for d in jm.silabas_del_poema(self.ROMANCE)],
                         [8] * 8)

    def test_coincide_con_escandir_poema(self):
        for d, r in zip(jm.silabas_del_poema(self.ROMANCE),
                        jm.escandir_poema(self.ROMANCE)):
            self.assertEqual(d['medida'], r[2])
            self.assertEqual(d['acentos'], r[3])

    def test_salta_las_lineas_en_blanco(self):
        con_huecos = [self.ROMANCE[0], '', '   ', self.ROMANCE[1]]
        self.assertEqual(len(jm.silabas_del_poema(con_huecos)), 2)

    def test_poema_vacio(self):
        self.assertEqual(jm.silabas_del_poema([]), [])
        self.assertEqual(jm.silabas_del_poema(['', '  ']), [])


class PruebaSinNotacionInterna(unittest.TestCase):
    """Nada de la notación interna del motor debe llegar a una pantalla.

    La virgulilla marca la diéresis, la almohadilla la sinéresis y la barra
    separa el nombre del factor de su valor. Son cosas nuestras: un filólogo no
    las reconoce. Ni el texto de las sílabas ni la explicación de las licencias
    pueden contenerlas.
    """

    VERSOS = ["ni me viene del cielo esta rüina.",
              "No fue el primero ardor el que ahora siento,",
              "Envuelto en seda y nardos, encajes y rubíes,",
              "de Amor la red y el lazo dulcemente"]

    PROHIBIDOS = ('~', '#', '|')

    def test_silabas(self):
        for v in self.VERSOS:
            for s in jm.silabas_del_verso(v)['silabas']:
                for c in self.PROHIBIDOS:
                    self.assertNotIn(c, s['texto'], f'{v!r} -> {s["texto"]!r}')

    def test_explicaciones(self):
        for v in self.VERSOS:
            for alt in jm.alternativas(v, 6):
                for lic in alt['licencias']:
                    for razon in lic['porque']:
                        for c in self.PROHIBIDOS:
                            self.assertNotIn(c, razon, f'{v!r} -> {razon!r}')

    def test_factor_desconocido_no_ensena_la_barra(self):
        self.assertNotIn('|', jm.explicar_factor('inventado|valor'))


class PruebaFormaEstrofica(unittest.TestCase):
    """analisis_de_rima nombra la forma, y no la nombra cuando no la hay."""

    SONETO = ["Un soneto me manda hacer Violante,",
              "que en mi vida me he visto en tal aprieto;",
              "catorce versos dicen que es soneto:",
              "burla burlando van los tres delante.",
              "Yo pensé que no hallara consonante",
              "y estoy a la mitad de otro cuarteto;",
              "mas si me veo en el primer terceto",
              "no hay cosa en los cuartetos que me espante.",
              "Por el primer terceto voy entrando",
              "y parece que entré con pie derecho,",
              "pues fin con este verso le voy dando.",
              "Ya estoy en el segundo, y aun sospecho",
              "que voy los trece versos acabando;",
              "contad si son catorce, y está hecho."]

    ROMANCE = ["Que por mayo era, por mayo,",
               "cuando hace la calor,",
               "cuando los trigos encañan",
               "y están los campos en flor,",
               "cuando canta la calandria",
               "y responde el ruiseñor,",
               "cuando los enamorados",
               "van a servir al amor,",
               "sino yo, triste, cuitado,",
               "que vivo en esta prisión,",
               "que ni sé cuándo es de día",
               "ni cuándo las noches son."]

    def analizar(self, versos):
        medidas = [jm.escandir_verso(v)[0] for v in versos]
        return jm.analisis_de_rima(versos, medidas)

    def test_soneto(self):
        r = self.analizar(self.SONETO)
        self.assertEqual(r['forma'], 'soneto')
        self.assertEqual(r['esquema'], 'ABBAABBACDCDCD')

    def test_romance(self):
        r = self.analizar(self.ROMANCE)
        self.assertEqual(r['forma'], 'romance')
        self.assertEqual(r['esquema'], '-a-a-a-a-a-a')

    def test_sin_forma(self):
        """Cuatro versos sueltos no son ninguna forma del catálogo."""
        r = self.analizar(["Verde que te quiero verde.",
                           "Verde viento. Verdes ramas.",
                           "El barco sobre la mar",
                           "y el caballo en la montaña."])
        self.assertIsNone(r['forma'])

    def test_compatible_con_rima_del_poema(self):
        """La API antigua sigue devolviendo el par, con lo mismo dentro."""
        esquema, versos = jm.rima_del_poema(self.SONETO)
        r = jm.analisis_de_rima(self.SONETO)
        self.assertEqual(esquema, r['esquema'])
        self.assertEqual(versos, r['versos'])


class PruebaRegresionPrecision(unittest.TestCase):
    """Umbrales de precisión. Si bajan, algo se ha roto."""

    UMBRALES = {'adso100': 0.9573, 'adso': 0.9570, 'carvajal': 0.8310}

    def test_precision(self):
        for nombre, umbral in self.UMBRALES.items():
            with self.subTest(corpus=nombre):
                corpus = evalkit.CORPUS_LOADERS[nombre]()
                salida = jm.escandir_poema([v for v, _ in corpus])
                acc = sum(1 for r, (v, g) in zip(salida, corpus) if r[3] == g) / len(corpus)
                self.assertGreaterEqual(round(acc, 4), umbral,
                                        f'{nombre}: {acc:.4f} < {umbral}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
