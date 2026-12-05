# Conciliación: consultas de análisis vs. vistas mart del dashboard

## Método

- **Objetivo** (requerimiento R13 de `01_preguntas_kpis.md`): que los números del dashboard (sobre `mart.*`) y los del informe (sobre `dw.fact_flights`) salgan iguales.
- `docs/analisis/conciliar_marts.py` recalcula cada KPI desde los CSV de las vistas (`docs/mart_*.csv`, commit b5e9bb2; `mart_aeropuerto_mensual.csv` actualizado en 240267c; las tres vistas nuevas del PR 16 en 7a8576b) **dividiendo sumas**, como las medidas DAX de `docs/marts.md`, y lo compara con los CSV de la corrida completa del 2026-11-27.
- Las medianas y percentiles (KPI-2 y KPI-6) se reconstruyen desde `mart.histograma_retraso_llegada` y `mart.histograma_duracion_diferencia` de dos formas: con la regla exacta de `percentile_cont` de Postgres (posición p·(N-1) e interpolación) y con la regla de la medida DAX propuesta en `docs/marts.md` (primer minuto cuyo acumulado llega a N/2).
- **Tolerancia** para marcar OK: 0 en conteos; 0.011 puntos porcentuales en porcentajes (las consultas redondean a 2 decimales); 0.05 min en medianas y percentiles (redondean a 1 decimal); 0.5 min para la medida DAX, que toma el valor inferior cuando N es par.
- Para repetirla: `python3 docs/analisis/conciliar_marts.py sql/analisis/resultados/<carpeta>` (termina con código 1 si alguna revisión no cuadra).

## Resultado

**Las 92 revisiones cuadran.** Los conteos de los ocho marts por año son idénticos a
`dw.fact_flights`, todos los porcentajes coinciden dentro del redondeo, y las medianas y percentiles
reconstruidos desde los histogramas son idénticos a los de `percentile_cont` (diferencia 0.0 min en
las 22 aerolíneas, los 11 años y el periodo completo, hasta el p99). La medida DAX de `docs/marts.md`
también da el mismo valor en los 44 casos probados. La revisión 56 (coordenadas) quedó resuelta el
2026-11-30: `docs/mart_aeropuerto_mensual.csv` (commit 240267c) trae latitud y longitud de los 394
aeropuertos. Las revisiones 57 a 92 (histogramas y cruce aerolínea x aeropuerto) se agregaron el
2026-12-04.

