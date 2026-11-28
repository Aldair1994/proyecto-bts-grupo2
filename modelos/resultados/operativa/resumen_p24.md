# Pregunta 24: retraso de llegada >= 15 min — resultados

- **Clase positiva**: retraso de llegada >= 15 min. **Universo**: vuelos operados (ni cancelados ni desviados).
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `operativa`): itinerario + congestión programada + rotación del avión (tramo del día, escala programada y **retraso de salida del tramo anterior del mismo avión**). Se conoce antes de la salida, no al publicar el itinerario; más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 6.2 min.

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
| Regresión logística | 0.570 | 0.803 | 0.483 | 0.475 | 0.479 | 0.476 | 0.512 | 0.745 |
| Bosque aleatorio | 0.520 | 0.812 | 0.507 | 0.511 | 0.509 | 0.510 | 0.572 | 0.771 |
| Gradient boosting | 0.242 | 0.819 | 0.526 | 0.513 | 0.520 | 0.516 | 0.592 | 0.778 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.808 | 0.000 | 0.000 | 0.000 | 0.000 | 0.192 | 0.500 |
| Regla (línea base) | 0.188 | 0.526 | 0.237 | 0.665 | 0.350 | 0.489 | 0.256 | 0.609 |
| Regresión logística | 0.570 | 0.800 | 0.479 | 0.477 | 0.478 | 0.478 | 0.511 | 0.743 |
| Bosque aleatorio | 0.520 | 0.810 | 0.504 | 0.507 | 0.505 | 0.506 | 0.571 | 0.767 |
| Gradient boosting | 0.242 | 0.817 | 0.524 | 0.506 | 0.515 | 0.509 | 0.588 | 0.773 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.857 | 0.000 | 0.000 | 0.000 | 0.000 | 0.143 | 0.500 |
| Regla (línea base) | 0.188 | 0.493 | 0.164 | 0.622 | 0.260 | 0.400 | 0.163 | 0.561 |
| Regresión logística | 0.570 | 0.823 | 0.392 | 0.432 | 0.411 | 0.424 | 0.420 | 0.714 |
| Bosque aleatorio | 0.520 | 0.826 | 0.407 | 0.457 | 0.430 | 0.446 | 0.476 | 0.740 |
| Gradient boosting | 0.242 | 0.834 | 0.427 | 0.466 | 0.446 | 0.458 | 0.502 | 0.749 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.918 | 0.000 | 0.000 | 0.000 | 0.000 | 0.082 | 0.500 |
| Regla (línea base) | 0.188 | 0.472 | 0.089 | 0.590 | 0.155 | 0.278 | 0.091 | 0.541 |
| Regresión logística | 0.570 | 0.865 | 0.242 | 0.300 | 0.268 | 0.286 | 0.243 | 0.668 |
| Bosque aleatorio | 0.520 | 0.864 | 0.246 | 0.316 | 0.277 | 0.299 | 0.285 | 0.679 |
| Gradient boosting | 0.242 | 0.872 | 0.264 | 0.315 | 0.287 | 0.303 | 0.301 | 0.689 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 109,024 | 77,718 | 71.29 | 3.74 | 37.4 |
| 2 | 109,023 | 32,651 | 29.95 | 1.57 | 53.1 |
| 3 | 109,024 | 22,115 | 20.28 | 1.06 | 63.7 |
| 4 | 109,023 | 16,993 | 15.59 | 0.82 | 71.9 |
| 5 | 109,023 | 13,905 | 12.75 | 0.67 | 78.6 |
| 6 | 109,024 | 12,173 | 11.17 | 0.59 | 84.5 |
| 7 | 109,023 | 10,528 | 9.66 | 0.51 | 89.5 |
| 8 | 109,024 | 8,970 | 8.23 | 0.43 | 93.8 |
| 9 | 109,023 | 7,556 | 6.93 | 0.36 | 97.5 |
| 10 | 109,023 | 5,251 | 4.82 | 0.25 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,351,461 | 0.5113 | 29.0 |
| Regresión logística | C=1.0 | 2,351,461 | 0.5110 | 27.1 |
| Bosque aleatorio | árboles=150, prof=14, hoja_min=50 | 600,000 | 0.5698 | 31.9 |
| Bosque aleatorio | árboles=150, prof=20, hoja_min=50 | 600,000 | 0.5715 | 36.4 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,351,461 | 0.5879 | 57.5 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,351,461 | 0.5864 | 90.6 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 308,963 | 19.40 | 0.526 | 0.580 | 0.552 | 0.639 |
| tipo_aerolinea | Regional | 350,292 | 19.69 | 0.539 | 0.530 | 0.535 | 0.610 |
| tipo_aerolinea | Tradicional | 430,979 | 18.32 | 0.514 | 0.447 | 0.478 | 0.540 |
| franja | Madrugada | 29,880 | 10.02 | 0.259 | 0.055 | 0.091 | 0.170 |
| franja | Mañana | 424,555 | 13.42 | 0.481 | 0.275 | 0.350 | 0.396 |
| franja | Noche | 245,100 | 25.67 | 0.545 | 0.661 | 0.598 | 0.700 |
| franja | Tarde | 390,699 | 21.75 | 0.529 | 0.579 | 0.553 | 0.637 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| retraso_salida_tramo_anterior | 0.3433 | 0.0014 |
| escala_prog_min | 0.0961 | 0.0015 |
| sin_tramo_anterior | 0.0309 | 0.0015 |
| tramo_del_dia | 0.0293 | 0.0011 |
| destino | 0.0259 | 0.0002 |
| origen | 0.0214 | 0.0005 |
| distancia | 0.0136 | 0.0007 |
| tiempo_programado | 0.0125 | 0.0003 |
| hora_salida | 0.0092 | 0.0001 |
| hora_llegada | 0.0080 | 0.0006 |
| aerolinea | 0.0063 | 0.0004 |
| mes | 0.0057 | 0.0006 |
| salidas_prog_origen_hora | 0.0036 | 0.0002 |
| tasa_ruta | 0.0036 | 0.0004 |
| llegadas_prog_destino_hora | 0.0032 | 0.0002 |

Figuras: `p24_curvas_pr.png`, `p24_matriz_confusion.png`, `p24_importancia.png`, `p24_calibracion.png`.
