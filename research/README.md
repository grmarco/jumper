# research/ — el banco de pruebas del que sale `jumper.py`

`jumper.py`, en la raíz, es un solo fichero sin dependencias: se descarga y
funciona. Aquí está de dónde sale. El desarrollo se hace en módulos separados y
cada cambio se mide, por separado, en los tres corpus del artículo de IEEE
Access (ADSO100, ADSO, Carvajal).

## Cómo se reconstruye

```bash
python3 research/construir.py jumper.py test_jumper.py
```

Junta `jumper_v2.py` con sus módulos hermanos, mete las tablas medidas dentro
como literales, escribe el fichero único y **no termina hasta que ese fichero
pasa las pruebas**. Escribe también la versión publicable de `test_jumper.py`
—las mismas pruebas, importando `jumper`, sin la regresión de precisión, que
necesita los corpus anotados y no se distribuyen.

Esa comprobación no es ceremonia. Pegar módulos en uno solo rompe cosas que en
el fuente funcionan: dos funciones de módulos distintos que comparten nombre
pasan a pisarse, y un envoltorio que delegaba en su módulo se llama a sí mismo.
Ha ocurrido tres veces, siempre con las pruebas del fuente en verde.

## El algoritmo

| fichero | qué hace |
|---|---|
| `jumper_v2.py` | el escandidor: silabeo, generación de candidatos, desambiguador y API pública |
| `tonicidad_norma.py` | qué palabras son átonas, y en qué contexto |
| `rasgos.py` | el contexto de cada licencia métrica, factor a factor |
| `patrones.py` | el modelo de patrones acentuales, `log P(patrón │ medida)` |
| `rima.py` | rima consonante y asonante, esquema y forma estrófica |
| `construir.py` | genera `jumper.py` y `test_jumper.py` |
| `test_jumper.py` | las pruebas, incluida la regresión de precisión sobre corpus |

## Las tablas

| fichero | qué contiene |
|---|---|
| `pesos-agrupado-dev.json` | log-odds de P(licencia │ contexto), medidos sobre la partición de desarrollo |
| `patrones-dev.json` | frecuencia de cada patrón acentual, con sus respaldos por posición |

Las dos se estiman con `estimar_pesos.py` y `patrones.py`, y **sólo sobre la
partición de desarrollo**: la separación es por autor en ADSO y por obra en
Carvajal, nunca por verso, para que ningún verso de evaluación haya contribuido
a los pesos con los que se le juzga.

## La medición

| fichero | qué hace |
|---|---|
| `evalkit.py` | replica el protocolo del notebook del artículo, sin pandas |
| `particiones.py` | la separación desarrollo/evaluación, por autor y por obra |
| `oraculo2.py`, `techo_total.py` | el techo: acierto máximo alcanzable con los candidatos que se generan |
| `culpa.py`, `residuo.py`, `diag_b.py` | reparto del error, verso a verso y palabra a palabra |
| `eval_rima.py`, `eval_rima_adso.py` | la rima, contra Carvajal y contra los sonetos de ADSO |
| `ab.py`, `aislado.py` | experimentos A/B con recuento de versos arreglados y rotos |

## Lo que se probó y no se quedó

Documentado abajo para que nadie lo reintente: el choque acentual como predictor
de tonicidad, la categoría gramatical como explicación de las palabras de masa
alta, la ventana de localidad en la rima, la detección del romance por cobertura
asonante o por regularidad de la alternancia, el cruce de los factores de
licencia, y la lista blanca de medidas para la cesura.

## Línea base y estado

```
                        adso100    adso   carvajal
artículo (2021)          0.9487  0.9468     0.8196
hoy                      0.9573  0.9570     0.8253
```

En evaluación, sobre las particiones que no se han visto: ADSO 0.9587,
Carvajal 0.8460. La rima, en Carvajal: 0.712 de esquemas exactos y 0.8355 por
verso, frente a 0.466 y 0.6090 de Rantanplan; en los 692 sonetos de ADSO, 0.961.

## Hallazgos medidos

### 1. El cuello de botella NO es (sólo) la desambiguación

Techo del oráculo (elegir siempre el mejor candidato posible, sabiendo la medida correcta):

| corpus | sistema | oráculo | irrecuperable |
|---|---|---|---|
| ADSO100 | 0.9487 | **0.9630** | 3.70 % |
| Carvajal | 0.8196 | **0.8429** | 15.71 % |

Es decir: un desambiguador perfecto ganaría como mucho +1.4 pp en ADSO100 y
+2.3 pp en Carvajal. El resto de errores son **de generación**: el análisis
correcto ni siquiera está entre los candidatos. La mayoría son de **tonicidad
léxica** (qué palabras llevan acento) y de convención de anotación.

### 2. Bug: `yeye()` bloqueaba la sinalefa ante `hon-`

`honor`, `honra`, `hondo`... La *h* es muda y la sinalefa se produce
(`del ver-de_ho-nor pri-vó_a las ver-des plan-tas` = 11).
Corregido: **+0.0028 ADSO100, +0.0029 ADSO, +0.0005 Carvajal**.

### 3. Bug cosmético: los dígrafos `qu`/`gu` se rompían al marcar diéresis

`quien` salía etiquetado como `qi~en`. Corregido (neutro en accuracy, pero la
salida etiquetada ya es válida).

### 4. Los corpus se contradicen entre sí — y ADSO100 tiene razón

De los 1387 versos que ADSO y ADSO100 comparten, **16 (1,15 %) están anotados
distinto**. El patrón dominante son los **adverbios en `-mente`**: ADSO100 les da
acento secundario en la base (`e-ter-na-MEN-te` → 4 y 8) y ADSO no.
Jumper implementa el acento secundario; desactivarlo empeora **los tres**
corpus (−0.0107 / −0.0063 / −0.0096), así que la anotación de ADSO es la
equivocada, no el algoritmo.

Además hay 2 versos repetidos dentro de ADSO con anotación contradictoria
consigo misma.

