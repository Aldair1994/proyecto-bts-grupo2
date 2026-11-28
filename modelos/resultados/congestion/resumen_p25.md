# Pregunta 25: cancelación — resultados

- **Clase positiva**: cancelación. **Universo**: todos los vuelos programados.
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `congestion`): itinerario + congestión programada del aeropuerto (salidas y llegadas programadas en la misma hora); más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 3.4 min.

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
| Regresión logística | 0.760 | 0.923 | 0.051 | 0.183 | 0.080 | 0.121 | 0.037 | 0.659 |
| Gradient boosting | 0.741 | 0.947 | 0.059 | 0.130 | 0.081 | 0.105 | 0.039 | 0.676 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.984 | 0.000 | 0.000 | 0.000 | 0.000 | 0.016 | 0.500 |
| Regla (línea base) | 0.034 | 0.927 | 0.042 | 0.158 | 0.066 | 0.101 | 0.028 | 0.638 |
| Regresión logística | 0.760 | 0.923 | 0.051 | 0.211 | 0.082 | 0.129 | 0.038 | 0.712 |
| Gradient boosting | 0.741 | 0.947 | 0.061 | 0.159 | 0.088 | 0.120 | 0.040 | 0.700 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.990 | 0.000 | 0.000 | 0.000 | 0.000 | 0.010 | 0.500 |
| Regla (línea base) | 0.034 | 0.722 | 0.013 | 0.374 | 0.026 | 0.058 | 0.012 | 0.566 |
| Regresión logística | 0.760 | 0.775 | 0.017 | 0.376 | 0.032 | 0.071 | 0.015 | 0.632 |
| Gradient boosting | 0.741 | 0.868 | 0.018 | 0.230 | 0.033 | 0.068 | 0.016 | 0.626 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.923 | 0.000 | 0.000 | 0.000 | 0.000 | 0.077 | 0.500 |
| Regla (línea base) | 0.034 | 0.909 | 0.109 | 0.025 | 0.041 | 0.030 | 0.086 | 0.542 |
| Regresión logística | 0.760 | 0.905 | 0.100 | 0.029 | 0.045 | 0.034 | 0.082 | 0.526 |
| Gradient boosting | 0.741 | 0.909 | 0.110 | 0.025 | 0.041 | 0.029 | 0.090 | 0.553 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 111,326 | 5,245 | 4.71 | 2.60 | 26.0 |
| 2 | 111,325 | 3,191 | 2.87 | 1.58 | 41.8 |
| 3 | 111,325 | 2,597 | 2.33 | 1.29 | 54.7 |
| 4 | 111,326 | 1,984 | 1.78 | 0.98 | 64.5 |
| 5 | 111,325 | 1,800 | 1.62 | 0.89 | 73.5 |
| 6 | 111,325 | 1,480 | 1.33 | 0.73 | 80.8 |
| 7 | 111,326 | 1,320 | 1.19 | 0.65 | 87.3 |
| 8 | 111,325 | 1,153 | 1.04 | 0.57 | 93.1 |
| 9 | 111,325 | 852 | 0.77 | 0.42 | 97.3 |
| 10 | 111,325 | 548 | 0.49 | 0.27 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,395,815 | 0.0382 | 27.6 |
| Regresión logística | C=1.0 | 2,395,815 | 0.0382 | 27.0 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,395,815 | 0.0404 | 44.6 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,395,815 | 0.0400 | 34.7 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 316,216 | 2.08 | 0.056 | 0.056 | 0.056 | 0.034 |
| tipo_aerolinea | Regional | 360,431 | 2.49 | 0.064 | 0.225 | 0.100 | 0.051 |
| tipo_aerolinea | Tradicional | 436,606 | 1.05 | 0.035 | 0.048 | 0.040 | 0.023 |
| franja | Madrugada | 30,588 | 2.15 | 0.065 | 0.099 | 0.078 | 0.041 |
| franja | Mañana | 432,261 | 1.55 | 0.050 | 0.086 | 0.063 | 0.030 |
| franja | Noche | 251,217 | 2.22 | 0.070 | 0.173 | 0.100 | 0.051 |
| franja | Tarde | 399,187 | 1.81 | 0.056 | 0.139 | 0.080 | 0.039 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| origen | 0.0177 | 0.0008 |
| destino | 0.0152 | 0.0011 |
| mes | 0.0131 | 0.0010 |
| aerolinea | 0.0070 | 0.0004 |
| hora_salida | 0.0034 | 0.0010 |
| tasa_origen_mes | 0.0031 | 0.0003 |
| tasa_ruta | 0.0015 | 0.0013 |
| dia_semana | 0.0015 | 0.0005 |
| es_feriado | 0.0010 | 0.0001 |
| tasa_aerolinea_franja | 0.0008 | 0.0002 |
| distancia | 0.0007 | 0.0002 |
| tasa_origen | 0.0004 | 0.0001 |
| tasa_destino | 0.0002 | 0.0001 |
| hora_llegada | 0.0001 | 0.0001 |
| estado_origen | 0.0000 | 0.0001 |

Figuras: `p25_curvas_pr.png`, `p25_matriz_confusion.png`, `p25_importancia.png`, `p25_calibracion.png`.
