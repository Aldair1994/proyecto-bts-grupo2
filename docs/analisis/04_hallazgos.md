# Hallazgos del análisis (Data Understanding y Análisis final)

## Fuentes y convenciones

- **Fuente de las cifras**: corrida completa del 2026-11-27 (66 consultas de `sql/analisis/` sobre los 67,249,397 vuelos de `dw.fact_flights`, 2010-2020). Resultados en `sql/analisis/resultados/20261127_completo/` (no se versionan; se regeneran con `correr_todo.sh`).
- **Citas**: cada cifra indica entre corchetes la consulta de donde sale, p. ej. [2.1] = consulta 2.1 de `sql/analisis/02_puntualidad_aerolineas.sql`. [mart_*] = CSV de las vistas mart en `docs/`.
- **Dato** = sale directo de una consulta. **Hipótesis** = interpretación que el dato sugiere pero no prueba; así se presenta en el informe.
- Definiciones y universos de los KPI: `01_preguntas_kpis.md`. Coherencia con el dashboard: `05_conciliacion_marts.md`. Figuras F01-F17: `figuras/README.md`. Correlaciones (2.11) y modelos (5.8): `modelos/README.md`.

## Avisos que acompañan a todas las cifras

- **Puntualidad (KPI-1)** = llegada con menos de 15 min de retraso, **sobre vuelos operados** (ni cancelados ni desviados). **Cancelación (KPI-3)** = sobre vuelos **programados**. **Causas de retraso (KPI-5)** = sobre minutos de vuelos operados con retraso de llegada >= 15 min.
- **Estacionalidad** (meses, días, horas, feriados) se calcula con **2010-01 a 2020-02** para que la pandemia no la distorsione. Las tendencias por año muestran 2020 aparte.
- **Aerolíneas que no cubren todo el periodo**: Spirit (NK) 2015-2020; Allegiant (G4) y Republic (YX) 2018-2020; Continental (CO) y ExpressJet XE 2010-2011; AirTran (FL) 2010-2014; US Airways (US) hasta jun-2015; Virgin America (VX) 2012 a mar-2018. Además hay regionales con años sin datos: Endeavor 9E (solo 2010, 2013 y 2018-2020), Envoy MQ (sin 2016-2017), PSA OH (2010 y 2018-2020), Mesa YV (sin 2014-2017) [1.12, 2.2]. **Un promedio del periodo de una aerolínea que solo existe en 2018-2020 incluye 2020, que fue un año atípicamente puntual.**

---

## PARTE I. Data Understanding

### 2.1 Volumen y cobertura [1.1, 1.2, 1.3]

- **Dato**: 67,249,397 vuelos programados en 132 meses, **sin meses ni días faltantes** (1.2 y 1.3 vacías). Coincide con el total esperado de `raw.flights`.
- **Dato**: 65,790,547 operados (97.83 %), 1,302,027 cancelados (1.94 %) y 156,836 desviados (0.23 %), todos sobre programados.
- **Dato**: el volumen bajó de 6.45 M (2010) a 5.67 M (2017) y **saltó a 7.21 M en 2018 (+1,531,574)**. Seis aerolíneas que no tenían vuelos en 2017 (G4, YX, OH, 9E, MQ, YV) aportan 1,447,824 vuelos en 2018: **el 94.5 % del salto** [1.12, 6.8].
- **Implicación**: la serie de volumen **no mide crecimiento del tráfico** entre 2017 y 2018; mide un cambio en las aerolíneas que reportan a BTS. En el informe y el dashboard, el volumen anual debe llevar esta nota o compararse solo con aerolíneas presentes todo el periodo.

### 2.2 Estados del vuelo [1.9, 4.1, 6.1]

| Estado | Vuelos | % sobre programados |
|---|---:|---:|
| A tiempo (< 15 min) | 53,749,985 | 79.93 |
| Retrasado (>= 15 min) | 12,040,210 | 17.90 |
| Cancelado | 1,302,027 | 1.94 |
| Desviado | 156,823 | 0.23 |
| Sin dato (operado sin `retraso_llegada`) | 352 | 0.0005 |

Sobre operados, la puntualidad del periodo es **81.70 %**; sin 2020 (2010-01 a 2020-02), **81.18 %**.

### 2.3 Distribución del retraso de llegada [1.7, 7.5, 7.7]

- **Dato**: mediana **-5 min** (la mitad de los vuelos llega antes de hora), p25 -14, p75 +7, p95 +66, p99 +168, p99.9 +393, máximo 3,864 min (64 h). El promedio (4.2 min) es mayor que la mediana: **distribución muy asimétrica a la derecha**.
- **Dato**: 61.9 % de los operados llega antes de la hora programada; 19.8 % entre 0 y 14 min tarde; 5.7 % llega con 60 min o más de retraso y 0.4 % con 4 h o más [7.5].
- **Implicación para el dashboard**: las vistas resumidas solo permiten **promedios**; la mediana sale de las vistas de histograma (`mart.histograma_retraso_llegada`), que reproducen exactamente estos percentiles hasta el p99 (`05_conciliacion_marts.md`). El retraso promedio sobrestima el retraso típico; usar el % a tiempo como métrica principal y la mediana como retraso típico, con el promedio solo como apoyo y con nota.

### 2.4 Categorías de retraso [7.6]

- **Dato**: la categoría **Extremo** pasó de 0.60 % de los operados (2010) a **1.25 % (2019)**, y el p99 del retraso de 149 a **199 min** [7.7]. En el mismo periodo la mediana mejoró de -4 a -6 min.
- **Hallazgo**: **el vuelo típico llega mejor, pero los retrasos graves son más frecuentes y más largos.** El KPI-1 (que solo mira el umbral de 15 min) no capta este deterioro; conviene mostrar también el % Severo + Extremo.

### 2.5 Aerolíneas [1.12, 2.1]

22 códigos de aerolínea. Los volúmenes más grandes: Southwest (13.3 M), Delta (9.0 M), American (7.7 M), SkyWest (7.2 M), United (5.4 M). Clasificación por tipo tomada de `dw.dim_airline.tipo_aerolinea`, la misma del mart (22 de 22).

### 2.6 Aeropuertos y rutas [3.3, 3.7]

394 aeropuertos. Los 30 más grandes concentran el **65.8 %** de los vuelos operados. Atlanta (4.08 M), O'Hare (3.12 M), Dallas/Fort Worth (2.74 M), Denver (2.47 M), Los Ángeles (2.25 M).

### 2.7 Distancia y duración [5.8, 7.3]

- **Dato**: la puntualidad casi no cambia con la distancia (82.24 % en < 500 millas, 80.14 % en >= 2,500 millas).
- **Dato**: los vuelos más largos recuperan más tiempo en el aire (mediana del cambio en vuelo de -5 min en < 500 millas a -9 min en 1,500-2,499 millas).

### 2.8 a 2.10 Estacionalidad, causas y cancelaciones

Ver Parte II, hallazgos 5.2, 5.4 y 5.5.

### 2.11 Relaciones entre variables

Universo: **3,125,831 vuelos operados** con retraso de llegada informado, muestra aleatoria del 5 % de cada año, de enero de 2010 a febrero de 2020 (sin el periodo COVID). Matrices completas de Pearson y Spearman y figura en `modelos/resultados/correlaciones.md` y `correlaciones.png` [`modelos/correlaciones.py`].

| Variable | Pearson con retraso de llegada >= 15 min | Spearman | ¿Se conoce antes del despegue? |
|---|---:|---:|---|
| Retraso de salida (min) | 0.569 | 0.571 | no |
| Taxi de salida (min) | 0.260 | 0.161 | no |
| Hora de salida programada | 0.138 | 0.141 | sí |
| Hora de llegada programada | 0.125 | 0.135 | sí |
| Taxi de llegada (min) | 0.105 | 0.050 | no |
| Duración programada (min) | 0.013 | 0.015 | sí |
| Distancia (millas) | 0.012 | 0.015 | sí |
| Mes | -0.010 | -0.011 | sí |
| Día de la semana | -0.008 | -0.008 | sí |

- **Dato**: retraso de salida y retraso de llegada, en minutos, tienen Pearson **0.95** (Spearman 0.65). El vuelo que sale tarde llega tarde: en el aire solo se recuperan unos minutos (2.7). Por eso el retraso de salida no se usa en los modelos (sería predecir el retraso con el propio retraso).
- **Dato**: entre lo que se conoce antes del despegue, la **hora programada** es la variable numérica más relacionada con el retraso (0.14), coherente con la caída de 19 puntos a lo largo del día (5.2). Distancia y duración programada no tienen relación lineal con el retraso (0.01), coherente con 2.7.
- **Dato**: distancia y duración programada miden casi lo mismo (0.98), y hora de salida y de llegada programadas también (0.72): son variables redundantes entre sí.
- **Advertencia**: mes, día de la semana y hora son cíclicos; una correlación lineal cercana a cero **no** significa que no influyan (junio, julio y diciembre son los meses críticos, 5.2). Aerolínea, aeropuerto y ruta son categóricas y no entran en esta matriz: su efecto se mide en los modelos (5.8).
- A nivel agregado: entre estados, minutos de clima por vuelo y puntualidad tienen **r = -0.42** (Pearson y Spearman) [5.6].

