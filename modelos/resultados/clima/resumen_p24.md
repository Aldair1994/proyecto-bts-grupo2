# Pregunta 24: retraso de llegada >= 15 min — resultados

- **Clase positiva**: retraso de llegada >= 15 min. **Universo**: vuelos operados (ni cancelados ni desviados).
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `clima`): itinerario + clima diario **observado** (NOAA) en el aeropuerto de origen y en el de destino el día de salida: lluvia, nieve, temperatura, viento, niebla y tormenta. Al predecir solo se tendría el pronóstico: es el techo de un pronóstico perfecto; más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 7.5 min.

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
| Regresión logística | 0.550 | 0.690 | 0.320 | 0.554 | 0.406 | 0.484 | 0.361 | 0.692 |
| Bosque aleatorio | 0.520 | 0.710 | 0.338 | 0.543 | 0.417 | 0.484 | 0.389 | 0.704 |
| Gradient boosting | 0.222 | 0.717 | 0.346 | 0.544 | 0.423 | 0.488 | 0.401 | 0.710 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.808 | 0.000 | 0.000 | 0.000 | 0.000 | 0.192 | 0.500 |
| Regla (línea base) | 0.188 | 0.526 | 0.237 | 0.665 | 0.350 | 0.489 | 0.256 | 0.609 |
| Regresión logística | 0.550 | 0.683 | 0.315 | 0.560 | 0.403 | 0.485 | 0.352 | 0.687 |
| Bosque aleatorio | 0.520 | 0.705 | 0.335 | 0.545 | 0.415 | 0.484 | 0.382 | 0.700 |
| Gradient boosting | 0.222 | 0.714 | 0.345 | 0.549 | 0.424 | 0.491 | 0.397 | 0.709 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.857 | 0.000 | 0.000 | 0.000 | 0.000 | 0.143 | 0.500 |
| Regla (línea base) | 0.188 | 0.493 | 0.164 | 0.622 | 0.260 | 0.400 | 0.163 | 0.561 |
| Regresión logística | 0.550 | 0.702 | 0.241 | 0.501 | 0.325 | 0.412 | 0.281 | 0.667 |
| Bosque aleatorio | 0.520 | 0.717 | 0.251 | 0.491 | 0.333 | 0.412 | 0.297 | 0.676 |
| Gradient boosting | 0.222 | 0.747 | 0.273 | 0.461 | 0.343 | 0.405 | 0.306 | 0.685 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.918 | 0.000 | 0.000 | 0.000 | 0.000 | 0.082 | 0.500 |
| Regla (línea base) | 0.188 | 0.472 | 0.089 | 0.590 | 0.155 | 0.278 | 0.091 | 0.541 |
| Regresión logística | 0.550 | 0.683 | 0.122 | 0.461 | 0.193 | 0.296 | 0.140 | 0.613 |
| Bosque aleatorio | 0.520 | 0.714 | 0.127 | 0.419 | 0.194 | 0.287 | 0.140 | 0.616 |
| Gradient boosting | 0.222 | 0.718 | 0.130 | 0.427 | 0.199 | 0.293 | 0.145 | 0.622 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 109,024 | 54,115 | 49.64 | 2.60 | 26.0 |
| 2 | 109,023 | 33,504 | 30.73 | 1.61 | 42.2 |
| 3 | 109,024 | 25,528 | 23.42 | 1.23 | 54.4 |
| 4 | 109,023 | 20,971 | 19.24 | 1.01 | 64.5 |
| 5 | 109,023 | 17,812 | 16.34 | 0.86 | 73.1 |
| 6 | 109,024 | 15,369 | 14.10 | 0.74 | 80.5 |
| 7 | 109,023 | 13,427 | 12.32 | 0.65 | 86.9 |
| 8 | 109,024 | 11,524 | 10.57 | 0.55 | 92.5 |
| 9 | 109,023 | 9,260 | 8.49 | 0.45 | 96.9 |
| 10 | 109,023 | 6,350 | 5.82 | 0.31 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,351,461 | 0.3518 | 33.6 |
| Regresión logística | C=1.0 | 2,351,461 | 0.3520 | 35.6 |
| Bosque aleatorio | árboles=150, prof=14, hoja_min=50 | 600,000 | 0.3801 | 33.5 |
| Bosque aleatorio | árboles=150, prof=20, hoja_min=50 | 600,000 | 0.3823 | 34.6 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,351,461 | 0.3974 | 71.8 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,351,461 | 0.3949 | 107.0 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 308,963 | 19.40 | 0.321 | 0.612 | 0.421 | 0.394 |
| tipo_aerolinea | Regional | 350,292 | 19.69 | 0.347 | 0.547 | 0.425 | 0.404 |
| tipo_aerolinea | Tradicional | 430,979 | 18.32 | 0.372 | 0.490 | 0.423 | 0.406 |
| franja | Madrugada | 29,880 | 10.02 | 0.283 | 0.202 | 0.236 | 0.223 |
| franja | Mañana | 424,555 | 13.42 | 0.308 | 0.300 | 0.304 | 0.276 |
| franja | Noche | 245,100 | 25.67 | 0.365 | 0.709 | 0.482 | 0.476 |
| franja | Tarde | 390,699 | 21.75 | 0.345 | 0.599 | 0.438 | 0.417 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| destino | 0.0540 | 0.0006 |
| origen | 0.0450 | 0.0010 |
| lluvia_mm_origen | 0.0369 | 0.0021 |
| lluvia_mm_destino | 0.0304 | 0.0012 |
| hora_salida | 0.0300 | 0.0009 |
| hora_llegada | 0.0187 | 0.0009 |
| aerolinea | 0.0124 | 0.0005 |
| tmax_c_origen | 0.0096 | 0.0005 |
| tasa_aerolinea_franja | 0.0094 | 0.0005 |
| tmax_c_destino | 0.0086 | 0.0005 |
| tmin_c_destino | 0.0086 | 0.0011 |
| dia_semana | 0.0074 | 0.0005 |
| tasa_ruta | 0.0066 | 0.0006 |
| mes | 0.0066 | 0.0001 |
| tormenta_origen | 0.0064 | 0.0003 |

Figuras: `p24_curvas_pr.png`, `p24_matriz_confusion.png`, `p24_importancia.png`, `p24_calibracion.png`.
