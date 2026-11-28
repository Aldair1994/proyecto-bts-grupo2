# Pregunta 25: cancelación — resultados

- **Clase positiva**: cancelación. **Universo**: todos los vuelos programados.
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `itinerario`): solo datos del itinerario; más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 3.0 min.

## Prevalencia de cada partición

| particion | filas | positivos | prevalencia_pct | descartadas_objetivo_nulo |
|---|---|---|---|---|
| entrenamiento | 2,395,815 | 38,617 | 1.61 | 0 |
| validación 2018 | 1,081,331 | 17,597 | 1.63 | 0 |
| prueba 2019 | 1,113,253 | 20,170 | 1.81 | 0 |
| 2020 ene-feb | 177,254 | 1,744 | 0.98 | 0 |
| 2020 mar-dic | 526,023 | 40,425 | 7.69 | 0 |

## Métricas en prueba 2019

Precisión = de los vuelos marcados como positivos, cuántos lo son. Recall = de los positivos reales, cuántos detecta. AUC-PR de un modelo al azar = prevalencia.

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.018 | 0.500 |
| Regla (línea base) | 0.034 | 0.926 | 0.042 | 0.143 | 0.065 | 0.097 | 0.029 | 0.613 |
| Regresión logística | 0.737 | 0.910 | 0.048 | 0.210 | 0.078 | 0.125 | 0.037 | 0.658 |
| Gradient boosting | 0.730 | 0.941 | 0.057 | 0.145 | 0.082 | 0.111 | 0.039 | 0.676 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.984 | 0.000 | 0.000 | 0.000 | 0.000 | 0.016 | 0.500 |
| Regla (línea base) | 0.034 | 0.927 | 0.042 | 0.158 | 0.066 | 0.101 | 0.028 | 0.638 |
| Regresión logística | 0.737 | 0.910 | 0.049 | 0.246 | 0.082 | 0.136 | 0.038 | 0.711 |
| Gradient boosting | 0.730 | 0.941 | 0.060 | 0.179 | 0.089 | 0.128 | 0.040 | 0.701 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.990 | 0.000 | 0.000 | 0.000 | 0.000 | 0.010 | 0.500 |
| Regla (línea base) | 0.034 | 0.722 | 0.013 | 0.374 | 0.026 | 0.058 | 0.012 | 0.566 |
| Regresión logística | 0.737 | 0.738 | 0.016 | 0.430 | 0.031 | 0.071 | 0.015 | 0.633 |
| Gradient boosting | 0.730 | 0.850 | 0.017 | 0.251 | 0.032 | 0.067 | 0.016 | 0.628 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.923 | 0.000 | 0.000 | 0.000 | 0.000 | 0.077 | 0.500 |
| Regla (línea base) | 0.034 | 0.909 | 0.109 | 0.025 | 0.041 | 0.030 | 0.086 | 0.542 |
| Regresión logística | 0.737 | 0.898 | 0.097 | 0.039 | 0.055 | 0.044 | 0.083 | 0.527 |
| Gradient boosting | 0.730 | 0.907 | 0.107 | 0.029 | 0.046 | 0.034 | 0.089 | 0.550 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 111,326 | 5,290 | 4.75 | 2.62 | 26.2 |
| 2 | 111,325 | 3,204 | 2.88 | 1.59 | 42.1 |
| 3 | 111,325 | 2,538 | 2.28 | 1.26 | 54.7 |
| 4 | 111,326 | 2,059 | 1.85 | 1.02 | 64.9 |
| 5 | 111,325 | 1,724 | 1.55 | 0.85 | 73.5 |
| 6 | 111,325 | 1,475 | 1.32 | 0.73 | 80.8 |
| 7 | 111,326 | 1,303 | 1.17 | 0.65 | 87.2 |
| 8 | 111,325 | 1,166 | 1.05 | 0.58 | 93.0 |
| 9 | 111,325 | 840 | 0.75 | 0.42 | 97.2 |
| 10 | 111,325 | 571 | 0.51 | 0.28 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,395,815 | 0.0382 | 27.3 |
| Regresión logística | C=1.0 | 2,395,815 | 0.0382 | 26.2 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,395,815 | 0.0403 | 36.1 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,395,815 | 0.0397 | 32.0 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 316,216 | 2.08 | 0.056 | 0.067 | 0.061 | 0.035 |
| tipo_aerolinea | Regional | 360,431 | 2.49 | 0.062 | 0.249 | 0.100 | 0.051 |
| tipo_aerolinea | Tradicional | 436,606 | 1.05 | 0.032 | 0.053 | 0.040 | 0.022 |
| franja | Madrugada | 30,588 | 2.15 | 0.056 | 0.090 | 0.069 | 0.039 |
| franja | Mañana | 432,261 | 1.55 | 0.048 | 0.098 | 0.064 | 0.030 |
| franja | Noche | 251,217 | 2.22 | 0.068 | 0.198 | 0.101 | 0.050 |
| franja | Tarde | 399,187 | 1.81 | 0.054 | 0.153 | 0.080 | 0.039 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| origen | 0.0180 | 0.0008 |
| destino | 0.0154 | 0.0010 |
| mes | 0.0129 | 0.0011 |
| aerolinea | 0.0067 | 0.0001 |
| hora_salida | 0.0032 | 0.0010 |
| tasa_origen_mes | 0.0028 | 0.0001 |
| tasa_ruta | 0.0021 | 0.0005 |
| dia_semana | 0.0015 | 0.0005 |
| es_feriado | 0.0011 | 0.0002 |
| tasa_aerolinea_franja | 0.0009 | 0.0001 |
| distancia | 0.0007 | 0.0002 |
| tasa_destino | 0.0002 | 0.0002 |
| estado_origen | 0.0001 | 0.0000 |
| hora_llegada | 0.0001 | 0.0001 |
| tasa_origen | 0.0000 | 0.0001 |

Figuras: `p25_curvas_pr.png`, `p25_matriz_confusion.png`, `p25_importancia.png`, `p25_calibracion.png`.