### 3. Análisis de visualización

Cada gráfico se eligió por el **trabajo que hace el dato** (comparar magnitudes, ver un cambio en el tiempo, ver una distribución, ubicar en el territorio), no por variedad. Las mismas reglas valen para las figuras de este informe (F01 a F17, `figuras/README.md`) y para el dashboard, que lee las vistas `mart` conciliadas con estas cifras (`05_conciliacion_marts.md`).

| Pregunta del negocio | KPI | Gráfico elegido | Por qué ese y no otro | Figura |
|---|---|---|---|---|
| ¿Cómo cambió el volumen y la puntualidad? | KPI-7, KPI-1 | Línea por mes | El tiempo es continuo: la línea muestra tendencia, estacionalidad y quiebres (2018, COVID) | F01, F02 |
| ¿En qué estado terminan los vuelos cada año? | KPI-1, KPI-3, KPI-8 | Barras apiladas al 100 % | Son partes de un total (programados) que se comparan entre años | F03 |
| ¿Cómo se reparte el retraso? | KPI-2 | Histograma en cubetas de 15 min y barras apiladas por categoría | La distribución es asimétrica, con cola larga: un promedio la esconde | F04, F05 |
| ¿Qué hora, día y mes son críticos? | KPI-1, KPI-3 | Línea por hora y por mes del año (cancelación en barras, en un segundo panel) y mapa de calor día x franja | Hora y mes tienen orden natural; el cruce de dos dimensiones se lee mejor como matriz de color | F06, F07, F08 |
| ¿Qué causa los minutos de retraso y las cancelaciones? | KPI-5 | Barras apiladas al 100 % por año | Composición que cambia en el tiempo | F09, F10 |
| ¿Qué aerolínea es más puntual? | KPI-1 | Puntos ordenados, un panel por tipo de aerolínea | Ranking en un rango estrecho (70 a 91 %): el eje no parte de cero y una barra truncada exageraría las diferencias, por eso son puntos; los paneles evitan comparar una regional con una tradicional | F11 |
| ¿Qué aeropuertos concentran los retrasos? | KPI-4 | Barras horizontales (30 mayores) con línea del promedio global | Ranking con una referencia común | F12 |
| ¿Dónde están? | KPI-4 | Mapa de puntos por aeropuerto y mapa de cuadros por estado | Ubicación: el tamaño del punto da el volumen y el color la tasa; el mapa de cuadros da a cada estado el mismo peso visual | F13, F17 |
| ¿Qué pasó con COVID? | KPI-7, KPI-3, KPI-1 | Línea semanal 2020 como % de 2019 y barras 2019 frente a 2020 por franja | Comparación contra una base (2019 = 100) en vez de dos series de escala distinta | F14, F15 |
| ¿Cuánto pesa el clima según el mes? | min. de clima por vuelo | Barras por mes | Doce valores con orden natural | F16 |
| ¿Qué se relaciona con el retraso? | correlaciones | Matriz de correlación | Muchas parejas de variables a la vez | 2.11 |
| ¿Sirve el modelo? | precisión, recall, AUC-PR | Curva precisión-recall, matriz de confusión e importancia de variables | Con una clase rara (19 % y 1.8 %) la curva ROC y el accuracy engañan; la curva precisión-recall no | 5.8 |

**Reglas que se aplicaron en todas las figuras**

- **Un solo eje por gráfico.** Cuando dos medidas tienen escalas distintas (puntualidad y cancelación, volumen y cancelación) van en **dos paneles**, nunca en un eje doble: el eje doble permite fabricar cruces que no existen (F06, F08, F14).
- **Las barras empiezan en cero.** Las líneas y los puntos pueden acotar el eje para mostrar la variación, y la figura lo dice (F08, F11).
- **El color hace un solo trabajo por gráfico**: un mismo azul de claro a oscuro para magnitud (mapas y mapa de calor; el subtítulo dice qué marca el oscuro: más retrasos en los mapas, más puntualidad en F07), colores distintos en orden fijo para categorías (causas, estados del vuelo), y gris para lo que es contexto (COVID, líneas base de los modelos). No se usa rojo y verde como única señal.
- **Cada porcentaje dice su universo** en el subtítulo o en el eje (sobre operados, sobre programados, sobre cancelados): es la convención de `01_preguntas_kpis.md`.
- **Mínimo de volumen en los rankings**, indicado en la nota (5,000 operados en aeropuertos y estados, 1,000 en el mapa), para que un aeropuerto con pocos vuelos no encabece la lista por azar.
- **Etiquetas selectivas**: se rotula el valor donde el lector lo necesita (barras de ranking, aeropuertos citados en el texto), no en cada punto.

**Tratamiento de los casos especiales**

- **COVID**: toda figura con eje de tiempo sombrea en gris desde 2020-03-01. Los promedios "normales" (estacionalidad, 5.2) usan 2010-01 a 2020-02, y 2020 se analiza aparte (5.6). En el dashboard, `periodo_covid` es un filtro visible ("Periodo", páginas 1 y 4).
- **Salto de volumen de 2018**: F01 lo anota en el propio gráfico (94.5 % se debe a seis aerolíneas que empezaron a reportar), para que no se lea como crecimiento del tráfico.
- **Aerolíneas que entran y salen del dato**: el ranking se muestra para un año (2019) y por tipo, no para todo el periodo, porque Spirit, Allegiant o Republic no existen en el dato antes de 2015-2018 y varias fusionadas desaparecen.
- **Cancelaciones de 2020**: F10 anota que el 84 % lleva código D (seguridad) desde la fuente y no refleja la causa real.
- **Mapa**: F17 no usa mapa base; Alaska, Hawái y Puerto Rico van en recuadros y Guam queda fuera (lo dice la nota). El color se acota a 8-26 % para que cuatro aeropuertos pequeños extremos no aplanen la escala del resto.
- **Valores atípicos del retraso**: el histograma agrupa las colas (menos de -45 min y 240 min o más) en la primera y la última cubeta, y lo indica.

**Lectura del dashboard de Power BI (capítulo 10)**

El dashboard (`dashboard/dashboard_bts_grupo2.pbix`, 10 páginas) lee los ocho CSV de las vistas `mart`. Sus capturas están en el capítulo 10 (figuras 10.1 a 10.10), exportadas con Año = 2019 en tarjetas y rankings; las series de tendencia muestran los 11 años. Cubre lo que pide el enunciado:

| Requisito del enunciado | Dónde está | Figura |
|---|---|---|
| KPI de puntualidad por aerolínea | Aerolíneas: tarjetas, ranking por tipo, tabla de detalle y gravedad por aerolínea | 10.2 |
| Mapa geográfico por aeropuerto | Aeropuertos: mapa de puntos (tamaño = salidas operadas) | 10.3 |
| Distribución de retrasos | Histograma por minuto y medianas (KPI-2); gravedad del retraso por año | 10.9, 10.8 |
| Comparación programada vs. real | Diferencia entre duración real y programada (KPI-6) y colchón de horario por año | 10.9, 10.8 |
| Ranking de aerolíneas y aeropuertos | Ranking por tipo de aerolínea; 30 aeropuertos con más vuelos; cruce aerolínea x aeropuerto | 10.2, 10.3, 10.10 |
| Filtros por fecha, aerolínea y aeropuerto | Año en todas las páginas salvo COVID (que fija 2019 y 2020) y Periodo antes/durante COVID en las páginas 1 y 4; tipo de aerolínea en 2, 5, 6 y 10; aerolínea en 2, 6, 9 y 10; estado y aeropuerto en 3 y 10. La fecha se filtra por año y periodo, no por mes ni por día | 10.1 a 10.10 |