### 5. `oh` / `ay`: inconsistencia de corpus, no de algoritmo

Tratar `oh` como átona en ADSO100 arregla **22 versos y no rompe ninguno**
(+0.0157). En ADSO completo arregla 37 y rompe 50 (−0.0013). Mismo fenómeno,
misma tradición: ADSO100 (revisado a mano) lo unifica como átono y ADSO no.
Igual con `ay` (+4/−0 en ADSO100, +5/−42 en ADSO).

**Esto acota el techo real:** mientras el gold no sea coherente, ese ~1 % es
ruido irreducible, y una parte de los "errores" del paper son aciertos.

### 6. Carvajal usa otra convención de tonicidad

Atribuyendo cada acento discrepante a su palabra:

* Jumper acentúa y Carvajal no: `no` (77), `un` (26), `ti` (16), `cada` (11), `oh` (12)
* Carvajal acentúa y Jumper no: `tan` (42), `nuestro/a/s` (63), `mientras` (21), `cuando` (14), `donde` (13)

Pero convertirlas en reglas léxicas fijas **empeora** (p. ej. `no` átona:
+56/−175 en Carvajal). La tonicidad de estas palabras es **contextual**, no
léxica: buena parte de las supresiones ocurren en **choque acentual** (dos
acentos en sílabas contiguas). Carvajal predice 22,66 % de versos con acentos
contiguos frente a 20,35 % del gold; ADSO está calibrado (27,21 % vs 26,14 %).

Excepción sólida y aislada: quitar `nuestro/nuestra/nuestros/nuestras` de las
átonas da **+0.0110 en Carvajal (+51/−3)** — pero −0.0026 en ADSO. Es un perfil
de anotación, no una regla universal.

### 7. La jerarquía de licencias métricas: la señal existe, los pesos no

Implementado (`MEJORAS['jerarquia_licencias']`) un coste por licencia —
dialefa < diéresis < sinéresis, más barata al final de verso, más barata si las
vocales en contacto son iguales o concurren 3+ vocales — y penalización por
choque acentual.

Resultado con pesos escogidos a mano: **+0.0014 ADSO100, +0.0005 ADSO,
−0.0002 Carvajal**. Marginal, consistente con el techo del oráculo.

Dos observaciones de diseño:

* El desempate actual del código (`v_amb_ratio_mejor <= v_amb_ratio`, que hace
  ganar al **último** candidato empatado, y el `continue` que salta los que
  llevan `~`/`#`) es *accidental pero determinante*: cambiarlo a `>` cuesta
  −0.004. Es la jerarquía de licencias ya implementada de forma implícita.
* La penalización por choque acentual **empeora** en ADSO: allí los choques son
  reales. Sólo Carvajal los suprime.

Conclusión: los costes hay que **aprenderlos** (un ranker sobre los candidatos),
no fijarlos a mano, y hay que aprenderlos **por corpus/convención**.

---

## Paso 2 — ampliación del generador de candidatos (hecho)

Sustituida la generación ad-hoc (`combinar_ambiguedades`, que componía candidatos
*a posteriori*) por una enumeración explícita del **producto de los puntos de
decisión** del verso: `generar_candidatos()` en `jumper_v2.py`.

### Recortes que tenía el generador antiguo

1. **`resolver_ambiguedades` llamaba a `combinar_ambiguedades` con los tres flags
   en `False`.** Es decir, sólo se componían dialefas entre sí; ninguna diéresis
   ni sinéresis se combinaba con nada. El código para hacerlo existía y no se usaba.
2. **`quitar_hiato` colapsaba todos los hiatos de la palabra a la vez**:
   `aéreo` → `er#o`, de 4 sílabas a 2 de golpe, y el candidato intermedio
   (una sola sinéresis) no existía. Ahora `quitar_hiato_en(palabra, k)` deshace
   sólo el k-ésimo.
3. **`separar_diptongo` devolvía un único diptongo por palabra**, y además el
   primero según el orden de la lista `diptongos`, no el primero de la palabra.
   `airear` sólo ofrecía `a~irear`. Ahora `posiciones_diptongo` los recorre en
   orden de palabra y cada uno es un candidato.
4. **Las composiciones de dialefas eran sólo por pares** (dos bucles anidados).

### Bug encontrado por el camino: las marcas no eran transparentes

`empieza_por_vocal('#óra')` devolvía `False` porque el `#` de sinéresis no es una
vocal, así que se perdía la sinalefa `que_ahora`. El generador antiguo lo
esquivaba por accidente: sólo insertaba la marca `if i == 1 or i == len(palabra)-1`,
nunca en la posición 0. Corregido con `sin_marcas()` en los dos predicados de
contacto — arregla también el caso simétrico de la marca en posición final, que
estaba latente en el original.

### El techo satura en 2 licencias simultáneas

| máx. licencias combinadas | techo ADSO100 | techo Carvajal |
|---|---|---|
| 1 | 0.9623 | 0.8417 |
| **2** | **0.9665** | **0.8447** |
| 3 | 0.9665 | 0.8447 |
| 4 | 0.9665 | 0.8447 |
| 5 | 0.9665 | 0.8447 |

Ningún verso de los tres corpus necesita combinar 3 o más licencias métricas.
`MAX_LICENCIAS = 2` es óptimo *y* más barato.

### Resultado

| corpus | sistema antes | sistema ahora | techo antes | techo ahora | candidatos/verso fallado |
|---|---|---|---|---|---|
| ADSO100 | 0.9487 | **0.9516** | 0.9630 | **0.9658** | 15.7 → **8.0** |
| ADSO | 0.9468 | **0.9498** | 0.9642 | **0.9673** | 16.7 → **8.1** |
| Carvajal | 0.8196 | **0.8221** | 0.8415 | **0.8447** | 11.0 → **5.9** |

El espacio de candidatos es a la vez **más ancho donde importa y la mitad de
grande**: la generación antigua producía duplicados y combinaciones mal formadas.
Tiempo de ejecución sin cambios (0.2 / 1.6 / 0.9 s).

