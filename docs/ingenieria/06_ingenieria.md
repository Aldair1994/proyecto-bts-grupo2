# Ingeniería de datos (Data Engineering)

## 1. Objetivo y alcance del rol

- Convertir los 132 archivos mensuales de BTS (enero de 2010 a diciembre de 2020) en una base PostgreSQL con un **modelo estrella** listo para el análisis y el dashboard, de forma **reproducible**: cualquier persona puede reconstruir todo desde el repositorio con Docker.
- Aplicar en la carga las reglas que definió el Data Administrator (capítulos 3 a 5) y publicar una **capa de consumo** (esquema `mart`) para que el dashboard y el informe den los mismos números.
- **Resultado**: 67,249,397 vuelos cargados en `raw.flights` y en `dw.fact_flights`, conciliados al dígito contra el conteo independiente del Data Administrator, año por año.

## 2. Arquitectura de la solución

La solución tiene cuatro capas en una sola base PostgreSQL 16, más los archivos intermedios en disco. Cada capa la escribe un solo script, así se sabe exactamente qué paso produjo cada dato.

| Capa | Contenido | Escribe | Lee |
|---|---|---|---|
| Archivos (`data/`) | ZIP mensuales de BTS (3.2 GB) y Parquet con 46 columnas (~1.2 GB) | `p1_download.py`, `p2_to_parquet.py` | Paso 3 |
| `raw` | `raw.flights`: los vuelos tal como vienen de BTS, tipados. Una partición por año. `raw.load_log`: bitácora de cargas | `p3_load_raw.py` | Paso 5 |
| `ref` | Lookups de BTS, catálogo de aerolíneas, feriados de EE. UU., coordenadas de aeropuertos | `p4_load_reference.py` | Paso 5 |
| `dw` | Modelo estrella: `fact_flights` (particionada por año) y 5 dimensiones | `p5_build_star.py` | Análisis (SQL) y paso 6 |
| `mart` | 5 vistas materializadas resumidas para el dashboard | `p6_build_marts.py` | Power BI, CSV en `docs/` |

## 3. Pipeline ETL (Data Preparation ejecutado)

### 3.1 Pasos del pipeline

El pipeline está separado en siete scripts, uno por fase, siguiendo la recomendación del catedrático de que cada fase tenga su propio script para saber exactamente cuál falló. `etl/run_pipeline.py` los orquesta y cada uno se puede correr por separado.

| Paso | Script | Qué hace | Cómo evita duplicar | Tiempo medido en el servidor |
|---|---|---|---|---|
| 1 | `p1_download.py` | Descarga el ZIP mensual de BTS; 3 reintentos y archivo temporal `.part` | Omite los ZIP ya descargados y válidos | ~17 s por mes |
| 2 | `p2_to_parquet.py` | Extrae solo las 46 columnas, les da tipo y guarda un Parquet comprimido por mes | Omite los Parquet existentes; conserva los ZIP | ~15 s por mes |
| 3 | `p3_load_raw.py` | Carga cada mes a `raw.flights` con `COPY` en su propia transacción | Borra el mes antes de cargarlo; registra en `raw.load_log` | ~12 s por mes |
| 4 | `p4_load_reference.py` | Carga lookups, catálogo, feriados y coordenadas a `ref.*` | `TRUNCATE` y recarga completa | Segundos |
| 5 | `p5_build_star.py` | Construye dimensiones y la tabla de hechos, un año a la vez | `ON CONFLICT` en dimensiones; borra el año antes de recargarlo | ~5 min por año |
| 6 | `p6_build_marts.py` | Recrea las 8 vistas del esquema `mart` | Borra y recrea cada vista | 15 a 20 min |
| 7 | `p7_cuarentena.py` | Copia a `raw.cuarentena` la clave de cada vuelo que falla una regla R01 a R13, con la regla y un detalle. No borra ni cambia `raw.flights`, la tabla de hechos ni el mart | Borra el año en la cuarentena antes de recalcularlo | 10 a 20 min |

- **Idempotencia**: todos los pasos se pueden repetir sin duplicar datos. Esto permitió, por ejemplo, cargar 2010-2015 y 2016-2020 en paralelo (dos integrantes) y construir el modelo estrella en dos tandas.
- **Bitácora**: cada paso escribe en `data/logs/pipeline_AAAAMMDD.log` (inicio, filas por mes, errores), además de la consola.
- **Carga completa del 26 de noviembre de 2026**: descarga, conversión y carga de los 132 meses en unas 1.5 horas; el modelo estrella en unos 60 minutos más.