- **Coherencia con este informe.** Las medidas dividen sumas de las vistas `mart` y no promedian porcentajes, igual que las consultas del informe; las 92 revisiones de `05_conciliacion_marts.md` cuadran sobre esas mismas vistas, incluidas las medianas desde los histogramas. Las tarjetas de 2019 repiten las cifras del informe: 7.42 M de vuelos programados, 80.9 % a tiempo, 1.8 % cancelados, 9 de 17 aerolíneas con 80 % o más, mediana de retraso de llegada de -6 min. La página COVID da -44.4 % de vuelos mar-dic y -71.6 % en mayo, como 5.6.
- **Reglas que conserva.** Títulos y tarjetas dicen el universo del porcentaje (sobre operados, sobre programados, sobre cancelados); las barras parten de cero; los rankings piden un mínimo de vuelos (5,000 salidas operadas en aeropuertos y estados, 1,000 en el mapa, 500 en el cruce); el salto de 2018 (seis aerolíneas nuevas) y el código D de 2020 van anotados en el propio gráfico; el ranking de aerolíneas es de un año y por tipo; el periodo COVID se sombrea en gris en la serie mensual.
- **Las cifras de las capturas son de 2019 y las del informe, del periodo.** Por eso no coinciden y no se contradicen: minutos controlables 70.3 % en 2019 frente a 71.2 % en 2010-2020 (5.4); meses menos puntuales de 2019 junio (75.3 %) y febrero (76.9 %), frente a junio, julio y diciembre en el promedio 2010-01 a 2020-02 (5.2). Para comparar con una meta hay que poner el filtro en el mismo periodo que la meta.
- **Tarjeta de la meta de aeropuertos (figura 10.3).** Las salidas retrasadas de 2019 (18.6 %) aparecen junto a la meta (18.6 %), pero la meta no es sobre el total: es sobre el cuartil peor de los 30 aeropuertos más grandes, que en 2019 estuvo en 23.0 % (21.7 % en el periodo). La meta no se cumple, como dice la tabla 7; que las dos tarjetas marquen lo mismo es coincidencia.
- **Diferencias de diseño con las figuras del informe.** El mapa de Power BI usa mapa base y codifica el volumen con el tamaño; la tasa de retraso aparece al pasar el cursor. F17 colorea por la tasa, así que para leer la geografía del retraso en papel sirve F17 y para explorar sirve el dashboard. El mapa de calor de la figura 10.4 va por hora y día (F07, por franja y día); en los dos el azul oscuro es más puntual. La participación de las causas de un año va en dona (figura 10.5); su evolución, en barras al 100 % como F09. En "Feriados frente a días normales" la puntualidad y la cancelación comparten un eje de 0 a 100 %, y por eso las barras de cancelación (1.8 % y 2.4 %) casi no se ven; el valor va rotulado.

### 4. Informe de calidad de datos [1.4 a 1.11, 5.9]

| # | Revisión | Resultado | Filas afectadas | Impacto | Acción |
|---|---|---|---:|---|---|
| Q1 | Meses o días sin datos | Ninguno | 0 | — | — |
| Q2 | Duplicados (llave natural, 2019) | Ninguno | 0 | — | Extender a los demás años si hay tiempo |
| Q3 | Hechos sin dimensión (FK) | Ninguno | 0 | — | — |
| Q4 | Coherencia `estado_vuelo` vs. cancelado / desviado / retraso | 0 incoherencias | 0 | — | — |
| Q5 | Cancelado **y** desviado a la vez | Se clasifican como Cancelado | 13 | Bajo | Documentar |
| Q6 | Operados sin `retraso_llegada` (`estado_vuelo = 'Sin dato'`) | 350 en 2018, 1 en 2017, 1 en 2020 | 352 | Bajo | Ya excluidos de "A tiempo"; cuentan en el denominador de operados |
| Q7 | Retraso de llegada o salida > 24 h | Crecen con los años: 4 (2010) a 170 (2019) | 617 llegada | Bajo | Conservar (son reales, cola de la distribución); excluir en el modelo si distorsionan |
| Q8 | Adelanto de llegada > 2 h | | 18 | Bajo | Conservar |
| Q9 | `tiempo_programado <= 0` | 5 en 2018, 1 en 2020 | 6 | Bajo | Excluir del KPI-6 (las consultas ya lo hacen) |
| Q10 | Causas que no suman el retraso de llegada | | 2 | Bajo | Ignorar |
| Q11 | Retraso >= 15 sin ninguna causa | | 2 | Bajo | Ignorar |
| Q12 | Causas informadas con retraso < 15 min | Ninguna | 0 | — | — |
| Q13 | Bloque horario nulo | | 1 | Bajo | — |
| Q14 | Nulos esperados | `retraso_llegada` 1.4-2.4 % por año (= cancelados + desviados; 6.2 % en 2020); causas ~81 % (solo existen con retraso >= 15) | — | — | Documentar como esperados |
| Q15 | Matrícula nula | 0.2-0.5 % por año; **3.3 % en 2020** | — | Bajo | No se usa en KPI |
| Q16 | Aeropuertos sin latitud/longitud ni zona horaria | **0 de 394** desde el 2026-11-29 (antes 394 de 394) | 0 vuelos [3.6] | Resuelto | Coordenadas de OurAirports y zona horaria IANA en `data/lookups/airport_coords.csv` (Data Engineering); el mapa por aeropuerto ya es posible [3.4] |
| Q17 | Aerolíneas con años sin datos (2.5 arriba) | 9E, MQ, OH, YV, + altas y bajas | — | **Medio** | Avisos en cada comparación entre años |

---

## PARTE II. Análisis final e insights

### 5.1 Aeropuertos con más retrasos (Objetivo 1) [3.1, 3.2, 3.3, 3.5, 3.7]

**Salidas retrasadas (KPI-4, sobre operados del aeropuerto de origen, mínimo 5,000 operados).** Global del periodo: 17.64 %.

| Grandes (top 30 por volumen), peores | % salida retrasada | | Grandes, mejores | % |
|---|---:|---|---|---:|
| Chicago Midway (MDW) | 25.39 | | Salt Lake City (SLC) | 12.34 |
| Newark (EWR) | 23.57 | | Seattle (SEA) | 14.11 |
| Dallas Love Field (DAL) | 22.66 | | Minneapolis (MSP) | 14.31 |
| Chicago O'Hare (ORD) | 22.15 | | Washington National (DCA) | 15.46 |
| San Francisco (SFO) | 21.70 | | Detroit (DTW) | 15.80 |

- **Dato**: los peores de todo el ranking son aeropuertos pequeños: North Bend/Coos Bay OTH (37.12 %), Arcata ACV (26.78 %), Modesto MOD (25.42 %), Chico CIC (24.91 %), que envían entre el 76 % y el 100 % de sus vuelos a San Francisco [mart_rutas_anual].
- **Dato**: los 30 más grandes (65.8 % de los vuelos) tienen **18.77 %** de salidas retrasadas; el resto, **15.47 %**. **Los hubs son peores en promedio**, aunque los casos extremos sean pequeños.
- **Dato**: en llegadas (KPI-1 por destino) los grandes peores son Newark (73.27 % a tiempo), San Francisco (74.47 %), LaGuardia (76.02 %), JFK (78.66 %) y Boston (78.76 %).
- **Dato**: de las 30 rutas con peor puntualidad, **23 tocan Newark (16) o San Francisco (7)**; la peor es EWR-OKC con 56.16 % a tiempo.
- **Dato (estados)**: peores Nueva Jersey (23.40 %), Illinois (22.60 %), Maryland (21.32 %), Colorado (19.95 %) y Nevada (19.43 %); mejores Hawái (8.35 %), Montana (9.84 %), Alaska (10.73 %), Idaho (11.70 %) y Utah (12.27 %).
- **Dato (mapa)**: con las coordenadas de los 394 aeropuertos el patrón se ve por aeropuerto y no solo por estado: entre los aeropuertos con más de un millón de vuelos, los más oscuros son Newark (23.57 %), O'Hare (22.15 %), San Francisco (21.70 %), Baltimore (21.32 %), Dallas-Fort Worth (20.47 %) y Denver (20.38 %); el noroeste (Seattle, Portland), Salt Lake City, Montana, Idaho y Hawái son los más claros [3.4, figura del mapa por aeropuerto].
- **Hipótesis 1 (congestión en tierra)**: Nueva York y Newark tienen las medianas de taxi-out más altas (JFK 23 min, LGA 22, EWR 19) frente a ~10 min en Midway. Su problema es de capacidad del aeropuerto y del espacio aéreo, no de la aerolínea.
- **Hipótesis 2 (propagación en bases de Southwest)**: Midway, Hobby, Love Field y Baltimore, todos bases fuertes de Southwest, están entre los peores en salidas con taxi-out bajo. Southwest es la aerolínea con mayor peso de "avión tardío" (51.7 % de sus minutos de retraso [5.4]): rotaciones cortas que propagan el retraso durante el día.

### 5.2 Estacionalidad (Objetivo 2) [4.1 a 4.9, 7.2] — periodo 2010-01 a 2020-02

| Dimensión | Peor | Mejor |
|---|---|---|
| Mes | Junio 77.14 %, Julio 77.69 %, Diciembre 78.49 % | Septiembre 85.09 %, Noviembre 84.83 %, Octubre 84.49 % |
| Temporada | Verano 78.24 % | Otoño 84.80 % |
| Día | Jueves 79.40 %, Viernes 79.60 % | Sábado 83.84 % |
| Hora de salida | 18:00-18:59 73.54 % | 05:00-05:59 92.34 % |
| Día x franja | Jueves noche 71.07 % | Miércoles madrugada 91.80 % |