### Lo que esto deja demostrado

Reparto del error con el generador nuevo:

| corpus | acierta | recuperable (desambiguador) | irrec. **tonicidad** | irrec. medida/silabeo |
|---|---|---|---|---|
| ADSO100 | 95.16 % | 1.42 % | 3.42 % | **0.00 %** |
| ADSO | 94.98 % | 1.74 % | 3.12 % | **0.16 %** |
| Carvajal | 82.21 % | 2.26 % | 14.18 % | 1.35 % |

**El silabeo está resuelto.** En ADSO100 no queda un solo verso cuya medida
correcta sea inalcanzable; en ADSO quedan 16 versos. Lo que queda es tonicidad
(paso 1) y, en mucha menor medida, el desambiguador (paso 3, ≈1.4–2.3 pp).

En Carvajal el 1.35 % de "medida" son en su mayoría artefactos del CSV
(versos truncados como `música oscura si ve-`, o `Length` incoherente con el
verso), no fallos del algoritmo.

### Nota: `tonicas_ocasionales` queda desactivado

Ofrecer `do`→`dó`, `quien`→`quién`, `oh`→`ó` como candidatos **empeora**
(+0/−12 en ADSO): el selector por ratio no puede juzgar una decisión de
tonicidad, sólo de licencia métrica. El mecanismo queda implementado y
apagado tras `MEJORAS['tonicas_ocasionales']`; es material del paso 1, donde un
modelo de tonicidad sí podrá usarlo.

---

## Estudio: ¿corpus mal anotado o algoritmo mejorable?

Herramientas: `tonicidad.py` (tasa de tonicidad por tipo de palabra),
`diagnostico_tonicidad.py` (clasifica el error), `explicabilidad.py` y `choque.py`
(¿lo explica algún rasgo?), `reanotacion.py` (¿cuánto compraría reanotar?),
`lista_reanotacion.py` (qué revisar exactamente).

### Método

Para cada aparición de cada palabra se localiza la sílaba donde caería su acento
léxico **dentro del análisis correcto** del verso (el candidato cuya medida
coincide con la del gold y cuyos acentos más se le parecen) y se mira si el gold
marca acento ahí. Se descartan las sílabas reclamadas por dos palabras a la vez
(sinalefa), donde no se puede saber de quién es el acento — sin ese filtro, `de`,
`el`, `que` o `y` parecen "tónicas" un 10 % de las veces y el diagnóstico sale
completamente falseado.

### Consistencia interna del gold

Decisiones de tonicidad que caen en palabras que el corpus trata de forma
uniforme (≥95 % o ≤5 % tónicas):

| corpus | uniforme | **masa ambigua** |
|---|---|---|
| ADSO100 | 98.85 % | **1.15 %** |
| ADSO | 96.82 % | **3.18 %** |
| Carvajal | 90.27 % | **9.73 %** |

### Reparto del error de tonicidad

| corpus | A) algoritmo (gold uniforme, jumper al revés) | B/C) gold no uniforme |
|---|---|---|
| ADSO100 | **0.52 %** | 1.15 % |
| ADSO | **0.06 %** | 3.18 % |
| Carvajal | **0.36 %** | 9.73 % |

Errores A (objetivos, corregibles sin discusión):

* **`cabe` (5 en ADSO, 6 en Carvajal) y `bajo` (4 en ADSO)**: están en `atonas`
  como preposiciones, pero en esos versos son **verbo** (*cabe* de caber) y
  **adjetivo/verbo**. Es el único caso real de tonicidad dependiente de la
  categoría gramatical con masa medible.
* `incluso`, `excepto` en `atonas` siendo adverbios (n=1 cada uno).
* `oh`/`ay` (30 en ADSO100): convención, no gramática — ver abajo.
* `nuestra`/`vuestra` (25 en Carvajal): convención del anotador.

### ¿Explica algo el contexto? No

Probados tres rasgos (choque acentual, primera palabra del verso, mayúscula
inicial) sobre las palabras de tonicidad variable: explican el **15–20 %** de la
masa, con reducciones de entropía pequeñas.

El choque acentual, que parecía la hipótesis fuerte, **no predice** cuando se
mide estricto sobre el gold:

| | sin choque | con choque |
|---|---|---|
| `no` (Carvajal, n=291) | P(tónica)=0.709 | 0.770 |
| `un` (Carvajal, n=241) | 0.812 | 0.692 |
| `oh` (ADSO, n=115) | 0.667 | 0.576 |

(El contraste global 0.73 vs 0.25 de *todas* las palabras es un confundido: las
palabras funcionales son a la vez átonas y vecinas de acentos léxicos.)

Y hay un argumento más fuerte contra la hipótesis de categoría gramatical: las
palabras que más masa ambigua aportan — `no`, `un`, `es`, `una`, `oh`, `ya`,
`todo`, `tan` — **tienen una sola categoría**. No hay POS que desambiguar.

### Lo que compraría reanotar

Gold "regularizado": para cada tipo de palabra se fija su tonicidad a la
**mayoritaria dentro del propio corpus** (sin importar ningún criterio externo;
sólo se elimina la contradicción interna). Sin tocar el algoritmo:

| corpus | acc actual | acc con gold consistente | ganancia | versos tocados |
|---|---|---|---|---|
| ADSO100 | 0.9516 | **0.9580** | +0.64 pp | 1.1 % |
| ADSO | 0.9498 | **0.9725** | +2.27 pp | 2.6 % |
| Carvajal | 0.8221 | **0.8828** | +6.08 pp | 9.6 % |

Control: el 99 % (ADSO) y el 91 % (Carvajal) de esas correcciones acercan el gold
a la decisión de jumper. Como el criterio de regularización se calcula **sólo
sobre el gold**, sin mirar el algoritmo, esto dice que jumper ya está alineado
con la práctica dominante de cada corpus y que las anotaciones minoritarias son
las que se salen.

