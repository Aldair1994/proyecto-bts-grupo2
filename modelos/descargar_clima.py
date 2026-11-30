#!/usr/bin/env python
"""Clima diario observado por aeropuerto, 2010-2020 (NOAA GHCN-Daily). No necesita el servidor.

    .venv/bin/python modelos/descargar_clima.py            # ~10 min la primera vez (queda en caché)

Pasos:
  1. Para cada aeropuerto de data/lookups/airport_coords.csv ordena las estaciones candidatas de
     GHCN-Daily: primero las que tienen lluvia, temperatura y viento 2010-2020 a no más de
     KM_PREFERIDA km (de cerca a lejos); después las que tienen lluvia y temperatura a no más de
     KM_MAXIMA km (el viento puede quedar nulo).
  2. Baja el resumen diario de las candidatas (servicio de NCEI, unidades métricas) a
     data/clima/noaa/estaciones/ (caché, no se versiona) y se queda con la primera que tenga lluvia
     informada en al menos COBERTURA_MINIMA de los días; si ninguna llega, con la de mayor cobertura.
     -> data/lookups/airport_estacion_clima.csv (se versiona).
  3. Une todo en data/modelos/clima_diario.parquet: una fila por aeropuerto y día.

Columnas de clima_diario: iata, fecha_id (AAAAMMDD), lluvia_mm, nieve_mm, nieve_suelo_mm, tmax_c,
tmin_c, viento_medio_ms, viento_max_ms (ráfaga máxima de 2 min), niebla, tormenta (0/1).
El día es el día local de la estación, igual que la fecha de salida del vuelo.
"""
import argparse
import io
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
COORDS = RAIZ / "data" / "lookups" / "airport_coords.csv"
MAPA = RAIZ / "data" / "lookups" / "airport_estacion_clima.csv"
CACHE = RAIZ / "data" / "clima" / "noaa"
BASE_GHCN = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/"
SERVICIO = ("https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations={id}"
            "&startDate={ini}-01-01&endDate={fin}-12-31&dataTypes={tipos}&format=csv&units=metric")
TIPOS = ["PRCP", "SNOW", "SNWD", "TMAX", "TMIN", "AWND", "WSF2", "WT01", "WT02", "WT03"]
ANIO_INI, ANIO_FIN = 2010, 2020
KM_PREFERIDA, KM_MAXIMA = 15.0, 50.0
COBERTURA_MINIMA = 0.80      # fracción de días 2010-2020 con lluvia informada
MAX_CANDIDATAS = 6
DIAS = pd.date_range(f"{ANIO_INI}-01-01", f"{ANIO_FIN}-12-31").size
COLUMNAS = ["lluvia_mm", "nieve_mm", "nieve_suelo_mm", "tmax_c", "tmin_c", "viento_medio_ms",
            "viento_max_ms", "niebla", "tormenta"]


def bajar(url: str, intentos: int = 4) -> bytes:
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001  (red inestable: se reintenta)
            if i == intentos - 1:
                raise
            time.sleep(3 * (i + 1))
            print(f"  reintento {i + 1}: {e}", file=sys.stderr)


def distancia_km(lat, lon, lats, lons):
    p, l, la, lo = np.radians(lat), np.radians(lon), np.radians(lats), np.radians(lons)
    h = np.sin((la - p) / 2) ** 2 + np.cos(p) * np.cos(la) * np.sin((lo - l) / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(h))


def candidatas(lat, lon, completas: pd.DataFrame, basicas: pd.DataFrame) -> list:
    """Estaciones candidatas en orden de preferencia: [(id, nombre, km, con_viento), ...].
    `completas` tienen viento en el inventario; `basicas`, lluvia y temperatura."""
    orden, vistos = [], set()
    for cand, limite, viento in ((completas, KM_PREFERIDA, True), (basicas, KM_MAXIMA, False)):
        if len(cand) == 0:
            continue
        d = distancia_km(lat, lon, cand["lat"].to_numpy(), cand["lon"].to_numpy())
        for i in np.argsort(d):
            if d[i] > limite:
                break
            if cand["id"].iloc[i] not in vistos:
                vistos.add(cand["id"].iloc[i])
                orden.append((cand["id"].iloc[i], cand["nombre"].iloc[i], float(d[i]), viento))
    return orden[:MAX_CANDIDATAS]


def elegir(cands: list, cobertura) -> tuple:
    """Primera candidata con cobertura >= COBERTURA_MINIMA; si ninguna, la de mayor cobertura (> 0).
    `cobertura(id)` -> fracción de días con lluvia informada. Devuelve (candidata, cobertura) o (None, 0)."""
    mejor, mejor_cob = None, 0.0
    for c in cands:
        cob = cobertura(c[0])
        if cob >= COBERTURA_MINIMA:
            return c, cob
        if cob > mejor_cob:
            mejor, mejor_cob = c, cob
    return mejor, mejor_cob