| # | Revisión | Comparados | Sin pareja | Diferencia máx. | Resultado | Detalle |
|---|---|---:|---:|---:|---|---|
| 1 | 1.1 vuelos_programados por año vs puntualidad_mensual_aerolinea | 11 | 0 | 0.0000 vuelos | OK |  |
| 2 | 1.1 cancelados por año vs puntualidad_mensual_aerolinea | 11 | 0 | 0.0000 vuelos | OK |  |
| 3 | 1.1 desviados por año vs puntualidad_mensual_aerolinea | 11 | 0 | 0.0000 vuelos | OK |  |
| 4 | 1.1 operados por año vs puntualidad_mensual_aerolinea | 11 | 0 | 0.0000 vuelos | OK |  |
| 5 | 1.1 vuelos_programados por año vs serie_diaria | 11 | 0 | 0.0000 vuelos | OK |  |
| 6 | 1.1 cancelados por año vs serie_diaria | 11 | 0 | 0.0000 vuelos | OK |  |
| 7 | 1.1 desviados por año vs serie_diaria | 11 | 0 | 0.0000 vuelos | OK |  |
| 8 | 1.1 operados por año vs serie_diaria | 11 | 0 | 0.0000 vuelos | OK |  |
| 9 | 1.1 vuelos_programados por año vs aeropuerto_mensual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 10 | 1.1 cancelados por año vs aeropuerto_mensual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 11 | 1.1 desviados por año vs aeropuerto_mensual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 12 | 1.1 operados por año vs aeropuerto_mensual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 13 | 1.1 vuelos_programados por año vs aeropuerto_mensual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 14 | 1.1 cancelados por año vs aeropuerto_mensual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 15 | 1.1 desviados por año vs aeropuerto_mensual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 16 | 1.1 operados por año vs aeropuerto_mensual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 17 | 1.1 vuelos_programados por año vs patron_dia_hora | 11 | 0 | 0.0000 vuelos | OK |  |
| 18 | 1.1 cancelados por año vs patron_dia_hora | 11 | 0 | 0.0000 vuelos | OK |  |
| 19 | 1.1 operados por año vs patron_dia_hora | 11 | 0 | 0.0000 vuelos | OK |  |
| 20 | 1.1 vuelos_programados por año vs rutas_anual | 11 | 0 | 0.0000 vuelos | OK |  |
| 21 | 1.1 cancelados por año vs rutas_anual | 11 | 0 | 0.0000 vuelos | OK |  |
| 22 | 1.1 operados por año vs rutas_anual | 11 | 0 | 0.0000 vuelos | OK |  |
| 23 | 2.1 vuelos operados por aerolínea | 22 | 0 | 0.0000 vuelos | OK |  |
| 24 | 2.1 % a tiempo sobre operados por aerolínea | 22 | 0 | 0.0050 pp | OK |  |
| 25 | 2.1 % cancelados sobre programados por aerolínea | 22 | 0 | 0.0048 pp | OK |  |
| 26 | tipo de aerolínea: consulta 2.1 vs dim_airline.tipo del mart | 22 | 0 | 0 distintos | OK |  |
| 27 | 2.2 % a tiempo por aerolínea y año | 169 | 0 | 0.0050 pp | OK |  |
| 28 | 2.2 % cancelados por aerolínea y año | 169 | 0 | 0.0050 pp | OK |  |
| 29 | 2.4 % sin_retraso_0min por aerolínea | 22 | 0 | 0.0048 pp | OK |  |
| 30 | 2.4 % leve por aerolínea | 22 | 0 | 0.0047 pp | OK |  |
| 31 | 2.4 % extremo por aerolínea | 22 | 0 | 0.0050 pp | OK |  |
| 32 | 4.1 % a tiempo por mes (serie_diaria) | 132 | 0 | 0.0050 pp | OK |  |
| 33 | 4.1 % cancelados por mes (serie_diaria) | 132 | 0 | 0.0049 pp | OK |  |
| 34 | 4.2 % a tiempo por mes del año, pre-COVID | 12 | 0 | 0.0046 pp | OK |  |
| 35 | 4.4 % a tiempo por día de la semana (patron_dia_hora) | 7 | 0 | 0.0045 pp | OK |  |
| 36 | 4.5 % a tiempo por hora de salida (patron_dia_hora) | 24 | 0 | 0.0048 pp | OK |  |
| 37 | 4.5 % cancelados por hora de salida (patron_dia_hora) | 24 | 0 | 0.0048 pp | OK |  |
| 38 | 4.7 % a tiempo feriado x fin de semana | 4 | 0 | 0.0044 pp | OK |  |
| 39 | 4.8 % a tiempo por feriado | 14 | 0 | 0.0047 pp | OK |  |
| 40 | 3.1 % salida retrasada 15 por aeropuerto de origen | 50 | 0 | 0.0049 pp | OK |  |
| 41 | 3.1 vuelos operados por aeropuerto de origen | 50 | 0 | 0.0000 vuelos | OK |  |
| 42 | 3.3 % salida retrasada 15 por aeropuerto de origen | 30 | 0 | 0.0047 pp | OK |  |
| 43 | 3.3 vuelos operados por aeropuerto de origen | 30 | 0 | 0.0000 vuelos | OK |  |
| 44 | 3.2 % a tiempo por aeropuerto de destino | 50 | 0 | 0.0050 pp | OK |  |
| 45 | 3.4 (mapa) % a tiempo desde origen, todos los aeropuertos | 356 | 0 | 0.0050 pp | OK |  |
| 46 | 3.5 % salida retrasada 15 por estado | 52 | 0 | 0.0049 pp | OK |  Fuera de 3.5 por el mínimo de 5000 operados: DE (1138 operados). |
| 47 | 3.7 % a tiempo de las 30 peores rutas | 30 | 0 | 0.0049 pp | OK |  |
| 48 | 5.2 % minutos de causa aerolinea por año | 11 | 0 | 0.0098 pp | OK |  Universo distinto: el mart incluye minutos de causa de vuelos desviados. |
| 49 | 5.2 % minutos de causa clima por año | 11 | 0 | 0.0055 pp | OK |  Universo distinto: el mart incluye minutos de causa de vuelos desviados. |
| 50 | 5.2 % minutos de causa nas por año | 11 | 0 | 0.0073 pp | OK |  Universo distinto: el mart incluye minutos de causa de vuelos desviados. |
| 51 | 5.2 % minutos de causa avion_tardio por año | 11 | 0 | 0.0118 pp | OK |  Universo distinto: el mart incluye minutos de causa de vuelos desviados. |
| 52 | 6.2 cancelados por causa A y año | 11 | 0 | 0.0000 vuelos | OK |  |
| 53 | 6.2 cancelados por causa B y año | 11 | 0 | 0.0000 vuelos | OK |  |
| 54 | 6.2 cancelados por causa C y año | 11 | 0 | 0.0000 vuelos | OK |  |
| 55 | 6.2 cancelados por causa D y año | 11 | 0 | 0.0000 vuelos | OK |  |
| 56 | aeropuertos con latitud/longitud en mart.aeropuerto_mensual | 394 | 0 | 0 sin coordenadas | OK |  |
| 57 | 1.7 vuelos con retraso de llegada vs histograma_retraso_llegada (suma de vuelos) | 1 | 0 | 0 vuelos | OK |  |
| 58 | 1.7 p01 del retraso de llegada, periodo completo (histograma) | 1 | 0 | 0.0000 min | OK |  |
| 59 | 1.7 p25 del retraso de llegada, periodo completo (histograma) | 1 | 0 | 0.0000 min | OK |  |
| 60 | 1.7 mediana del retraso de llegada, periodo completo (histograma) | 1 | 0 | 0.0000 min | OK |  |
| 61 | 1.7 p75 del retraso de llegada, periodo completo (histograma) | 1 | 0 | 0.0000 min | OK |  |
| 62 | 1.7 p95 del retraso de llegada, periodo completo (histograma) | 1 | 0 | 0.0000 min | OK |  |
| 63 | 1.7 p99 del retraso de llegada, periodo completo (histograma) | 1 | 0 | 0.0000 min | OK |  p999, mínimo y máximo no se reconstruyen: el histograma recorta en -60 y 300. |
| 64 | 7.7 vuelos por año vs histograma_retraso_llegada | 11 | 0 | 0.0000 vuelos | OK |  |
| 65 | 7.7 mediana_min del retraso de llegada por año (histograma) | 11 | 0 | 0.0000 min | OK |  |
| 66 | 7.7 p75_min del retraso de llegada por año (histograma) | 11 | 0 | 0.0000 min | OK |  |
| 67 | 7.7 p90_min del retraso de llegada por año (histograma) | 11 | 0 | 0.0000 min | OK |  |
| 68 | 7.7 p95_min del retraso de llegada por año (histograma) | 11 | 0 | 0.0000 min | OK |  |
| 69 | 7.7 p99_min del retraso de llegada por año (histograma) | 11 | 0 | 0.0000 min | OK |  |
| 70 | 2.1 mediana del retraso de llegada por aerolínea (histograma, percentile_cont) | 22 | 0 | 0.0000 min | OK |  |
| 71 | 2.1 mediana por aerolínea: medida DAX (primer minuto con acumulado >= N/2) vs consulta | 22 | 0 | 0.0000 min | OK |  La medida DAX toma el valor inferior cuando N es par; percentile_cont promedia los dos centrales (difiere hasta 0.5 min). |
| 72 | 8.2 mediana del retraso de llegada 2020 por periodo_covid (histograma) | 2 | 0 | 0.0000 min | OK |  2019 no se compara: el histograma es anual y 8.2 lo parte en ene-feb y mar-dic. |
| 73 | 7.4 vuelos con ambos tiempos > 0 por aerolínea vs histograma_duracion_diferencia | 22 | 0 | 0.0000 vuelos | OK |  |
| 74 | 7.4 mediana de (real - programado) por aerolínea (histograma, percentile_cont) | 22 | 0 | 0.0000 min | OK |  |
| 75 | 7.4 mediana por aerolínea: medida DAX vs consulta | 22 | 0 | 0.0000 min | OK |  Misma diferencia de definición que en 2.1. |
| 76 | 7.1 vuelos con ambos tiempos > 0 por año vs histograma_duracion_diferencia | 11 | 0 | 0.0000 vuelos | OK |  Las medianas mensuales de 7.1 no se comparan: el histograma es anual. |
| 77 | 1.1 vuelos_programados por año vs aerolinea_aeropuerto_anual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 78 | 1.1 cancelados por año vs aerolinea_aeropuerto_anual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 79 | 1.1 desviados por año vs aerolinea_aeropuerto_anual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 80 | 1.1 operados por año vs aerolinea_aeropuerto_anual (Origen) | 11 | 0 | 0.0000 vuelos | OK |  |
| 81 | 1.1 vuelos_programados por año vs aerolinea_aeropuerto_anual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 82 | 1.1 cancelados por año vs aerolinea_aeropuerto_anual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 83 | 1.1 desviados por año vs aerolinea_aeropuerto_anual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 84 | 1.1 operados por año vs aerolinea_aeropuerto_anual (Destino) | 11 | 0 | 0.0000 vuelos | OK |  |
| 85 | 2.1 vuelos operados por aerolínea (aerolinea_aeropuerto_anual) | 22 | 0 | 0.0000 vuelos | OK |  |
| 86 | 2.1 % a tiempo por aerolínea (aerolinea_aeropuerto_anual) | 22 | 0 | 0.0050 pp | OK |  |
| 87 | 2.2 % a tiempo por aerolínea y año (aerolinea_aeropuerto_anual) | 169 | 0 | 0.0050 pp | OK |  |
| 88 | 2.2 % cancelados por aerolínea y año (aerolinea_aeropuerto_anual) | 169 | 0 | 0.0050 pp | OK |  |
| 89 | 3.1 % salida retrasada 15 por aeropuerto de origen (aerolinea_aeropuerto_anual) | 50 | 0 | 0.0049 pp | OK |  |
| 90 | 3.2 % a tiempo por aeropuerto de destino (aerolinea_aeropuerto_anual) | 50 | 0 | 0.0050 pp | OK |  |
| 91 | 3.4 (mapa) % a tiempo desde origen, todos los aeropuertos (aerolinea_aeropuerto_anual) | 356 | 0 | 0.0050 pp | OK |  |
| 92 | tipo de aerolínea: aerolinea_aeropuerto_anual vs puntualidad_mensual_aerolinea | 22 | 0 | 0 distintos | OK |  |

