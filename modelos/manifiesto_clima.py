#!/usr/bin/env python
"""Manifiesto con hash SHA-256 de los datos de NOAA que usan los modelos (como docs/manifiesto_fuente.csv para BTS).

    .venv/bin/python modelos/manifiesto_clima.py              # escribe docs/manifiesto_clima.csv
    .venv/bin/python modelos/manifiesto_clima.py --verificar  # compara la caché con el manifiesto

Recorre la caché de descargar_clima.py (data/clima/noaa/, no se versiona): los dos catálogos de
GHCN-Daily y el CSV diario de cada estación candidata. La columna `aeropuertos` dice qué aeropuertos
usan la estación según data/lookups/airport_estacion_clima.csv (vacía = candidata descartada).
`descargado_utc` es la fecha de modificación del archivo en la caché. Un CSV vacío es una estación
sin datos en 2010-2020 y también se registra.

Estados al verificar: OK (el hash coincide), DISTINTO (NOAA pudo revisar la serie o el archivo
cambió), FALTA (no está en la caché). Termina con código 0 solo si todo está en OK.
"""
import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

import descargar_clima as D

RAIZ = Path(__file__).resolve().parents[1]
MANIFIESTO = RAIZ / "docs" / "manifiesto_clima.csv"
COLUMNAS = ["archivo", "estacion_id", "aeropuertos", "url", "bytes", "sha256", "descargado_utc"]


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def construir(cache: Path, mapa: pd.DataFrame) -> pd.DataFrame:
    usan = (mapa.dropna(subset=["estacion_id"]).sort_values("iata_code")
            .groupby("estacion_id").iata_code.agg(" ".join).to_dict())
    filas = []
    rutas = sorted(cache.glob("ghcnd-*.txt")) + sorted((cache / "estaciones").glob("*.csv"))
    for ruta in rutas:
        if ruta.parent.name == "estaciones":
            est = ruta.stem
            url = D.SERVICIO.format(id=est, ini=D.ANIO_INI, fin=D.ANIO_FIN, tipos=",".join(D.TIPOS))
        else:
            est, url = "", D.BASE_GHCN + ruta.name
        filas.append({
            "archivo": ruta.relative_to(cache).as_posix(), "estacion_id": est,
            "aeropuertos": usan.get(est, ""), "url": url, "bytes": ruta.stat().st_size,
            "sha256": sha256(ruta),
            "descargado_utc": datetime.fromtimestamp(ruta.stat().st_mtime, timezone.utc).isoformat(timespec="seconds"),
        })
    return pd.DataFrame(filas, columns=COLUMNAS)


def verificar(cache: Path, manifiesto: pd.DataFrame) -> pd.DataFrame:
    def estado(archivo, esperado):
        ruta = cache / archivo
        if not ruta.exists():
            return "FALTA"
        return "OK" if sha256(ruta) == esperado else "DISTINTO"
    res = manifiesto[["archivo", "sha256"]].copy()
    res["estado"] = [estado(a, h) for a, h in zip(res.archivo, res.sha256)]
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verificar", action="store_true", help="compara la caché con el manifiesto")
    a = ap.parse_args()
    if a.verificar:
        res = verificar(D.CACHE, pd.read_csv(MANIFIESTO, dtype=str, keep_default_na=False))
        print(res.estado.value_counts().to_string())
        malos = res[res.estado != "OK"]
        if len(malos):
            print(malos.to_string(index=False))
        sys.exit(0 if malos.empty else 1)
    man = construir(D.CACHE, pd.read_csv(D.MAPA))
    if man.empty:
        sys.exit(f"No hay archivos en {D.CACHE}: corre antes modelos/descargar_clima.py")
    man.to_csv(MANIFIESTO, index=False)
    usadas = (man.aeropuertos != "").sum()
    print(f"Guardado {MANIFIESTO.relative_to(RAIZ)}: {len(man)} archivos "
          f"({usadas} estaciones usadas, {man.bytes.sum() / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