*Cautela honesta:* es una estimación del techo de lo que da la consistencia. Un
reanotador humano no tiene por qué coincidir siempre con la mayoría.

### Casos indiscutibles

De las posiciones marcadas, son **palabras léxicas plenas que el gold deja sin
acentuar** pese a acentuarlas ≥90 % de las veces: 67 de 300 en ADSO, 42 de 453
en Carvajal.

```
sangre  (tónica 0.97 de 33)  mané sangre y luceros mezclados con rocío.
amor    (tónica 0.99 de 102) este amor sin futuro y esta luz de los dientes.
luz     (tónica 0.98 de 94)  este amor sin futuro y esta luz de los dientes.
cielo   (tónica 0.98 de 53)  y desemboca en noche, mientras el cielo raso
dulce   (tónica 0.96 de 78)  Dulce Señor, mis vanos pensamientos
señor   (tónica 0.94 de 51)  Señor Lope, este mundo todo es temas;
```

No hay teoría métrica en la que *sangre*, *amor*, *luz* o *cielo* sean átonas.

### Entregable: qué revisar exactamente

`lista_reanotacion.py` genera `reanotar-<corpus>.csv` con las posiciones donde el
corpus se contradice a sí mismo, con el verso, la palabra, la sílaba, lo que dice
el gold y lo que dice el uso mayoritario:

| corpus | posiciones | versos | % del corpus |
|---|---|---|---|
| ADSO100 | 13 | 13 | 0.9 % |
| ADSO | 300 | 265 | 2.6 % |
| Carvajal | 453 | 410 | 9.4 % |

Son **688 versos en total**, no 16 000: la reanotación es tarea de días, no de meses.

---

## El camino completo hasta el 100 %

`techo_total.py` descompone cada verso fallado en cascada. Con tonicidad perfecta,
un acento del gold es alcanzable si cae en la sílaba tónica de *alguna* palabra
del verso; lo que no cumple eso ya no es un problema de tonicidad.

| corpus | A acierta | B desambiguador | C **tonicidad** | D acento interno | E silabeo | **techo A+B+C** |
|---|---|---|---|---|---|---|
| ADSO100 | 95.30 % | 1.42 % | 3.13 % | 0.14 % | 0.00 % | **99.86 %** |
| ADSO | 95.12 % | 1.74 % | 2.79 % | 0.19 % | 0.16 % | **99.66 %** |
| Carvajal | 82.32 % | 2.26 % | 12.24 % | 1.83 % | 1.35 % | **96.83 %** |

En versos: quedarían **2** en ADSO100, **35** en ADSO y **139** en Carvajal.

### Qué es cada residuo

**D — el gold acentúa una sílaba que ninguna palabra puede acentuar.**
En ADSO son sobre todo **versos que no están en español**: `reqüiescant in bello,
que no in pace`, `Sit, o sancte Hymene, hace dies clara`, `hoje celebraon
desejadas bodas`. El sistema aplica reglas de acentuación castellana a latín y
portugués. Es una limitación nombrable y acotada.
En Carvajal (80 versos) el desfase es de ±1 sílaba repartido simétricamente
(35 a +1, 34 a −1) y sin concentrarse en el segundo hemistiquio, de modo que no
es un error sistemático de cómputo de hemistiquios: son posiciones que no
cuadran con ninguna silabación plausible del verso.

**E — no se alcanza siquiera la medida.**
En Carvajal, artefactos del CSV: versos truncados (`música oscura si ve-`),
columna `Length` incoherente con el verso (`de las frágiles y grasas hojas del
nazareno` anotado 3-6-7-9). En ADSO, 16 versos.

### La conclusión

El techo arquitectónico de este enfoque sobre endecasílabo del Siglo de Oro está
en **~99.9 %**. Lo que separa al sistema de ahí es, casi todo, tonicidad — y la
tonicidad ya está medida: sólo el 0.06–0.52 % de las decisiones son error
objetivo del algoritmo; el resto es anotación que se contradice a sí misma.

Es decir: **"resolver la tonicidad" contra el gold actual es imposible por
definición**, porque el gold no es una función. Contra un gold consistente, el
sistema ya estaría hoy en 0.9580 / 0.9725 / 0.8828, y el techo sigue en 99.9 %.

---

## De quién es la culpa de cada verso que falla (`culpa.py`)

No basta con oponer «algoritmo» a «anotación»: hay una tercera cosa, y no es la
más pequeña.

| corpus | fallos | desambiguador | convención | gold contradictorio | otra lengua | artefacto / otros |
|---|---|---|---|---|---|---|
| ADSO100 | 66 | **1.42 %** | 1.92 % | 0.64 % | 0.07 % | 0.64 % |
| ADSO | 501 | **1.74 %** | 0.00 % | 2.33 % | 0.03 % | 0.78 % |
| Carvajal | 774 | **2.26 %** | 2.86 % | 7.74 % | 0.00 % | 4.82 % |

**Desambiguador — puro algoritmo.** El análisis correcto está entre los
candidatos y el sistema elige otro. No tiene nada que ver con la anotación: es
error nuestro, y es la única bolsa que sigue mereciendo ingeniería.

**Convención — ni error del corpus ni del algoritmo.** El corpus es coherente
consigo mismo pero su criterio no es el de la norma. En ADSO100 es enteramente
`oh` y `ay` (el punto que la norma dejó abierto); en Carvajal, `tan`,
`nuestro/a/os/as`, `mientras`, `cada` y los relativos. Se resuelve *decidiendo*,
no corrigiendo — y la decisión tiene coste en el otro sentido. ADSO da 0.00 %
porque la norma se derivó en buena parte de su uso.

**Gold contradictorio.** El corpus se contradice a sí mismo. Es lo que cubre la
lista de reanotación.

**Artefacto / otros.** En Carvajal, 4.82 %: versos truncados, `Length`
incoherente con el verso y los desfases de ±1 sílaba que no cuadran con ninguna
silabación plausible.

### Matiz importante