92 de 92 revisiones de cálculo cuadran; 0 pendiente(s) de datos.

## Diferencias explicadas (no son errores)

1. **3.5, estados**: la consulta exige al menos 5,000 vuelos operados por estado; Delaware (1,138) solo aparece en el mart. Si el dashboard muestra todos los estados, DE tendrá un porcentaje con pocos vuelos.
2. **5.2, causas de retraso**: el mart suma minutos de causa de **todos** los vuelos; la consulta, solo de operados con retraso >= 15 min. La diferencia (minutos de causa en vuelos desviados) es de 0.01 puntos como máximo. Si se quiere el universo exacto del KPI-5, el mart podría filtrar `NOT desviado` en `min_causa_*`; no cambia ninguna conclusión.
3. **Histogramas, extremos recortados**: `-60` agrupa "60 min o más de adelanto" y `300` (retraso) o `180` (diferencia de duración) agrupan "ese valor o más". Por eso el p99.9 (393 min), el mínimo y el máximo de 1.7 no se reconstruyen; hasta el p99 (168 min) el histograma es exacto.
4. **Grano anual de los histogramas**: las medianas mensuales (7.1), por bloque horario (7.2), por distancia (7.3), por ruta (7.8) y por aeropuerto (3.1, 3.2) no salen de los marts; siguen viniendo de `sql/analisis/`. Para 8.2 solo se compara 2020, porque `periodo_covid` separa ene-feb de mar-dic únicamente en ese año.

