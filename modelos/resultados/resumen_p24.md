# Pregunta 24: retraso de llegada >= 15 min — resultados

- **Clase positiva**: retraso de llegada >= 15 min. **Universo**: vuelos operados (ni cancelados ni desviados).
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `itinerario`): solo datos del itinerario; más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 5.1 min.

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
| Regresión logística | 0.490 | 0.569 | 0.254 | 0.654 | 0.366 | 0.498 | 0.281 | 0.638 |
| Bosque aleatorio | 0.467 | 0.592 | 0.263 | 0.631 | 0.371 | 0.493 | 0.296 | 0.649 |
| Gradient boosting | 0.177 | 0.589 | 0.262 | 0.635 | 0.371 | 0.494 | 0.298 | 0.649 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.808 | 0.000 | 0.000 | 0.000 | 0.000 | 0.192 | 0.500 |
| Regla (línea base) | 0.188 | 0.526 | 0.237 | 0.665 | 0.350 | 0.489 | 0.256 | 0.609 |
| Regresión logística | 0.490 | 0.563 | 0.253 | 0.657 | 0.366 | 0.498 | 0.282 | 0.636 |
| Bosque aleatorio | 0.467 | 0.588 | 0.261 | 0.631 | 0.370 | 0.492 | 0.296 | 0.646 |
| Gradient boosting | 0.177 | 0.585 | 0.261 | 0.636 | 0.370 | 0.494 | 0.296 | 0.646 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.857 | 0.000 | 0.000 | 0.000 | 0.000 | 0.143 | 0.500 |
| Regla (línea base) | 0.188 | 0.493 | 0.164 | 0.622 | 0.260 | 0.400 | 0.163 | 0.561 |
| Regresión logística | 0.490 | 0.506 | 0.173 | 0.643 | 0.272 | 0.416 | 0.189 | 0.590 |
| Bosque aleatorio | 0.467 | 0.520 | 0.172 | 0.616 | 0.269 | 0.406 | 0.182 | 0.585 |
| Gradient boosting | 0.177 | 0.512 | 0.172 | 0.633 | 0.271 | 0.413 | 0.183 | 0.588 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.918 | 0.000 | 0.000 | 0.000 | 0.000 | 0.082 | 0.500 |
| Regla (línea base) | 0.188 | 0.472 | 0.089 | 0.590 | 0.155 | 0.278 | 0.091 | 0.541 |
| Regresión logística | 0.490 | 0.528 | 0.096 | 0.560 | 0.163 | 0.284 | 0.101 | 0.560 |
| Bosque aleatorio | 0.467 | 0.571 | 0.096 | 0.499 | 0.160 | 0.271 | 0.096 | 0.557 |
| Gradient boosting | 0.177 | 0.559 | 0.096 | 0.517 | 0.162 | 0.275 | 0.098 | 0.559 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 109,024 | 39,308 | 36.05 | 1.89 | 18.9 |
| 2 | 109,023 | 30,636 | 28.10 | 1.47 | 33.6 |
| 3 | 109,024 | 26,096 | 23.94 | 1.26 | 46.2 |
| 4 | 109,023 | 22,916 | 21.02 | 1.10 | 57.2 |
| 5 | 109,023 | 20,450 | 18.76 | 0.98 | 67.1 |
| 6 | 109,024 | 17,893 | 16.41 | 0.86 | 75.7 |
| 7 | 109,023 | 16,258 | 14.91 | 0.78 | 83.5 |
| 8 | 109,024 | 14,201 | 13.03 | 0.68 | 90.3 |
| 9 | 109,023 | 12,081 | 11.08 | 0.58 | 96.1 |
| 10 | 109,023 | 8,021 | 7.36 | 0.39 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,351,461 | 0.2817 | 24.2 |
| Regresión logística | C=1.0 | 2,351,461 | 0.2818 | 25.3 |
| Bosque aleatorio | árboles=150, prof=14, hoja_min=50 | 600,000 | 0.2952 | 25.3 |
| Bosque aleatorio | árboles=150, prof=20, hoja_min=50 | 600,000 | 0.2960 | 31.3 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,351,461 | 0.2964 | 46.8 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,351,461 | 0.2932 | 62.2 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 308,963 | 19.40 | 0.262 | 0.726 | 0.385 | 0.312 |
| tipo_aerolinea | Regional | 350,292 | 19.69 | 0.252 | 0.637 | 0.361 | 0.289 |
| tipo_aerolinea | Tradicional | 430,979 | 18.32 | 0.273 | 0.563 | 0.368 | 0.298 |
| franja | Madrugada | 29,880 | 10.02 | 0.228 | 0.179 | 0.201 | 0.169 |
| franja | Mañana | 424,555 | 13.42 | 0.212 | 0.277 | 0.240 | 0.196 |
| franja | Noche | 245,100 | 25.67 | 0.290 | 0.843 | 0.431 | 0.351 |
| franja | Tarde | 390,699 | 21.75 | 0.257 | 0.737 | 0.381 | 0.302 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| destino | 0.0419 | 0.0006 |
| origen | 0.0405 | 0.0005 |
| hora_salida | 0.0251 | 0.0003 |
| mes | 0.0233 | 0.0018 |
| aerolinea | 0.0171 | 0.0005 |
| tasa_origen_mes | 0.0124 | 0.0002 |
| hora_llegada | 0.0118 | 0.0011 |
| tasa_aerolinea_franja | 0.0117 | 0.0010 |
| dia_semana | 0.0099 | 0.0004 |
| tiempo_programado | 0.0078 | 0.0006 |
| tasa_ruta | 0.0064 | 0.0003 |
| distancia | 0.0053 | 0.0002 |
| tasa_destino | 0.0016 | 0.0008 |
| tasa_origen | 0.0015 | 0.0007 |
| es_feriado | 0.0013 | 0.0003 |

Figuras: `p24_curvas_pr.png`, `p24_matriz_confusion.png`, `p24_importancia.png`, `p24_calibracion.png`.
