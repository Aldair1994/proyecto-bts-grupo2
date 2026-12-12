# Changelog

Formato de versiones: MAYOR.MENOR.PARCHE. Mayor si cambia el esquema, menor si cambia una regla o una definicion, parche si se corrige un dato.

## [1.0.0] - Data Administrator (borrador)

### Agregado
- `docs/Documento_CRISP-DM_Grupo2.docx` y `docs/generar_documento.py`: documento formal con Business Understanding, Data Understanding, gobierno de datos y lineamientos de Data Preparation.
- `docs/diccionario_datos.csv`: 53 campos de la fuente BTS con tipo, unidad, nulos esperados y su columna en `raw.flights`.
- `docs/eventos_externos.csv`: 30 eventos de 2010 a 2020 (pandemia, 737 MAX, huracanes, tormentas, fallas) para marcar o filtrar en el analisis.
- `docs/manifiesto_fuente.csv`: hash SHA-256 de los 132 zip mensuales de BTS (enero 2010 a diciembre 2020).
- `calidad/perfilado_calidad.py` y `calidad/diccionario.py`: reglas de calidad R01 a R13 sobre los zip de BTS.
- `docs/calidad/q_*.csv`: resultados de la corrida sobre los 132 archivos (67,249,397 vuelos).

### Hallazgos de la corrida de calidad
- Sin nulos en campos obligatorios, banderas invalidas, horas fuera de rango ni distancias no positivas.
- 4 duplicados de la clave natural, 969 vuelos normales sin dato de retraso, 352 con ArrDel15 incoherente, 2 con causas que no suman.
- 39,234 vuelos cancelados traen hora de salida (se cancelaron tras salir de la puerta); se conservan.
- Gate Return (FirstDepTime, TotalAddGTime, LongestAddGTime) vacio en 99.4 %.

### Cambiado
- `.gitignore`: se agregan excepciones para los CSV de `docs/` y `docs/calidad/`.

## [1.0.1] - Data Administrator

### Agregado
- `docs/catalogo_aerolineas.csv`: las 22 aerolíneas presentes en los datos, con tipo (tradicional, bajo costo, regional), anios de aparicion y fusiones.
- `sql/quality/checks.sql`: reglas R01 a R11 y conciliacion de filas por anio contra lo esperado segun los zip (67,249,397 filas). Sin correr todavia contra una base cargada.
- Seccion 3.7 del documento con el catalogo y sus advertencias.

## [1.0.2] - Data Administrator

### Cambiado
- `sql/quality/checks.sql`: la conciliacion por anio compara ahora los zip, `raw.load_log` y `raw.flights`, y marca cada anio como OK o REVISAR. Sin correr todavia contra una base cargada.
- `.gitignore`: se une con los cambios de `main` (lookups versionados y `data/logs/`).


## [1.1.0] - Data Administrator

### Agregado
- `calidad/verificar_descargas.py`: compara los zip descargados contra `docs/manifiesto_fuente.csv` y marca cada mes como OK, DISTINTO, CORRUPTO o FALTA.

## [1.1.1] - Data Administrator

### Corregido
- `docs/catalogo_aerolineas.csv`: el codigo OH son dos empresas (Comair en 2010, PSA Airlines en 2018-2020); antes figuraba solo como PSA. Se agrega la nota de anios sin datos en 9E, MQ y YV.
- Documento CRISP-DM, seccion 3.7: advertencia sobre codigos reutilizados y anios sin datos.

## [1.2.0] - Data Administrator

### Agregado
- `docs/calidad/servidor/`: evidencia de la verificacion de la carga (132 zips OK, `checks.sql` todo OK, 67,249,397 filas en raw y en la tabla de hechos).
- Documento CRISP-DM: verificacion de la carga en el servidor.

### Cambiado
- Definicion de `estado_vuelo`: se registra el valor `Sin dato` (352 vuelos operados sin `arr_del15`), implementado por Data Engineering en el commit `9b8209f`.
- `docs/columnas.md`: la cantidad de `Sin dato` es 352, no ~969.
- `sql/quality/checks.sql`: se corrige el comando de uso escrito en el encabezado.

## [2.0.0] - Data Administrator

Sube la version mayor porque cambio el esquema: capa nueva `mart` y columnas nuevas en las dimensiones. Recoge cambios de Data Engineering y del Data Analyst que no estaban registrados.