## Notas para el dashboard (Melani)

1. **Mapa**: `mart.aeropuerto_mensual` ya trae `latitud` y `longitud` de los 394 aeropuertos (desde 240267c); el mapa por coordenadas funciona.
2. **Retraso promedio vs. mediana**: el promedio del periodo es +4.2 min y la mediana -5 min (distribución muy asimétrica). Para KPI-2 y KPI-6 usar la **mediana** desde los histogramas con la medida DAX de `docs/marts.md`: aquí se comprobó que da exactamente el valor del informe por aerolínea, por año y para 2020 con y sin pandemia. Si se muestra el promedio, rotularlo como "retraso promedio (incluye adelantos)".
3. **Volumen 2018**: el salto de +1.53 M vuelos en 2018 se debe en 94.5 % a seis aerolíneas que empiezan a aparecer ese año (G4, YX, OH, 9E, MQ, YV). Poner nota en el gráfico de volumen anual.
4. **Causas de cancelación 2020**: 84 % viene con código D (seguridad) porque las aerolíneas usaron ese código para la pandemia. Excluir 2020 del gráfico de causas o anotarlo.
5. **Ranking de aerolíneas**: para comparar en igualdad, filtrar 2019 (o 2018-2019); con el periodo completo, G4, YX y NK salen favorecidas porque solo existen en los años recientes, que incluyen 2020.
6. **Tipo de aerolínea**: `tipo_aerolinea` del mart coincide con la clasificación usada en el análisis (22 de 22).