- **Hallazgo principal: la hora del día es el factor estacional más fuerte.** La puntualidad cae casi en línea recta de 92.3 % (5 a. m.) a 73.5 % (6 p. m.): **19 puntos**, más que la diferencia entre el mejor y el peor mes (8 puntos). El p90 del retraso pasa de 10 min a 53 min [7.2]. La cancelación también sube con la hora (1.34 % a las 9 a. m., 2.01 % a las 6 p. m.).
- **Hipótesis**: retraso acumulado en la rotación del avión (coherente con que "avión tardío" sea la primera causa, 5.4).
- **Dos picos de retraso al año**: verano (tormentas, más vuelos) e invierno (nieve, más cancelaciones: enero 2.69 % y febrero 2.91 %).
- **Feriados**: no empeoran la operación. Los feriados entre semana tienen 82.16 % a tiempo frente a 80.59 % de los días normales, con ~9 % menos vuelos por día [4.7]. Acción de Gracias es el mejor día del año (91.94 % a tiempo, 0.17 % cancelados); el peor feriado es Año Nuevo observado (70.14 %) y el Día de los Presidentes, en febrero (76.74 %, 2.89 % cancelados) [4.8].
- **Demanda semanal**: el pico está en las semanas 28 a 31 (julio, ~128 mil vuelos por semana) y el valle en las semanas 47 a 52 (~115 mil) [4.9].
- **Tendencia anual** (KPI-1): 81.4 % (2010) → 83.1 % (2012, mejor año pre-COVID) → **78.2 % (2014, peor año)** → 80.9 % (2019) → 90.2 % (2020). **No hay mejora sostenida entre 2010 y 2019.** Los peores meses fueron dic-2013 (71.06 %) y ene-2014 (72.71 %, 6.54 % cancelados), que coinciden con la tormenta de nieve y la irrupción ártica de enero de 2014 (`docs/eventos_externos.csv`, E09A y E09B; impacto operativo hasta el 8 de enero).

### 5.3 Puntualidad por aerolínea (Objetivo 3) [2.1, 2.2, 2.4, 2.5, 6.3]

**Por tipo (periodo completo)**: tradicionales 83.27 % a tiempo y 1.39 % cancelados; regionales 80.73 % y **2.83 %**; bajo costo 80.47 % y 1.78 %. **Las regionales cancelan el doble que las tradicionales.**

**Ranking 2019** (último año normal; evita que 2020 favorezca a las aerolíneas recientes):

| Tradicional | % a tiempo | Bajo costo | % | Regional | % |
|---|---:|---|---:|---|---:|
| Hawaiian HA | 88.56 | Southwest WN | 82.44 | Endeavor 9E | 82.46 |
| Delta DL | 85.52 | Spirit NK | 81.09 | SkyWest OO | 81.23 |
| Alaska AS | 81.47 | Allegiant G4 | 79.38 | Republic YX | 80.75 |
| American AA | 78.89 | JetBlue B6 | 74.67 | PSA OH | 80.21 |
| United UA | 78.64 | Frontier F9 | 74.51 | Envoy MQ | 79.07 |
| | | | | Mesa YV | 78.83 |
| | | | | ExpressJet EV | 74.22 |

- **Dato (periodo completo)**: Hawaiian lidera todo el periodo (91.12 %); JetBlue (76.39 %) y Frontier (77.15 %) son las menos puntuales [2.1].
- **Dato (2010 vs. 2019, solo aerolíneas presentes ambos años [2.5])**: **Delta es la que más mejoró (+6.4 puntos, 79.15 % a 85.52 %)** y canceló solo 0.19 % en 2019 (la segunda más baja, tras Hawaiian con 0.16 %). Las que más empeoraron: United (-8.0), Frontier (-7.4), ExpressJet (-7.1), Alaska (-6.8) y Mesa (-6.4). United 2010 y United 2019 no son la misma empresa (fusión con Continental); OH 2010 era Comair.
- **Dato (gravedad [2.4])**: Southwest tiene muchos retrasos leves y moderados pero pocos extremos (0.49 %); Allegiant (1.64 %), JetBlue (1.41 %) y ExpressJet (1.34 %) tienen la mayor proporción de retrasos extremos.
- **Dato (holgura de itinerario [7.4])**: United y Delta programan con más colchón (mediana real - programado de -9 y -7 min); en Southwest solo 18.5 % de los vuelos dura más de lo programado, frente a 50 % en Hawaiian.
- **Hipótesis**: parte de la puntualidad de una aerolínea viene de cómo programa (colchón), no solo de cómo opera. Comparar puntualidad sin considerar la holgura favorece a quien programa vuelos más largos.

### 5.4 Clima y geografía (Objetivo 4) [5.1 a 5.8, 6.2]

**Participación de causas sobre los 721.8 M de minutos de retraso (vuelos con retraso >= 15 min, 2010-2020)** [5.1]:

| Avión tardío | Aerolínea | NAS (sistema) | Clima | Seguridad |
|---:|---:|---:|---:|---:|
| 39.95 % | 31.23 % | 24.06 % | 4.74 % | 0.14 % |

- **Hallazgo**: **el 71 % de los minutos de retraso tiene causas que la aerolínea controla o puede amortiguar** (aerolínea + avión tardío). El clima explícito pesa menos del 5 %.
- **Límite**: `retraso_clima` solo registra clima extremo; el clima no extremo cuenta como NAS y su efecto se arrastra como avión tardío. **El 4.74 % es un piso, no el efecto total del clima.**
- **El clima sí domina las cancelaciones**: es la primera causa de cancelación todos los años de 2010 a 2019 (42 % a 59 % de los cancelados) [6.2]. Los 10 días con más cancelaciones antes de 2020 son tormentas y huracanes: 1-feb-2011 (33.6 %), huracán Sandy 29-oct-2012 (27.8 %), 13-feb-2014 (27.5 %), 14-mar-2017 (25.0 %), tormenta Jonas 23-ene-2016 (24.5 %) [mart_serie_diaria, eventos E03, E05, E27, E28, E13].
- **Meses**: el clima pesa más en junio (0.74 min de clima por vuelo operado) y julio (0.73) y en enero (0.66); menos en octubre (0.26) [5.5].
- **Geografía**: más minutos de clima por vuelo en las Dakotas (SD 1.13, ND 1.02) e Illinois (0.93); menos en Hawái (0.09), Puerto Rico (0.12), Arizona (0.17) y California (0.17) [5.6]. Entre estados, más clima se asocia con menos puntualidad (r = -0.42), pero **California es poco afectada por el clima y aun así tiene puntualidad media (81.8 %)**: ahí pesa la congestión (SFO, LAX).
- **Distancia**: casi sin relación con la puntualidad (2 puntos entre el rango más corto y el más largo) [5.8].
- **Tendencia**: la participación del clima en los minutos de retraso subió de 4.40 % (2010) a 5.51 % (2019) y 7.04 % (2020) [5.2].

### 5.5 Cancelaciones (Objetivo 5) [6.1 a 6.9]

- **Dato**: 1.94 % de cancelados en todo el periodo; **1.62 % antes de COVID**; entre 1.17 % (2016) y 2.18 % (2014); **5.99 % en 2020** [6.1].
- **Dato (causa)**: clima 42-59 %, aerolínea 22-38 %, NAS 13-23 %, seguridad < 0.4 % (2010-2019). La participación de la aerolínea bajó de 37.2 % (2010) a 28.1 % (2019).
- **Dato (2020)**: el **84.4 % de las cancelaciones de 2020 tiene el código D (seguridad)**: 97,858 de 110,187 en marzo y 125,371 de 130,078 en abril. El código viene así de la fuente BTS (`CancellationCode`). **No son incidentes de seguridad**: BTS no tiene un código para la pandemia y las aerolíneas usaron D. Hay que **excluir 2020 de cualquier análisis de causas de cancelación** o explicarlo.
- **Dato (aeropuertos)**: las tasas más altas están en aeropuertos pequeños de montaña o clima extremo: Sun Valley SUN (10.14 %), Modesto MOD (8.45 %), Aspen ASE (7.66 %) [6.4].
- **Dato (franja)**: la noche cancela más que la mañana todos los días de la semana (p. ej. lunes 2.04 % frente a 1.52 %) [6.6].
- **Desvíos**: 0.17 % a 0.26 % por año; evento todavía más raro que la cancelación [6.1, 6.8].
- **Implicación para el modelo (pregunta 25)**: la clase "cancelado" es entre 1.2 % y 2.2 % de los vuelos por año antes de 2020 (de 45 a 84 no cancelados por cada cancelado) y sube a 6 % en 2020 [6.9]. Un modelo que diga "nunca se cancela" tendría 98 % de exactitud: reportar precisión, recall y curva precisión-recall, y no entrenar con 2020 sin tratarlo aparte.

### 5.6 Efecto COVID (Objetivo 6) [8.1 a 8.7]

