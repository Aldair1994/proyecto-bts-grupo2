"""Genera los diagramas del capítulo de Data Engineering con Graphviz (comando `dot`).
Uso, desde la raíz del repo: python docs/ingenieria/generar_diagramas.py
Salida: docs/ingenieria/figuras/DE01_arquitectura.png y DE02_modelo_estrella.png
"""
import subprocess
from pathlib import Path

FIG = Path(__file__).resolve().parent / "figuras"
FIG.mkdir(exist_ok=True)

AZUL, AZUL_CLARO, GRIS, VERDE, NARANJA = "#1F2A44", "#D9E2F3", "#F2F2F2", "#E2F0D9", "#FCE4D6"

ARQ = f"""
digraph G {{
  rankdir=LR; dpi=200; fontname="Arial"; nodesep=0.35; ranksep=0.45;
  node [fontname="Arial", fontsize=11, shape=box, style="rounded,filled", fillcolor="{GRIS}", color="#7F7F7F"];
  edge [fontname="Arial", fontsize=9, color="#595959"];

  bts [label="BTS TranStats\\n132 ZIP mensuales\\n2010-2020", fillcolor="{NARANJA}"];
  lk  [label="Referencias\\nlookups BTS, catálogo,\\nferiados, coordenadas", fillcolor="{NARANJA}"];

  subgraph cluster_srv {{
    label="Servidor AWS EC2 (Docker)"; fontname="Arial"; fontsize=12; style="rounded,dashed"; color="#7F7F7F";
    subgraph cluster_files {{
      label="Archivos (data/)"; style="rounded"; color="#BFBFBF"; fontsize=10;
      zip [label="ZIP\\n3.2 GB"]; pq [label="Parquet\\n46 columnas"];
    }}
    subgraph cluster_pg {{
      label="PostgreSQL 16"; style="rounded"; color="{AZUL}"; fontsize=10;
      raw  [label="raw\\nflights (particionada)\\nload_log", fillcolor="{AZUL_CLARO}"];
      ref  [label="ref\\nlookups y catálogos", fillcolor="{AZUL_CLARO}"];
      dw   [label="dw\\nfact_flights + 5 dims\\n(modelo estrella)", fillcolor="{AZUL_CLARO}"];
      mart [label="mart\\n5 vistas resumidas", fillcolor="{VERDE}"];
    }}
  }}

  pbi [label="Dashboard\\nPower BI", fillcolor="{VERDE}"];
  sql [label="Análisis SQL\\ny modelos (Python)", fillcolor="{VERDE}"];
  csv [label="CSV en docs/\\n(sin servidor)", fillcolor="{VERDE}"];

  bts -> zip [label="p1 descarga"];
  zip -> pq  [label="p2 Parquet"];
  pq  -> raw [label="p3 COPY"];
  lk  -> ref [label="p4"];
  raw -> dw  [label="p5"];
  ref -> dw  [label="p5"];
  dw  -> mart [label="p6"];
  mart -> pbi; mart -> csv; dw -> sql;
}}
"""

def tabla(nombre, filas, color):
    f = "".join(f'<TR><TD ALIGN="LEFT" PORT="{p}">{t}</TD></TR>' for p, t in filas)
    return (f'<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" COLOR="#7F7F7F">'
            f'<TR><TD BGCOLOR="{color}"><B>{nombre}</B></TD></TR>{f}</TABLE>>')

FACT = tabla("fact_flights", [
    ("pk", "<I>flight_id, fecha_id (PK)</I>"), ("f", "fecha_id (FK)"), ("a", "airline_id (FK)"),
    ("o", "origin_airport_id (FK)"), ("d", "destination_airport_id (FK)"), ("b", "bloque_salida_id (FK)"),
    ("c", "cancelacion_id (FK)"), ("m1", "retraso_salida, retraso_llegada"), ("m2", "retraso_total, categoria_retraso"),
    ("m3", "estado_vuelo, cancelado, desviado"), ("m4", "distancia, tiempos, taxi"), ("m5", "5 causas de retraso (min)"),
    ("p", "<I>particionada por año (11)</I>")], "#B4C7E7")

DIMS = {
    "dim_fecha": [("k", "fecha_id (PK, AAAAMMDD)"), ("x", "año, trimestre, mes, semana"), ("y", "día, fin de semana, feriado"), ("z", "temporada, periodo_covid")],
    "dim_airline": [("k", "airline_id (PK)"), ("x", "codigo, nombre"), ("y", "tipo_aerolinea"), ("z", "anio_inicio, anio_fin")],
    "dim_airport": [("k", "airport_id (PK, AirportID BTS)"), ("x", "codigo_iata, nombre"), ("y", "ciudad, estado"), ("z", "latitud, longitud, zona_horaria")],
    "dim_bloque_horario": [("k", "bloque_id (PK, 0-23)"), ("x", "etiqueta, franja")],
    "dim_cancelacion": [("k", "cancelacion_id (PK, A-D)"), ("x", "descripcion")],
}

EST = f"""
digraph G {{
  layout=neato; overlap=false; splines=true; dpi=200; sep="+12";
  node [shape=plaintext, fontname="Arial", fontsize=10];
  edge [color="#595959", arrowhead=crow, arrowtail=none, dir=both, arrowsize=0.8, fontname="Arial", fontsize=9];
  fact [label={FACT}, pos="0,0!"];
  dim_fecha [label={tabla("dim_fecha", DIMS["dim_fecha"], AZUL_CLARO)}, pos="-4.6,2.4!"];
  dim_airline [label={tabla("dim_airline", DIMS["dim_airline"], AZUL_CLARO)}, pos="4.6,2.4!"];
  dim_airport [label={tabla("dim_airport", DIMS["dim_airport"], AZUL_CLARO)}, pos="4.8,-1.9!"];
  dim_bloque_horario [label={tabla("dim_bloque_horario", DIMS["dim_bloque_horario"], AZUL_CLARO)}, pos="-4.6,-1.4!"];
  dim_cancelacion [label={tabla("dim_cancelacion", DIMS["dim_cancelacion"], AZUL_CLARO)}, pos="-2.6,-3.7!"];
  dim_fecha -> fact; dim_airline -> fact; dim_bloque_horario -> fact; dim_cancelacion -> fact;
  dim_airport -> fact [label="origen"]; dim_airport -> fact [label="destino"];
}}
"""

for nombre, src in (("DE01_arquitectura", ARQ), ("DE02_modelo_estrella", EST)):
    subprocess.run(["dot", "-Tpng", "-o", str(FIG / f"{nombre}.png")], input=src.encode("utf-8"), check=True)
    print("ok", nombre)