Decir «lo que queda es todo anotación» sería exagerado. Entre **1.4 y 2.3 puntos
son fallo de desambiguación**, con el análisis correcto ya generado y a mano.
Esa es exactamente la cifra que apareció al principio como techo del
desambiguador, y sigue siendo trabajo pendiente de algoritmo.

---

## Mejora del desambiguador (plan aprobado, ejecutado)

### Resultado

| | adso100 | ADSO test* | Carvajal test* | adso | carvajal |
|---|---|---|---|---|---|
| paper IEEE Access | 0.9487 | — | — | 0.9468 | 0.8196 |
| antes de esta fase | 0.9537 | 0.9534 | 0.8428 | 0.9519 | 0.8232 |
| **ahora** | **0.9573** | **0.9568** | **0.8437** | **0.9558** | **0.8232** |
| Δ de esta fase | +0.0036 (+7/−2) | +0.0035 (+34/−14) | +0.0009 (+4/−2) | +0.0039 (+66/−26) | +0.0000 (+5/−5) |

\* conjuntos **reservados**: pesos y patrones estimados sólo en la mitad de
desarrollo, partida **por autor** (ADSO) y **por obra** (Carvajal), nunca por verso.

Tiempo: 0.22 / 1.90 / 1.05 s — sin cambio apreciable.
Culpa del algoritmo en ADSO: 2.21 % → **1.86 %**.

### Qué se hizo

**1. Recuperar la puntuación.** `quitar_puntuacion` se aplicaba en la primera
línea del análisis, así que el desambiguador no podía saber si un contacto caía
en una pausa — el rasgo que más predice la dialefa (×2.05). `contexto_verso()`
la recupera una sola vez desde el verso original, sin tocar el contador de
sílabas. Regresión verificada: idéntica con los rasgos desactivados.

**2. La tradición medida en vez de enumerada.** `clasificar` comparaba con una
lista de patrones canónicos escrita a mano. `patrones.py` la sustituye por
P(patrón) estimada del corpus, con dos respaldos:

* **por hemistiquios** en versos compuestos — la tradición describe el
  alejandrino como dos heptasílabos, no como un patrón de 14 posiciones. Pasa de
  107 patrones para 369 versos a **27 patrones con los 8 primeros cubriendo el 90.5 %**;
* **por distancia al final del verso**, agrupando todas las medidas, para las
  medidas raras. Saca a la luz la alternancia rítmica anclada en el final:

  | distancia al final | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
  |---|---|---|---|---|---|---|---|
  | P(acento) | 1.000 | **0.053** | 0.424 | 0.142 | **0.769** | 0.084 | 0.495 |

**3. Pesos de licencia = probabilidades observadas.** `estimar_pesos.py` mide
P(licencia | contexto) y el puntuador usa su log-odds. Sin parámetros ajustados:

```
puntuación(candidato) = log P(patrón) + Σ log-odds(licencias)
```

Los dos términos son log-probabilidades medidas y `PESO_LICENCIAS = 1.0` es la
suma pura. Cada peso se publica con su n y tiene lectura lingüística directa.

**4. La regla `dó`.** `do` relativo es átono; `dó` interrogativo, tónico. Los
textos áureos no siempre escriben la tilde, pero el signo de interrogación del
verso la delata: **0.79 de tónicas frente a 0.065** en el resto.

### Hallazgo: qué transfiere y qué no

Comparando las probabilidades entre corpus, **los pesos de dialefa transfieren**
(razones 0.86–1.32 entre ADSO y Carvajal) pero **los de diéresis y sinéresis no**:
la sinéresis es un rasgo de época, no fonológico — base 0.152 en el Siglo de Oro
frente a 0.091 en Carvajal. Por eso los pesos se estiman sobre desarrollo
agrupado de ambos corpus y no sobre uno solo: estimarlos sólo en ADSO daba +0.0021
en ADSO y **−0.0030 en Carvajal**.

### Cuánto cuesta ser interpretable

`ranker.py` entrena un perceptrón promediado sobre los mismos rasgos, como
referencia. Precisión de ordenación sobre los versos ambiguos resolubles:

| | desarrollo | **prueba** |
|---|---|---|
| puntuador medido (el del sistema) | 0.9158 | **0.8835** |
| ranker aprendido (referencia) | 0.9215 | **0.8872** |

**0.37 puntos.** Ese es el precio de tener pesos justificables uno a uno, sobre
el subconjunto ambiguo — y sobre el corpus entero es una fracción de eso.

Además el ranker **redescubre la misma estructura**: diéresis muy negativa,
`dialefa|triple|pausa` y `dialefa|tonica|pausa` muy positivas, `dialefa|iguales`
negativa. Y penaliza el `ratio` de `clasificar` (−6.3) cuando dispone de
`logP_patron` (+5.1): evidencia de que la lista canónica escrita a mano sobra en
cuanto hay tradición medida.

### Reglas descartadas por no separar

* **`o`** interjección vs. conjunción: tras `¡`/`¿` sube a 0.57 (n=21). Es cara o
  cruz; no entra.
* **`si`/`sí`**: 0.00 tónicas en 480 apariciones. Los corpus **sí** escriben esa
  tilde. No hay nada que corregir.

---

## Escandir un verso solo: quitarle la dependencia del contexto

**El problema de uso.** El módulo de poemas calcula las medidas frecuentes del
contexto y aproxima cada verso ambiguo hacia ellas. Es correcto para un poema,
pero desconcierta a quien analiza un verso suelto: el mismo verso cambia de
análisis según sus vecinos, y no hay forma de preguntar «¿cómo suena éste solo?».

Con el puntuador probabilístico eso ya se puede formular, porque el criterio es
una probabilidad y no una lista de medidas admitidas:

```
log P(medida) + log P(patrón | medida) + Σ log-odds(licencias)
```

`escandir_verso(verso)` elige la lectura más probable del verso **en aislamiento**,
sin mirar nada más.

### Cuánto cuesta