### 3.2 Selección de columnas

- Se cargan **46 de las 109 columnas** de la tabla Reporting Carrier On-Time Performance, cubriendo las 8 categorías que pide el enunciado: periodo, aerolínea, origen y destino, salida, llegada, cancelaciones y desvíos, resumen del vuelo, causas del retraso y regreso a puerta.
- La justificación de cada columna está en `docs/columnas.md`, y el diccionario completo, con las columnas que no se cargan, en `docs/diccionario_datos.csv` (capítulo 3).
- Los ZIP se conservan: si el equipo necesita otra columna, se agrega en `etl/config.py` y se regenera desde el paso 2 sin volver a descargar.

### 3.3 Tipado y limpieza en la carga

- **Banderas**: BTS las codifica como `0.00` / `1.00`; se convierten a `boolean`.
- **Horas**: vienen como `hhmm` en hora local (por ejemplo `0730`); se guardan como entero pequeño. `2400` (medianoche) se trata como hora 0 al calcular el bloque horario.
- **Textos vacíos**: se convierten a `NULL`, no a cadena vacía.
- **Fechas inválidas**: se descartarían con aviso en la bitácora; en la carga real no hubo ninguna.
- **Codificación**: las lookups de BTS vienen en Windows-1252 (nombres con acentos, como aeropuertos de Puerto Rico); el script detecta la codificación y las lee bien.
- **Validación de columnas**: si BTS cambia el nombre de una columna, el paso 2 se detiene e indica cuál falta, en lugar de cargar datos incompletos.

### 3.4 Reglas de negocio aplicadas en la tabla de hechos

Las reglas están en `sql/build/20_fact_flights.sql` y siguen las definiciones del capítulo 5.

| Campo | Regla | Resultado en los 67.2 M de vuelos |
|---|---|---:|
| `estado_vuelo` | Cancelado > Desviado > Sin dato > Retrasado (`ArrDel15`) > A tiempo | Sin dato: 352 vuelos |
| `categoria_retraso` | Sin retraso (≤ 0), Leve (1-14), Moderado (15-59), Severo (60-179), Extremo (≥ 180); nulo si cancelado o desviado | Sin retraso: 42,174,530 |
| `retraso_total` | Minutos de retraso positivo en la llegada; nulo si cancelado o desviado | — |
| `bloque_salida_id` | Hora programada de salida (0 a 23) | — |

- **Sin dato**: 352 vuelos operados traen el indicador de retraso de llegada (`ArrDel15`) incoherente con los minutos de retraso. Antes se contaban como "a tiempo"; se corrigió y coincide con la regla R08 del Data Administrator.
- **Sin retraso**: la categoría se llamaba "A tiempo", igual que un valor de `estado_vuelo`. Se renombró a pedido del Data Analyst para que no se confundan.
- **Criterio oficial**: "a tiempo" es llegar con menos de 15 minutos de retraso, igual que BTS.

### 3.5 Integración con fuentes de referencia

| Fuente | Uso | Detalle |
|---|---|---|
| BTS `L_UNIQUE_CARRIERS` y `L_AIRPORT_ID` | Nombres de aerolíneas y aeropuertos | Descargadas a mano con “Get Lookup Table” (la descarga automática devuelve HTML) y versionadas en `data/lookups/` |
| Catálogo del Data Administrator | Nombre común y tipo de aerolínea (Tradicional, Bajo costo, Regional) | Corrige códigos reutilizados por BTS: XE y EV aparecían como sus dueños actuales (JSX y aha!); OH fue Comair en 2010 y PSA desde 2018 |
| Librería `holidays` | Feriados federales de EE. UU. | 122 feriados de 2010 a 2020 en `dim_fecha` |
| OurAirports (dominio público) | Latitud y longitud de los 394 aeropuertos | 391 por código IATA; 3 resueltos a mano: PBI (que hoy figura como DJT), PFN (cerrado en 2010) e ISN (cerrado en 2019) |
| `timezonefinder` (zonas IANA) | Zona horaria de cada aeropuerto | Calculada desde las coordenadas; por ejemplo America/Phoenix, que no cambia de horario en verano |