- **Dato**: ene-feb 2020 tenía **más** vuelos que 2019 (+4.0 % y +7.7 %). En marzo se programaron +2.6 %, pero se canceló el 17 %. Caída máxima en **mayo: -71.6 %** de vuelos frente a mayo de 2019. De julio a diciembre se estabilizó entre -40 % y -47 % [8.1].
- **Dato (semanal)**: el mínimo fue la semana 20 (27.1 % del volumen de 2019). Las cancelaciones superaron el 40 % en las semanas 13 a 15 (máximo diario 53.15 % el 30-mar-2020). **El año cerró en 55-66 % del volumen de 2019: no hubo recuperación a niveles previos** [8.3, 6.7].
- **Dato (mar-dic)**: 3.51 M de vuelos programados frente a 6.30 M (-44.4 %); cancelación 7.67 % frente a 1.63 %; puntualidad **91.80 %** frente a 81.17 %; mediana de retraso -11 min frente a -7 [8.2].
- **Hallazgo: la mejora de la puntualidad en 2020 no es solo efecto de composición.** Sí cambió la mezcla (más vuelos de mañana, menos de noche: 22.6 % a 18.6 % de los vuelos), pero **la puntualidad subió dentro de cada franja**: noche 74.24 % a 90.35 %, tarde 78.40 % a 91.25 %, mañana 87.09 % a 92.94 % [8.7]. Con menos vuelos desaparece la congestión que explica el deterioro a lo largo del día.
- **Dato (causas)**: en 2020 "avión tardío" bajó de 40.1 % a 26.0 % de los minutos de retraso y "aerolínea" subió de 30.8 % a 45.5 % [8.6]. Con menos rotaciones se propaga menos el retraso.
- **Dato (quién recortó más, mar-dic)**: ExpressJet -72.6 %, Hawaiian -62.2 %, JetBlue -61.7 %, United -60.1 %; quien menos, Allegiant -10.2 % (aunque canceló 17.3 %), Endeavor -23.7 % y Southwest -35.0 % [8.4]. Aeropuertos: Westchester HPN -79.4 %, **LaGuardia -71.0 %, JFK -65.4 %**, Washington National -63.2 %, Boston -60.8 %: **la zona de Nueva York y Washington fue la más afectada** [8.5].
- **Implicación**: 2020 no sirve como referencia de puntualidad ni de causas; se reporta aparte y se advierte en el dashboard (franja sombreada desde 2020-03-01).

### 5.7 Programado vs. real [7.1 a 7.4, 7.8]

- **Dato**: la duración real es sistemáticamente menor que la programada: mediana de -4 a -6 min cada mes de 2010 a 2019 y -7 min en 2019. Entre 26 % y 29 % de los vuelos dura más de lo programado, según la distancia [7.1, 7.3].
- **Dato**: la mediana mensual de la duración programada pasó de ~112 min (2010) a ~128 min (2017) [7.1]. **Hipótesis**: las aerolíneas añadieron colchón al itinerario, lo que mejora el KPI-1 sin que la operación sea más rápida (pregunta 19 del enunciado, *schedule padding*). Falta descartar que sea un cambio en la mezcla de rutas (controlar por distancia).
- **Excepción**: las rutas cortas de Hawái (entre islas) y Alaska no tienen colchón: duran 1-3 min más de lo programado [7.8].

### 5.8 Modelos (preguntas 24 y 25)

Resultados completos, búsqueda de hiperparámetros y figuras en `modelos/resultados/` (`resumen_p24.md`, `resumen_p25.md`) [`modelos/entrenar.py`]. Muestra de 5,293,676 vuelos: 5 % de cada año 2010-2017 (entrenamiento) y 15 % de 2018 (validación), 2019 (prueba) y 2020 (robustez). Ningún modelo usa datos del propio vuelo posteriores a su salida (retraso de salida, hora real, taxi). Hiperparámetros y umbral (máximo F1) se eligieron en validación; la prueba se evaluó una sola vez.

Se entrenaron cinco variantes según **cuándo** se hace la predicción y **con qué datos** (`--variables` en `entrenar.py`):

| Variante | Qué sabe el modelo | Momento de la predicción | Resultados |
|---|---|---|---|
| Itinerario | ruta, hora y fecha programadas, aerolínea, distancia | al publicar el itinerario (meses antes) | `modelos/resultados/` |
| Congestión | lo anterior + vuelos programados en el aeropuerto en esa hora | igual | `modelos/resultados/congestion/` |
| Operativa (solo pregunta 24) | lo anterior + rotación del avión: tramo del día, escala programada y **retraso de salida del tramo anterior del mismo avión** | cuando el tramo anterior ya despegó (del orden de 1 a 3 horas antes; estimado con la duración del tramo y la escala, no medido) | `modelos/resultados/operativa/` |
| Clima | itinerario + clima diario **observado** en el aeropuerto de origen y en el de destino el día de salida (NOAA): lluvia, nieve, temperatura, viento, niebla y tormenta | el día del vuelo, **si se tuviera un pronóstico perfecto** (es un techo) | `modelos/resultados/clima/` |
| Operativa + clima (solo pregunta 24) | operativa + clima | igual que la operativa, con pronóstico perfecto | `modelos/resultados/operativa_clima/` |

**Pregunta 24, modelo de itinerario: ¿el vuelo llegará con 15 minutos o más de retraso?** Universo: vuelos operados. Prueba 2019: 1,090,234 vuelos, **19.07 %** con retraso (ese es el AUC-PR de un modelo al azar).

| Modelo | Accuracy | Precisión | Recall | F1 | AUC-PR | AUC-ROC |
|---|---:|---:|---:|---:|---:|---:|
| Clase mayoritaria ("nunca se retrasa") | 0.809 | 0.000 | 0.000 | 0.000 | 0.191 | 0.500 |
| Regla (tasa histórica de la aerolínea en esa franja) | 0.523 | 0.233 | 0.657 | 0.344 | 0.246 | 0.601 |
| Regresión logística | 0.569 | 0.254 | 0.654 | 0.366 | 0.281 | 0.638 |
| Bosque aleatorio | 0.592 | 0.263 | 0.631 | 0.371 | 0.296 | 0.649 |
| **Gradient boosting** | 0.589 | 0.262 | 0.635 | 0.371 | **0.298** | 0.649 |

- **Dato**: el mejor modelo (gradient boosting) detecta el **63.5 %** de los vuelos retrasados, pero de cada 100 vuelos que marca solo **26** se retrasan. Para lograr ese recall marca casi la mitad de los vuelos.
- **Dato**: los tres modelos superan a las líneas base (AUC-PR 0.28-0.30 frente a 0.246 de la regla y 0.191 del azar), pero la mejora es moderada: AUC-ROC de 0.65. Bosque aleatorio y gradient boosting empatan; la logística queda 1.5 puntos abajo.
- **Dato**: la accuracy engaña: decir "ningún vuelo se retrasa" acierta el 80.9 % y no detecta ninguno. Por eso se reporta precisión, recall y AUC-PR.
- **Variables más importantes** (caída del AUC-PR al permutarlas): aeropuerto de destino (0.042) y de origen (0.041), hora programada de salida (0.025), mes (0.023) y aerolínea (0.017). Distancia aporta 0.005. Coincide con los hallazgos 5.1 a 5.3.
- **Por subgrupo**: el modelo funciona mejor donde hay más retraso: recall 0.84 en la noche y 0.74 en la tarde, frente a 0.28 en la mañana.
- **Robustez 2020**: en enero-febrero (prevalencia 14.3 %) el AUC-PR baja a 0.18-0.19, y en marzo-diciembre (8.2 %) a 0.10, apenas arriba del azar. El modelo aprendido con 2010-2017 no se traslada al periodo COVID.
- **Riesgo por decil** (vuelos ordenados por puntaje, 10 grupos iguales): en el 10 % de vuelos con más riesgo se retrasa el **36.1 %**; en el 10 % con menos riesgo, el **7.4 %**. El modelo ordena el riesgo (5 veces entre extremos) aunque no acierte vuelo por vuelo.
- **Interpretación**: con lo que se sabe al programar el vuelo (ruta, hora, mes, aerolínea) se puede ordenar el riesgo, pero no predecir el retraso de un vuelo concreto. Falta lo que ocurre el mismo día.

**Pregunta 24, comparación de variantes** (gradient boosting, prueba 2019, prevalencia 19.07 %):

| Variante | Accuracy | Precisión | Recall | F1 | AUC-PR | AUC-ROC | Retraso en el decil de más riesgo | En el de menos riesgo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Itinerario | 0.589 | 0.262 | 0.635 | 0.371 | 0.298 | 0.649 | 36.1 % | 7.4 % |
| Congestión | 0.594 | 0.263 | 0.628 | 0.371 | 0.300 | 0.650 | 36.4 % | 7.2 % |
| **Operativa** | **0.819** | **0.526** | 0.513 | **0.520** | **0.592** | **0.778** | **71.3 %** | **4.8 %** |

- **Dato**: la congestión programada **no aporta** (AUC-PR 0.300 frente a 0.298): el modelo ya la conocía a través del aeropuerto y la hora.
- **Dato**: saber cómo va el avión **duplica** el desempeño (AUC-PR de 0.298 a 0.592). De cada 100 vuelos que el modelo operativo marca, **53** se retrasan (antes 26), y detecta el 51 % de los retrasos. El 10 % de vuelos con más riesgo concentra el **37.4 %** de todos los retrasos del año.
- **Dato**: la variable más importante es, por mucho, el retraso de salida del tramo anterior del avión (caída del AUC-PR de 0.343 al permutarla), seguida de la escala programada (0.096). Aeropuertos y hora pasan a segundo plano (0.02-0.03). En la muestra de 2012, cuando el tramo anterior salió con más de 60 min de retraso, el 86 % de los vuelos llegó tarde; cuando salió a tiempo, el 10 %.
- **Dato**: los tres algoritmos mejoran en el mismo orden: logística 0.512, bosque aleatorio 0.572, gradient boosting 0.592.
- **Robustez 2020**: el modelo operativo se sostiene mejor: AUC-PR 0.50 en enero-febrero (prevalencia 14.3 %) y 0.30 en marzo-diciembre (8.2 %), frente a 0.18 y 0.10 del de itinerario. El mecanismo (el retraso se hereda entre tramos) no cambió con la pandemia.
- **Por subgrupo**: funciona mejor de tarde y noche (AUC-PR 0.64 y 0.70) que de mañana (0.40), porque el primer vuelo del avión no tiene tramo anterior. El **25 %** de los vuelos no tiene tramo anterior ese día y para ellos el modelo equivale al de itinerario.
- **Interpretación**: confirma con un modelo el hallazgo 5.4 ("avión tardío" es la primera causa, 40 % de los minutos): **el retraso se hereda a lo largo de la rotación del avión**. Son dos herramientas distintas: el modelo de itinerario sirve para planificar (qué rutas y horarios tienen más riesgo) y el operativo para avisar al pasajero y reasignar recursos el mismo día.
- **Límite del modelo operativo**: no usa nada del propio vuelo, pero **no** se puede aplicar al comprar el boleto. Supone que el tramo anterior se identifica por la matrícula programada (si la aerolínea cambia de avión, la predicción pierde su base).

