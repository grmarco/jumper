# Criterio de tonicidad para la escansión automática del español

**Versión 1.0 — 21 de agosto de 2026**

Norma explícita sobre qué palabras llevan acento en el verso. Se deriva del uso
mayoritario observado en ADSO (10 269 versos), ADSO100 (1 404) y la antología
anotada por Antonio Carvajal (4 378), contrastado con la descripción fonológica
estándar. Su forma ejecutable es la función `es_atona` de `jumper.py`.

## Por qué hace falta

El error que le queda a Jumper se reparte así:

| corpus | error objetivo del algoritmo | anotación internamente contradictoria |
|---|---|---|
| ADSO100 | 0.52 % | 1.15 % |
| ADSO | 0.06 % | 3.18 % |
| Carvajal | 0.36 % | 9.73 % |

Ni el choque acentual ni la categoría gramatical explican esa contradicción (ver
`README.md`, sección «¿corpus mal anotado o algoritmo mejorable?»). No es un
problema de algoritmo: es que **no había norma escrita**, así que cada anotador
—y cada lote— resolvió los casos dudosos a su manera. Este documento la fija,
para que el sistema deje de perseguir la convención de cada corpus y pueda
comprobarse contra un criterio.

## Cómo se leen las tablas

Cada celda es la proporción de apariciones en que el corpus marca acento en esa
palabra, medida sobre el análisis correcto del verso y **descartando las sílabas
que dos palabras comparten por sinalefa** (sin ese filtro, `de`, `el`, `que` e `y`
parecen tónicas un 10 % de las veces y el diagnóstico sale falseado).

---

## 1. Clases átonas — consenso de los tres corpus

Ninguna discusión: los tres corpus coinciden por debajo de 0.05.

### 1.1 Artículo determinado — **átono**

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `el` | 0.00 (199) | 0.00 (1621) | 0.00 (702) |
| `la` | 0.00 (255) | 0.00 (1635) | 0.01 (874) |
| `lo` `los` `las` | 0.00 | 0.00 | 0.00 |

Incluye las contracciones `al` y `del`.

### 1.2 Preposiciones — **átonas**

`a, ante, con, contra, de, desde, durante, en, entre, hacia, hasta, mediante,
para, por, sin, so, sobre, tras`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `de` | 0.00 (307) | 0.00 (2238) | 0.00 (1142) |
| `en` | 0.00 (216) | 0.00 (1340) | 0.00 (496) |
| `por` | 0.01 (90) | 0.00 (635) | 0.01 (167) |
| `para` | 0.07 (28) | 0.02 (201) | 0.02 (108) |
| `sobre` | 0.00 (3) | 0.03 (40) | 0.02 (62) |
| `contra` | 0.00 (3) | 0.07 (28) | 0.14 (21) |

Las polisílabas (`para`, `sobre`, `contra`, `entre`) se comportan igual que las
monosílabas: no reciben acento aunque tengan vocal plena.

**Excepciones que NO son preposición** (ver § 3): `cabe`, `bajo`, `según`.

### 1.3 Conjunciones — **átonas**

`y, e, ni, o, u, que, si, pero, mas, sino, pues, porque, aunque, conque, como,
cuando, mientras`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `y` | 0.00 (284) | 0.00 (1852) | 0.00 (923) |
| `que` | 0.00 (258) | 0.00 (1947) | 0.00 (466) |
| `si` | 0.03 (39) | 0.00 (399) | 0.01 (83) |
| `mas` | 0.00 (23) | 0.00 (194) | 0.00 (34) |
| `como` | 0.00 (9) | 0.00 (180) | 0.04 (219) |

`mas` (conjunción adversativa) es átona; `más` (adverbio) es tónica: 0.97–1.00.
La tilde ya los distingue y el algoritmo la respeta.

### 1.4 Pronombres clíticos — **átonos**

`me, te, se, nos, os, le, les` — 0.00–0.03 en los tres corpus. También `lo, la,
los, las` en función de complemento.

### 1.5 Posesivos antepuestos — **átonos**

`mi, mis, tu, tus, su, sus, nuestro/a/os/as, vuestro/a/os/as`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `mi` | 0.00 (68) | 0.00 (614) | 0.01 (156) |
| `su` | 0.00 (91) | 0.00 (608) | 0.01 (287) |

