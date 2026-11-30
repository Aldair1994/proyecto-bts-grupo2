# Pregunta 24: retraso de llegada >= 15 min — resultados

- **Clase positiva**: retraso de llegada >= 15 min. **Universo**: vuelos operados (ni cancelados ni desviados).
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `operativa_clima`): variante operativa + clima diario **observado** (NOAA) en origen y destino. Techo de un pronóstico perfecto; más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 8.8 min.

## Prevalencia de cada partición

| particion | filas | positivos | prevalencia_pct | descartadas_objetivo_nulo |
|---|---|---|---|---|
| entrenamiento | 2,351,461 | 443,195 | 18.85 | 0 |
| validación 2018 | 1,060,998 | 203,299 | 19.16 | 52 |
| prueba 2019 | 1,090,234 | 207,860 | 19.07 | 0 |
| 2020 ene-feb | 175,170 | 25,116 | 14.34 | 0 |
| 2020 mar-dic | 484,733 | 39,880 | 8.23 | 0 |

## Métricas en prueba 2019

Precisión = de los vuelos marcados como positivos, cuántos lo son. Recall = de los positivos reales, cuántos detecta. AUC-PR de un modelo al azar = prevalencia.

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.809 | 0.000 | 0.000 | 0.000 | 0.000 | 0.191 | 0.500 |
| Regla (línea base) | 0.188 | 0.523 | 0.233 | 0.657 | 0.344 | 0.482 | 0.246 | 0.601 |
| Regresión logística | 0.597 | 0.808 | 0.498 | 0.524 | 0.510 | 0.518 | 0.544 | 0.778 |
| Bosque aleatorio | 0.547 | 0.816 | 0.515 | 0.557 | 0.535 | 0.548 | 0.595 | 0.801 |
| Gradient boosting | 0.288 | 0.833 | 0.562 | 0.554 | 0.558 | 0.555 | 0.632 | 0.813 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.808 | 0.000 | 0.000 | 0.000 | 0.000 | 0.192 | 0.500 |
| Regla (línea base) | 0.188 | 0.526 | 0.237 | 0.665 | 0.350 | 0.489 | 0.256 | 0.609 |
| Regresión logística | 0.597 | 0.805 | 0.491 | 0.523 | 0.507 | 0.517 | 0.539 | 0.773 |
| Bosque aleatorio | 0.547 | 0.815 | 0.517 | 0.553 | 0.534 | 0.545 | 0.596 | 0.796 |
| Gradient boosting | 0.288 | 0.832 | 0.562 | 0.545 | 0.553 | 0.548 | 0.628 | 0.809 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.857 | 0.000 | 0.000 | 0.000 | 0.000 | 0.143 | 0.500 |
| Regla (línea base) | 0.188 | 0.493 | 0.164 | 0.622 | 0.260 | 0.400 | 0.163 | 0.561 |
| Regresión logística | 0.597 | 0.837 | 0.435 | 0.470 | 0.452 | 0.463 | 0.461 | 0.760 |
| Bosque aleatorio | 0.547 | 0.833 | 0.431 | 0.516 | 0.470 | 0.496 | 0.512 | 0.783 |
| Gradient boosting | 0.288 | 0.858 | 0.503 | 0.494 | 0.499 | 0.496 | 0.554 | 0.801 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.918 | 0.000 | 0.000 | 0.000 | 0.000 | 0.082 | 0.500 |
| Regla (línea base) | 0.188 | 0.472 | 0.089 | 0.590 | 0.155 | 0.278 | 0.091 | 0.541 |
| Regresión logística | 0.597 | 0.859 | 0.250 | 0.360 | 0.295 | 0.331 | 0.266 | 0.703 |
| Bosque aleatorio | 0.547 | 0.860 | 0.257 | 0.372 | 0.304 | 0.341 | 0.306 | 0.716 |
| Gradient boosting | 0.288 | 0.873 | 0.288 | 0.369 | 0.323 | 0.349 | 0.334 | 0.730 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 109,024 | 81,262 | 74.54 | 3.91 | 39.1 |
| 2 | 109,023 | 37,397 | 34.30 | 1.80 | 57.1 |
| 3 | 109,024 | 23,946 | 21.96 | 1.15 | 68.6 |
| 4 | 109,023 | 17,023 | 15.61 | 0.82 | 76.8 |
| 5 | 109,023 | 13,065 | 11.98 | 0.63 | 83.1 |
| 6 | 109,024 | 10,510 | 9.64 | 0.51 | 88.1 |
| 7 | 109,023 | 8,530 | 7.82 | 0.41 | 92.2 |
| 8 | 109,024 | 6,899 | 6.33 | 0.33 | 95.6 |
| 9 | 109,023 | 5,547 | 5.09 | 0.27 | 98.2 |
| 10 | 109,023 | 3,681 | 3.38 | 0.18 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,351,461 | 0.5390 | 40.6 |
| Regresión logística | C=1.0 | 2,351,461 | 0.5391 | 40.4 |
| Bosque aleatorio | árboles=150, prof=14, hoja_min=50 | 600,000 | 0.5915 | 30.7 |
| Bosque aleatorio | árboles=150, prof=20, hoja_min=50 | 600,000 | 0.5955 | 35.3 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,351,461 | 0.6274 | 79.2 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,351,461 | 0.6276 | 121.5 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 308,963 | 19.40 | 0.570 | 0.595 | 0.582 | 0.667 |
| tipo_aerolinea | Regional | 350,292 | 19.69 | 0.564 | 0.578 | 0.571 | 0.649 |
| tipo_aerolinea | Tradicional | 430,979 | 18.32 | 0.553 | 0.502 | 0.526 | 0.590 |
| franja | Madrugada | 29,880 | 10.02 | 0.342 | 0.140 | 0.198 | 0.230 |
| franja | Mañana | 424,555 | 13.42 | 0.487 | 0.346 | 0.404 | 0.445 |
| franja | Noche | 245,100 | 25.67 | 0.597 | 0.677 | 0.635 | 0.731 |
| franja | Tarde | 390,699 | 21.75 | 0.571 | 0.617 | 0.593 | 0.678 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| retraso_salida_tramo_anterior | 0.3343 | 0.0016 |
| escala_prog_min | 0.0982 | 0.0016 |
| destino | 0.0363 | 0.0004 |
| origen | 0.0327 | 0.0006 |
| tramo_del_dia | 0.0293 | 0.0004 |
| distancia | 0.0209 | 0.0003 |
| tiempo_programado | 0.0204 | 0.0007 |
| sin_tramo_anterior | 0.0195 | 0.0007 |
| lluvia_mm_destino | 0.0147 | 0.0011 |
| lluvia_mm_origen | 0.0145 | 0.0003 |
| hora_salida | 0.0123 | 0.0004 |
| hora_llegada | 0.0100 | 0.0001 |
| tasa_ruta | 0.0081 | 0.0008 |
| tmax_c_destino | 0.0070 | 0.0001 |
| aerolinea | 0.0062 | 0.0005 |

Figuras: `p24_curvas_pr.png`, `p24_matriz_confusion.png`, `p24_importancia.png`, `p24_calibracion.png`.