**Clima externo (NOAA), preguntas 24 y 25.** A cada aeropuerto se le asignó la estación más cercana de la red GHCN-Daily de NOAA con datos de 2010 a 2020 (`modelos/descargar_clima.py`, `data/lookups/airport_estacion_clima.csv`; datos descargados el 2026-11-30, con el hash de los 411 archivos en `docs/manifiesto_clima.csv`): 393 de 394 aeropuertos tienen estación (mediana de 0.9 km; falta Dillingham, Alaska) y el 99.75 % de los vuelos de la muestra tiene dato de lluvia en el origen. Se une por aeropuerto y día de salida.

| Pregunta (gradient boosting, prueba 2019) | Variante | Precisión | Recall | F1 | AUC-PR | AUC-ROC | Decil de más riesgo |
|---|---|---:|---:|---:|---:|---:|---:|
| 24 Retraso (prevalencia 19.07 %) | Itinerario | 0.262 | 0.635 | 0.371 | 0.298 | 0.649 | 36.1 % |
| 24 Retraso | **Clima** | 0.346 | 0.544 | 0.423 | **0.401** | 0.710 | 49.6 % |
| 24 Retraso | Operativa | 0.526 | 0.513 | 0.520 | 0.592 | 0.778 | 71.3 % |
| 24 Retraso | **Operativa + clima** | 0.562 | 0.554 | 0.558 | **0.632** | 0.813 | 74.5 % |
| 25 Cancelación (prevalencia 1.81 %) | Itinerario | 0.057 | 0.145 | 0.082 | 0.039 | 0.676 | 4.75 % |
| 25 Cancelación | **Clima** | 0.270 | 0.160 | 0.201 | **0.145** | 0.784 | 8.79 % |

- **Dato (cancelación)**: con el clima del día el AUC-PR pasa de 0.039 a **0.145** (casi 4 veces) y la precisión de 6 a **27** de cada 100 alertas, con un recall parecido (16.0 %). El 10 % de vuelos con más riesgo concentra el **48.5 %** de todas las cancelaciones de 2019 (se cancela el 8.79 %, 4.9 veces el promedio).
- **Dato (retraso)**: el clima sube el AUC-PR del modelo de itinerario de 0.298 a **0.401** y el del operativo de 0.592 a **0.632**. Aporta, pero menos que saber cómo va el avión: el retraso del tramo anterior sigue siendo la variable principal (0.334) y la lluvia queda en 0.015.
- **Variables de clima más importantes**: la **lluvia** en destino y en origen (cancelación: 0.069 y 0.059; retraso: 0.030 y 0.037, solo detrás de los aeropuertos) y, en cancelación, la **nieve** (0.037 y 0.030) y el viento en destino (0.016). En 2019 se canceló el 7.6 % de los vuelos que salían de un aeropuerto con nevada ese día, frente al 1.6 % del resto.
- **Robustez 2020**: en enero-febrero el modelo de cancelación con clima mantiene un AUC-PR de 0.122 (prevalencia 1.0 %); de marzo a diciembre cae a 0.092, casi el azar (0.077): las cancelaciones de la pandemia no dependen del clima.
- **Límite (importante)**: es clima **observado**, que solo se conoce cuando el día terminó. Un modelo real usaría el **pronóstico**, que es menos exacto, así que estas cifras son un **techo**, no el desempeño esperado. Además es un resumen del día completo (no de la hora del vuelo) y la niebla y la tormenta solo se registran en estaciones con observador.
- **Interpretación**: confirma con datos externos el insight 3: **el clima sí explica las cancelaciones** (lluvia, nieve y viento del día) y explica una parte menor de los retrasos. El `retraso_clima` de BTS (4.74 % de los minutos) subestima su efecto, como se advirtió en 5.4.

**Pregunta 25: ¿el vuelo será cancelado?** Universo: todos los vuelos programados. Prueba 2019: 1,113,253 vuelos, **1.81 %** cancelados.

| Modelo | Accuracy | Precisión | Recall | F1 | AUC-PR | AUC-ROC |
|---|---:|---:|---:|---:|---:|---:|
| Clase mayoritaria ("nunca se cancela") | 0.982 | 0.000 | 0.000 | 0.000 | 0.018 | 0.500 |
| Regla (tasa histórica del aeropuerto de origen en ese mes) | 0.926 | 0.042 | 0.143 | 0.065 | 0.029 | 0.613 |
| Regresión logística | 0.910 | 0.048 | 0.210 | 0.078 | 0.037 | 0.658 |
| **Gradient boosting** | 0.941 | 0.057 | 0.145 | 0.082 | **0.039** | 0.676 |

- **Dato**: la cancelación **no se puede predecir con utilidad práctica** usando solo datos del itinerario. El mejor modelo duplica al azar (AUC-PR 0.039 frente a 0.018), pero de cada 100 alertas solo **6** son cancelaciones reales y detecta el 14.5 %.
- **Dato**: un modelo con 98.2 % de accuracy ("nunca se cancela") no detecta ninguna cancelación. Es el ejemplo más claro de por qué la accuracy no sirve con eventos raros.
- **Variables más importantes**: aeropuerto de origen (0.018) y destino (0.015), mes (0.013) y aerolínea (0.007). Detecta mejor en regionales (recall 0.25) que en tradicionales (0.05), coherente con que las regionales cancelan el doble (5.3).
- **Robustez 2020**: de marzo a diciembre (7.69 % de cancelados) el AUC-PR es 0.089, prácticamente el azar (0.077). Las cancelaciones de la pandemia no siguen ningún patrón aprendido.
- **Riesgo por decil**: el 10 % de vuelos con más riesgo se cancela **4.75 %** y el 10 % con menos riesgo **0.51 %** (9 veces). El modelo no sirve para dar alertas, pero sí separa itinerarios de riesgo alto y bajo.
- **Congestión**: no cambia nada (AUC-PR 0.039). **La variante operativa no se aplica a esta pregunta**: en 2019 el 13 % de los vuelos cancelados no trae matrícula y ningún vuelo operado carece de ella, así que la variable delataría la cancelación.
- **Interpretación**: las cancelaciones dependen de eventos del día (tormentas, 42-59 % de los cancelados, 5.4) que el itinerario no contiene. Con el clima del día el modelo mejora casi 4 veces (ver "Clima externo" arriba), lo que confirma que un modelo útil necesita el pronóstico del clima.

**Advertencias**: los modelos entrenados con pesos de clase no están calibrados (su puntaje ordena el riesgo, no es una probabilidad; ver `p24_calibracion.png` y `p25_calibracion.png`). Todo se midió sobre una muestra, no sobre los 67.2 M de vuelos.

---

## 6. Insights (interpretación para el negocio)

1. **El retraso se fabrica a lo largo del día.** La puntualidad cae 19 puntos de la primera salida a la de las 6 p. m. y "avión tardío" es la primera causa (40 % de los minutos). Proteger las primeras rotaciones y dar holgura entre rotaciones en la tarde rinde más que cualquier acción por temporada.
2. **Pocos aeropuertos concentran el problema.** Newark y San Francisco aparecen en 23 de las 30 peores rutas; Nueva York, Newark, Chicago y San Francisco tienen los peores indicadores entre los grandes. Son cuellos de botella de capacidad (taxi-out alto) que afectan a toda la red.
3. **El clima explica las cancelaciones, no los retrasos.** Menos del 5 % de los minutos de retraso es clima explícito, pero el clima causa la mitad de las cancelaciones y los días de tormenta concentran los peores picos. Las cancelaciones se gestionan con planes de contingencia por tormenta; los retrasos, con la programación de la operación.
4. **La puntualidad del sector no mejoró de 2010 a 2019** (81 % al inicio y al final), y los retrasos graves (Extremo) se duplicaron. Las mejoras de algunas aerolíneas (Delta +6.4 puntos) se compensan con caídas de otras (United, Frontier, JetBlue).
5. **Comparar aerolíneas exige contexto**: tipo (las regionales cancelan el doble), años cubiertos (2020 infla a las recientes) y holgura de itinerario (programar más largo "compra" puntualidad).
6. **2020 demuestra el efecto de la congestión**: con 44 % menos vuelos, la puntualidad subió 10 puntos y subió en todas las franjas. Es un experimento natural que cuantifica cuánto del retraso normal se debe a la saturación del sistema.