### Agregado
- Capítulo 10 del documento con las 10 páginas del dashboard de Power BI (`docs/dashboard/pagina-*.png`, generadas desde `dashboard/dashboard_bts_grupo2.pdf`).
- `docs/Documento_CRISP-DM_Grupo2.pdf`: exportación final del documento.
- Portada del documento con universidad, curso, fecha y la tabla de integrantes del grupo con carné y rol.
- `docs/Informe_final_Grupo2.docx` y `.pdf`: informe final del proyecto (resultados, decisiones, lecciones aprendidas y mejoras futuras), con su generador `docs/generar_informe_final.py`.
- Documento CRISP-DM: se alinearon cuatro frases con el resto del texto: 92 revisiones de conciliación (6.3.6), manifiesto con hash de NOAA existente (3.3), los 352 vuelos descritos como indicador de retraso incoherente (6.3.4) y objetivos de la sección 7.10.3 (cuatro cumplidos, uno parcial, dos no cumplidos).
- Esquema `mart` con ocho vistas materializadas (cinco originales y tres del PR 16: dos histogramas y el cruce aerolinea x aeropuerto; `sql/build/30_marts.sql`, paso `marts`). Los CSV de las cinco originales estan en `docs/mart_*.csv`.
- `dw.dim_airline`: columnas `tipo_aerolinea`, `anio_inicio` y `anio_fin`, desde el catalogo.
- Coordenadas y zona horaria de los 394 aeropuertos (`data/lookups/airport_coords.csv`; OurAirports y timezonefinder), 2026-11-29.
- Clima diario de NOAA GHCN-Daily para los modelos (`modelos/descargar_clima.py`, `data/lookups/airport_estacion_clima.csv`), descargado el 2026-11-30. No se carga a la base.
- `docs/manifiesto_clima.csv` y `modelos/manifiesto_clima.py`: hash SHA-256 de los 411 archivos de NOAA usados (2 catálogos de GHCN-Daily y 409 estaciones candidatas, 389 de ellas asignadas a algún aeropuerto); `--verificar` compara una descarga nueva contra el manifiesto.
- `docs/diccionario_derivados.csv`: columnas de `mart`, coordenadas, estaciones y clima.
- `docs/fuentes_aerolineas.csv` y `docs/fuentes_eventos.csv`: respaldo de la clasificacion y de los eventos, buscado con ayuda de IA. El Data Administrator reviso los enlaces de los eventos.
- Documento CRISP-DM: capitulos de Data Engineering y Data Analyst, acceso al servidor, uso de IA del Data Administrator y fuentes complementarias.
- `raw.cuarentena` y paso `cuarentena` del pipeline (`etl/p7_cuarentena.py`, `sql/build/40_cuarentena.sql`): guarda la clave de cada vuelo que falla R01, R02 o R04 a R10, con la regla y un detalle. No borra ni cambia `raw.flights`, la tabla de hechos ni el mart. `sql/quality/checks.sql` parte 4 compara la cuarentena con lo esperado.

### Cambiado
- `categoria_retraso`: el valor `A tiempo` pasa a `Sin retraso` (0 minutos o menos).
- `docs/eventos_externos.csv` (cambio menor de definicion): tras una auditoria de fechas hecha con Copilot Researcher, E06 termina el 2013-04-27, E10 queda con fin provisional el 2014-10-13, E19 va del 2018-01-11 al 2018-04-25, E24 pasa de ~95 % a 96.1 % y E25 se declara corte analitico del equipo.
- `docs/eventos_externos.csv` y `docs/fuentes_eventos.csv` (segunda auditoria con Copilot Researcher): E02, E03, E04, E05 y E23 se acortan al impacto meteorologico documentado; E27 pasa a 2014-02-11/13; E09, E17, E20 y E26 se dividen en E09A/B, E17A/B/C, E20A/B y E26A/B porque mezclaban fenomenos distintos (30 a 35 filas). Se agregan enlaces oficiales de NWS, WPC, NHC y Port Authority, revisados por el Data Administrator.
- `docs/eventos_externos.csv` (cambio menor de definicion, propuesto en la revision del PR 15): columna `fin_impacto_operativo` para los eventos de clima. Es el ultimo dia despues de `fin` en que la tasa nacional de cancelacion diaria sigue por encima del percentil 90 de 2010-2019 (3.42 %), con tope de 7 dias; en tormentas seguidas (E09A/B, E26A/B) el impacto de A llega hasta el de B. La tasa es nacional: en eventos que pegan en pocos aeropuertos (E15, E17C, E20A, E20B, E23) la columna queda igual a `fin`. Es un dato empirico de contexto calculado con BTS, no un filtro de exclusion; `inicio` y `fin` no cambian.
- `docs/evidencia/auditoria_eventos_1.pdf` y `auditoria_eventos_2.pdf`: informes de Copilot Researcher que respaldan los cambios de fechas y los enlaces nuevos. Son el rastro de la auditoria; las fuentes oficiales siguen en `docs/fuentes_eventos.csv`.
- `docs/fuentes_aerolineas.csv`: PSA, Endeavor y Republic quedan respaldadas por el sitio oficial de cada empresa; Hawaiian sigue como criterio del equipo.
- Las consultas de analisis toman el tipo de aerolinea de `dw.dim_airline.tipo_aerolinea`.
- Documento CRISP-DM: seis objetivos (antes cinco), tabla de capas con `mart`, seccion 5.3 corregida (las aerolineas se unen por codigo, no por identificador numerico) y pendientes al dia.