- **Aeropuertos**: se unen por el identificador numérico de BTS (`AirportID`), no por el código IATA, porque un código se puede reasignar con los años (capítulo 5.3).
- **Aerolíneas**: se unen por el código de texto `Reporting_Airline`, no por `DOT_ID`. Por eso un código reutilizado queda en una sola fila de `dim_airline`: OH junta a Comair (2010) y a PSA Airlines (2018-2020). El catálogo lo advierte y los análisis por aerolínea no deben comparar un periodo con el otro (ver 6.8).

### 3.6 Conciliación y validación

Cada cifra se comparó contra una fuente independiente, no solo contra el propio pipeline.

| Año | Filas esperadas (Data Administrator) | raw.flights | dw.fact_flights | % a tiempo sobre operados |
|---|---:|---:|---:|---:|
| 2010 | 6,450,117 | 6,450,117 | 6,450,117 | 81.4 |
| 2011 | 6,085,281 | 6,085,281 | 6,085,281 | 81.4 |
| 2012 | 6,096,762 | 6,096,762 | 6,096,762 | 83.1 |
| 2013 | 6,369,482 | 6,369,482 | 6,369,482 | 79.7 |
| 2014 | 5,819,811 | 5,819,811 | 5,819,811 | 78.2 |
| 2015 | 5,819,079 | 5,819,079 | 5,819,079 | 81.4 |
| 2016 | 5,617,658 | 5,617,658 | 5,617,658 | 82.6 |
| 2017 | 5,674,621 | 5,674,621 | 5,674,621 | 81.5 |
| 2018 | 7,206,195 | 7,206,195 | 7,206,195 | 80.9 |
| 2019 | 7,422,037 | 7,422,037 | 7,422,037 | 80.9 |
| 2020 | 4,688,354 | 4,688,354 | 4,688,354 | 90.2 |
| **Total** | **67,249,397** | **67,249,397** | **67,249,397** | |

- **Integridad de la fuente**: el Data Administrator verificó los 132 ZIP del servidor contra los hashes SHA-256 de su manifiesto: 132 de 132 coinciden (`calidad/verificar_descargas.py`).
- **Reglas de calidad**: `sql/quality/checks.sql` (reglas R01 a R13) pasó completo sobre la base cargada. La evidencia está en `docs/calidad/servidor/`.
- **Cuarentena**: el paso 7 aparta en `raw.cuarentena` los vuelos que fallan R01, R02, R04 a R10, sin sacarlos de la base: 4 copias duplicadas (R01), 969 vuelos normales sin dato de retraso (R07), 352 con `arr_del15` incoherente (R08) y 2 con causas que no suman (R09); las demás reglas dan 0. No entran los 39,234 cancelados con hora de salida (R06, son reales), los 635 retrasos atípicos (R11, solo se marcan), ni R03 (el tipo `boolean` ya lo garantiza), R12 (conciliación por mes, arriba) y R13 (la caída de 2020 es real). Como no se borra nada, el total sigue en 67,249,397 y el mart no cambia.
- **Contra la cifra oficial**: sobre todos los vuelos programados, 2010 da 79.8 % a tiempo, la cifra que publicó BTS para ese año.
- **Dashboard contra informe**: el Data Analyst concilió las vistas `mart` contra las consultas de análisis: las 92 revisiones cuadran (`docs/analisis/05_conciliacion_marts.md`).

## 4. Modelo de datos

### 4.1 Diseño general

- **Grano de la tabla de hechos**: un registro por vuelo programado. Es el nivel más fino que trae BTS, así que cualquier agregación (por día, aerolínea, ruta) se puede obtener sin perder información.
- **Esquema en estrella** (Kimball): una tabla de hechos rodeada de dimensiones desnormalizadas. Se prefirió sobre el copo de nieve porque las dimensiones son pequeñas (la más grande tiene 4,018 filas), y así las consultas y Power BI usan una sola unión por dimensión.
- **Dimensión de rol**: `dim_airport` cumple dos roles, origen y destino, con dos llaves foráneas desde la tabla de hechos.

### 4.2 Tabla de hechos: dw.fact_flights

| Grupo | Columnas |
|---|---|
| Llaves | `flight_id` (sustituta), `fecha_id`, `airline_id`, `origin_airport_id`, `destination_airport_id`, `bloque_salida_id`, `cancelacion_id` |
| Atributos degenerados | `numero_vuelo`, `matricula` |
| Horarios (hhmm, hora local) | `hora_salida_prog`, `hora_salida_real`, `hora_llegada_prog`, `hora_llegada_real` |
| Medidas de retraso (min) | `retraso_salida`, `retraso_llegada`, `retraso_total`, `taxi_out`, `taxi_in` |
| Clasificación | `categoria_retraso`, `retraso_salida_15`, `retraso_llegada_15`, `estado_vuelo`, `cancelado`, `desviado` |
| Resumen del vuelo | `distancia`, `tiempo_programado`, `tiempo_real`, `tiempo_aire` |
| Causas del retraso (min) | `retraso_aerolinea`, `retraso_clima`, `retraso_nas`, `retraso_seguridad`, `retraso_avion_tardio` |
| Regreso a puerta | `tiempo_extra_puerta` |