def catalogo_estaciones():
    """Estaciones con registro 2010-2020: (con lluvia+temperatura+viento, con lluvia+temperatura)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    for f in ("ghcnd-stations.txt", "ghcnd-inventory.txt"):
        if not (CACHE / f).exists():
            print("Bajando", f)
            (CACHE / f).write_bytes(bajar(BASE_GHCN + f))
    st = pd.read_fwf(CACHE / "ghcnd-stations.txt", colspecs=[(0, 11), (12, 20), (21, 30), (41, 71)],
                     names=["id", "lat", "lon", "nombre"])
    inv = pd.read_fwf(CACHE / "ghcnd-inventory.txt", colspecs=[(0, 11), (31, 35), (36, 40), (41, 45)],
                      names=["id", "elemento", "ini", "fin"])
    inv = inv[(inv.ini <= ANIO_INI) & (inv.fin >= ANIO_FIN)]
    elementos = inv.groupby("id")["elemento"].apply(set)
    basicas = elementos[elementos.apply(lambda s: {"PRCP", "TMAX"} <= s)].index
    completas = elementos[elementos.apply(lambda s: {"PRCP", "TMAX", "AWND"} <= s)].index
    return st[st.id.isin(completas)].reset_index(drop=True), st[st.id.isin(basicas)].reset_index(drop=True)


def normalizar(crudo: pd.DataFrame) -> pd.DataFrame:
    """Resumen diario de NCEI (unidades métricas) -> columnas del proyecto. Una fila por día."""
    def num(c):
        if c in crudo:
            return pd.to_numeric(crudo[c], errors="coerce")
        return pd.Series(np.nan, index=crudo.index)

    def marca(*cs):
        return np.maximum.reduce([num(c).fillna(0).to_numpy() for c in cs]).clip(0, 1).astype("int8")

    fecha = pd.to_datetime(crudo["DATE"])
    return pd.DataFrame({
        "fecha_id": (fecha.dt.year * 10000 + fecha.dt.month * 100 + fecha.dt.day).astype("int32"),
        "lluvia_mm": num("PRCP"), "nieve_mm": num("SNOW"), "nieve_suelo_mm": num("SNWD"),
        "tmax_c": num("TMAX"), "tmin_c": num("TMIN"),
        "viento_medio_ms": num("AWND"), "viento_max_ms": num("WSF2"),
        # Los tipos de tiempo (WT**) solo vienen cuando ocurrieron: ausente = 0.
        "niebla": marca("WT01", "WT02"), "tormenta": marca("WT03"),
    }).astype({c: "float32" for c in COLUMNAS[:7]})


def bajar_estacion(est: str) -> pd.DataFrame:
    ruta = CACHE / "estaciones" / f"{est}.csv"
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        url = SERVICIO.format(id=est, ini=ANIO_INI, fin=ANIO_FIN, tipos=",".join(TIPOS))
        tmp = ruta.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_bytes(bajar(url))
        os.replace(tmp, ruta)
    texto = ruta.read_bytes()
    if not texto.strip():
        return pd.DataFrame(columns=["fecha_id"] + COLUMNAS)
    return normalizar(pd.read_csv(io.BytesIO(texto), dtype=str)).drop_duplicates("fecha_id")


def cobertura_lluvia(est: str) -> float:
    return float(bajar_estacion(est)["lluvia_mm"].notna().sum()) / DIAS


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", default="data/modelos/clima_diario.parquet")
    ap.add_argument("--hilos", type=int, default=6)
    a = ap.parse_args()

    completas, basicas = catalogo_estaciones()
    aeropuertos = list(pd.read_csv(COORDS).itertuples())

    def resolver(ap):
        c, cob = elegir(candidatas(ap.latitude, ap.longitude, completas, basicas), cobertura_lluvia)
        return {"iata_code": ap.iata_code, "estacion_id": c[0] if c else None,
                "estacion_nombre": c[1] if c else None, "distancia_km": round(c[2], 1) if c else None,
                "cobertura_lluvia_pct": round(100 * cob, 1) if c else None}

    with ThreadPoolExecutor(a.hilos) as ex:
        mapa = pd.DataFrame(list(ex.map(resolver, aeropuertos)))
    mapa.to_csv(MAPA, index=False)
    con = mapa.dropna(subset=["estacion_id"])
    print(f"Aeropuertos: {len(mapa)}; con estación: {len(con)}; sin estación con datos a {KM_MAXIMA:.0f} km: "
          f"{sorted(mapa[mapa.estacion_id.isna()].iata_code)}")
    print(f"Distancia a la estación (km): mediana {con.distancia_km.median():.1f}, máxima {con.distancia_km.max():.1f}; "
          f"con cobertura de lluvia < {100 * COBERTURA_MINIMA:.0f} %: "
          f"{sorted(con[con.cobertura_lluvia_pct < 100 * COBERTURA_MINIMA].iata_code)}")
    partes = []
    for r in con.itertuples():
        d = bajar_estacion(r.estacion_id).copy()
        d.insert(0, "iata", r.iata_code)
        partes.append(d)
    clima = pd.concat(partes, ignore_index=True)
    salida = RAIZ / a.salida
    salida.parent.mkdir(parents=True, exist_ok=True)
    clima.to_parquet(salida, index=False)
    print(f"Guardado {salida}: {len(clima):,} filas; cobertura de días "
          f"{100 * len(clima) / (DIAS * len(con)):.1f} %")
    print("Nulos (%):", (100 * clima[COLUMNAS].isna().mean()).round(1).to_dict())


if __name__ == "__main__":
    main()
