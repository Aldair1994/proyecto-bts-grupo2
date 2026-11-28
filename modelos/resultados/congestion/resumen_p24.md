# Pregunta 24: retraso de llegada >= 15 min — resultados

- **Clase positiva**: retraso de llegada >= 15 min. **Universo**: vuelos operados (ni cancelados ni desviados).
- **Partición** (opción B de `docs/analisis/03_plan_modelos.md` §5): entrenamiento 2010-2017 (muestra 5 %), validación 2018, prueba 2019 y 2020 como prueba de robustez (muestra 15 %).
- **Variables** (variante `congestion`): itinerario + congestión programada del aeropuerto (salidas y llegadas programadas en la misma hora); más tasas históricas calculadas solo con entrenamiento (fuera de pliegue por año en las filas de entrenamiento). Ninguna variable del propio vuelo posterior a su salida (§4).
- Hiperparámetros y umbral (máximo F1) elegidos en **validación**; la prueba se evaluó una sola vez.
- **Mejor modelo en validación (AUC-PR)**: Gradient boosting.
- Tiempo total: 5.3 min.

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
| Regresión logística | 0.497 | 0.570 | 0.255 | 0.655 | 0.367 | 0.499 | 0.283 | 0.641 |
| Bosque aleatorio | 0.467 | 0.591 | 0.263 | 0.634 | 0.371 | 0.494 | 0.297 | 0.649 |
| Gradient boosting | 0.184 | 0.594 | 0.263 | 0.628 | 0.371 | 0.492 | 0.300 | 0.650 |

## Métricas en validación 2018 (selección)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.808 | 0.000 | 0.000 | 0.000 | 0.000 | 0.192 | 0.500 |
| Regla (línea base) | 0.188 | 0.526 | 0.237 | 0.665 | 0.350 | 0.489 | 0.256 | 0.609 |
| Regresión logística | 0.497 | 0.565 | 0.254 | 0.657 | 0.367 | 0.499 | 0.283 | 0.638 |
| Bosque aleatorio | 0.467 | 0.586 | 0.261 | 0.634 | 0.370 | 0.493 | 0.296 | 0.646 |
| Gradient boosting | 0.184 | 0.590 | 0.262 | 0.628 | 0.370 | 0.491 | 0.297 | 0.647 |

## Robustez: 2020 ene-feb (antes de COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.857 | 0.000 | 0.000 | 0.000 | 0.000 | 0.143 | 0.500 |
| Regla (línea base) | 0.188 | 0.493 | 0.164 | 0.622 | 0.260 | 0.400 | 0.163 | 0.561 |
| Regresión logística | 0.497 | 0.509 | 0.173 | 0.642 | 0.273 | 0.417 | 0.191 | 0.592 |
| Bosque aleatorio | 0.467 | 0.518 | 0.172 | 0.621 | 0.270 | 0.408 | 0.182 | 0.585 |
| Gradient boosting | 0.184 | 0.518 | 0.174 | 0.632 | 0.273 | 0.414 | 0.185 | 0.591 |

## Robustez: 2020 mar-dic (con COVID)

| modelo | umbral | accuracy | precision | recall | f1 | f2 | auc_pr | auc_roc |
|---|---|---|---|---|---|---|---|---|
| Clase mayoritaria | inf | 0.918 | 0.000 | 0.000 | 0.000 | 0.000 | 0.082 | 0.500 |
| Regla (línea base) | 0.188 | 0.472 | 0.089 | 0.590 | 0.155 | 0.278 | 0.091 | 0.541 |
| Regresión logística | 0.497 | 0.564 | 0.100 | 0.537 | 0.169 | 0.287 | 0.106 | 0.574 |
| Bosque aleatorio | 0.467 | 0.582 | 0.097 | 0.490 | 0.162 | 0.270 | 0.098 | 0.561 |
| Gradient boosting | 0.184 | 0.594 | 0.099 | 0.485 | 0.164 | 0.272 | 0.101 | 0.568 |

## Riesgo por decil de Gradient boosting (prueba 2019)

Vuelos ordenados por el puntaje del modelo y partidos en 10 grupos iguales (decil 1 = mayor riesgo). No depende de ningún umbral.