| | adso100 | adso | carvajal |
|---|---|---|---|
| a) contexto impuesto (actual) | 0.9573 | 0.9558 | 0.8232 |
| b) **verso solo, probabilístico** | 0.9530 | 0.9525 | **0.8291** |
| c) **isométrico → a ; polimétrico → b** | **0.9573** | **0.9558** | **0.8291** |

Prescindir **por completo** del contexto cuesta 0.43 y 0.33 puntos en los corpus
isométricos — mucho menos de lo que cabía temer — y **gana 0.59 en el polimétrico**,
que es justo donde la heurística de la medida frecuente fuerza peor.

De ahí `escandir_poema`, que decide antes de empezar: si el poema es isométrico
su medida se conoce y conviene imponerla (es lo que hace un lector que sabe que
tiene delante un soneto); si es polimétrico, cada verso se escande por sus
propios méritos. Es el mejor de los dos en los tres corpus.

`escandir_texto` pasa a usarlo. Coste: Carvajal completo 1.03 s → 2.71 s, porque
se puntúan todos los candidatos de todos los versos en vez de sólo los ambiguos.
Sigue siendo un orden de magnitud más rápido que Rantanplan.

### Lo que NO funcionó

**El contexto como prior blando.** Mezclar la distribución local de medidas con
la de la tradición, `log[(1-λ)·P_trad + λ·P_poema]`, parecía la solución elegante.
Medido, es peor que las dos opciones puras (0.9402 / 0.9344 / 0.8307 con λ=0.3):
gana algo en polimétrico pero pierde mucho en isométrico, donde la restricción
dura es sencillamente correcta. Retirado.

**Reanalizarlo todo.** La ventaja del módulo actual en corpus isométricos viene
de ser conservador: sólo interviene cuando la medida calculada es implausible.
Reanalizar todos los versos con el criterio probabilístico rompe más versos
correctos de los que arregla (−1.0 punto en ADSO).

### Bug corregido por el camino

`_CONTEXTO_ACTUAL` (el contexto del verso original, que necesita la regla `dó`)
es estado global fijado al analizar un verso con puntuación. `escandir_verso` no
lo fijaba, así que heredaba el contexto del verso anterior. Ahora ambas entradas
nuevas lo fijan explícitamente. El módulo de poemas nunca estuvo afectado.

---

## Fiabilidad y profesionalización del código

### Bugs encontrados y corregidos

Los tres primeros los encontró **la propia suite de pruebas** al escribirla, no
la lectura del código.

| bug | síntoma | efecto |
|---|---|---|
| `normalizar_qu_gu` no cubría los dígrafos con tilde | `sanguíneos` daba **5 sílabas** en vez de 4: la *u* muda de `guí` contaba como vocal | ADSO **0.9558 → 0.9561**; era la causa de que «Espíritus sanguíneos vaporosos» llevara toda la sesión en la categoría de silabeo irrecuperable |
| ü ortográfica confundida con diéresis poética | `ungüento` daba 4 sílabas: `güe` **sí** es diptongo (*un-güen-to*), a diferencia de `rü-i-na` | corregido: la ü sólo se neutraliza tras `g`/`q` |
| palabra sin vocales | `palabra_silabas_acentos('psst')` devolvía acento en la sílaba **0**, que no existe | ahora `None`, y el verso lo omite |
| entrada vacía o sólo puntuación | **`IndexError`** | análisis vacío bien formado |
| salida etiquetada | `'¡Oh, bella Clori!...'` salía como `'oh bella clori...'` | `proyectar_marcas` devuelve el verso del usuario con las marcas encima |
| estado global `_CONTEXTO_ACTUAL` | un verso heredaba el contexto del anterior | eliminado: el contexto se pasa como parámetro |

Una regresión propia por el camino, digna de mención: al arreglar la entrada
vacía filtré los tokens vacíos de `verso_op` — y **el token vacío es la marca de
dialefa**. Costó 4.6 puntos hasta que la evaluación lo delató. Ahora está
comentado en el sitio para que nadie lo repita.

### Cifras y números romanos

`expandir_numeros` los lee antes de contar: `1605` → *mil seiscientos cinco*,
`XVI` → *dieciséis*. Los romanos tras nombre propio se leen como ordinales
(*Felipe segundo*) y el resto como cardinales (*el siglo dieciséis*), que es la
lectura española y da otro cómputo. No se tocan las palabras que parecen romanos
(`mi`, `di`, `vi`, `mil`).

### Suite de pruebas

`lab/test_jumper.py`, 18 pruebas, sólo biblioteca estándar:

```bash
python3 -m unittest discover -s lab -p 'test_*.py'
```

Cubre silabeo palabra a palabra, sinalefa, expansión de números, casos límite,
**determinismo** (que un verso no cambie según lo analizado antes — el fallo que
ya ocurrió una vez), el contrato público que usan la app y el notebook, y
umbrales de precisión sobre los tres corpus.

### Limpieza

De 1355 líneas con nueve flags, cinco políticas y código muerto, a **1198** con
más funcionalidad. Se retiraron: los cinco flags que ya eran resultados cerrados,
las tres políticas de desambiguación que perdieron y su maquinaria (`COSTES`,
`coste_licencias`, `coste_choques`), `combinar_ambiguedades`,
`combinar_con_simbolo`, `_marcar_dieresis` y el bloque de anotación de
candidatos que `resolver_ambiguedades` ya ignoraba — no sólo código muerto, sino
cómputo desperdiciado en cada verso ambiguo.

`MEJORAS` conserva una sola opción, porque es la única que sigue siendo una
elección: `'patron'` (desambiguador nuevo) o `'original'` (heurística del
artículo, para reproducirlo).

### Un solo fichero otra vez

`lab/construir.py` genera `lab/jumper.py`: 1568 líneas, **cuatro imports de la
biblioteca estándar** y las tablas medidas embebidas como literales. Se mantiene
el `wget jumper.py` del notebook y la afirmación de cero dependencias del
artículo. Verificado copiándolo a un directorio limpio.

