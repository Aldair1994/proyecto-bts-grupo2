"""Paso 7 - Cuarentena de calidad (reglas R01 a R13).

Uso:
    python etl/p7_cuarentena.py --start 2010 --end 2020

Ejecuta sql/build/40_cuarentena.sql año por año: copia en raw.cuarentena la clave de
cada vuelo que falla una regla, con la regla y un detalle. No borra ni cambia nada en
raw.flights, dw.fact_flights ni el mart; solo mide. Se puede volver a correr (vacía el
año antes de insertar). Con los 67 M de vuelos tarda unos 10-20 minutos.

Al final compara los conteos por regla con los esperados y verifica que raw.flights y
dw.fact_flights sigan teniendo las mismas filas.
"""

import argparse

import psycopg

from common import connect, get_logger
from config import SQL_DIR, YEAR_END, YEAR_START

log = get_logger("p7_cuarentena")

CUARENTENA_SQL = SQL_DIR / "build" / "40_cuarentena.sql"

# Conteos esperados para 2010-2020 (sql/quality/checks.sql)
ESPERADO = {"R01": 4, "R02": 0, "R04": 0, "R05": 0, "R06": 0,
            "R07": 969, "R08": 352, "R09": 2, "R10": 0}
TOTAL_ESPERADO = 67_249_397


def main(start: int, end: int) -> None:
    sql = CUARENTENA_SQL.read_text(encoding="utf-8")
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT DISTINCT year FROM raw.load_log WHERE year BETWEEN %s AND %s ORDER BY 1",
                        (start, end))
            years = [r[0] for r in cur.fetchall()]

        for year in years:
            log.info("Cuarentena %d", year)
            # ClientCursor permite varios comandos en un solo execute con parámetros
            with psycopg.ClientCursor(conn) as cur:
                cur.execute(sql, {"anio": year})
            conn.commit()

        conn.execute("ANALYZE raw.cuarentena")
        conn.commit()

        with conn.cursor() as cur:
            cur.execute("""
                SELECT regla, count(*)
                FROM raw.cuarentena
                WHERE flight_date >= make_date(%s, 1, 1) AND flight_date < make_date(%s + 1, 1, 1)
                GROUP BY regla ORDER BY regla""", (start, end))
            encontrados = {r[0]: r[1] for r in cur.fetchall()}

            completo = (start, end) == (YEAR_START, YEAR_END)
            for regla in sorted(set(ESPERADO) | set(encontrados)):
                n = encontrados.get(regla, 0)
                if completo and regla in ESPERADO:
                    estado = "OK" if n == ESPERADO[regla] else "REVISAR"
                    log.info("%s: %s filas (esperado %s) %s", regla, f"{n:,}", f"{ESPERADO[regla]:,}", estado)
                else:
                    log.info("%s: %s filas", regla, f"{n:,}")

            cur.execute("SELECT (SELECT count(*) FROM raw.flights), (SELECT count(*) FROM dw.fact_flights)")
            raw_n, fact_n = cur.fetchone()
            log.info("raw.flights: %s filas, dw.fact_flights: %s filas (sin cambios por la cuarentena)",
                     f"{raw_n:,}", f"{fact_n:,}")
            if completo and (raw_n != TOTAL_ESPERADO or fact_n != TOTAL_ESPERADO):
                log.warning("El total esperado es %s; revisar la carga", f"{TOTAL_ESPERADO:,}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", type=int, default=YEAR_START)
    p.add_argument("--end", type=int, default=YEAR_END)
    a = p.parse_args()
    main(a.start, a.end)