### 4.3 Dimensiones

| Dimensión | Llave | Filas | Atributos principales |
|---|---|---:|---|
| `dim_fecha` | `fecha_id` (AAAAMMDD) | 4,018 | Año, trimestre, mes, semana ISO, día de la semana, fin de semana, feriado, temporada, periodo COVID |
| `dim_airline` | `airline_id` (sustituta) | 22 | Código BTS, nombre común, tipo de aerolínea, primer y último año con datos |
| `dim_airport` | `airport_id` (AirportID de BTS) | 394 | Código IATA, nombre, ciudad, estado, latitud, longitud, zona horaria |
| `dim_bloque_horario` | `bloque_id` (0-23) | 24 | Etiqueta del bloque y franja (madrugada, mañana, tarde, noche) |
| `dim_cancelacion` | `cancelacion_id` (A-D) | 4 | Causa: aerolínea, clima, NAS, seguridad |

### 4.4 Particionamiento e índices

- `raw.flights` y `dw.fact_flights` están **particionadas por año** (11 particiones más una por defecto), como recomendó el catedrático para importar y limpiar volúmenes grandes.
- **Por qué ayuda**: una consulta que filtra por año lee solo su partición (“partition pruning”), y recargar un año borra y llena solo esa partición sin tocar las demás. Esto permitió cargar y reconstruir 2010-2015 y 2016-2020 en paralelo.
- **Índices** en la tabla de hechos por fecha, aerolínea, aeropuerto de origen y aeropuerto de destino, que son los filtros más usados en el análisis.

### 4.5 Decisiones de diseño

- **AirportID en lugar de IATA** como llave de aeropuerto: el código IATA de un aeropuerto puede cambiar (PBI hoy figura como DJT) y un mismo código puede reasignarse; el AirportID de BTS es estable.
- **fecha_id como entero AAAAMMDD**: es legible, ordena bien y sirve como llave de partición de la tabla de hechos.
- **Bloque horario desde la hora programada**, no desde la real: el pasajero elige la hora programada al comprar el boleto, y esa existe aunque el vuelo se cancele.
- **Nombre común del catálogo antes que la lookup de BTS**, porque BTS reutiliza códigos y la lookup muestra el dueño actual del código, no el del periodo.

## 5. Capa de consumo para el dashboard (esquema mart)

Con DirectQuery sobre 67 millones de filas, cada visual de Power BI tardaría varios segundos. Por eso se publicaron 5 vistas materializadas que resumen la tabla de hechos en pocas miles de filas, y se exportaron a CSV en `docs/` para trabajar sin servidor.

| Vista | Grano | Filas | Preguntas que responde |
|---|---|---:|---|
| `mart.puntualidad_mensual_aerolinea` | mes × aerolínea | 2,009 | Ranking, tipo de aerolínea, causas, COVID |
| `mart.aeropuerto_mensual` | mes × aeropuerto × rol | 82,281 | Peores aeropuertos, congestión, mapa |
| `mart.patron_dia_hora` | mes × día × hora | 21,901 | Mejor día y hora para volar |
| `mart.serie_diaria` | día | 4,018 | Feriados, curva del COVID, eventos externos |
| `mart.rutas_anual` | año × ruta | 56,797 | Rutas más transitadas |

- **Solo conteos y sumas**: las vistas no guardan porcentajes ni promedios. Los porcentajes se calculan en el dashboard dividiendo sumas (medidas DAX en `docs/marts.md`), porque promediar porcentajes ya calculados da resultados incorrectos cuando los grupos tienen distinto tamaño.
- **Mismas convenciones que el análisis**: operado significa ni cancelado ni desviado; cada porcentaje dice su universo.
- **Validadas**: las cinco vistas suman exactamente 67,249,397 vuelos programados.

## 6. Infraestructura y despliegue

### 6.1 Contenedores

