# Proyecto Integrador de Análisis de Datos (CRISP-DM): Grupo 2

Análisis de puntualidad de vuelos en EE. UU. con datos de **BTS TranStats**, de **2010 a 2020**.
Curso: Introducción al Análisis de Datos, Maestría en Ingeniería en Ciencias de la Computación, USAC EEP.

| Rol | Integrante |
|---|---|
| Data Administrator | Marvin Ariel Lau Aspurez |
| Data Engineering | Andoni Aldair Rojas Alvarez, Edwin Antonio López Ordóñez |
| Data Analyst | Mynor Joel Lombardo Molina Guevara |
| BI Analyst | Melani Alejandra López de la Roca |

## Entregables

| Entregable | Dónde está |
|---|---|
| Documento formal CRISP-DM | [`docs/Documento_CRISP-DM_Grupo2.pdf`](docs/Documento_CRISP-DM_Grupo2.pdf) y su fuente en [`docs/Documento_CRISP-DM_Grupo2.docx`](docs/Documento_CRISP-DM_Grupo2.docx) |
| Modelo en estrella (diagrama y SQL) | Capítulo 6 del documento, [`docs/ingenieria/06_ingenieria.md`](docs/ingenieria/06_ingenieria.md) y [`sql/init/03_dw_star.sql`](sql/init/03_dw_star.sql) |
| Dataset limpio | Esquema `dw` de la base, versión 2.0.0. Ver [Dataset limpio](#dataset-limpio) |
| Dashboard público | Ver [Dashboard](#dashboard) |
| Presentación | [`docs/Presentacion_Grupo2_BTS.pptx`](docs/Presentacion_Grupo2_BTS.pptx) |
| Repositorio de GitHub | Este repositorio. La versión final lleva la etiqueta `2.0.0` |

## Arquitectura

```
BTS (zip mensual) ─▶ p1_download ─▶ p2_to_parquet ─▶ p3_load_raw ─▶ raw.flights (particionada por año)
                                                                          │
BTS Get Lookup Table + feriados ─▶ p4_load_reference ─▶ ref.*             │
                                                         └──────┬─────────┘
                                                                ▼
                                                     p5_build_star ─▶ dw.* (modelo estrella) ─▶ Dashboard
```

| Capa | Contenido |
|---|---|
| `raw` | 46 columnas seleccionadas de BTS, tipadas. Una partición por año, de 2010 a 2020. Incluye `raw.cuarentena` con los vuelos que fallan una regla de calidad |
| `ref` | Lookups de BTS (aerolíneas, aeropuertos), feriados de EE. UU. y coordenadas (opcional) |
| `dw`  | `fact_flights` (particionada por año) + `dim_fecha`, `dim_airline`, `dim_airport`, `dim_bloque_horario`, `dim_cancelacion` |
| `mart` | Vistas materializadas resumidas para el dashboard (ver [`docs/marts.md`](docs/marts.md)) |

El detalle de cada columna y las reglas de negocio están en [`docs/columnas.md`](docs/columnas.md).

## Estructura

```
├── docker-compose.yml      # PostgreSQL 16 + contenedor del ETL
├── Dockerfile              # imagen Python del ETL
├── .env.example            # credenciales de ejemplo (copiar a .env)
├── sql/
│   ├── init/               # se ejecuta solo al crear la base: esquemas y tablas
│   ├── build/              # modelo estrella, marts y cuarentena (los corre el ETL)
│   ├── analisis/           # consultas del informe de hallazgos
│   └── quality/            # verificaciones de calidad
├── etl/
│   ├── config.py           # rango de años, rutas y columnas seleccionadas
│   ├── p1_download.py … p7_cuarentena.py
│   └── run_pipeline.py     # orquestador
├── calidad/                # perfilado de calidad y diccionario de datos
├── modelos/                # muestra, correlaciones y modelos de retraso y cancelación
├── dashboard/              # .pbix de Power BI y su exportación en PDF
├── docs/                   # documento, presentación, diccionarios, marts y análisis
└── data/                   # zips, parquet, lookups y logs (no se suben a git)
```

## Manual de instalación

### Requisitos
- Docker y Docker Compose
- Disco: unos 10 GB libres durante la carga (los zips se borran al convertirlos a Parquet)
- RAM recomendada: 16 GB (con 8 GB, bajar `shared_buffers` a 2GB en `docker-compose.yml`)

### 1. Levantar la base
```bash
git clone <url-del-repo>
cd proyecto-bts-grupo2
cp .env.example .env        # y cambiar la contraseña
docker compose up -d db
```
La primera vez se crean solos los esquemas `raw`, `ref` y `dw` con sus particiones.

### 2. Correr el pipeline
```bash
# Todo de una vez (descarga, Parquet, carga, referencias y modelo estrella)
docker compose run --rm etl python etl/run_pipeline.py --start 2010 --end 2020

# O repartido entre dos personas:
docker compose run --rm etl python etl/run_pipeline.py --start 2010 --end 2015 --steps download parquet
docker compose run --rm etl python etl/run_pipeline.py --start 2016 --end 2020 --steps download parquet
# ... después, con todos los Parquet en data/parquet/:
docker compose run --rm etl python etl/run_pipeline.py --steps load reference star
```

Cada paso se puede repetir sin duplicar datos: los meses ya descargados, convertidos o cargados se omiten. Los zips se conservan por defecto (para regenerar el Parquet si cambian las columnas); para liberar espacio usar `--delete-zip`. Para recargar un mes: `python etl/p3_load_raw.py --start 2015 --end 2015 --force`.

Después del modelo estrella, `--steps marts cuarentena` construye el mart y la cuarentena de calidad (`raw.cuarentena`: vuelos que fallan una regla R01 a R13, sin borrarlos de la base).

Los logs quedan en `data/logs/pipeline_AAAAMMDD.log`.

### 3. Conectarse
- **Power BI / DBeaver / pgAdmin:** host del servidor, puerto `5432`, base `bts` y el usuario y la contraseña del `.env`.
- El dashboard lee las vistas del esquema `mart` (con copia en CSV en `docs/mart_*.csv`); para análisis propios, usar el esquema `dw`.

### Tablas de referencia (lookups)
`data/lookups/L_UNIQUE_CARRIERS.csv` y `data/lookups/L_AIRPORT_ID.csv` se descargaron a mano con el botón *Get Lookup Table* de BTS (la descarga automática devuelve HTML) y están versionadas en el repositorio, así que no hay que volver a bajarlas.

### Coordenadas y zona horaria de aeropuertos
`data/lookups/airport_coords.csv` tiene latitud, longitud y zona horaria de los 394 aeropuertos de 2010-2020 (llave: código IATA).
- **Coordenadas:** [OurAirports](https://ourairports.com/data/) (dominio público), por código IATA. Tres casos se resolvieron a mano y quedan anotados en la columna `fuente`: PBI (que hoy figura con IATA "DJT"), PFN (cerrado en 2010) e ISN (cerrado en 2019).
- **Zona horaria:** calculada a partir de las coordenadas con la librería `timezonefinder` (base de zonas IANA).

### Si falla la descarga de BTS
- **Zips mensuales:** se pueden bajar a mano desde la página de BTS y guardar en `data/raw_zip/` con el nombre `bts_ontime_AAAA_MM.zip`.

## Dataset limpio

El dataset limpio del proyecto es el esquema `dw` de la base PostgreSQL, en su versión **2.0.0** (etiqueta `2.0.0` de este repositorio):

| Tabla | Filas | Qué contiene |
|---|---:|---|
| `dw.fact_flights` | 67,249,397 | Un registro por vuelo programado, de enero de 2010 a diciembre de 2020. Particionada por año |
| `dw.dim_fecha` | 4,018 | Año, trimestre, mes, semana ISO, día, feriado, temporada y periodo COVID |
| `dw.dim_airline` | 22 | Aerolíneas, con su tipo y los años con datos |
| `dw.dim_airport` | 394 | Aeropuertos, con ciudad, estado, coordenadas y zona horaria. Sirve de origen y de destino |
| `dw.dim_bloque_horario` | 24 | Bloque horario de salida y franja del día |
| `dw.dim_cancelacion` | 4 | Causa de cancelación (A a D) |

Es el resultado de limpiar y tipar los 132 archivos mensuales de BTS (46 de las 109 columnas) y de aplicar las reglas de negocio de la tabla de hechos. No se borra ningún vuelo: los que fallan una regla de calidad se marcan en `raw.cuarentena` y siguen en la tabla de hechos. El detalle de cada columna está en [`docs/columnas.md`](docs/columnas.md) y el modelo, en el capítulo 6 del documento y en [`docs/ingenieria/06_ingenieria.md`](docs/ingenieria/06_ingenieria.md).

Los 67 millones de filas no caben en GitHub, así que el dataset no se versiona: se reconstruye desde el repositorio. Después de levantar la base (paso 1 del manual de instalación):

```bash
docker compose run --rm etl python etl/run_pipeline.py --start 2010 --end 2020
```

Para comprobar que quedó completo:

```sql
SELECT count(*) FROM dw.fact_flights;   -- 67249397
```

## Dashboard

Dashboard de Power BI, de 10 páginas, publicado en modo público: [abrir el dashboard](https://app.powerbi.com/view?r=eyJrIjoiNDJlODQwZWItYTg4NC00MWNkLWE1OGYtOGFhNGE5NDQ3OTZjIiwidCI6IjIzYjVhMmVmLTM0OTYtNGEwYy04Y2ExLWI1ODM3OWI3YTQ0YyIsImMiOjR9&disablecdnExpiration=1797072115).

El archivo está en [`dashboard/dashboard_bts_grupo2.pbix`](dashboard/dashboard_bts_grupo2.pbix) y una exportación en PDF en [`dashboard/dashboard_bts_grupo2.pdf`](dashboard/dashboard_bts_grupo2.pdf). Lee las vistas del esquema `mart` y no guarda la contraseña de la base.

## Mejoras futuras

- Exportar el esquema `dw` a Parquet y publicarlo en Drive, para tener el dataset limpio sin reconstruirlo.
- Sustituir el clima observado de los modelos por el pronóstico del día anterior y calibrar los modelos.
- Cargar el clima de NOAA a la base y al dashboard, hoy solo se usa en los modelos.
- Monitorear la prevalencia, la precisión y el recall cada semana, y reentrenar cada año o si el AUC-PR baja de 0.50.

## Uso de IA
Partes del código de este repositorio se generaron con asistencia de IA (Claude, de Anthropic) y el equipo las revisó, probó y ajustó. Se documenta como pide el curso.
