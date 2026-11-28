# Correlaciones entre variables (informe 2.11)

- **Universo**: 3,125,831 vuelos operados con retraso de llegada informado, muestra del 5 % de cada año, 2010-01 a 2020-02 (sin COVID). Las variables con * se conocen al despegar o después: **prohibidas en los modelos**.
- Retraso de salida vs. retraso de llegada: Pearson **0.95**. Usarlo en el modelo sería predecir el retraso con el propio retraso (fuga de información); por eso se excluye.

## Correlación con el objetivo de la pregunta 24 (retraso de llegada >= 15 min)

| Variable | Pearson | Spearman | ¿Permitida en el modelo? |
|---|---:|---:|---|
| Retraso de salida (min) * | 0.569 | 0.571 | no (fuga) |
| Taxi de salida (min) * | 0.260 | 0.161 | no (fuga) |
| Hora de salida programada | 0.138 | 0.141 | sí |
| Hora de llegada programada | 0.125 | 0.135 | sí |
| Taxi de llegada (min) * | 0.105 | 0.050 | no (fuga) |
| Duración programada (min) | 0.013 | 0.015 | sí |
| Distancia (millas) | 0.012 | 0.015 | sí |
| Mes | -0.010 | -0.011 | sí |
| Día de la semana | -0.008 | -0.008 | sí |

## Pearson

| | Retraso de llegada (min) | Retraso de salida (min) * | Taxi de salida (min) * | Taxi de llegada (min) * | Distancia (millas) | Duración programada (min) | Hora de salida programada | Hora de llegada programada | Mes | Día de la semana |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Retraso de llegada (min) | 1.00 | 0.95 | 0.23 | 0.10 | -0.02 | -0.02 | 0.10 | 0.09 | -0.01 | -0.01 |
| Retraso de salida (min) * | 0.95 | 1.00 | 0.06 | 0.01 | 0.02 | 0.02 | 0.11 | 0.10 | -0.01 | -0.00 |
| Taxi de salida (min) * | 0.23 | 0.06 | 1.00 | 0.03 | 0.07 | 0.12 | 0.01 | 0.03 | -0.01 | -0.02 |
| Taxi de llegada (min) * | 0.10 | 0.01 | 0.03 | 1.00 | 0.08 | 0.11 | -0.04 | -0.01 | 0.01 | 0.00 |
| Distancia (millas) | -0.02 | 0.02 | 0.07 | 0.08 | 1.00 | 0.98 | -0.01 | 0.03 | 0.00 | 0.02 |
| Duración programada (min) | -0.02 | 0.02 | 0.12 | 0.11 | 0.98 | 1.00 | -0.02 | 0.03 | -0.00 | 0.01 |
| Hora de salida programada | 0.10 | 0.11 | 0.01 | -0.04 | -0.01 | -0.02 | 1.00 | 0.72 | -0.00 | 0.01 |
| Hora de llegada programada | 0.09 | 0.10 | 0.03 | -0.01 | 0.03 | 0.03 | 0.72 | 1.00 | -0.01 | 0.01 |
| Mes | -0.01 | -0.01 | -0.01 | 0.01 | 0.00 | -0.00 | -0.00 | -0.01 | 1.00 | 0.00 |
| Día de la semana | -0.01 | -0.00 | -0.02 | 0.00 | 0.02 | 0.01 | 0.01 | 0.01 | 0.00 | 1.00 |

## Spearman

| | Retraso de llegada (min) | Retraso de salida (min) * | Taxi de salida (min) * | Taxi de llegada (min) * | Distancia (millas) | Duración programada (min) | Hora de salida programada | Hora de llegada programada | Mes | Día de la semana |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Retraso de llegada (min) | 1.00 | 0.65 | 0.24 | 0.09 | -0.05 | -0.07 | 0.13 | 0.12 | -0.00 | -0.01 |
| Retraso de salida (min) * | 0.65 | 1.00 | 0.00 | -0.06 | 0.08 | 0.06 | 0.17 | 0.17 | -0.00 | 0.00 |
| Taxi de salida (min) * | 0.24 | 0.00 | 1.00 | 0.06 | 0.09 | 0.16 | -0.00 | 0.02 | -0.00 | -0.02 |
| Taxi de llegada (min) * | 0.09 | -0.06 | 0.06 | 1.00 | 0.12 | 0.17 | -0.07 | -0.03 | 0.01 | 0.00 |
| Distancia (millas) | -0.05 | 0.08 | 0.09 | 0.12 | 1.00 | 0.98 | -0.03 | 0.07 | 0.00 | 0.02 |
| Duración programada (min) | -0.07 | 0.06 | 0.16 | 0.17 | 0.98 | 1.00 | -0.04 | 0.06 | -0.00 | 0.01 |
| Hora de salida programada | 0.13 | 0.17 | -0.00 | -0.07 | -0.03 | -0.04 | 1.00 | 0.81 | -0.00 | 0.01 |
| Hora de llegada programada | 0.12 | 0.17 | 0.02 | -0.03 | 0.07 | 0.06 | 0.81 | 1.00 | -0.01 | 0.01 |
| Mes | -0.00 | -0.00 | -0.00 | 0.01 | 0.00 | -0.00 | -0.00 | -0.01 | 1.00 | 0.00 |
| Día de la semana | -0.01 | 0.00 | -0.02 | 0.00 | 0.02 | 0.01 | 0.01 | 0.01 | 0.00 | 1.00 |

Figura: `correlaciones.png`. Nota: mes, día y hora son cíclicos; una correlación lineal baja no descarta un efecto (ver los patrones por hora y mes en `docs/analisis/04_hallazgos.md` 5.2).