Los polisílabos son divergencia declarada (§ 4).

### 1.6 Relativos — **átonos**

`que, quien(es), cual(es), cuyo/a/os/as, donde, adonde, do, cuanto/a/os/as, cuan, tan`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `quien` | 0.00 (30) | 0.00 (226) | 0.18 (17) |
| `donde` | 0.00 (8) | 0.00 (62) | 0.28 (46) |
| `do` (= donde) | 0.17 (6) | 0.21 (95) | — |

Los interrogativos y exclamativos correspondientes (`qué, quién, cuál, dónde,
cuándo, cómo, cuánto`) llevan tilde y son **tónicos**; la ortografía ya los separa.

### 1.7 Tratamientos — **átonos**

`don, doña, fray, frey, san, sor`. Datos escasos (n < 25) y algo mezclados
(`don` 0.29 en ADSO); se mantienen átonos por coherencia de clase y se marcan
para revisión.

---

## 2. Clases tónicas — consenso de los tres corpus

### 2.1 Artículo indeterminado — **tónico**

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `un` | 1.00 (32) | 1.00 (346) | 0.73 (241) |
| `una` | 1.00 (10) | 1.00 (83) | 0.89 (99) |

A diferencia del determinado. Con 429 apariciones al 1.00 en ADSO, la norma es
clara; Carvajal se aparta (§ 4).

### 2.2 Pronombres tónicos — **tónicos**

`yo, tú, él, ella, mí, ti, sí, nosotros, vosotros, ellos` — 0.94–1.00.

### 2.3 Adverbios — **tónicos**

`no, ya, muy, más, menos, solo/sólo, bien, mal, siempre, nunca, hoy, ayer, ahora, luego`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `no` | 1.00 (91) | 1.00 (817) | 0.75 (291) |
| `ya` | 0.95 (22) | 0.94 (268) | 0.93 (70) |
| `más` | 1.00 (53) | 1.00 (466) | 0.97 (117) |
| `siempre` | 1.00 (16) | 1.00 (91) | 0.97 (63) |

### 2.4 Demostrativos, cuantificadores y numerales — **tónicos**

`este, esta, ese, esa; todo, tal, cada; dos, tres … mil; gran`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `este` | 1.00 (10) | 1.00 (106) | 0.89 (27) |
| `todo` | 1.00 (16) | 1.00 (104) | 0.91 (67) |
| `gran` | 0.83 (6) | 0.86 (78) | 1.00 (3) |

### 2.5 Adverbios en `-mente` — **doble acento**

El adverbio conserva el acento de la base y añade el de `-mén-te`:
*e-ter-na-**mén**-te* → acentos en 1 y 4 (relativos a la palabra).

Es el punto en que ADSO y ADSO100 más se contradicen: de los 16 versos que ambos
anotan distinto entre los 1 387 que comparten, la mayoría son adverbios en
`-mente` (ADSO100 marca el acento secundario, ADSO no). Desactivarlo empeora los
tres corpus (−0.0107 / −0.0063 / −0.0096), de modo que la anotación de ADSO es la
equivocada.

---

## 3. Reglas contextuales — homógrafos que sí alternan

Cuatro casos, todos contrastados. Son la única tonicidad dependiente de
categoría gramatical con masa medible en estos corpus.

| regla | tónica | contraste | evidencia |
|---|---|---|---|
| `cabe` | **siempre** | — | 1.00 (n=11): es el verbo *caber*, no la preposición arcaica |
| `aun` ante `no` | **sí** (= *aún*, todavía) | `aun` en el resto: 0.20–0.23 (n=27) | 0.75–1.00 (n=5) |
| `bajo` no seguido de determinante | **sí** (adjetivo/verbo) | `bajo` + determinante (preposición): 0.38 (n=21) | 1.00 (n=7) |
| `puesto` no seguido de `que` | **sí** (sustantivo/participio) | `puesto que` (locución conjuntiva): 0.17 (n=6) | 1.00 (n=13) |
| `luego` fuera de posición inicial | **sí** (adverbio temporal) | `luego` inicial (conjunción ilativa): 0.50 (n=10) | 0.97 (n=37) |