| Servicio | Imagen | Función |
|---|---|---|
| `db` | `postgres:16` | Base de datos. Al crearse por primera vez ejecuta `sql/init/` y deja listos los esquemas y las particiones |
| `etl` | Python 3.12 (`Dockerfile`) | Corre los scripts del pipeline bajo demanda; monta `etl/`, `sql/`, `docs/` y `data/` |

- **Configuración para carga masiva**: `shared_buffers` de 4 GB, `maintenance_work_mem` de 1 GB y `max_wal_size` de 8 GB, ajustados a un servidor de 16 GB de RAM.
- **Credenciales**: en un archivo `.env` que no se sube al repositorio; el repositorio solo trae `.env.example`.

### 6.2 Servidor en la nube

- **AWS EC2 t3.xlarge** (4 vCPU, 16 GB de RAM), Ubuntu 24.04, disco gp3 de 77 GB e IP elástica fija. Lo administra el Data Analyst.
- **Uso de disco**: los 132 ZIP, los Parquet y la base con todas sus capas caben con holgura; una base local con solo 2010 ocupó 2.56 GB, por lo que los 11 años se estimaron en unos 30 GB.
- **Horario**: encendido de lunes a viernes de 7:00 a 11:00 p.m. y fines de semana de 5:00 a 10:00 p.m. (hora de Guatemala), con apagado automático programado para no consumir créditos si alguien olvida apagarlo.
- **Descarga en el servidor**: el pipeline corrió directamente en la nube, donde la descarga desde BTS es más rápida y no hay que mover archivos entre computadoras.

### 6.3 Acceso y seguridad

- **SSH solo con llave pública**, sin contraseña. Cada integrante tiene su propia llave registrada en el servidor.
- **PostgreSQL no está expuesto a internet**: el puerto 5432 no se abre; DBeaver y Power BI se conectan por un **túnel SSH**.
- **Procesos largos dentro de tmux**: si se corta la conexión, la carga sigue corriendo en el servidor.

### 6.4 Costo estimado (TCO)

Siguiendo el criterio del catedrático de comparar el costo total a unos 3 años. Precios de lista de AWS en us-east-1 (noviembre de 2026); son estimaciones a confirmar en la facturación real.

| Concepto | Precio de lista | Con horario (~130 h/mes) | Encendido 24/7 |
|---|---|---:|---:|
| EC2 t3.xlarge | USD 0.1664 por hora | USD 22 / mes | USD 121 / mes |
| Disco gp3 77 GB | USD 0.08 por GB-mes | USD 6 / mes | USD 6 / mes |
| IPv4 pública (IP elástica) | USD 0.005 por hora | USD 4 / mes | USD 4 / mes |
| **Total mensual** | | **USD 32** | **USD 131** |
| **Total a 3 años** | | **~USD 1,150** | **~USD 4,700** |

- **Lectura**: operar con horario cuesta alrededor de la cuarta parte que tenerlo encendido siempre. Para un uso académico, los créditos de cuenta nueva de AWS (de USD 100 a 200) cubren el proyecto.
- **Para producción**: con actualizaciones diarias convendría una instancia reservada o apagar fuera de horario de forma automática, y evaluar si el procesamiento se puede hacer por lotes sin un servidor encendido todo el día.

## 7. Uso de inteligencia artificial

El curso permite usar IA siempre que se documente. En Data Engineering se usó **Claude (Anthropic)** como asistente para redactar el código del pipeline, los scripts SQL, las vistas y la primera versión de este capítulo.

- **Cómo se controló**: cada pieza se probó primero con datos simulados que imitan el formato de BTS, luego con un año real (2010) en una computadora local y por último con la carga completa en el servidor.
- **Validación independiente**: los resultados no se dieron por buenos porque el código corriera, sino porque coincidieron con fuentes externas al pipeline: los conteos y hashes del Data Administrator, las consultas del Data Analyst y la cifra oficial de BTS.
- **Errores encontrados al trabajar con datos reales y corregidos**: la descarga automática de lookups devolvía HTML; la codificación Windows-1252 de las lookups; 352 vuelos sin dato que se contaban como a tiempo; nombres de aerolíneas incorrectos en la lookup por códigos reutilizados; y la categoría "A tiempo" que se confundía con el estado del vuelo. Varios de estos los detectaron el Data Administrator y el Data Analyst al revisar los datos.

## 8. Desviaciones respecto a los lineamientos y pendientes

Los lineamientos del capítulo 5 son la propuesta del Data Administrator; esto es lo que quedó implementado distinto o pendiente, para que no haya sorpresas al leer el modelo.