7. **El retraso de un vuelo se puede anticipar el mismo día, no al venderlo.** Con solo el itinerario un modelo apenas ordena el riesgo (AUC-PR 0.298); al saber con cuánto retraso despegó el tramo anterior del mismo avión, acierta 53 de cada 100 alertas y el 10 % de vuelos de más riesgo concentra el 37 % de los retrasos (AUC-PR 0.592). La información que sirve existe una o pocas horas antes de la salida (5.8).
8. **La cancelación se anticipa con el clima, no con el itinerario.** Con el itinerario solo 6 de cada 100 alertas de cancelación son reales; con el clima del día (lluvia, nieve, viento) son 27, y el 10 % de vuelos de más riesgo concentra casi la mitad de las cancelaciones. Es un techo (clima observado, no pronóstico), pero muestra dónde está la información (5.8).

## 7. Conclusiones (valor actual de cada objetivo frente a su meta)

Las metas son **propuestas del Data Analyst, por validar con el equipo** (detalle en `01_preguntas_kpis.md`).

| Objetivo | Valor actual | Meta propuesta | Estado |
|---|---|---|---|
| 1. Aeropuertos | KPI-4 global 17.64 %; hubs 18.77 % vs. resto 15.47 %; peor grande MDW 25.39 %, mejor SLC 12.34 %. Cuartil peor de los 30 grandes: 21.7 % | Cuartil peor de los 30 grandes en 18.6 % (mediana actual de los grandes) | No cumplida (faltan 3.1 puntos) |
| 2. Estacionalidad | Meses críticos: junio, julio, diciembre; franja crítica 17:00-21:59 (73.5-75.3 %) | Identificar los 3 meses y las 5 horas críticas | Cumplida |
| 3. Aerolíneas | Tradicional 83.27 %, bajo costo 80.47 %, regional 80.73 %. Brecha dentro del tipo (periodo): tradicional 10.9 pts, bajo costo 8.1, regional 5.4 | Cada aerolínea >= 80 % a tiempo; brecha <= 5 puntos por tipo | No cumplida (9 de 17 aerolíneas en 2019) |
| 4. Clima y geografía | Clima 4.74 % de los minutos de retraso; 71.2 % aerolínea + avión tardío; clima 42-59 % de las cancelaciones | Explicar >= 70 % de los minutos con causas controlables | Cumplida (71.2 %) |
| 5. Cancelaciones | 1.94 % (periodo), 1.62 % (pre-COVID), 5.99 % (2020); desvío 0.23 %. Modelo de itinerario: recall 14.5 %, precisión 5.7 %; decil de más riesgo 2.6 veces el promedio. Con clima observado: recall 16.0 %, precisión 27.0 %; 4.9 veces | (a) recall >= 20 % y precisión >= 10 %; (b) decil de más riesgo >= 2 veces el promedio | (a) No cumplida con el umbral de F1 máximo (clima: precisión 27 %, recall 16 %). Cumplida con reserva con un umbral alternativo fijado en validación para recall >= 30 %: en prueba da recall 20.5 % y precisión 23.6 % (17,555 alertas en vez de 11,976; `modelos/resultados/clima/umbrales_p25.csv`). Reserva: el umbral se eligió para alcanzar la meta y el recall cae de 30 % a 20.5 % entre años; además es clima observado, un techo. (b) cumplida |
| 6. COVID | -44.4 % de vuelos mar-dic; peor mes mayo -71.6 %; mejor mes de abr-dic, noviembre con 60.5 % del volumen de 2019 (66 % en la mejor semana) | Documentar la caída máxima y el mes de regreso al 80 % de 2019 | Documentado: ningún mes de 2020 llega al 80 % |
| Modelo (pregunta 24) | AUC-PR 0.298 (itinerario) y 0.592 (operativo); regla de referencia 0.246 | Superar la referencia por >= 0.05 de AUC-PR | Cumplida (+0.052 y +0.346) |

## 8. Recomendaciones

- **Aerolíneas**: reforzar la holgura de rotación después de las 2 p. m. y en jueves y viernes; vigilar el % Severo + Extremo además del KPI-1.
- **Aeropuertos y autoridad (FAA)**: priorizar capacidad en EWR, LGA, JFK, ORD y SFO (taxi-out y NAS).
- **Pasajeros**: el vuelo más puntual es el primero de la mañana (92 %); evitar conexiones ajustadas por la tarde y en verano.
- **Alerta temprana**: usar el retraso de salida del tramo anterior del avión para avisar al pasajero y reasignar puerta, tripulación o avión antes de que el retraso se herede (modelo operativo, 5.8). Para cancelaciones, incorporar el pronóstico del clima del origen y del destino: con clima observado el modelo concentra el 48.5 % de las cancelaciones en el 10 % de vuelos de más riesgo (5.8).
- **Monitoreo**: KPI-1, KPI-3 y % Severo + Extremo por hora y aeropuerto en el dashboard.

## 9. Limitaciones

- Las coordenadas y la zona horaria de los aeropuertos se cargaron el 2026-11-29 (Q16), después de la corrida de referencia: el mapa por aeropuerto usa el archivo `data/lookups/airport_coords.csv`. Las horas siguen en hora local de cada aeropuerto; no se convirtieron a una zona común.
- `retraso_clima` subestima el clima. El clima externo (NOAA) se usó solo en los modelos, como resumen diario **observado** por aeropuerto: mide un techo, no un pronóstico; no se cargó a la base ni al dashboard. En 22 de los 393 aeropuertos con estación, la estación queda a más de 15 km (máximo 49.8 km), por lo que su clima es una aproximación; en 6 supera los 30 km: Wrangell WRG (49.8), Mammoth Lakes MMH (44.1), Escanaba ESC (43.4), Tokeen TKI (42.5), Ponce PSE (34.3) y Eagle EGE (32.7), varios en montaña o en islas, donde el clima cambia en poca distancia. Son aeropuertos pequeños (0.23 % de los vuelos de la muestra salen de ellos). Dillingham (Alaska) no tiene estación con datos.
- Cambios en las aerolíneas que reportan a BTS (salto de 2018, años faltantes de regionales).
- Códigos de cancelación de 2020 (D) no reflejan la causa real.
- `periodo_covid` desde 2020-03-01 es un supuesto.
- Correlaciones y modelos calculados sobre una muestra (5 % de 2010-2017, 15 % de 2018-2020). El modelo de itinerario ordena el riesgo pero no predice vuelos individuales; el operativo mejora mucho pero solo sirve horas antes de la salida y no cubre cancelaciones (5.8).

---

## 10. Informe de evaluación (CRISP-DM, fase Evaluation)

Esta sección responde a los tres puntos que pide el enunciado para la fase de evaluación: calidad y completitud de los modelos (al menos tres), coherencia entre los KPI del dashboard y los datos reales, y comparación con los objetivos del Business Understanding. Cierra con la decisión sobre cada modelo y la lista de mejoras futuras. Las cifras salen de `modelos/resultados/` (archivos `metricas_p24.csv`, `metricas_p25.csv` y `deciles_*.csv` de cada variante) y de `05_conciliacion_marts.md`.

**Diseño de la prueba.** Se entrenó con una muestra de 2010 a 2017, se eligieron hiperparámetros y umbral con 2018 (validación) y se midió una sola vez sobre 2019 (prueba). Los dos tramos de 2020 miden robustez ante un cambio de régimen. El umbral de cada modelo es el que maximizó F1 en validación y se dejó fijo después; así la matriz de confusión de 2019 no está ajustada a los datos que evalúa. Se compararon cuatro candidatos por pregunta: la clase mayoritaria, una regla de referencia con la tasa histórica, regresión logística, bosque aleatorio (solo pregunta 24) y gradient boosting.

### 10.1 Matriz de confusión e indicadores validados

Matriz de confusión sobre la prueba de 2019 de la regla de referencia y del mejor modelo de cada pregunta. Las versiones con clima observado marcan el techo con un pronóstico perfecto; la operativa es la que se puede desplegar. VP = retrasos (o cancelaciones) detectados; FP = alertas falsas; FN = casos no detectados; VN = vuelos normales sin alerta. Las matrices en figura están en 5.8.

| Pregunta y modelo (prueba 2019) | VP | FP | FN | VN | Precisión | Recall | F1 | AUC-PR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 Regla de referencia (tasa aerolínea x franja) | 136,575 | 449,191 | 71,285 | 433,183 | 0.233 | 0.657 | 0.344 | 0.246 |
| 24 Gradient boosting operativo (desplegable) | 106,625 | 95,962 | 101,235 | 786,412 | 0.526 | 0.513 | 0.520 | 0.592 |
| 24 Gradient boosting operativo + clima (techo) | 115,136 | 89,765 | 92,724 | 792,609 | 0.562 | 0.554 | 0.558 | 0.632 |
| 25 Regla de referencia (tasa aeropuerto x mes) | 2,884 | 65,108 | 17,286 | 1,027,975 | 0.042 | 0.143 | 0.065 | 0.029 |
| 25 Gradient boosting de itinerario | 2,924 | 48,421 | 17,246 | 1,044,662 | 0.057 | 0.145 | 0.082 | 0.039 |
| 25 Gradient boosting con clima (techo) | 3,237 | 8,739 | 16,933 | 1,084,344 | 0.270 | 0.160 | 0.201 | 0.145 |