`incluso` y `según` figuraban como preposiciones átonas y son adverbio y
preposición tónica: 1.00 en todos los casos observados.

---

## 4. Divergencias declaradas

Casos en que los corpus **no** coinciden. Se fija criterio y se hace constar qué
corpus se aparta, para que la discrepancia sea auditable y no invisible.

| palabra | criterio | se aparta | motivo |
|---|---|---|---|
| `tan` | átona | Carvajal (0.80, n=56) | cuantificador proclítico; ADSO 0.01 con n=329 |
| `nuestro/a/os/as` | átona | Carvajal (0.86–1.00, n=66) | posesivo antepuesto = proclítico |
| `vuestro/a/os/as` | átona | ADSO (0.12–0.20, n=110) | misma clase |
| `mientras` | átona | Carvajal (0.75, n=28) | conjunción |
| `cuando` `donde` `cual` `cuanto` `cuyo` | átonas | Carvajal (0.28–1.00) | relativos |
| `no` | tónica | Carvajal (0.75, n=291) | adverbio con acento propio; ADSO 1.00 con n=908 |
| `un` `una` | tónicas | Carvajal (0.73 / 0.89) | ADSO 1.00 con n=429 |
| `ti` | tónica | Carvajal (0.57, n=30) | pronombre tónico por definición |
| `cada` | tónica | Carvajal (0.41, n=17) | ADSO 1.00 con n=40 |

El patrón es nítido: **Carvajal marca como tónicas palabras que ADSO trata como
proclíticas**. Es coherente con una anotación de ritmo percibido antes que de
acento léxico. La norma adopta el criterio léxico porque es el reproducible.

### 4.1 Punto sin resolver: `oh`

| | ADSO100 | ADSO | Carvajal |
|---|---|---|---|
| `oh` | **0.00** (26) | 0.60 (115) | 0.63 (41) |
| `ay` | 0.00 (4) | 0.90 (63) | 1.00 (9) |

De los 23 versos con `oh` que ADSO y ADSO100 comparten, **22 están anotados
igual**: ADSO100 no des-acentuó nada al revisar. La diferencia está entre los
sonetos que cubre ADSO100 y el resto de ADSO, es decir, **inconsistencia entre
lotes del propio ADSO**, no dos criterios enfrentados.

La norma adopta **tónica** provisionalmente (la interjección es núcleo
exclamativo, y es lo que hacen 2 de 3 corpus), y deja constancia de que este
punto necesita decisión editorial explícita. Coste de la decisión: 26
apariciones en ADSO100, 46 en ADSO.

---

## 5. Cómo se aplica

1. **Al algoritmo.** La norma es la función `es_atona` de `jumper.py`, con su
   léxico por clases y sus reglas contextuales.
2. **A la reanotación.** Aplicando la norma al gold se localizan las posiciones
   donde la anotación contradice el uso mayoritario del propio corpus: 13 en
   ADSO100, 300 en ADSO y 453 en Carvajal — **688 versos en total**. Es tarea de
   días, no de meses. (Las listas se generan con el banco de pruebas, que
   necesita los corpus y no se distribuye aquí.)
3. **A corpus nuevos.** Se anota contra esta norma, se pre-anota con el sistema
   y se revisa sólo donde discrepe.

## 6. Validación

Aplicando la norma sin ningún otro cambio:

| corpus | sin norma | con norma | Δ | versos |
|---|---|---|---|---|
| ADSO100 | 0.9516 | **0.9530** | +0.0014 | +4 / −2 |
| ADSO | 0.9498 | **0.9512** | +0.0014 | +23 / −9 |
| Carvajal | 0.8221 | **0.8232** | +0.0011 | +6 / −1 |

Ganancia pequeña y **positiva en los tres corpus**, con proporción favorable de
versos arreglados frente a rotos: la señal de que la norma describe el material y
no está ajustada a ninguno de ellos en particular.

La ganancia grande no está aquí, sino en aplicar la norma **al gold**: hacer cada
corpus consistente consigo mismo llevaría a ADSO100 a 0.9580, a ADSO a 0.9725 y a
Carvajal a 0.8828 sin tocar una línea del algoritmo.