El desarrollo sigue en módulos separados; el fichero se regenera con
`python3 lab/construir.py`.

### Estado

```
adso100 0.9573   adso 0.9561   carvajal 0.8234  (0.8291 vía escandir_poema)
18/18 pruebas    0.23s / 1.90s / 1.05s
```

---

## Análisis de rima

Portado de `js/rhymeAnalyzer.js` de [jumper_web](https://github.com/grmarco/jumper_web),
apoyándose en el análisis de palabra de Jumper en lugar de duplicarlo — el módulo
original lleva su propia copia de la lógica de acentuación, y es una copia
antigua que arrastra el bug de `qu`/`gu` con tilde.

Evaluado con `lab/eval_rima.py` contra la columna `Rhyme` de `carvajal.csv`:
**3 064 versos anotados, 81 obras con esquema completo**, un gold que no se había
usado nunca.

### Resultado

| sistema | esquema exacto | por verso |
|---|---|---|
| Rantanplan 0.7.1 (`always_return_rhyme=True`) | 0.466 | 0.6090 |
| jumper_web (JS original) | 0.569 | 0.7008 |
| **lab/rima.py** | **0.699** | **0.8355** |

### Correcciones sobre el original, todas medidas

1. **Núcleo de la sílaba tónica**, no la primera vocal del diptongo: *tierra*
   rima con *guerra*. El original tomaba la *i* y lo parcheaba con un
   `slice(idx-1+len)` frágil.
2. **Quitar la tilde de la clave**: la posición ya indica la tónica, y
   conservarla impedía que *dónde* rimase con *esconde*.
3. **Dos pasadas**: toda la consonancia y después la asonancia. Resolverlas
   verso a verso hace que un verso temprano que sólo asona se lleve versos que
   habrían formado grupo consonante.
4. **Yeísmo con `ll`/`y` como consonante.** Convertirlas en la vocal *i* crea
   diptongos falsos (*sollozo* → *soiozo*) y **costó 10 puntos**.
5. **El caso se decide una vez por poema**, no grupo a grupo: consonante
   mayúscula, asonante minúscula. Acierta en **79 de 81 obras**; la regla de
   arte mayor/menor sólo en 61.
6. **Reconocimiento de forma estrófica** (la idea que sí valía la pena tomar de
   Rantanplan): se calcula el esquema bajo las dos hipótesis de rima y gana la
   que produce una forma reconocible — soneto, cuartetos, terceto encadenado,
   pareados. Antes: 0.603. Después: 0.644.
7. **El romance se reconstruye, no se filtra.** Sus impares son libres pero
   pueden asonar por azar, así que no se detecta mirando el esquema ya
   construido: hay que comprobar la forma sobre las rimas y reconstruirlo. Con
   dos guardas para no confundirlo con un ABAB consonante cuyos pares asuenan
   por añadidura. De 0.644 a **0.699** y de 0.754 a **0.835**.

### Hipótesis probadas y descartadas

* **Ventana de localidad.** La rima suele ser local —dentro de la estrofa—, así
  que limitar su alcance parecía obvio. Medido, **empeora en todos los valores**
  (0.616 con ventana de 16 frente a 0.699 sin límite): las silvas de este corpus
  riman a mucha distancia.
* **Detectar el romance por cobertura del mayor grupo asonante** (72/81, umbral
  ajustado sobre 15 poemas) o **por regularidad de alternancia** (69/81, frente a
  66/81 de "siempre consonante"). Ninguna fiable; se resolvió reconstruyendo la
  forma.

### Una corrección sobre Rantanplan

En una primera medición pareció que se abstenía en 48 de 81 poemas y que, donde
respondía, acertaba el 98.5 %. **Era un parámetro por defecto**: con
`always_return_rhyme=True` responde en 80 de 81 y baja a 0.6090. Aquel 98.5 % era
sobre un subconjunto que él mismo seleccionaba.

### Lo que queda

**Cuatro poemas concentran el 59 % del error**, y son formas largas e inusuales:
*Siesta en el Mirador* (bloques de siete versos monorrimos), *Centinelas*
(silva de 7/11/14 muy irregular), *Sol que Alude*, *Las Ínsulas Extrañas*.
Ampliar el catálogo de formas es el camino, pero cada forma nueva cubre un solo
poema de este corpus: haría falta más material anotado para que valga la pena.

---

## El error de medida en Carvajal

Fallar la medida es el error más grave: si el verso no mide lo que debe, el
patrón acentual ya no puede ser correcto. `lab/medidas.py` estudia, para cada
verso cuya medida no se alcanza, qué medidas **puede** producir el algoritmo,
cuál pide el gold y si la columna `Length` concuerda con su propio `Metric`.

La señal que lo desató: en el grupo mayoritario las medidas alcanzables eran
**siempre mayores** que la del gold, nunca menores. Contábamos de más, y de
forma sistemática.

### Tres bugs

**1. La *h* intervocálica bloqueaba el diptongo.** Es muda y no debería
romperlo: `sobrehumana` daba 5 sílabas en vez de 4, `prohibido` 4 en vez de 3,
`rehusar` 3 en vez de 2. Y como el par resultante sí es diptongo, `posiciones_hiato`
devolvía `[]` y **tampoco se ofrecía la variante con sinéresis**: la medida
correcta quedaba fuera de alcance por completo.

**2. La cesura se cerraba en palabra átona.** En `Ciñe tu anillo de oro mi caz.
Y cuando todas`, `en_hemistiquio(6, factor_de=1, arte=14)` daba `6+1 == 7` y el
algoritmo daba por cerrado el hemistiquio **después de la preposición «de»**,
bloqueando su propia sinalefa `de_oro`. Un hemistiquio no puede acabar en átona;
la guarda `palabra not in atonas` existía para la compensación y faltaba en el
bloqueo de la sinalefa.

**3. Se decidía por la longitud si un verso era compuesto.** La cesura es un
fenómeno general —la cláusula rítmica española no da para más de once sílabas, y
por eso los versos largos se parten en hemistiquios—, así que **ninguna medida
debe quedar excluida a priori**. Lo que estaba mal era imponerla por regla.

Medido por medida en Carvajal, la cesura es **imprescindible** en el alejandrino
y **perjudica** en todas las demás:

| medida | n | con cesura | sin cesura |
|---|---|---|---|
| **14** | 677 | **0.7858** | 0.6160 |
| 12 | 44 | 0.7500 | **0.8182** |
| 13 | 19 | 0.5789 | **0.8947** |
| 15 | 19 | 0.5789 | **0.7368** |
| 16 | 12 | 0.7500 | **0.8333** |
| 17 | 11 | 0.6364 | **0.7273** |

Eso no dice que esos versos no tengan cesura, sino que **la anotación no aplica
su compensación silábica** salvo en el alejandrino, que es el único que marca
con barra:

| medida | versos | con cesura (`/`) |
|---|---|---|
| 11 | 2 336 | 0 % |
| 12 | 41 | 0 % |
| 13 | 19 | 0 % |
| **14** | **682** | **97.1 %** |
| 15 | 20 | 15 % |
| 16, 17, 20, 23 | 35 | 0 % |

**Dónde cae la cesura ya era correcto.** `ceil(n/2)` no parte el verso por la
mitad simétrica: da 7+6 para el tridecasílabo, 8+7 para el pentadecasílabo y 9+8
para el heptadecasílabo, que son exactamente los cortes clásicos. La única
variante que no cubre es el 7+5 del dodecasílabo.

**Si un verso largo es compuesto** queda como opción declarada, `CESURA`:

* `'clasica'` (por defecto) — todo verso de más de once sílabas se lee como
  compuesto, que es la doctrina: la cláusula rítmica española no admite más de
  once sílabas seguidas sin pausa.
* `'probable'` — se calculan las dos lecturas y gana la más probable según el
  modelo de la tradición.

`'probable'` rinde 0.20 puntos más en Carvajal (0.8273 frente a 0.8253) y 0.23 en
su mitad reservada, pero es una decisión **estadística sobre este corpus**, no
normativa. Por defecto va la norma: un escandidor tiene que aplicar bien el
criterio clásico antes que apurar décimas en un dataset.

### Resultado

| | antes | ahora |
|---|---|---|
| Carvajal | 0.8241 | **0.8253** |
| Carvajal reservado | 0.8451 | **0.8460** |
| ADSO | 0.9570 | 0.9570 |
| ADSO100 | 0.9558 | **0.9573** |
| versos con la medida inalcanzable | 59 (1.35 %) | **45 (1.03 %)** |

(Con `CESURA = 'probable'`: Carvajal 0.8273, reservado 0.8483, 43 inalcanzables.)

### De quién es lo que queda

De los 45: **43 % es claramente del corpus** —versos truncados en el fichero
(`música oscura si ve-`), `Length` que no cuadra con su propio patrón,
medidas imposibles (`álamos vencidos` anotado con 3 sílabas cuando tiene 6)— y
un 7.5 % es nuestro: versos que acaban en palabra átona por encabalgamiento
(`…con la`), donde forzamos tónica la última palabra y además le sumamos el +1
de aguda. Son 4 versos; no se tocó por no ajustar a cuatro casos.

### Validación independiente de la rima: los sonetos de ADSO

Toda la rima se había medido sobre Carvajal, que es también donde se tomaron las
decisiones. ADSO no trae anotación de rima, pero **son sonetos**: su estructura
se conoce sin anotarla. Son **692 sonetos completos**, de otra época y otro
anotador, que no han intervenido en ninguna decisión del módulo.

`lab/eval_rima_adso.py` comprueba si el análisis recupera la forma: cuartetos
ABBA ABBA o ABAB ABAB y tercetos con dos o tres rimas.

| | cuartetos | tercetos | soneto completo |
|---|---|---|---|
| antes | 0.949 | 0.967 | 0.919 |
| **ahora** | **0.980** | **0.981** | **0.961** |

Que un módulo afinado sobre Carvajal recupere el 96 % de los sonetos de ADSO es
la mejor evidencia de que no está sobreajustado.

### Dos mejoras que salieron de ahí, las dos doctrinales

**El acento de los adverbios en `-mente`.** La rima la manda siempre la
terminación: *fácilmente* rima en `-ente`, no en `-acilmente`. Fallaba sólo
cuando la base lleva tilde, porque se tomaba esa tilde como acento. El doble
acento de `-mente` estaba implementado en el análisis de verso pero no en el de
palabra, que es lo que usa la rima.

**La forma completa los versos sueltos.** Un poeta puede permitirse una rima
imperfecta: en un soneto ABBA ABBA cuyo segundo verso sólo *asuena* con el grupo
B, ese verso pertenece a B porque **la forma lo exige**. Un lector lo ve; el
agrupamiento por rima, solo, no. Se completa únicamente cuando el verso asuena
con exactamente un grupo existente **y** al asignarlo el esquema pasa a encajar
en una forma del catálogo.

Resultado: ADSO 0.919 → **0.961** y Carvajal 0.699 → **0.712**. Subir en los dos
a la vez, y sobre todo en el que no se tocó, es lo que distingue una mejora real
de un ajuste.

### El yeísmo es indiferente

Igualar `ll` e `y` es una decisión de época —en el Siglo de Oro eran fonemas
distintos—, así que quedó tras la opción `YEISMO`. Medido sobre los sonetos de
ADSO: **cifras idénticas con y sin él**. Los pares `ll`/`y` en posición de rima
son demasiado escasos para decidir nada.

### Lo que queda

27 sonetos de 692. El 81 % son versos sueltos cuya pareja tampoco asuena en
nuestro modelo (`urdimbre` con `diciembre`), y cinco tienen cuartetos que no son
ni ABBA ni ABAB. Ampliar más el catálogo o relajar más la rima cubriría casos
sueltos a costa de precisión: es donde conviene parar.
