# Jumper

Escansión automática de poesía española **sin silabación**: mide el verso, marca
sus licencias métricas y devuelve su esquema acentual y su tipo dentro de la
tradición.

Un solo fichero, sin dependencias fuera de la biblioteca estándar de Python.

![captura de la interfaz](https://github.com/grmarco/jumper/blob/master/img/captura.png)

La interfaz de escritorio está disponible para Windows y Linux en la sección
**Releases**.

## Uso

```python
import jumper

jumper.escandir_verso('Cuando la alegre y dulce primavera')
# ['Cuando la alegre y dulce primavera',      verso original
#  'Cuando la alegre y dulce primavera',      verso con sus marcas métricas
#  11,                                        sílabas
#  [4, 6, 10],                                acentos
#  [4, 6, 10],                                acentos del tipo más próximo
#  'Endecasílabo sáfico corto',               tipo
#  1.0]                                       ajuste con ese tipo

jumper.escandir_texto(poema)        # el poema entero
jumper.escandir_verso(verso)        # un verso suelto, sin contexto

jumper.rima_de('tierra')            # ('erra', 'ea')  consonante y asonante
jumper.rima_del_poema(versos)       # ('ABBAABBACDCDCD', [...])
jumper.analisis_de_rima(versos, medidas)
# {'esquema': 'ABBAABBACDCDCD', 'forma': 'soneto', 'versos': [...]}
```

Y, para **mostrar** la escansión en vez de sólo contarla:

```python
jumper.silabas_del_verso(verso)     # el verso partido en sílabas, para dibujarlo
jumper.silabas_del_poema(versos)    # lo mismo, con el poema entero delante
jumper.alternativas(verso)          # las demás lecturas posibles, con su porqué
```

`silabas_del_verso` devuelve la división que produce la medida —el texto tal
como lo escribió el autor— y, en cada sílaba, si es tónica y qué licencia la
afecta: `sinalefa` cuando funde dos palabras, `sineresis` cuando funde dos
vocales de una misma, `dieresis` cuando parte un diptongo. Trae además la cesura
y la compensación del hemistiquio, que es una sílaba métrica sin texto que la
sostenga. `silabas_del_poema` hace lo mismo escandiendo con el poema delante,
que es la lectura que se evalúa contra los corpus y la que hay que dibujar.

`alternativas` devuelve las lecturas rivales ordenadas por verosimilitud, cada
una con su puntuación desglosada: el término de tradición —`log P(patrón)`— por
un lado y el de cada licencia por otro, con el contexto que lo justifica dicho
en castellano. Sirve para explicar por qué se eligió una lectura y no otra en
lugar de limitarse a dictarla, y para decir cuándo el margen es tan estrecho que
el verso es genuinamente ambiguo.

`escandir_texto` decide solo cómo tratar el contexto: si el poema es
**isométrico** su medida se conoce y se impone —es lo que hace un lector que
sabe que tiene delante un soneto—; si es **polimétrico**, cada verso se escande
por sus propios méritos.

`escandir_verso` analiza un verso **aislado**, eligiendo su lectura más
probable. Prescindir por completo del contexto cuesta unas tres décimas en
corpus de metro fijo y **gana** medio punto en los polimétricos.

## Análisis de rima

`rima_de(palabra)` da su rima **consonante** —la secuencia de fonemas desde la
vocal tónica— y su **asonante** —sólo las vocales de esa secuencia—. La rima es
fonética, no ortográfica: se neutralizan b/v, la h muda, la u muda de qu/gu, y
ll/y por yeísmo (opcional, `YEISMO`). El núcleo del diptongo es el que cuenta,
de modo que *tierra* rima con *guerra*; y en un adverbio en `-mente` la rima la
manda siempre la terminación, aunque la base lleve tilde.

`rima_del_poema(versos)` da el esquema, y `analisis_de_rima(versos, medidas)`
lo mismo con el nombre de la forma estrófica que ha resultado ser. Agrupa por consonancia y después por
asonancia, reconoce la forma estrófica —soneto, romance, cuartetos, terceto
encadenado, pareados— y deja que **la forma complete los versos sueltos que
reclama**: en un soneto ABBA ABBA, un verso que sólo asuena con el grupo B
pertenece a B porque la forma lo exige. Mayúscula para la rima consonante,
minúscula para la asonante, `-` para el verso sin pareja.

### Resultados

Sobre la antología anotada por Antonio Carvajal, 73 obras con esquema completo:

| | esquema exacto | etiquetas por verso |
|---|---|---|
| Rantanplan 0.7.1 | 0.466 | 0.6090 |
| **Jumper** | **0.712** | **0.8355** |

Y sobre los **692 sonetos de ADSO** —que no traen anotación de rima, pero cuya
forma se conoce, y que no intervinieron en ninguna decisión del módulo—:

| | cuartetos | tercetos | soneto completo |
|---|---|---|---|
| **Jumper** | **0.980** | **0.981** | **0.961** |

Recuperar el 96 % de la forma en un corpus de otra época que no se usó para
ajustar nada es la evidencia de que el módulo generaliza.

## Novedades de esta versión

**Desambiguador probabilístico.** Ante un verso ambiguo, cada análisis posible se
puntúa como

```
log P(patrón acentual) + Σ log-odds(licencias métricas)
```

Los dos términos son log-probabilidades **medidas sobre corpus**, no parámetros
ajustados a mano: cada peso se puede consultar y justificar por separado. La
tradición métrica deja de ser una lista de patrones canónicos escrita a mano y
pasa a ser una distribución estimada, con respaldo por hemistiquios en los versos
compuestos y por distancia al final del verso en las medidas menos frecuentes.

Los rasgos que pesan en cada licencia, todos medidos:

| rasgo del contacto | P(dialefa) |
|---|---|
| proclítico + proclítico (*y en*) | 0.013 |
| palabra plena + proclítico | 0.099 |
| vocales iguales (*de este*) | 0.032 |
| tres o más vocales concurrentes | 0.127 |
| pausa de puntuación en el contacto | 0.135 |

| par vocálico | `ui` | `ia` | `ua` | `ue` | `io` | `ie` | `au` |
|---|---|---|---|---|---|---|---|
| P(diéresis) | 0.115 | 0.049 | 0.035 | 0.013 | 0.011 | 0.006 | 0.004 |

*rüido* y *Dïana* ceden; *cielo* y *causa*, no.

**Criterio de tonicidad explícito.** Qué palabras llevan acento en el verso ya no
es una lista implícita en el código sino una norma escrita, con su evidencia y
sus divergencias declaradas: [`CRITERIO-TONICIDAD.md`](CRITERIO-TONICIDAD.md).
Incluye cinco reglas contextuales contrastadas para homógrafos —`cabe` verbo
frente a preposición, `bajo` adjetivo frente a preposición, `aun`/`aún`,
`puesto que`, `luego`— y la lectura de `dó` interrogativo.

**Cifras y números romanos.** `1605` se lee *mil seiscientos cinco* y `XVI`
*dieciséis* antes de contar. Los romanos tras nombre propio se leen como
ordinales (*Felipe segundo*), que en español da otro cómputo.

**Correcciones de silabeo.** La *u* muda de `qu`/`gu` no se neutralizaba cuando
la vocal siguiente llevaba tilde, y *sanguíneos* salía con cinco sílabas en vez
de cuatro. La diéresis ortográfica de `güe`/`güi` se confundía con la poética, y
*ungüento* salía con cuatro en vez de tres.

**Salida legible.** El verso etiquetado conserva mayúsculas y puntuación:
`No fue el primero ardor el que a#hora siento,` en lugar del texto normalizado.

## Resultados

Protocolo del artículo de IEEE Access, sobre ADSO100 (1 404 versos), ADSO
(10 269 revisados a mano) y la antología anotada por Antonio Carvajal (4 378).

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| Jumper (IEEE Access, 2021) | 0.9487 | 0.9468 | 0.8196 |
| **Jumper (esta versión)** | **0.9558** | **0.9570** | **0.8298** |

Los pesos y la distribución de patrones se estimaron **sólo sobre una mitad de
desarrollo**, partida por autor en ADSO y por obra en Carvajal, nunca por verso.
Sobre las mitades reservadas la mejora se mantiene: ADSO 0.9540 → 0.9586 y
Carvajal 0.8433 → 0.8451.

Dos advertencias honestas:

* La comparación con Rantanplan que aparece en el artículo usa cifras de **marzo
  de 2021**. Rantanplan ha seguido desarrollándose desde entonces y no se ha
  vuelto a medir aquí.
* Todo lo anterior se ha medido sobre estos tres corpus. **No hay todavía
  validación sobre un corpus externo**, así que no puede descartarse que parte de
  la mejora sea ajuste a este material.

### Dónde falla

Análisis del error por lo que haría falta para corregirlo:

| | acierta | desambiguación | tonicidad | acentuación de palabra | silabeo |
|---|---|---|---|---|---|
| ADSO | 95.70 % | 1.29 % | 2.68 % | 0.19 % | 0.15 % |
| Carvajal | 82.41 % | 2.17 % | 12.24 % | 1.83 % | 1.35 % |

El silabeo y el inventario de licencias ya no limitan: en ADSO100 no queda un
solo verso cuya medida correcta sea inalcanzable. El grueso de lo que resta es
tonicidad, y en buena parte no es aprendible — es anotación que se contradice a
sí misma dentro del propio corpus.

## Pruebas

```bash
python3 -m unittest test_jumper -v
```

Cubren el silabeo palabra a palabra, la sinalefa, la expansión de números, los
casos límite, el determinismo del análisis, la escansión dibujable, la rima y la
forma estrófica. `jumper.py` y `test_jumper.py` se generan los dos desde
`research/`, y la generación no termina hasta que el fichero recién escrito pasa
las pruebas.

## Investigación

Este código se enmarca en las investigaciones del *Research Group in Natural
Language Processing and Information Retrieval* de la UNED:
https://sites.google.com/view/nlp-uned/home

## Cita

Remón, Guillermo Marco, y Julio Gonzalo. «Automatic Scansion of Spanish Poetry
without Syllabification». arXiv:2012.12799 [cs], diciembre de 2020.
http://arxiv.org/abs/2012.12799

```bibtex
@ARTICLE{2020arXiv201212799R,
       author = {{Rem{\'o}n}, Guillermo Marco and {Gonzalo}, Julio},
        title = "{Automatic Scansion of Spanish Poetry without Syllabification}",
      journal = {arXiv e-prints},
     keywords = {Computer Science - Computation and Language},
         year = 2020,
        month = dec,
          eid = {arXiv:2012.12799},
        pages = {arXiv:2012.12799},
archivePrefix = {arXiv},
       eprint = {2012.12799},
 primaryClass = {cs.CL},
       adsurl = {https://ui.adsabs.harvard.edu/abs/2020arXiv201212799R},
      adsnote = {Provided by the SAO/NASA Astrophysics Data System}
}
```
