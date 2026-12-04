# Capa de consumo para el dashboard (esquema `mart`)

Vistas materializadas que resumen los 67 millones de vuelos de `dw.fact_flights` en unas pocas miles de filas. Se crean con `sql/build/30_marts.sql` (paso `marts` del pipeline) y se recrean cada vez que se recarga la tabla de hechos.

**En Power BI conviene IMPORTAR estas vistas** en lugar de usar DirectQuery sobre `fact_flights`: pesan poco y el dashboard responde al instante.

## Vistas

| Vista | Grano (una fila por…) | Preguntas que responde |
|---|---|---|
| `mart.puntualidad_mensual_aerolinea` | mes × aerolínea | Ranking de aerolíneas, tipo (tradicional / bajo costo / regional), evolución anual, causas de retraso y de cancelación, COVID |
| `mart.aeropuerto_mensual` | mes × aeropuerto × rol (`Origen` / `Destino`) | Aeropuertos con más retrasos, congestión (taxi), mapa por estado |
| `mart.patron_dia_hora` | mes × día de la semana × hora programada | Mejor día y hora para volar, retraso acumulado en el día |
| `mart.serie_diaria` | día | Feriados, caída y recuperación por COVID, días críticos (cruzar con `docs/eventos_externos.csv`) |
| `mart.rutas_anual` | año × ruta (origen → destino) | Rutas más transitadas y su puntualidad, distancia vs. retraso |
| `mart.histograma_retraso_llegada` | año × aerolínea × minuto de retraso de llegada | Histograma minuto a minuto (R4) y mediana del retraso típico (KPI-2) |
| `mart.histograma_duracion_diferencia` | año × aerolínea × minuto de (duración real − programada) | Mediana de la diferencia entre duración real y programada (KPI-6) |
| `mart.aerolinea_aeropuerto_anual` | año × aerolínea × aeropuerto × rol | Filtrar aerolínea y aeropuerto a la vez (R12) |

## Reglas

- **Programado** = todos los vuelos. **Operado** = ni cancelado ni desviado (mismas convenciones que `docs/analisis/01_preguntas_kpis.md`).
- Las vistas guardan **conteos y sumas**, nunca porcentajes ni promedios. Así se pueden filtrar y agregar por cualquier combinación sin error.
- Los porcentajes y promedios se calculan en el dashboard **dividiendo sumas**. **Nunca promediar una columna de porcentaje.**
- `periodo_covid` = mes desde marzo de 2020.
- En `aeropuerto_mensual`, `vuelos_retrasados_15` es la **salida** retrasada en el rol `Origen` y la **llegada** retrasada en el rol `Destino`. Filtrar siempre por `rol`.

## Medidas DAX sugeridas

Sobre `mart.puntualidad_mensual_aerolinea` (cambiar el nombre de la tabla para las otras vistas):

```dax
% A tiempo (sobre operados) =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[vuelos_a_tiempo] ),
         SUM ( puntualidad_mensual_aerolinea[vuelos_operados] ) )

% A tiempo (sobre programados, criterio BTS) =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[vuelos_a_tiempo] ),
         SUM ( puntualidad_mensual_aerolinea[vuelos_programados] ) )

% Cancelados (sobre programados) =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[vuelos_cancelados] ),
         SUM ( puntualidad_mensual_aerolinea[vuelos_programados] ) )

Retraso promedio de llegada (min) =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[suma_retraso_llegada_min] ),
         SUM ( puntualidad_mensual_aerolinea[n_retraso_llegada] ) )

Minutos de retraso por causa (total) =
SUM ( puntualidad_mensual_aerolinea[min_causa_aerolinea] )
  + SUM ( puntualidad_mensual_aerolinea[min_causa_clima] )
  + SUM ( puntualidad_mensual_aerolinea[min_causa_nas] )
  + SUM ( puntualidad_mensual_aerolinea[min_causa_seguridad] )
  + SUM ( puntualidad_mensual_aerolinea[min_causa_avion_tardio] )

% Minutos por clima =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[min_causa_clima] ), [Minutos de retraso por causa (total)] )

Taxi-out promedio (min) =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[suma_taxi_out_min] ),
         SUM ( puntualidad_mensual_aerolinea[n_taxi_out] ) )

Colchón de horario (min) =
DIVIDE ( SUM ( puntualidad_mensual_aerolinea[suma_tiempo_programado_min] )
           - SUM ( puntualidad_mensual_aerolinea[suma_tiempo_real_min] ),
         SUM ( puntualidad_mensual_aerolinea[n_tiempo_real] ) )
```

`Colchón de horario` positivo significa que los vuelos duran menos de lo programado (pregunta 19, *schedule padding*).

### Medianas desde los histogramas

Las dos vistas de histograma guardan cuántos vuelos hubo en cada minuto. La mediana es el primer minuto donde el acumulado llega a la mitad de los vuelos, y respeta cualquier filtro del reporte. Ejemplo para KPI-2 (para KPI-6 se cambia la tabla por `histograma_duracion_diferencia`):

```dax
Mediana retraso llegada (min) =
VAR _tabla = histograma_retraso_llegada
VAR _total = SUM ( _tabla[vuelos] )
VAR _minutos =
    SUMMARIZE ( ALLSELECTED ( _tabla[minuto] ), _tabla[minuto] )
VAR _acum =
    ADDCOLUMNS ( _minutos, "@acum",
        CALCULATE ( SUM ( histograma_retraso_llegada[vuelos] ),
                    FILTER ( ALLSELECTED ( histograma_retraso_llegada[minuto] ),
                             histograma_retraso_llegada[minuto] <= EARLIER ( histograma_retraso_llegada[minuto] ) ) ) )
RETURN
    MINX ( FILTER ( _acum, [@acum] >= _total / 2 ), histograma_retraso_llegada[minuto] )
```

El histograma agrupa los extremos: `-60` significa "60 min o más de adelanto" y `300` (o `180` en la diferencia de duración) significa ese valor o más. Si la mediana cae en un extremo, hay que revisar con `sql/analisis/`. Esta medida es la propuesta; hay que probarla contra `07_programado_vs_real.sql` antes de usarla.

## Lo que estas vistas NO tienen

- **Medianas y percentiles en las otras vistas:** no se pueden reconstruir a partir de sumas. Para el retraso de llegada y la diferencia de duración usar los histogramas; para lo demás, las consultas de `sql/analisis/` contra `dw.fact_flights`.
- **Detalle por vuelo individual** y **por mes dentro de aerolínea × aeropuerto** (el cruce es anual): usar `dw.fact_flights` (en DirectQuery o con SQL).