| Lineamiento | Estado | Motivo o siguiente paso |
|---|---|---|
| Horas en minutos desde medianoche y en UTC | Pendiente | Hoy se guardan como `hhmm` en hora local. Con la zona horaria de cada aeropuerto ya cargada, se puede agregar una vista con salida y llegada en UTC |
| Banderas como SMALLINT 0/1 con prefijo `es_` | Distinto | Se usó `boolean` nativo de PostgreSQL (`cancelado`, `desviado`); Power BI lo interpreta igual |
| Bandera `es_atipico` para retrasos extremos | Pendiente | `categoria_retraso = 'Extremo'` cubre buena parte del uso |
| Tabla de cuarentena por regla R01 a R13 | Hecho (mínimo viable) | `raw.cuarentena` (paso 7) guarda la clave del vuelo, la regla y un detalle. Los vuelos se marcan pero no se sacan de `raw.flights`, para no cambiar los resultados. Siguiente paso: excluir de los promedios los que se decida rechazar |
| `es_evento` y `evento_id` en `dim_fecha` | Pendiente | `docs/eventos_externos.csv` ya existe; falta cargarlo a `ref` y unirlo a la dimensión |
| Orquestación con Airflow | No se usó | Los scripts por fase con bitácora e idempotencia cumplen la función a esta escala |
| Llave de aerolínea por identificador numérico (`DOT_ID`) | Distinto | `dim_airline` se une por el código `Reporting_Airline`; OH reúne a Comair (2010) y PSA (2018-2020) en una fila. Siguiente paso: usar `DOT_ID_Reporting_Airline` como llave, que distingue a las dos empresas, y reconstruir la tabla de hechos |
| Clima externo para las preguntas 24 y 25 | Hecho en los modelos | El Data Analyst unió el clima diario observado de NOAA GHCN-Daily a los modelos, con la estación más cercana a cada aeropuerto según `airport_coords.csv` (capítulo 7). No se cargó a la base ni al dashboard. Siguiente paso: una tabla `ref.clima_diario` unida a la tabla de hechos por aeropuerto y fecha |

## 9. Manual técnico

### 9.1 Requisitos

- Docker y Docker Compose; Git.
- Disco: unos 45 GB libres para los ZIP, los Parquet y la base completa.
- RAM: 16 GB recomendados (con 8 GB, bajar `shared_buffers` a 2 GB en `docker-compose.yml`).

### 9.2 Instalación y carga completa

1. Clonar el repositorio y crear el archivo de credenciales: `git clone https://github.com/Aldair1994/proyecto-bts-grupo2` y `cp .env.example .env` (cambiar la contraseña).
2. Levantar la base: `docker compose up -d db`. La primera vez crea los esquemas y las particiones.
3. Construir la imagen del ETL: `docker compose --profile etl build`.
4. Correr el pipeline completo: `docker compose --profile etl run --rm etl python etl/run_pipeline.py --start 2010 --end 2020`.
5. Verificar: `raw.load_log` debe tener 132 meses y 67,249,397 filas, y correr `sql/quality/checks.sql` (la parte 4 compara la cuarentena por regla con lo esperado).

### 9.3 Operación

- **Correr un solo paso**: agregar `--steps` con uno o varios de `download`, `parquet`, `load`, `reference`, `star`, `marts` y `cuarentena`.
- **Repartir la carga entre dos personas**: cada una corre su rango de años con `--start` y `--end`; después, una sola corre `--steps reference star marts`.
- **Recargar un mes**: `python etl/p3_load_raw.py --start 2015 --end 2015 --force` y luego reconstruir ese año con el paso `star`.
- **Agregar una columna de BTS**: editarla en `etl/config.py` y en `sql/init/01_raw_flights.sql`, y regenerar desde el paso `parquet`.
- **Procesos largos**: dentro de `tmux`, para que no se detengan si se corta la conexión.
- **Bitácora**: `data/logs/pipeline_AAAAMMDD.log`.

### 9.4 Conexión para análisis y dashboard

- **DBeaver**: conexión PostgreSQL a `localhost:5432`, base `bts`, con la opción “Use SSH Tunnel” hacia el servidor y autenticación por llave.
- **Power BI**: abrir el túnel con `ssh -N -L 5433:localhost:5432 ubuntu@<servidor>` y conectar a `localhost:5433` en modo **Importar**, solo con las vistas del esquema `mart`. También se pueden cargar los CSV de `docs/mart_*.csv` sin servidor.
