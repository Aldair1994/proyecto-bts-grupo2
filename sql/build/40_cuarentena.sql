-- =====================================================================
-- 40_cuarentena.sql
-- Cuarentena de calidad: copia en raw.cuarentena la clave de cada vuelo que falla
-- una regla de calidad (R01 a R13, calidad/diccionario.py), con la regla y un detalle.
-- etl/p7_cuarentena.py lo ejecuta año por año con el parámetro %(anio)s. Primero vacía
-- el año en la cuarentena, así que se puede volver a correr sin duplicar.
--
-- NO borra ni modifica raw.flights: los vuelos siguen en la base, en dw.fact_flights
-- y en el mart. La cuarentena sirve para medir y revisar, no cambia ningún resultado.
--
-- Reglas que se aplican aquí (una fila por vuelo y regla; un vuelo puede fallar varias):
--   R01 duplicados de la clave natural: una fila por cada copia extra (esperado 4)
--   R02 origen o destino vacío (fecha, aerolínea y banderas ya son NOT NULL en raw)
--   R04 horas fuera de rango (0000-2400, minutos 00-59)
--   R05 distancia no positiva
--   R06 cancelado sin código de cancelación
--   R07 vuelo normal sin retraso de salida o de llegada (esperado 969)
--   R08 arr_del15 incoherente con arr_delay (esperado 352)
--   R09 causas que no suman el retraso de llegada, tolerancia 1 min (esperado 2)
--   R10 aerolínea o aeropuerto sin descripción en ref
-- Reglas que no van a cuarentena:
--   R03 banderas 0/1: el tipo boolean de raw.flights ya lo garantiza en la carga
--   R06 cancelados con hora de salida (39,234): son reales, se conservan
--   R11 retrasos atípicos (635): se marcan, no se apartan
--   R12 meses completos: se concilia por mes en sql/quality/checks.sql (parte 1)
--   R13 caída de 2020: es real (pandemia), no es error
-- =====================================================================

CREATE TABLE IF NOT EXISTS raw.cuarentena (
    regla              varchar(3)  NOT NULL,
    flight_date        date        NOT NULL,
    reporting_airline  varchar(3)  NOT NULL,
    flight_number      integer,
    origin             varchar(5),
    dest               varchar(5),
    crs_dep_time       smallint,
    detalle            text,
    registrado_en      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS cuarentena_regla_idx ON raw.cuarentena (regla);
CREATE INDEX IF NOT EXISTS cuarentena_fecha_idx ON raw.cuarentena (flight_date);

DELETE FROM raw.cuarentena
WHERE flight_date >= make_date(%(anio)s, 1, 1)
  AND flight_date <  make_date(%(anio)s + 1, 1, 1);

-- R01: se agrupa por la clave natural; un grupo con n filas deja n-1 filas en cuarentena
INSERT INTO raw.cuarentena (regla, flight_date, reporting_airline, flight_number, origin, dest, crs_dep_time, detalle)
SELECT 'R01', d.flight_date, d.reporting_airline, d.flight_number, d.origin, d.dest, d.crs_dep_time,
       format('copia %%s de %%s', k, d.n)
FROM (
    SELECT flight_date, reporting_airline, flight_number, origin, dest, crs_dep_time, count(*) AS n
    FROM raw.flights
    WHERE flight_date >= make_date(%(anio)s, 1, 1)
      AND flight_date <  make_date(%(anio)s + 1, 1, 1)
    GROUP BY flight_date, reporting_airline, flight_number, origin, dest, crs_dep_time
    HAVING count(*) > 1
) d
CROSS JOIN LATERAL generate_series(2, d.n) AS k;

-- R02 a R10: una sola lectura del año; cada regla devuelve un detalle o NULL si el vuelo la cumple
INSERT INTO raw.cuarentena (regla, flight_date, reporting_airline, flight_number, origin, dest, crs_dep_time, detalle)
SELECT r.regla, f.flight_date, f.reporting_airline, f.flight_number, f.origin, f.dest, f.crs_dep_time, r.detalle
FROM raw.flights f
LEFT JOIN ref.airlines al ON al.code = f.reporting_airline
LEFT JOIN ref.airports ao ON ao.airport_id = f.origin_airport_id
LEFT JOIN ref.airports ad ON ad.airport_id = f.dest_airport_id
CROSS JOIN LATERAL (
    SELECT NOT f.cancelled AND NOT f.diverted AS normal
) n
CROSS JOIN LATERAL (VALUES
    ('R02', CASE WHEN f.origin IS NULL OR f.dest IS NULL
                 THEN 'origen o destino vacío' END),
    ('R04', CASE WHEN f.crs_dep_time < 0 OR f.crs_dep_time > 2400 OR f.crs_dep_time %% 100 > 59
                   OR f.dep_time     < 0 OR f.dep_time     > 2400 OR f.dep_time     %% 100 > 59
                   OR f.crs_arr_time < 0 OR f.crs_arr_time > 2400 OR f.crs_arr_time %% 100 > 59
                   OR f.arr_time     < 0 OR f.arr_time     > 2400 OR f.arr_time     %% 100 > 59
                 THEN format('crs_dep=%%s dep=%%s crs_arr=%%s arr=%%s',
                             f.crs_dep_time, f.dep_time, f.crs_arr_time, f.arr_time) END),
    ('R05', CASE WHEN f.distance <= 0
                 THEN format('distance=%%s', f.distance) END),
    ('R06', CASE WHEN f.cancelled AND f.cancellation_code IS NULL
                 THEN 'cancelado sin código' END),
    ('R07', CASE WHEN n.normal AND (f.arr_delay IS NULL OR f.dep_delay IS NULL)
                 THEN format('dep_delay=%%s arr_delay=%%s',
                             coalesce(f.dep_delay::text, 'vacío'), coalesce(f.arr_delay::text, 'vacío')) END),
    ('R08', CASE WHEN n.normal AND coalesce((f.arr_delay >= 15)::int, 0) <> coalesce(f.arr_del15::int, -1)
                 THEN format('arr_del15=%%s arr_delay=%%s',
                             coalesce(f.arr_del15::int::text, 'vacío'), coalesce(f.arr_delay::text, 'vacío')) END),
    ('R09', CASE WHEN n.normal AND f.arr_delay >= 15
                  AND abs(coalesce(f.carrier_delay, 0) + coalesce(f.weather_delay, 0) + coalesce(f.nas_delay, 0)
                        + coalesce(f.security_delay, 0) + coalesce(f.late_aircraft_delay, 0) - f.arr_delay) > 1
                 THEN format('suma causas=%%s arr_delay=%%s',
                             coalesce(f.carrier_delay, 0) + coalesce(f.weather_delay, 0) + coalesce(f.nas_delay, 0)
                           + coalesce(f.security_delay, 0) + coalesce(f.late_aircraft_delay, 0), f.arr_delay) END),
    ('R10', CASE WHEN al.code IS NULL THEN format('aerolínea %%s sin descripción', f.reporting_airline)
                 WHEN ao.airport_id IS NULL THEN format('aeropuerto origen %%s sin descripción', f.origin_airport_id)
                 WHEN ad.airport_id IS NULL THEN format('aeropuerto destino %%s sin descripción', f.dest_airport_id) END)
) AS r(regla, detalle)
WHERE f.flight_date >= make_date(%(anio)s, 1, 1)
  AND f.flight_date <  make_date(%(anio)s + 1, 1, 1)
  AND r.detalle IS NOT NULL;