- **Lectura operativa (pregunta 24)**: la regla de referencia avisa de 586 mil vuelos para atinar en 137 mil; el modelo operativo avisa de 203 mil y atina en 107 mil. Pierde 30 mil retrasos detectados pero elimina 353 mil alertas falsas. Para una operación que tiene que reasignar puerta, tripulación o avión por cada alerta, esa reducción es la diferencia entre un sistema usable y uno que se ignora.
- **Lectura operativa (pregunta 25)**: sin clima, 6 de cada 100 alertas de cancelación son reales; con el clima del día, 27 de cada 100, y las alertas falsas bajan de 48 mil a 9 mil. El recall se queda en 16 %: la mayoría de las cancelaciones de 2019 no se anuncian ni con el clima observado.
- **Ordenamiento del riesgo**: el 10 % de vuelos con más puntaje concentra el 37.4 % de los retrasos (modelo operativo; 39.1 % con clima) y el 48.5 % de las cancelaciones (modelo con clima). Es la forma de uso que mejor resiste la baja precisión: priorizar, no decidir vuelo por vuelo.

**Estabilidad del umbral.** Los indicadores se validan comprobando que el umbral elegido en 2018 se sostiene en 2019 y midiendo cuánto cae cuando cambia el régimen (2020). La prevalencia es la proporción real de positivos en cada partición.

| Modelo y partición | Prevalencia | Precisión | Recall | AUC-PR |
|---|---:|---:|---:|---:|
| 24 Operativo, validación 2018 | 19.2 % | 0.524 | 0.506 | 0.588 |
| 24 Operativo, prueba 2019 | 19.1 % | 0.526 | 0.513 | 0.592 |
| 24 Operativo, 2020 ene-feb | 14.3 % | 0.427 | 0.466 | 0.502 |
| 24 Operativo, 2020 mar-dic | 8.2 % | 0.264 | 0.315 | 0.301 |
| 25 Con clima, validación 2018 | 1.6 % | 0.365 | 0.262 | 0.248 |
| 25 Con clima, prueba 2019 | 1.8 % | 0.270 | 0.160 | 0.145 |
| 25 Con clima, 2020 ene-feb | 1.0 % | 0.189 | 0.187 | 0.122 |
| 25 Con clima, 2020 mar-dic | 7.7 % | 0.227 | 0.013 | 0.092 |

- **Validado**: en la pregunta 24 los indicadores de validación y prueba son casi idénticos (diferencia de 0.004 en AUC-PR), así que el umbral y los hiperparámetros no están sobreajustados a 2018.
- **Con reserva**: en la pregunta 25 el AUC-PR cae de 0.248 en validación a 0.145 en prueba. Hipótesis, no verificada: el modelo con clima depende de pocos días de tormenta y el peso de esos días cambia de un año a otro. El indicador que se reporta es el de 2019, el más bajo de los dos.
- **Cambio de régimen**: de marzo a diciembre de 2020 el modelo de cancelación detecta el 1.3 % de los casos. Las cancelaciones de la pandemia no dependen del clima ni del itinerario. Cualquier despliegue necesita un monitoreo de la prevalencia y un criterio de reentrenamiento (10.4).

### 10.2 Coherencia entre el dashboard y los datos reales

Las 92 revisiones de `05_conciliacion_marts.md` cuadran: los conteos por año de las ocho vistas `mart` son idénticos a `dw.fact_flights`, los porcentajes coinciden dentro del redondeo a dos decimales, y las medianas y percentiles de los histogramas reproducen los de `percentile_cont` con diferencia de 0.0 minutos hasta el p99. Las dos diferencias de universo (Delaware fuera del mínimo de 5,000 vuelos en 3.5; minutos de causa de vuelos desviados en 5.2) están documentadas y no cambian ninguna conclusión. Cada cifra del dashboard tiene por tanto una consulta de `sql/analisis/` que la reproduce sobre la base completa.

### 10.3 Resultados frente a los objetivos del negocio

La tabla de la sección 7 compara cada objetivo con su meta: cuatro de las siete filas se cumplen (estacionalidad, causas controlables, documentación de COVID y modelo de la pregunta 24) y tres no (aeropuertos, aerolíneas y alerta de cancelación). Las tres que fallan describen el estado del sistema, no una falla del análisis: el cuartil peor de los aeropuertos grandes está 3.1 puntos arriba de la meta, 9 de 17 aerolíneas no llegan al 80 % en 2019, y la cancelación no se anuncia con recall de 20 % y precisión de 10 % a la vez con el umbral de F1 máximo. Para esa meta se midió un punto de operación alternativo con el modelo con clima: el umbral que da recall 30 % en validación produce en prueba recall 20.5 % y precisión 23.6 %, con 17,555 alertas en lugar de 11,976 (`umbrales_p25.csv`). La meta se cumple con reserva: el umbral se eligió para alcanzarla, el salto de 30 % a 20.5 % entre validación y prueba muestra que el recall de este modelo no es estable de un año a otro, y la cifra sigue siendo un techo por usar clima observado. Elegir el umbral es una decisión de negocio sobre cuántas alertas falsas se toleran. Las metas siguen siendo propuestas del Data Analyst hasta que el equipo las valide.

### 10.4 Revisión del proceso y decisión

- **Reproducibilidad y linaje**: muestra, clima, entrenamiento (12 pruebas automáticas, `modelos/pruebas.py`) y conciliación corren desde cero con scripts de `modelos/` y `docs/analisis/`; las consultas del informe, con `sql/analisis/correr_todo.sh`. Linaje BTS -> `raw` -> `dw` -> `mart`, con el hash de los 132 archivos de origen en `docs/manifiesto_fuente.csv`; el clima de NOAA, con el de sus 411 archivos en `docs/manifiesto_clima.csv`.
- **Correspondencia con la operación**: el modelo de itinerario usa solo lo que se conoce al programar el vuelo. El operativo supone que el tramo anterior se identifica por la matrícula programada y que su retraso de salida ya se conoce; si la aerolínea cambia de avión, la predicción pierde su base. Los modelos con clima usan clima observado, que no existe antes del vuelo: miden un techo.
- **Supuestos y riesgos pendientes**: modelos sin calibrar (el puntaje ordena, no es una probabilidad); resultados sobre una muestra y no sobre los 67.2 M de vuelos; `periodo_covid` desde 2020-03-01; la clasificación de aerolíneas por tipo es la del catálogo del Data Administrator.

**Decisión.**

1. **Modelo operativo de la pregunta 24: pasa a piloto** como alerta temprana del mismo día (recomendación "Alerta temprana", sección 8). Condición: medir precisión y recall semanales contra los retrasos reales y recalibrar el umbral si la prevalencia se aleja más de 5 puntos de la de 2019.
2. **Modelo de itinerario de la pregunta 24: se queda como herramienta de planificación** (qué rutas, horas y meses concentran riesgo), no como alerta. Es el que alimenta los hallazgos 5.1 a 5.3.
3. **Modelo de cancelación (pregunta 25): no se despliega.** Sin pronóstico del clima no supera 6 % de precisión; con pronóstico el techo es 27 %. Se recomienda una iteración nueva cuando se integre un pronóstico diario.
4. **Dashboard**: los KPI están conciliados y pueden publicarse con las definiciones de `01_preguntas_kpis.md`.

### 10.5 Lista de mejoras futuras

1. Sustituir el clima observado por el **pronóstico** del día anterior (NOAA NDFD o similar) para medir el desempeño real, no el techo.
2. Cargar el clima diario a la base (`dw` o `mart`) para que el dashboard muestre el efecto del clima por aeropuerto, hoy visible solo en los modelos.
3. **Calibrar** los puntajes (Platt o isotónica) para que se lean como probabilidades y se puedan fijar umbrales por costo de cada error.
4. Acordar con el negocio el umbral de cancelación a partir de la tabla de puntos de operación (`umbrales_p25.csv`): recall 20.5 % con precisión 23.6 % ya es alcanzable con el modelo con clima.
5. Entrenar sobre la **base completa** en vez de la muestra del 5 %, aprovechando el servidor fuera del horario de uso.
6. Agregar al modelo operativo el estado del aeropuerto en la hora previa (retraso promedio de la última hora) y usar la hora del vuelo, no el día, para el clima.
7. Resolver el 13 % de cancelaciones sin matrícula en 2019 para aplicar la variante operativa a la pregunta 25 sin fuga.
8. Definir el **monitoreo** del despliegue: prevalencia semanal, precisión y recall por franja, y reentrenamiento anual o cuando el AUC-PR en producción caiga por debajo de 0.50.
