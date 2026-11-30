# Pregunta 25: cancelación — resultados

- **Clase positiva**: cancelación. **Universo**: todos los vuelos programados.
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `clima`): itinerario + clima diario **observado** (NOAA) en el aeropuerto de origen y en el de destino el día de salida: lluvia, nieve, temperatura, viento, niebla y tormenta. Al predecir solo se tendría el pronóstico: es el techo de un pronóstico perfecto; más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 4.0 min.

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
| Regresión logística | 0.920 | 0.975 | 0.211 | 0.148 | 0.174 | 0.157 | 0.113 | 0.770 |
| Gradient boosting | 0.883 | 0.977 | 0.270 | 0.160 | 0.201 | 0.175 | 0.145 | 0.784 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.984 | 0.000 | 0.000 | 0.000 | 0.000 | 0.016 | 0.500 |
| Regla (línea base) | 0.034 | 0.927 | 0.042 | 0.158 | 0.066 | 0.101 | 0.028 | 0.638 |
| Regresión logística | 0.920 | 0.978 | 0.275 | 0.226 | 0.248 | 0.235 | 0.190 | 0.816 |
| Gradient boosting | 0.883 | 0.981 | 0.365 | 0.262 | 0.305 | 0.277 | 0.248 | 0.820 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.990 | 0.000 | 0.000 | 0.000 | 0.000 | 0.010 | 0.500 |
| Regla (línea base) | 0.034 | 0.722 | 0.013 | 0.374 | 0.026 | 0.058 | 0.012 | 0.566 |
| Regresión logística | 0.920 | 0.976 | 0.117 | 0.218 | 0.153 | 0.186 | 0.076 | 0.782 |
| Gradient boosting | 0.883 | 0.984 | 0.189 | 0.187 | 0.188 | 0.187 | 0.122 | 0.819 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.923 | 0.000 | 0.000 | 0.000 | 0.000 | 0.077 | 0.500 |
| Regla (línea base) | 0.034 | 0.909 | 0.109 | 0.025 | 0.041 | 0.030 | 0.086 | 0.542 |
| Regresión logística | 0.920 | 0.920 | 0.202 | 0.015 | 0.027 | 0.018 | 0.086 | 0.517 |
| Gradient boosting | 0.883 | 0.921 | 0.227 | 0.013 | 0.024 | 0.015 | 0.092 | 0.541 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 111,326 | 9,788 | 8.79 | 4.85 | 48.5 |
| 2 | 111,325 | 2,734 | 2.46 | 1.36 | 62.1 |
| 3 | 111,325 | 1,829 | 1.64 | 0.91 | 71.2 |
| 4 | 111,326 | 1,412 | 1.27 | 0.70 | 78.2 |
| 5 | 111,325 | 1,113 | 1.00 | 0.55 | 83.7 |
| 6 | 111,325 | 933 | 0.84 | 0.46 | 88.3 |
| 7 | 111,326 | 818 | 0.73 | 0.41 | 92.4 |
| 8 | 111,325 | 672 | 0.60 | 0.33 | 95.7 |
| 9 | 111,325 | 545 | 0.49 | 0.27 | 98.4 |
| 10 | 111,325 | 326 | 0.29 | 0.16 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,395,815 | 0.1902 | 39.1 |
| Regresión logística | C=1.0 | 2,395,815 | 0.1903 | 41.8 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,395,815 | 0.2471 | 38.2 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,395,815 | 0.2477 | 36.3 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 316,216 | 2.08 | 0.276 | 0.077 | 0.121 | 0.106 |
| tipo_aerolinea | Regional | 360,431 | 2.49 | 0.299 | 0.244 | 0.269 | 0.205 |
| tipo_aerolinea | Tradicional | 436,606 | 1.05 | 0.192 | 0.116 | 0.145 | 0.096 |
| franja | Madrugada | 30,588 | 2.15 | 0.239 | 0.096 | 0.137 | 0.105 |
| franja | Mañana | 432,261 | 1.55 | 0.232 | 0.112 | 0.151 | 0.102 |
| franja | Noche | 251,217 | 2.22 | 0.301 | 0.205 | 0.244 | 0.191 |
| franja | Tarde | 399,187 | 1.81 | 0.274 | 0.177 | 0.215 | 0.157 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| destino | 0.0811 | 0.0030 |
| lluvia_mm_destino | 0.0694 | 0.0051 |
| origen | 0.0688 | 0.0039 |
| lluvia_mm_origen | 0.0594 | 0.0004 |
| nieve_mm_destino | 0.0370 | 0.0003 |
| nieve_mm_origen | 0.0298 | 0.0002 |
| aerolinea | 0.0196 | 0.0021 |
| hora_salida | 0.0177 | 0.0044 |
| viento_medio_ms_destino | 0.0161 | 0.0011 |
| tmax_c_destino | 0.0107 | 0.0027 |
| viento_medio_ms_origen | 0.0089 | 0.0013 |
| tmin_c_origen | 0.0075 | 0.0015 |
| viento_max_ms_destino | 0.0070 | 0.0009 |
| tasa_ruta | 0.0069 | 0.0022 |
| mes | 0.0067 | 0.0005 |

Figuras: `p25_curvas_pr.png`, `p25_matriz_confusion.png`, `p25_importancia.png`, `p25_calibracion.png`.
