-- =====================================================================
-- modelos/muestra_operativa.sql  --  Variables adicionales para los mismos vuelos de modelos/muestra.sql
-- Solo SELECT. La ejecuta modelos/extraer_muestra.py --operativa UNA VEZ POR AÑO, reemplazando
-- {desde}, {hasta} y {por_mil}. Se une a la muestra por flight_id.
--
-- Las ventanas se calculan sobre TODOS los vuelos del año y después se filtra la cubeta
-- (la congestión y el tramo anterior dependen de vuelos que no están en la muestra).
--
-- Congestión programada (se conoce al publicar el itinerario; no hay fuga):
--   * salidas_prog_origen_hora: vuelos programados para salir del mismo aeropuerto, el mismo
--     día y en la misma hora programada (incluye al propio vuelo).
--   * llegadas_prog_destino_hora: vuelos con llegada programada al mismo aeropuerto de destino
--     en la misma hora, entre los que salen ese día (aproximación: no corrige el cambio de día).
--
-- Rotación del avión (mismo avión = misma matrícula, mismo día, orden por hora programada):
--   * tramo_del_dia: número de tramo programado del avión ese día (1 = primer vuelo).
--   * escala_prog_min: minutos programados entre la llegada del tramo anterior y esta salida.
--   * retraso_salida_tramo_anterior: retraso de SALIDA del tramo anterior del avión. Se conoce
--     cuando ese tramo despega, es decir, antes de la salida de este vuelo, pero NO al publicar
--     el itinerario: solo se usa en el modelo "operativo" (ver modelos/README.md).
--   Las dos últimas solo se informan si el tramo anterior terminaba en el aeropuerto de origen
--   de este vuelo (continuidad); si no, quedan nulas.
--   SOLO PARA LA PREGUNTA 24: el 13 % de los vuelos cancelados no trae matrícula (2019) y
--   ningún vuelo operado carece de ella, así que en la pregunta 25 delatarían la cancelación.
-- =====================================================================
WITH base AS (
    SELECT f.flight_id, f.fecha_id, f.origin_airport_id, f.destination_airport_id,
           f.bloque_salida_id, f.hora_salida_prog, f.hora_llegada_prog, f.retraso_salida,
           NULLIF(btrim(f.matricula), '') AS matricula
    FROM dw.fact_flights f
    WHERE f.fecha_id BETWEEN {desde} AND {hasta}
), v AS (
    SELECT b.*,
           count(*) OVER (PARTITION BY origin_airport_id, fecha_id, bloque_salida_id)
               AS salidas_prog_origen_hora,
           count(*) OVER (PARTITION BY destination_airport_id, fecha_id, mod(hora_llegada_prog / 100, 24))
               AS llegadas_prog_destino_hora,
           row_number() OVER w               AS tramo,
           lag(destination_airport_id) OVER w AS ant_destino,
           lag(hora_llegada_prog) OVER w      AS ant_llegada_prog,
           lag(retraso_salida) OVER w         AS ant_retraso_salida
    FROM base b
    WINDOW w AS (PARTITION BY matricula, fecha_id ORDER BY hora_salida_prog, flight_id)
)
SELECT flight_id,
       salidas_prog_origen_hora,
       llegadas_prog_destino_hora,
       CASE WHEN matricula IS NOT NULL THEN tramo END AS tramo_del_dia,
       CASE WHEN matricula IS NOT NULL AND ant_destino = origin_airport_id
                 AND (hora_salida_prog / 100 * 60 + hora_salida_prog % 100)
                   - (ant_llegada_prog / 100 * 60 + ant_llegada_prog % 100) >= 0
            THEN (hora_salida_prog / 100 * 60 + hora_salida_prog % 100)
               - (ant_llegada_prog / 100 * 60 + ant_llegada_prog % 100) END AS escala_prog_min,
       CASE WHEN matricula IS NOT NULL AND ant_destino = origin_airport_id
            THEN ant_retraso_salida END AS retraso_salida_tramo_anterior
FROM v
WHERE mod(hashint8(flight_id)::bigint + 2147483648, 1000) < {por_mil}