| decil | filas | positivos | tasa_pct | veces_el_promedio | pct_positivos_acumulado |
|---|---|---|---|---|---|
| 1 | 109,024 | 39,719 | 36.43 | 1.91 | 19.1 |
| 2 | 109,023 | 30,620 | 28.09 | 1.47 | 33.8 |
| 3 | 109,024 | 26,119 | 23.96 | 1.26 | 46.4 |
| 4 | 109,023 | 22,612 | 20.74 | 1.09 | 57.3 |
| 5 | 109,023 | 20,362 | 18.68 | 0.98 | 67.1 |
| 6 | 109,024 | 18,171 | 16.67 | 0.87 | 75.8 |
| 7 | 109,023 | 16,169 | 14.83 | 0.78 | 83.6 |
| 8 | 109,024 | 14,198 | 13.02 | 0.68 | 90.4 |
| 9 | 109,023 | 12,019 | 11.02 | 0.58 | 96.2 |
| 10 | 109,023 | 7,871 | 7.22 | 0.38 | 100.0 |

## Búsqueda de hiperparámetros (validación)

| modelo | configuracion | filas_entrenamiento | auc_pr_validacion | segundos |
|---|---|---|---|---|
| Regresión logística | C=0.1 | 2,351,461 | 0.2827 | 27.2 |
| Regresión logística | C=1.0 | 2,351,461 | 0.2820 | 25.1 |
| Bosque aleatorio | árboles=150, prof=14, hoja_min=50 | 600,000 | 0.2959 | 24.9 |
| Bosque aleatorio | árboles=150, prof=20, hoja_min=50 | 600,000 | 0.2964 | 27.3 |
| Gradient boosting | hojas=31, tasa=0.1 | 2,351,461 | 0.2975 | 56.8 |
| Gradient boosting | hojas=127, tasa=0.1 | 2,351,461 | 0.2941 | 71.3 |

## Gradient boosting por subgrupo (prueba 2019)

| variable | valor | filas | prevalencia_pct | precision | recall | f1 | auc_pr |
|---|---|---|---|---|---|---|---|
| tipo_aerolinea | Bajo costo | 308,963 | 19.40 | 0.264 | 0.714 | 0.386 | 0.315 |
| tipo_aerolinea | Regional | 350,292 | 19.69 | 0.251 | 0.635 | 0.360 | 0.291 |
| tipo_aerolinea | Tradicional | 430,979 | 18.32 | 0.276 | 0.556 | 0.369 | 0.300 |
| franja | Madrugada | 29,880 | 10.02 | 0.228 | 0.168 | 0.194 | 0.165 |
| franja | Mañana | 424,555 | 13.42 | 0.211 | 0.274 | 0.238 | 0.196 |
| franja | Noche | 245,100 | 25.67 | 0.291 | 0.840 | 0.432 | 0.354 |
| franja | Tarde | 390,699 | 21.75 | 0.259 | 0.724 | 0.381 | 0.305 |

## Importancia de variables de Gradient boosting (permutación, validación)

| variable | caida_auc_pr | desv |
|---|---|---|
| destino | 0.0411 | 0.0002 |
| origen | 0.0365 | 0.0008 |
| hora_salida | 0.0253 | 0.0001 |
| mes | 0.0205 | 0.0018 |
| aerolinea | 0.0174 | 0.0002 |
| hora_llegada | 0.0117 | 0.0008 |
| tasa_aerolinea_franja | 0.0117 | 0.0010 |
| tasa_origen_mes | 0.0115 | 0.0005 |
| dia_semana | 0.0082 | 0.0005 |
| tiempo_programado | 0.0081 | 0.0001 |
| tasa_ruta | 0.0064 | 0.0008 |
| llegadas_prog_destino_hora | 0.0043 | 0.0010 |
| distancia | 0.0038 | 0.0004 |
| salidas_prog_origen_hora | 0.0025 | 0.0003 |
| tasa_destino | 0.0017 | 0.0006 |

Figuras: `p24_curvas_pr.png`, `p24_matriz_confusion.png`, `p24_importancia.png`, `p24_calibracion.png`.
