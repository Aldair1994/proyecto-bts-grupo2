#!/usr/bin/env python3
"""Genera Documento_CRISP-DM_Grupo2.docx (parte del Data Administrator) y docs/diccionario_datos.csv.
Uso (desde la raiz del repo): python docs/generar_documento.py   (requiere pandas y python-docx)
Si ya existen docs/calidad/q_*.csv (salida de calidad/perfilado_calidad.py), el informe de calidad las incluye."""
import sys
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

B = Path(__file__).resolve().parent.parent   # raiz del repo
sys.path.insert(0, str(B / "calidad"))
from diccionario import CAMPOS, DERIVADOS, DESC_MART, EVENTOS, LOOKUPS, REGLAS, VISTAS_MART, VISTAS_MART_NUEVAS  # noqa: E402

OUT = B / "docs" / "Documento_CRISP-DM_Grupo2.docx"
(B / "docs").mkdir(exist_ok=True)
_ev = pd.DataFrame(EVENTOS, columns=["id", "inicio", "fin", "tipo", "evento", "alcance", "tratamiento"])

# fin_impacto_operativo: ultimo dia, despues de fin, en que la tasa NACIONAL de cancelacion diaria sigue por encima del
# percentil 90 de 2010-2019. Solo eventos de clima y con tope de 7 dias. En tormentas seguidas (A/B) el impacto de A llega hasta el de B.
# Es un dato empirico de contexto (BTS, regla del equipo), no un filtro de exclusion.
_sd = pd.read_csv(B / "docs" / "mart_serie_diaria.csv", parse_dates=["fecha"])
_sd["tasa"] = _sd["vuelos_cancelados"] / _sd["vuelos_programados"] * 100
UMBRAL_CANCEL = float(_sd.loc[_sd["anio"] < 2020, "tasa"].quantile(0.9))
_tasa = _sd.set_index("fecha")["tasa"]


def _fin_operativo(r):
    if r["tipo"] != "Clima":
        return ""
    fin = pd.Timestamp(r["fin"])
    tope = fin + pd.Timedelta(days=7)
    cur = fin
    while cur < tope and _tasa.get(cur + pd.Timedelta(days=1), 0) >= UMBRAL_CANCEL:
        cur += pd.Timedelta(days=1)
    return cur.strftime("%Y-%m-%d")


_ev["fin_impacto_operativo"] = _ev.apply(_fin_operativo, axis=1)
_ev.to_csv(B / "docs" / "eventos_externos.csv", index=False, encoding="utf-8-sig")

import importlib.util  # noqa: E402

_cfg = B / "etl" / "config.py"
RAW_MAP = {}
if _cfg.exists():
    _sp = importlib.util.spec_from_file_location("etl_config", _cfg)
    _m = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(_m)
    RAW_MAP = {k: v[0] for k, v in _m.COLUMNS.items()}
N_RAW = len(RAW_MAP)
pd.DataFrame([c + (RAW_MAP.get(c[0], "no se carga"),) for c in CAMPOS],
             columns=["campo_bts", "tipo_sql", "categoria_bts", "descripcion", "unidad_formato", "nulos_esperados", "uso", "columna_en_raw_flights"]
             ).to_csv(B / "docs" / "diccionario_datos.csv", index=False, encoding="utf-8-sig")

# Diccionario de datos derivados: las columnas de las vistas mart salen del encabezado de sus CSV.
_derivados = []
for _v in VISTAS_MART:
    for _c in pd.read_csv(B / "docs" / f"mart_{_v}.csv", nrows=0).columns:
        _derivados.append((f"mart.{_v}", _c, DESC_MART[_c], "sql/build/30_marts.sql"))
for _v, _cols in VISTAS_MART_NUEVAS.items():
    for _c in _cols:
        _derivados.append((f"mart.{_v}", _c, DESC_MART[_c], "sql/build/30_marts.sql"))
pd.DataFrame(_derivados + DERIVADOS, columns=["conjunto", "campo", "descripcion", "origen"]
             ).to_csv(B / "docs" / "diccionario_derivados.csv", index=False, encoding="utf-8-sig")

doc = Document()
s = doc.sections[0]
s.left_margin = s.right_margin = Cm(2.5)
s.top_margin = s.bottom_margin = Cm(2.3)
st = doc.styles["Normal"]
st.font.name = "Arial"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for nombre, tam in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
    h = doc.styles[nombre]
    h.font.name, h.font.size, h.font.bold = "Arial", Pt(tam), True
    h.font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    h.paragraph_format.space_before = Pt(14 if nombre == "Heading 1" else 10)


def p(texto, italica=False, centrado=False):
    par = doc.add_paragraph()
    r = par.add_run(texto)
    r.italic = italica
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centrado else WD_ALIGN_PARAGRAPH.JUSTIFY
    return par


def lista(items):
    for t in items:
        doc.add_paragraph(t, style="List Bullet")


def sombrear(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), color)
    tcPr.append(sh)


def tabla(encabezado, filas, anchos=None, tam=8.5):
    t = doc.add_table(rows=1, cols=len(encabezado))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, e in enumerate(encabezado):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(e)
        r.bold, r.font.size = True, Pt(tam)
        sombrear(c, "D9E2F3")
    for fila in filas:
        cs = t.add_row().cells
        for i, v in enumerate(fila):
            cs[i].text = ""
            cs[i].paragraphs[0].add_run(str(v)).font.size = Pt(tam)
            cs[i].paragraphs[0].paragraph_format.space_after = Pt(0)
    if anchos:
        for fila in t.rows:
            for i, w in enumerate(anchos):
                fila.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def toc():
    par = doc.add_paragraph()
    r = par.add_run()
    for tipo, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), (None, "Clic derecho y Actualizar campo para ver el indice."), ("end", None)):
        if tipo:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)
        elif txt.startswith("TOC"):
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)
        else:
            tt = OxmlElement("w:t")
            tt.text = txt
            r._r.append(tt)


# ------------------------------------------------------------------ portada
for _ in range(2):
    doc.add_paragraph()
p("Universidad de San Carlos de Guatemala", centrado=True)
p("Escuela de Estudios de Postgrado, Maestría en Ingeniería en Ciencias de la Computación", centrado=True)
p("Curso: Introducción al Análisis de Datos", centrado=True)
doc.add_paragraph()
p("Proyecto integrador de Análisis de Datos (CRISP-DM)", centrado=True).runs[0].font.size = Pt(20)
p("Vuelos comerciales de Estados Unidos, 2010 a 2020", centrado=True).runs[0].font.size = Pt(14)
p("Fuente: Bureau of Transportation Statistics, TranStats (On-Time Reporting Carrier)", italica=True, centrado=True)
doc.add_paragraph()
p("Grupo 2", centrado=True).runs[0].bold = True
tabla(["Integrante", "Carné", "Rol"], [
    ("Andoni Aldair Rojas Alvarez", "201213180", "Data Engineering"),
    ("Edwin Antonio López Ordóñez", "200313430", "Data Engineering"),
    ("Mynor Joel Lombardo Molina Guevara", "201503392", "Data Analyst"),
    ("Melani Alejandra López de la Roca", "201900172", "BI Analyst"),
    ("Marvin Ariel Lau Aspurez", "009515820", "Data Administrator"),
], anchos=[8.0, 3.0, 5.0], tam=10)
doc.add_paragraph()
p("Diciembre de 2026", centrado=True)
doc.add_page_break()
doc.add_heading("Contenido", 1)
toc()
doc.add_page_break()

# ------------------------------------------------------------------ 1
doc.add_heading("1. Cómo leer este documento", 1)
p("Este es el documento formal CRISP-DM del grupo 2, y quien lo lidera es el Data Administrator. Los capítulos 1 a 5 son de ese "
  "rol: Business Understanding, diccionario de datos, metadatos, calidad, gobierno y lineamientos de preparación. El capítulo 6 "
  "es de Data Engineering y el 7 del Data Analyst. Al final van el uso de inteligencia artificial y los pendientes del Data Administrator.")
tabla(["Fase CRISP-DM", "Peso", "Qué aporta el Data Administrator"], [
    ("Business Understanding", "10 %", "Redacción del documento, supuestos, riesgos y restricciones de datos"),
    ("Data Understanding", "15 %", "Inventario de fuentes, diccionario de datos, informe de calidad"),
    ("Data Preparation", "20 %", "Reglas de limpieza y validación, definición de variables derivadas, cuarentena"),
    ("Modelo en estrella", "20 %", "Convenciones de nombres, llaves y metadatos de cada tabla"),
    ("Dashboard", "15 %", "Definición oficial de cada KPI para que el tablero y los datos coincidan"),
    ("Análisis final e insights", "20 %", "Trazabilidad: toda cifra citada se puede rastrear a su versión del dataset"),
], anchos=[4.2, 1.6, 10.2])

# ------------------------------------------------------------------ 2
doc.add_heading("2. Business Understanding", 1)
doc.add_heading("2.1 Problema y objetivos del negocio", 2)
p("Un retraso en un vuelo le cuesta tiempo al pasajero y plata a la aerolínea y al aeropuerto. Las autoridades reportan miles "
  "de millones de minutos perdidos cada año, pero la información viene en archivos mensuales de más de cien columnas que nadie "
  "lee completos. Nuestro trabajo es convertir once años de ese reporte (2010 a 2020) en un modelo ordenado y en un tablero que "
  "responda dónde, cuándo y con quién se atrasan más los vuelos. Los usuarios del resultado son un analista de operaciones de "
  "una aerolínea o de un aeropuerto, y un pasajero frecuente que quiere decidir con qué aerolínea y a qué hora viajar.")
p("Trabajamos seis objetivos, dos más de los cuatro mínimos que pide el curso. Las metas, propuestas por el Data Analyst y "
  "validadas por el equipo, y su estado están en el capítulo 7.")
tabla(["Id", "Objetivo", "Indicador de referencia"], [
    ("O1", "Identificar los aeropuertos con mayor incidencia de retrasos", "Porcentaje de salidas con 15 minutos o más de retraso por aeropuerto y puntualidad de llegada por destino"),
    ("O2", "Determinar patrones estacionales en los vuelos", "Puntualidad y retraso por mes, día de la semana, franja horaria y feriado"),
    ("O3", "Calcular qué aerolíneas tienen mejor desempeño puntual", "Porcentaje de llegadas a tiempo (menos de 15 minutos de retraso) por aerolínea, separado por tipo"),
    ("O4", "Analizar el impacto del clima y la geografía en los retrasos", "Participación de cada causa en los minutos de retraso, por mes, estado y distancia"),
    ("O5", "Reducir la incertidumbre sobre cancelaciones y desvíos", "Tasa de cancelación y de desvío; precisión y recall del modelo de cancelación"),
    ("O6", "Cuantificar el efecto de COVID-19 en 2020", "Variación de vuelos, cancelación y puntualidad de 2020 frente a los mismos meses de 2019"),
], anchos=[1.1, 6.4, 8.5])
doc.add_heading("2.2 Definición oficial de los KPI iniciales", 2)
p("Dejamos cada KPI definido una sola vez, con su fórmula, para que el modelo, el dashboard y el informe digan lo mismo. "
  "Un vuelo cuenta como retrasado cuando llega o sale con 15 minutos o más sobre lo programado, que es el umbral que usa el propio BTS.")
tabla(["KPI", "Fórmula", "Universo"], [
    ("Puntualidad de llegada", "Vuelos con ArrDelay < 15 / vuelos operados", "Vuelos no cancelados ni desviados"),
    ("Puntualidad de salida", "Vuelos con DepDelay < 15 / vuelos operados", "Vuelos no cancelados ni desviados"),
    ("Retraso promedio de llegada", "Promedio de ArrDelayMinutes", "Vuelos no cancelados ni desviados"),
    ("Tasa de cancelación", "Vuelos con Cancelled = 1 / vuelos programados", "Todos los registros"),
    ("Tasa de desvío", "Vuelos con Diverted = 1 / vuelos programados", "Todos los registros"),
    ("Participación por causa", "Minutos de cada causa / suma de minutos de las cinco causas", "Vuelos con ArrDelay >= 15"),
], anchos=[4.2, 7.3, 4.5])
doc.add_heading("2.3 Preguntas de negocio", 2)
lista([
    "¿Cuáles son los 20 aeropuertos con más retrasos de salida y cambia ese ranking entre 2010 y 2020?",
    "¿En qué meses y franjas del día se concentran los retrasos? ¿Hay diferencia clara entre viernes y martes?",
    "¿Qué aerolíneas son más puntuales y cuánto pesa el tamaño de la aerolínea en ese resultado?",
    "¿Qué proporción del retraso viene de causas que la aerolínea controla (CarrierDelay, LateAircraftDelay) frente al clima y el espacio aéreo?",
    "¿Los estados del noreste pierden más minutos por clima que los del sur? ¿Y en invierno?",
    "¿Cómo se comportó la puntualidad en 2020, cuando el tráfico cayó casi a la mitad?",
    "¿Cuánto cambia la puntualidad según la distancia del vuelo?",
])
doc.add_heading("2.3.1 Lista de requerimientos analíticos", 3)
lista([
    "Detalle diario por vuelo con los 11 años completos, sin muestreos.",
    "Dimensiones de aerolínea, aeropuerto y fecha con sus nombres descriptivos (tablas Get Lookup).",
    "Calendario de feriados de Estados Unidos para el análisis estacional.",
    "Bandera de atípicos en lugar de borrar registros, para poder filtrar en el reporte.",
    "Dashboard con filtros por fecha, aerolínea y aeropuerto, y mapa por aeropuerto.",
])
doc.add_heading("2.4 Evaluación de la situación", 2)
tabla(["Aspecto", "Situación"], [
    ("Fuentes", "BTS TranStats, tabla On-Time Reporting Carrier; tablas Get Lookup para aerolíneas, aeropuertos y causas de cancelación"),
    ("Permisos y privacidad", "Datos públicos y agregados por vuelo, sin información de pasajeros. No hay datos personales"),
    ("Volumen", "67.2 millones de registros en 132 archivos mensuales (3.2 GB comprimidos)"),
    ("Infraestructura", "Base en contenedor Docker, pipeline en Python y SQL, dashboard en Looker Studio, Power BI o Tableau"),
    ("Costo", "Cero en licencias; el costo real es tiempo de descarga y espacio en disco (varios GB descomprimidos)"),
    ("Dependencias", "El sitio de BTS debe estar disponible; el modelo en estrella depende de que la limpieza cierre primero"),
], anchos=[3.8, 12.2])
doc.add_heading("2.5 Supuestos, riesgos y restricciones", 2)
tabla(["Riesgo o supuesto", "Impacto", "Mitigación"], [
    ("Volumen de 65 millones de filas en una laptop", "Alto: se traba la carga y el dashboard", "Cargar por mes con COPY, índices al final, agregados precalculados para el tablero"),
    ("Cambios de aerolíneas por fusiones (US Airways con American, Virgin America con Alaska, entre otras)", "Medio: series por aerolínea con quiebres", "Documentar las fusiones en dim_airline y analizar con la aerolínea tal como reporta BTS cada año"),
    ("Las horas vienen en hora local, sin zona", "Medio: no se pueden comparar horas entre costas sin convertir", "Mapa aeropuerto a zona horaria y columna en UTC en la capa limpia"),
    ("Causas de retraso solo vienen para llegadas con 15 minutos o más", "Medio: no se pueden promediar causas sobre todos los vuelos", "Definir el universo en cada KPI y avisarlo en el dashboard"),
    ("2020 es atípico por la pandemia", "Alto: sesga tendencias y los modelos", "Descargar 2020 completo, perfilarlo aparte, reportar con y sin ese año y usar dim_fecha.periodo_covid como variable"),
    ("Cambios de definición de columnas en el período", "Bajo", "Comparar esquemas mensuales antes de cargar"),
], anchos=[5.6, 4.4, 6.0])
doc.add_heading("2.6 Plan de trabajo por rol", 2)
tabla(["Entregable de fase", "Responsable principal", "Apoyo"], [
    ("Documento Business Understanding, Canvas Data Product", "Data Administrator", "BI Analyst"),
    ("Inventario de fuentes, diccionario, informe de calidad", "Data Administrator", "Data Analyst (EDA)"),
    ("Scripts ETL y dataset limpio", "Data Engineering", "Data Administrator (reglas)"),
    ("Modelo en estrella y carga en Docker", "Data Engineering", "BI Analyst (diseño)"),
    ("KPI, wireframes y dashboard", "BI Analyst", "Data Administrator (definiciones)"),
    ("Hallazgos, insights y modelos (3 mínimos)", "Data Analyst", "Todo el equipo"),
], anchos=[7.0, 4.6, 4.4])
doc.add_heading("2.7 Canvas Data Product", 2)
tabla(["Bloque", "Contenido"], [
    ("Usuarios", "Analistas de operaciones de aerolíneas y aeropuertos; pasajeros frecuentes"),
    ("Problema", "Los retrasos se reportan en archivos enormes y no se ven patrones sin un modelo ordenado"),
    ("Producto de datos", "Modelo estrella en SQL, dataset limpio y dashboard público de puntualidad 2010 a 2020"),
    ("Fuentes", "BTS On-Time Reporting Carrier, tablas Get Lookup, calendario de feriados federales, lista de aeropuertos FAA (opcional), clima (opcional)"),
    ("Métricas de éxito", "KPI del dashboard iguales a los calculados directo de la fuente; ranking reproducible"),
    ("Riesgos", "Volumen, fusiones de aerolíneas, horas locales, año 2020"),
    ("Responsables", "Grupo 2: un Data Administrator, un BI Analyst, un Data Analyst y Data Engineering"),
], anchos=[3.8, 12.2])

# ------------------------------------------------------------------ 3
doc.add_heading("3. Data Understanding", 1)
doc.add_heading("3.1 Inventario de fuentes", 2)
tabla(["Fuente", "Contenido", "Cobertura", "Método de obtención"], [
    ("BTS TranStats, On-Time Reporting Carrier", f"Un registro por vuelo, 109 columnas; el pipeline carga {N_RAW} en raw.flights", "Enero 2010 a diciembre 2020, 132 archivos mensuales", "Descarga mensual con etl/p1_download.py. El manifiesto con hash SHA-256 de cada archivo está en docs/manifiesto_fuente.csv"),
    ("BTS Get Lookup Table", "Descripción de aerolíneas, aeropuertos y causas de cancelación", "Vigente al día de descarga", "etl/p4_load_reference.py baja las de aerolíneas y aeropuertos; la descarga manual desde la interfaz BTS queda como respaldo (ver README)"),
    ("Feriados federales de EE. UU.", "Fechas de feriados", "2010 a 2020", "Se carga en el esquema ref con etl/p4_load_reference.py"),
    ("OurAirports y timezonefinder", "Coordenadas y zona horaria de los 394 aeropuertos", "Cargadas el 29 de noviembre de 2026", "Versionadas en data/lookups/airport_coords.csv"),
    ("NOAA GHCN-Daily", "Clima diario por estación cercana a cada aeropuerto; solo se usa en los modelos", "2010 a 2020, descargado el 30 de noviembre de 2026", "modelos/descargar_clima.py; la asignación de estaciones está en data/lookups/airport_estacion_clima.csv"),
], anchos=[3.8, 4.6, 3.8, 3.8])
p("El BTS publica estos datos en dominio público y los reportan las aerolíneas con al menos 1 % de los ingresos nacionales de "
  "pasajeros, así que no cubre a las aerolíneas pequeñas. Es una limitación que mencionamos en las conclusiones.")
doc.add_heading("3.2 Diccionario de datos", 2)
p("Elegimos los campos de las ocho categorías que pide el enunciado. Cada uno trae su tipo SQL propuesto, la unidad y si se "
  "esperan nulos, porque en esta fuente un nulo casi siempre tiene una explicación de negocio (por ejemplo, un vuelo cancelado "
  "no tiene hora de llegada). La última columna dice cómo se llama el campo en raw.flights, o 'no se carga' cuando el ETL no lo "
  "trae. El mismo contenido se entrega en docs/diccionario_datos.csv, y docs/columnas.md tiene la justificación de cada columna que carga el pipeline.")
cats = {}
for c in CAMPOS:
    cats.setdefault(c[2], []).append(c)
for cat, campos in cats.items():
    doc.add_heading(cat, 3)
    tabla(["Campo BTS", "Tipo SQL", "Descripción", "Unidad", "Nulos", "En raw.flights"],
          [(c[0], c[1], c[3], c[4], c[5], RAW_MAP.get(c[0], "no se carga")) for c in campos], anchos=[3.2, 1.8, 4.8, 2.0, 2.2, 2.6], tam=7.5)
doc.add_heading("Tablas Get Lookup y su destino", 3)
tabla(["Lookup BTS", "Se une con", "Destino en el modelo"], LOOKUPS, anchos=[4.0, 6.5, 5.5])
doc.add_heading("Datos derivados y complementarios", 3)
p("Además de los campos de BTS, el proyecto usa datos que se calculan o que vienen de otras fuentes. Sus columnas están descritas "
  "una por una en docs/diccionario_derivados.csv.")
tabla(["Conjunto", "Grano", "Uso"], [
    ("mart.puntualidad_mensual_aerolinea", "Mes y aerolínea", "Dashboard e informe"),
    ("mart.aeropuerto_mensual", "Mes, aeropuerto y rol", "Dashboard y mapa"),
    ("mart.patron_dia_hora", "Mes, día de la semana y hora", "Dashboard"),
    ("mart.serie_diaria", "Día", "Dashboard"),
    ("mart.rutas_anual", "Año y ruta", "Dashboard"),
    ("mart.histograma_retraso_llegada", "Año, aerolínea y minuto de retraso", "Dashboard (R4, KPI-2)"),
    ("mart.histograma_duracion_diferencia", "Año, aerolínea y minuto de diferencia de duración", "Dashboard (KPI-6)"),
    ("mart.aerolinea_aeropuerto_anual", "Año, aerolínea, aeropuerto y rol", "Dashboard (R12)"),
    ("Coordenadas y zona horaria", "Aeropuerto", "dim_airport, mapa y asignación de estaciones"),
    ("Clima diario de NOAA", "Aeropuerto y día", "Modelos de las preguntas 24 y 25; no está en la base"),
], anchos=[6.0, 4.4, 5.6])

doc.add_heading("3.3 Metadatos técnicos y de negocio", 2)
tabla(["Metadato", "Valor"], [
    ("Nombre del conjunto", "bts_ontime_g2_2010_2020"),
    ("Propietario del dato", "Bureau of Transportation Statistics, U.S. Department of Transportation"),
    ("Custodio en el proyecto", "Data Administrator, grupo 2"),
    ("Granularidad", "Un vuelo programado por fila"),
    ("Clave natural", "FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline + Origin + Dest + CRSDepTime"),
    ("Frecuencia de actualización de la fuente", "Mensual; para este proyecto el corte es estático (2010 a 2020)"),
    ("Codificación y formato", "CSV dentro de ZIP, UTF-8, separador coma, fechas AAAA-MM-DD, horas hhmm local"),
    ("Clasificación", "Público, sin datos personales"),
    ("Licencia y cita", "Dominio público; se cita como Bureau of Transportation Statistics (2024), TranStats Data Library"),
], anchos=[5.0, 11.0])
p("Fuentes complementarias:")
tabla(["Fuente", "Condiciones y cita", "Cómo queda registrada la versión"], [
    ("OurAirports", "Dominio público, según lo anotado por Data Engineering", "El CSV resultante está versionado en Git"),
    ("NOAA GHCN-Daily", "El archivo readme del conjunto no declara una licencia; pide citar a Menne et al. (2012) y el conjunto de datos", "Fecha de descarga 30 de noviembre de 2026. Los datos no se suben y todavía no hay manifiesto con hash, así que una descarga posterior podría no coincidir"),
], anchos=[3.2, 6.4, 6.4])
doc.add_heading("3.4 Observaciones sobre la fuente que afectan el análisis", 2)
lista([
    "Las horas vienen en hora local y en formato hhmm como entero. Medianoche puede aparecer como 2400 y las horas menores a 1000 pierden el cero a la izquierda.",
    "Un retraso negativo significa adelanto. Por eso la fuente trae también DepDelayMinutes y ArrDelayMinutes, que llegan a cero como mínimo.",
    "Los vuelos cancelados no traen horas reales ni retrasos, y los desviados no traen llegada. Esos nulos son legítimos y no se imputan.",
    "Las cinco columnas de causa de retraso solo se llenan cuando la llegada se atrasó 15 minutos o más.",
    "Las aerolíneas se fusionan en el período (por ejemplo Continental con United, AirTran con Southwest, US Airways con American, Virgin America con Alaska). Comparar una aerolínea entre 2010 y 2020 sin tomar eso en cuenta engaña.",
    "El año 2020 es el primer año de la pandemia y trae una caída fuerte del tráfico y un salto de cancelaciones desde marzo. Esos valores son reales, así que no se tratan como errores: 2020 se descarga completo aunque el resto sea muestra, se perfila aparte y se reporta con y sin ese año.",
])
doc.add_heading("3.5 Informe de calidad de datos", 2)
p("Medimos la calidad con trece reglas agrupadas por dimensión. Cada regla está implementada en calidad/perfilado_calidad.py y "
  "genera su conteo por archivo mensual, de modo que cualquier problema se rastrea hasta el mes que lo trae.")
tabla(["Id", "Dimensión", "Regla", "Tratamiento"], REGLAS, anchos=[1.0, 2.6, 7.4, 5.0], tam=8)
resumen = B / "docs" / "calidad" / "q_resumen_reglas.csv"
nulos = B / "docs" / "calidad" / "q_nulos_por_columna.csv"
if resumen.exists():
    df = pd.read_csv(resumen)
    df.columns = ["Métrica", "Total", "% de filas"]
    doc.add_heading("Resultado de la corrida de calidad", 3)
    tabla(list(df.columns), [(r[0], f"{int(r[1]):,}", f"{r[2]:.4f}") for r in df.itertuples(index=False)], anchos=[7.0, 4.0, 4.0])
    if nulos.exists():
        nd = pd.read_csv(nulos)
        nd = nd[nd["nulos"] > 0].sort_values("nulos", ascending=False).head(20)
        doc.add_heading("Columnas con más nulos", 3)
        tabla(["Columna", "Nulos", "% de filas"], [(r[0], f"{int(r[1]):,}", f"{r[2]:.2f}") for r in nd.itertuples(index=False)], anchos=[7.0, 4.0, 4.0])
    doc.add_heading("Lectura de la corrida completa", 3)
    p("La corrida cubre los 132 archivos mensuales de enero de 2010 a diciembre de 2020: 67,249,397 vuelos en 4,018 días.", italica=True)
    lista([
        "La fuente viene bastante limpia. No hay nulos en los campos obligatorios, ni banderas inválidas, ni horas fuera de rango, ni distancias no positivas. Hay 4 duplicados de la clave natural y 2 casos donde las causas no suman el retraso de llegada.",
        "Hay 969 vuelos normales sin dato de retraso (0.0014 %) y 352 donde ArrDel15 no coincide con ArrDelay (0.0005 %). Son pocos. En el modelo en estrella, los 352 sin ArrDel15 quedan con estado_vuelo 'Sin dato'; la cuarentena (sección 6) los aparta en raw.cuarentena sin quitarlos de la base.",
        "La regla R06 salió más estricta que la realidad. 39,234 vuelos cancelados (0.058 % del total, entre 600 y 1,200 por mes) sí traen hora de salida, porque se cancelaron después de salir de la puerta. No es error de captura: se conservan y se marcan con una bandera, no se rechazan.",
        "Los nulos grandes son legítimos. Las cinco causas de retraso vienen vacías en 82.1 % de los registros porque solo aplican a llegadas con 15 minutos o más. CancellationCode viene vacío en 98.1 % porque solo aplica a cancelados. ArrDelay vacío en 2.17 % corresponde a los cancelados y desviados.",
        "Las tres columnas de Gate Return (FirstDepTime, TotalAddGTime, LongestAddGTime) están vacías en 99.4 % de las filas. Que estén casi siempre vacías es lo esperado: solo traen valor los vuelos que regresaron a la puerta, unos 400 mil. Si la pregunta de regresos a puerta se queda en la lista final se conservan; si se descarta, no hace falta usarlas en el modelo en estrella ni en el dashboard.",
        "Se cancelaron 1,302,027 vuelos (1.94 %) y se desviaron 156,836 (0.23 %). Entre 2010 y 2019 la cancelación anual va de 1.17 % (2016) a 2.18 % (2014). En 2020 sube a 5.99 %, con 281,034 vuelos cancelados.",
        "El volumen anual baja de 7.4 millones de vuelos en 2019 a 4.7 millones en 2020. La tasa diaria de cancelación antes de 2020 tiene mediana de 0.87 %. Entre el 20 de marzo y el 10 de abril de 2020 va de 19.9 % a 53.2 %, con el pico del 30 de marzo. Esto confirma con datos el evento E24.",
        "Antes de 2020, los días más extremos son tormentas de invierno y huracanes: 33.6 % el 1 de febrero de 2011, 27.8 % el 29 de octubre de 2012 (Sandy), 27.5 % el 13 de febrero de 2014, 25.0 % el 14 de marzo de 2017 y 24.5 % el 23 de enero de 2016 (Jonas). Los eventos E26 a E30 se agregaron a la tabla porque el dato los mostró y no estaban en la lista inicial.",
        "El dato también confirma el vórtice polar del 6 de enero de 2014 (19 %), Irene el 28 de agosto de 2011 (20.8 %) y la falla de Southwest alrededor del 21 de julio de 2016. El 28 de enero de 2019 llega a 7.3 %, pero con estos datos no podemos separar el cierre de gobierno de otras causas; queda sin confirmar.",
    ])
    doc.add_heading("Verificación de la carga en el servidor", 3)
    p("El 26 de noviembre de 2026 comprobamos la base ya cargada (commit 9b8209f), en modo de solo lectura. La evidencia está en docs/calidad/servidor/.")
    tabla(["Control", "Resultado"], [
        ("Zips descargados contra el manifiesto SHA-256", "132 de 132 OK"),
        ("Filas por año: zip, raw.load_log y raw.flights", "11 de 11 años OK, con 12 meses cada uno"),
        ("Reglas de calidad y totales de control", "13 de 13 iguales a lo medido en la fuente"),
        ("raw.flights contra dw.fact_flights", "67,249,397 filas en ambas; diferencia 0"),
    ], anchos=[9.0, 7.0])
    p("La puntualidad se cita sobre vuelos operados (no cancelados ni desviados): 80.9 % en 2019 y 90.2 % en 2020. Sobre vuelos "
      "programados da 79.2 % y 84.6 %. El alza de 2020 coincide con la caída del tráfico, pero estas consultas no demuestran la causa.")
else:
    p("[PENDIENTE] Aquí se insertan los conteos de cada regla y el porcentaje de nulos por columna. Se llenan al correr "
      "00_descarga_bts.py, luego 01_perfilado_calidad.py, y regenerar este documento.", italica=True)

doc.add_heading("3.6 Eventos externos del período 2010 a 2020", 2)
p("Revisamos qué pasó en esos once años fuera de la operación normal de las aerolíneas. Sobre terrorismo la respuesta es corta: "
  "en este período no hubo en Estados Unidos un ataque que paralizara el espacio aéreo como el del 11 de septiembre de 2001, que "
  "queda fuera de nuestro rango. Lo que sí hubo fueron incidentes locales de seguridad, como el tiroteo en LAX en 2013 y el de Fort "
  "Lauderdale en 2017, que cerraron terminales por horas. Los marcamos, pero no justifican cortar la serie.")
p("Lo que de verdad mueve los datos son otras cosas: la pandemia de 2020, la suspensión de los Boeing 737 MAX desde marzo de 2019, "
  "el cierre de gobierno de diciembre de 2018 a enero de 2019, huracanes y tormentas de invierno grandes, fallas informáticas de "
  "Southwest y Delta en 2016, el incendio del centro de control de Chicago en 2014, y cambios regulatorios y corporativos que "
  "alteran las series. Dos de ellos merecen atención especial. La regla de la demora en pista de tres horas, vigente desde abril de "
  "2010, hace que las aerolíneas cancelen vuelos antes de arriesgar la multa, así que la tasa de cancelación de 2010 no es "
  "comparable del todo con la de años anteriores. Y la suspensión del 737 MAX se traslapa con la pandemia, de modo que en 2020 "
  "hay que separar los dos efectos por aerolínea antes de atribuirle todo al COVID.")
p("Las fechas las armamos con fuentes de referencia general y las confirmamos con los datos: el script de calidad generó "
  "q_cancelaciones_diarias.csv, y un evento real tiene que verse como un pico de cancelaciones ese mismo día. Si una fecha no "
  "aparece en el dato, se corrige o se descarta. El mismo contenido está en docs/eventos_externos.csv.")
_fe = pd.read_csv(B / "docs" / "fuentes_eventos.csv", encoding="utf-8-sig").drop_duplicates("id")
_tf = _fe["tipo_fuente"].value_counts()
p("Como la primera versión de la lista no citaba fuentes, después buscamos un respaldo para cada evento con ayuda de inteligencia "
  f"artificial. Los enlaces están en docs/fuentes_eventos.csv: la fuente principal es oficial en {_tf.get('Oficial', 0)} eventos, de la "
  f"empresa afectada en {_tf.get('Empresa', 0)} y secundaria en {_tf.get('Secundaria', 0)}. El Data Administrator abrió y revisó los "
  "enlaces, y una auditoría posterior de las fechas, hecha con Copilot Researcher, corrigió cinco eventos: E06 (termina el 27 de abril de 2013), E10 (fin provisional "
  "el 13 de octubre de 2014), E19 (del 11 de enero al 25 de abril de 2018), E24 (caída de 96.1 % en abril de 2020 y emergencia "
  "proclamada el 13 de marzo) y E25 (julio es un corte analítico del equipo, no un inicio oficial).")
p("Una segunda auditoría con Copilot Researcher revisó las tormentas, los huracanes y los incidentes de aeropuerto. Acortó E02, E03, E04, "
  "E05 y E23 al impacto meteorológico documentado, y dividió los eventos que mezclaban fenómenos distintos: E09 (tormenta y frío ártico), "
  "E17 (Harvey, Irma y María), E20 (Florence y Michael) y E26 (dos tormentas de febrero de 2010). Por eso la tabla pasa de 30 a "
  "35 filas. E27 se corrigió a 11-13 de febrero, y E13, E15, E30, E08 y E16 quedaron confirmados. Como intervalo principal usamos "
  "el impacto en Estados Unidos y no la vida completa del ciclón. El Data Administrator revisó también los enlaces nuevos.")
p("Los datos de cancelación mostraron que en E02, E03, E04 y E05 los días recortados todavía tenían cancelaciones muy altas, así que "
  "agregamos la columna fin_impacto_operativo a docs/eventos_externos.csv. Es el último día, después de fin, en que la tasa diaria de cancelación "
  f"sigue por encima del percentil 90 de 2010 a 2019 ({UMBRAL_CANCEL:.2f} %), con tope de 7 días y solo en eventos de clima. "
  "Para Sandy (E05) da el 1 de noviembre de 2012. Es un dato empírico de contexto, calculado con BTS, y no un filtro de exclusión: usarlo para "
  "excluir días tomaría el criterio del mismo dato que se quiere explicar. La tasa es nacional, así que en eventos regionales como Sandy en Nueva York "
  "el impacto local puede durar más de lo que muestra el promedio; por eso en E15, E17C, E20A, E20B y E23, que pegaron en pocos aeropuertos, la tasa nacional nunca pasa del umbral y la columna queda igual a fin. "
  "En las tormentas seguidas, el impacto de E09A llega hasta el de E09B (8 de enero de 2014) y el de E26A hasta el de E26B (13 de febrero de 2010), así que conviene no contar dos veces esos días. "
  "Las fechas inicio y fin siguen siendo las meteorológicas con fuente.")
p("Quedan con reservas el fin de E12 y el intervalo de Delta en E14, que no tienen fuente primaria; la duración de 11 horas del apagón "
  "de E18; la fecha de fin de E10; y la recuperación de E05 del 31 de octubre al 2 de noviembre, que necesita una fuente de reapertura. "
  "De E08 y E16 no hay hora de normalización. Las cifras de cancelación de E26 a E30 salen de nuestros datos y no de esas fuentes.")
tabla(["Id", "Inicio", "Fin", "Tipo", "Evento", "Tratamiento"],
      [(e[0], e[1], e[2], e[3], e[4], e[6]) for e in EVENTOS], anchos=[1.0, 2.0, 2.0, 2.2, 5.6, 3.6], tam=7.5)
p("Proponemos guardar esta tabla como ref_eventos_externos y unirla a dim_fecha con una columna es_evento (0/1) y otra evento_id. "
  "Así Data Analyst puede incluir o excluir esos días con un filtro, sin borrar nada de la fuente.")

doc.add_heading("3.7 Catálogo de aerolíneas", 2)
p("BTS no clasifica a las aerolíneas, así que armamos un catálogo con las 22 que aparecen en los datos: tradicionales, de bajo costo "
  "y regionales. La clasificación es criterio del equipo a partir del modelo de negocio conocido de cada aerolínea, no una "
  "categoría oficial, y está en docs/catalogo_aerolineas.csv. Sirve para la pregunta de aerolíneas de bajo costo contra tradicionales.")
_fa = pd.read_csv(B / "docs" / "fuentes_aerolineas.csv", encoding="utf-8-sig")
_n_resp = int((_fa["respaldo"] == "Respaldada").sum())
p("Después buscamos fuentes para esa clasificación, con ayuda de inteligencia artificial. De las 22 aerolíneas, "
  f"{_n_resp} tienen respaldo: el informe del Inspector General del Departamento de Transporte (2012), el estudio de Hüschelrath y "
  "Müller (2011) o, para PSA, Endeavor y Republic, el sitio oficial de la propia empresa, que es una página actual y no prueba cada "
  "año. Hawaiian no tiene respaldo: ninguna fuente la declara tradicional, de bajo costo o híbrida, y su categoría es criterio del equipo.")
p("Las categorías también cambian con el tiempo. Spirit describe su modelo como de ultra bajo costo en su informe anual de 2019, y un "
  "informe de la GAO de 2026 le da esa etiqueta a Spirit, Frontier y Allegiant. Para Frontier y Allegiant no se encontró un documento de "
  "la época que use esa etiqueta, así que el catálogo las deja como bajo costo, igual que a Spirit. El detalle por aerolínea está en "
  "docs/fuentes_aerolineas.csv. Las consultas de análisis y el dashboard toman el tipo de este catálogo, así que un cambio aquí mueve "
  "sus resultados después de recargar la base.")
cat = pd.read_csv(B / "docs" / "catalogo_aerolineas.csv")
tabla(["Código", "Aerolínea", "Tipo", "Años en los datos", "Vuelos", "Nota"],
      [(r.reporting_airline, r.nombre_comun, r.tipo_aerolinea,
        f"{r.anio_inicio_en_datos} a {r.anio_fin_en_datos}", f"{int(r.vuelos_2010_2020):,}", "" if pd.isna(r.nota) else r.nota)
       for r in cat.itertuples()], anchos=[1.3, 3.6, 2.0, 2.2, 2.2, 4.7], tam=7.5)
p("Cuatro cosas afectan cualquier comparación entre aerolíneas. Spirit solo aparece desde 2015, y Allegiant y Republic desde 2018, "
  "porque BTS solo recoge a las que superan cierto tamaño; comparar 2010 contra 2020 por aerolínea deja fuera a esas. Varias "
  "desaparecen por fusión (Continental, AirTran, US Airways, Virgin America, ExpressJet). Y los regionales (SkyWest, Envoy, Endeavor, "
  "PSA, Mesa, Republic, ExpressJet) vuelan para las grandes, así que un ranking que los mezcle con ellas confunde dos cosas distintas. "
  "Por último, un código puede pasar de una empresa a otra o tener años vacíos: OH es Comair en 2010 y PSA de 2018 a 2020, "
  "y 9E, MQ y YV no tienen datos en todos los años. Los años de la tabla son el primero y el último con datos.")

# ------------------------------------------------------------------ 4
doc.add_heading("4. Gobierno de datos y versionado", 1)
doc.add_heading("4.1 Roles y responsabilidades", 2)
tabla(["Rol", "Responsabilidad sobre el dato"], [
    ("Data Administrator", "Custodio. Aprueba diccionario, reglas de calidad, definición de KPI y cada cambio de versión"),
    ("Data Engineering", "Implementa las reglas en el ETL y publica la capa limpia; avisa si una regla no se puede cumplir"),
    ("BI Analyst", "Usa las definiciones oficiales de KPI; pide cambios a través del Data Administrator"),
    ("Data Analyst", "Consume solo versiones publicadas; reporta anomalías encontradas en el EDA"),
], anchos=[4.0, 12.0])
doc.add_heading("4.2 Capas y linaje", 2)
tabla(["Capa", "Contenido", "Quién escribe"], [
    ("data/raw_zip y data/parquet", "ZIP mensuales de BTS y su conversión a Parquet con solo las columnas seleccionadas", "etl/p1_download.py y p2_to_parquet.py"),
    ("raw", f"raw.flights: {N_RAW} columnas tipadas, una partición por año de 2010 a 2020", "etl/p3_load_raw.py"),
    ("ref", "Lookups de BTS (aerolíneas, aeropuertos), catálogo de aerolíneas, feriados de EE. UU. y coordenadas de aeropuertos", "etl/p4_load_reference.py"),
    ("dw", "Modelo estrella: fact_flights particionada por año y sus dimensiones", "etl/p5_build_star.py"),
    ("mart", "Ocho vistas materializadas con conteos y sumas para el dashboard; se exportan a docs/mart_*.csv", "etl/p6_build_marts.py"),
    ("cuarentena (propuesta)", "Registros que fallen una regla R01 a R13, con el código de la regla; aún no existe en el ETL", "Por acordar con Data Engineering"),
], anchos=[2.6, 10.0, 3.4])
p("Para el linaje proponemos que cada versión del dataset registre qué archivos del manifiesto la alimentaron y cuántas filas entraron "
  "y salieron en cada paso. El log de data/logs ya guarda parte de eso; falta cruzarlo con los hashes del manifiesto.")
doc.add_heading("4.3 Convenciones de nombres", 2)
lista([
    "Tablas en minúsculas y snake_case: fact_flights, dim_airline, dim_airport, dim_fecha, dim_vuelo.",
    "Llaves sustitutas con sufijo _id (airline_id, fecha_id). La llave natural de BTS se conserva como columna aparte.",
    "Columnas del modelo en español como pide el enunciado (retraso_salida, retraso_llegada, estado_vuelo); las de raw.flights usan el nombre de BTS en snake_case.",
    "Fechas en formato ISO, horas en minutos desde medianoche o en TIME, nunca como hhmm entero en el modelo final.",
    "Banderas en SMALLINT 0/1 con prefijo es_ (es_cancelado, es_desviado, es_atipico, es_feriado).",
])
doc.add_heading("4.4 Versionado", 2)
p("Versionamos tres cosas por separado y las amarramos con una etiqueta.")
tabla(["Qué", "Cómo", "Ejemplo"], [
    ("Código y documentación", "Repositorio GitHub, ramas por rol y merge a main con revisión de otro compañero", "Tag v1.0.0"),
    ("Fuente cruda", "Manifiesto con SHA-256, tamaño y fecha de descarga por archivo, versionado en Git; los ZIP no se suben", "docs/manifiesto_fuente.csv"),
    ("Dataset limpio", "Versión semántica MAYOR.MENOR.PARCHE. Mayor si cambia el esquema, menor si cambia una regla, parche si se corrige un dato", "bts_clean_v1.2.0.parquet"),
], anchos=[4.0, 8.4, 3.6])
p("Cada versión del dataset lleva un archivo CHANGELOG con la fecha, el motivo y el conteo de filas antes y después. Si un número "
  "del informe final no cuadra con el dashboard, la primera pregunta es en qué versión se calculó cada uno.")
doc.add_heading("4.5 Control de cambios sobre reglas y KPI", 2)
p("Un cambio en una regla de calidad o en la fórmula de un KPI se pide por escrito en un issue del repositorio, lo aprueba el "
  "Data Administrator y sube la versión del dataset. Con esto evitamos el clásico caso de dos compañeros calculando la puntualidad "
  "de forma distinta y presentando cifras que no se parecen.")

doc.add_heading("4.6 Acceso al servidor", 2)
p("La base está en un servidor en la nube que administra el Data Analyst; sus características, horario y costo están en la sección 6.6. "
  "Para el gobierno de los datos valen estas reglas:")
lista([
    "El ingreso por SSH es con llave pública, una por integrante, sin contraseña.",
    "PostgreSQL no está expuesto a internet; las herramientas se conectan por túnel SSH.",
    "Las contraseñas van en un archivo .env que no se sube al repositorio.",
])

# ------------------------------------------------------------------ 5
doc.add_heading("5. Lineamientos para Data Preparation", 1)
doc.add_heading("5.1 Selección, limpieza y estandarización", 2)
lista([
    f"El pipeline carga {N_RAW} de las 109 columnas de BTS en raw.flights. El diccionario documenta además {len(CAMPOS) - N_RAW} campos de la fuente que hoy no se cargan, por si el equipo los necesita.",
    "No se borra ningún vuelo por tener retraso extremo. Proponemos marcarlo con es_atipico (aún no implementado) y se decide en cada análisis. Esto sigue el principio de cargar todo y filtrar en el reporte.",
    "Los duplicados exactos de la clave natural se identifican y se cuentan en el log (en la fuente son solo 4).",
    "Las horas se convierten a minutos desde medianoche. El 2400 pasa a 0 y se suma un día cuando corresponde a la llegada.",
    "Zonas horarias: se le asigna a cada aeropuerto su zona IANA y se calcula salida y llegada en UTC, que es lo que permite comparar entre costas.",
])
doc.add_heading("5.2 Variables derivadas", 2)
tabla(["Variable", "Definición propuesta", "Estado"], [
    ("retraso_total", "Minutos de retraso positivo en la llegada (equivale a ArrDelayMinutes); nulo si el vuelo se canceló o se desvió. retraso_salida y retraso_llegada conservan el signo", "Implementada en sql/build/20_fact_flights.sql"),
    ("categoria_retraso", "Sin retraso (0 o menos), Leve (1 a 14), Moderado (15 a 59), Severo (60 a 179), Extremo (180 o más); nulo si cancelado o desviado", "Implementada"),
    ("estado_vuelo", "Cancelado, Desviado, Sin dato (operado sin ArrDel15: 352 vuelos), Retrasado (ArrDel15) o A tiempo, en ese orden de prioridad", "Implementada"),
    ("semana", "Semana ISO del año de FlightDate (dim_fecha.semana_iso)", "Implementada"),
    ("trimestre", "Trimestre calculado desde la fecha (dim_fecha.trimestre)", "Implementada"),
    ("es_evento", "1 si la fecha cae dentro de un evento de ref_eventos_externos; evento_id con el código", "Propuesta"),
    ("es_feriado", "Verdadero si la fecha es feriado federal de EE. UU. (dim_fecha.es_feriado)", "Implementada"),
    ("periodo_covid", "Verdadero desde el 1 de marzo de 2020 (dim_fecha.periodo_covid). Si el equipo quiere separar caída (marzo a junio) y recuperación (julio a diciembre) habría que agregar una columna", "Implementada como bandera simple"),
    ("franja_horaria", "Madrugada (antes de las 6), Mañana, Tarde (12 a 17) y Noche, según el bloque de salida programada (dim_bloque_horario)", "Implementada"),
], anchos=[3.2, 10.0, 2.8])
doc.add_heading("5.3 Integración", 2)
p("El lineamiento es unir por los identificadores numéricos de BTS y no por los códigos de texto, porque un código puede pasar de un "
  "aeropuerto o de una empresa a otra con los años. En lo implementado, los aeropuertos se unen por AirportID, pero las aerolíneas "
  "se unen por el código Reporting_Airline. Por eso OH junta en una sola fila a Comair (2010) y a PSA Airlines (2018 a 2020); la "
  "sección 6.8 lo registra como desviación. Las coordenadas se agregan por código IATA. Antes y después de cada unión se compara "
  "el conteo de filas, porque una unión que pierde registros es un error, no un detalle.")

doc.add_heading("5.4 Tratamiento de eventos externos en la capa de datos", 2)
p("Desde el gobierno de datos nuestra regla es sencilla: ningún período ni evento se borra de la fuente ni del dataset limpio. "
  "Los eventos de la sección 3.6, incluida la pandemia de 2020, se conservan completos y se identifican con periodo_covid, que ya existe en dim_fecha, "
  "y con es_evento y evento_id, que proponemos agregar a esa dimensión. Así cualquier compañero puede incluirlos o excluirlos con un filtro, y "
  "la versión del dataset deja claro con qué reglas se construyó.")
lista([
    "La tabla ref_eventos_externos se versiona junto al dataset; cambiar una fecha o agregar un evento sube la versión menor.",
    "periodo_covid usa la misma definición para todo el grupo: verdadero desde el 1 de marzo de 2020. Si el equipo la cambia, se registra en el CHANGELOG.",
    "Como casi todos los grupos de la clase tienen 2020 dentro de su rango, conviene acordar la definición con ellos para que las cifras sean comparables. El grupo 2 termina en diciembre de 2020, así que no observa la recuperación posterior.",
    "Qué períodos se excluyen en cada análisis o en el entrenamiento de los modelos lo deciden Data Analyst y el equipo. Cada cifra del informe debe decir si incluye o no esos períodos.",
])

# ------------------------------------------------------------------ 6 (Data Engineering)
# El texto sale de docs/ingenieria/06_ingenieria.md; ver docs/ingenieria/seccion_ingenieria.py.
sys.path.insert(0, str(B / "docs" / "ingenieria"))
from seccion_ingenieria import agregar as agregar_ingenieria  # noqa: E402

doc.add_page_break()
_n_dia, _faltan_dia = agregar_ingenieria(doc, B, numero=6)
print(f"Capítulo 6 (Data Engineering): {_n_dia} diagramas" + (f"; FALTAN {_faltan_dia}" if _faltan_dia else ""))

# ------------------------------------------------------------------ 7 (Data Analyst)
# El texto sale de docs/analisis/04_hallazgos.md; ver docs/analisis/seccion_analista.py.
sys.path.insert(0, str(B / "docs" / "analisis"))
from seccion_analista import agregar as agregar_analisis  # noqa: E402

doc.add_page_break()
_n_fig, _faltan = agregar_analisis(doc, B, numero=7)
print(f"Capítulo 7 (Data Analyst): {_n_fig} figuras" + (f"; FALTAN {_faltan}" if _faltan else ""))
doc.add_page_break()

# ------------------------------------------------------------------ 8
doc.add_heading("8. Uso de inteligencia artificial (Data Administrator)", 1)
p("El curso permite usar inteligencia artificial siempre que se documente. En el rol de Data Administrator se usó Claude (Anthropic) "
  "como asistente. El uso en Data Engineering está descrito en la sección 6.7.")
doc.add_heading("8.1 Para qué se usó", 2)
p("Para redactar los borradores de los capítulos de este rol, el diccionario de datos, la lista de eventos externos, el catálogo de "
  "aerolíneas y el CHANGELOG. También para escribir los scripts de perfilado y de verificación de descargas y las consultas de "
  "checks.sql, y para revisar entregas de otros integrantes.")
doc.add_heading("8.2 Cómo se verificó", 2)
p("Las reglas de calidad se corrieron primero sobre los 132 archivos de BTS en una computadora local. Después se corrieron sobre la "
  "base del servidor, que cargó el pipeline de Data Engineering, y los conteos coincidieron en los 11 años, con un total de "
  "67,249,397 vuelos. Los 132 archivos del servidor se compararon por su hash SHA-256 contra los descargados localmente y todos "
  "coincidieron.")
doc.add_heading("8.3 Errores encontrados y corregidos", 2)
p("El catálogo registraba el código OH solo como PSA Airlines, cuando en 2010 correspondía a Comair. El comando de uso escrito en "
  "checks.sql no funcionaba, porque el contenedor de la base no tiene acceso a esa carpeta. Además, la sección 5.3 daba a entender "
  "que las aerolíneas se unían por identificador numérico, y en realidad se unen por el código.")
doc.add_heading("8.4 Fuentes y limitaciones", 2)
p("Necesitaba verificar las fuentes porque salieron sin citarse. Se utilizó el complemento de IA Copilot Researcher "
  "y Claude para buscar fuentes que, al revisarlas, se pudieron respaldar.")

# ------------------------------------------------------------------ 9
doc.add_heading("9. Pendientes del Data Administrator", 1)
tabla(["Tarea", "Estado"], [
    ("Diccionario de datos (fuente y derivados), metadatos y reglas de calidad", "Listo en este documento y en docs/"),
    ("Scripts de descarga y perfilado", "Listos y corridos con los 132 archivos"),
    ("Confirmar que etl/p4_load_reference.py carga bien las lookups de BTS", "Hecho: versionadas en data/lookups/"),
    ("Informe de calidad con cifras reales", "Listo, sección 3.5"),
    ("Repositorio GitHub con ramas y CHANGELOG", "Hecho"),
    ("Integrar los capítulos de Data Engineering y Data Analyst", "Hecho: capítulos 6 y 7"),
    ("Integrar el dashboard y sus capturas", "Hecho: capítulo 10"),
    ("Validar con el equipo las metas, la definición de periodo_covid y los eventos", "Hecho: metas validadas; periodo_covid desde marzo de 2020; eventos solo como contexto"),
    ("Manifiesto con hash de los datos de NOAA", "Hecho: docs/manifiesto_clima.csv (411 archivos)"),
    ("Reglas R01 a R13 dentro del ETL, con cuarentena", "Hecho (mínimo viable): raw.cuarentena marca los vuelos que fallan una regla; no se excluyen de raw.flights"),
    ("Etiqueta de versión en Git", "Hecho: 2.0.0"),
    ("Exportar a PDF", "Hecho"),
], anchos=[11.0, 5.0])

# ------------------------------------------------------------------ 10 (Dashboard)
doc.add_page_break()
doc.add_heading("10. Dashboard de Power BI", 1)
p("El dashboard lo construyó Alejandra en Power BI sobre las vistas del esquema mart. El archivo está en dashboard/dashboard_bts_grupo2.pbix "
  "y el PDF exportado en dashboard/dashboard_bts_grupo2.pdf, para verlo sin Power BI. El archivo no guarda la contraseña de la base. "
  "Tiene 10 páginas, una por pregunta de negocio. Las cifras se revisaron contra la base y coinciden.")
p("Las capturas son del PDF exportado, con el filtro de año en 2019 en las tarjetas y los gráficos que lo usan. Las series de tendencia muestran "
  "los 11 años. Cada página se puede filtrar por año, tipo de aerolínea o aeropuerto según el caso.")
_dash = [
    ("Resumen", "Puntualidad mensual frente a la meta propuesta del 80 %, vuelos por año y puntualidad por tipo de aerolínea. La zona gris es el periodo COVID."),
    ("Aerolíneas", "Ranking por tipo de aerolínea, brecha entre la mejor y la peor del tipo, y gravedad del retraso."),
    ("Aeropuertos", "Mapa por tamaño de operación y los 30 aeropuertos grandes con más salidas retrasadas."),
    ("Cuándo volar", "Puntualidad por día de la semana y hora, por mes, franja y temporada, y feriados frente a días normales."),
    ("Causas y clima", "Participación de cada causa en los minutos de retraso, mezcla por año y peso del clima."),
    ("Cancelaciones y desvíos", "Cancelaciones por año, causa y aerolínea, y los días con más cancelaciones. En 2020 el 84 % lleva el código de seguridad."),
    ("COVID-19", "Vuelos y puntualidad de 2020 frente a 2019, caída por aeropuerto y por aerolínea."),
    ("Retrasos y rutas", "Gravedad del retraso de llegada, colchón de horario, rutas más transitadas y efecto de la distancia."),
    ("Distribución de retrasos y medianas", "Histogramas por minuto y medianas de KPI-2 y KPI-6, calculadas desde las vistas de histograma."),
    ("Aerolínea y aeropuerto a la vez", "Cruce de aerolínea y aeropuerto con el rol de origen o destino (R12)."),
]
for _i, (_t, _d) in enumerate(_dash, 1):
    doc.add_heading(f"10.{_i} {_t}", 2)
    p(_d)
    _img = B / "docs" / "dashboard" / f"pagina-{_i:02d}.png"
    doc.add_picture(str(_img), width=Cm(16))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p(f"Figura 10.{_i}. Página {_i} del dashboard: {_t}.", italica=True, centrado=True)

doc.add_heading("Referencias", 1)
for r in sorted([
    "Bureau of Transportation Statistics. (2024). TranStats Data Library. U.S. Department of Transportation. https://www.transtats.bts.gov/",
    "Hüschelrath, K., & Müller, K. (2011). Low cost carriers and the evolution of the U.S. airline industry (ZEW Discussion Paper No. 11-051). https://www.zew.de/fileadmin/FTP/dp/dp11051.pdf",
    "Menne, M. J., Durre, I., Vose, R. S., Gleason, B. E., & Houston, T. G. (2012). An overview of the Global Historical Climatology Network-Daily database. Journal of Atmospheric and Oceanic Technology, 29, 897-910. https://doi.org/10.1175/JTECH-D-11-00103.1",
    "Menne, M. J., Durre, I., Korzeniewski, B., McNeill, S., Thomas, K., Yin, X., Anthony, S., & Ray, R. (2012). Global Historical Climatology Network - Daily (GHCN-Daily), Version 3 [conjunto de datos]. NOAA National Climatic Data Center. https://doi.org/10.7289/V5D21VHZ (consultado el 30 de noviembre de 2026).",
    "OurAirports. (s. f.). Open data downloads. https://ourairports.com/data/",
    "U.S. Department of Transportation, Office of Inspector General. (2012). Aviation industry performance: A review of the aviation industry, 2008-2011 (CC-2012-029). https://www.oig.dot.gov/sites/default/files/Aviation%20Industry%20Performance%5E9-24-12.pdf",
    "U.S. Government Accountability Office. (2026). GAO-26-107740. https://files.gao.gov/assets/gao-26-107740.pdf",
    "Han, J., Kamber, M., & Pei, J. (2022). Data mining: Concepts and techniques (4th ed.). Morgan Kaufmann.",
    "Kimball, R., & Ross, M. (2013). The data warehouse toolkit: The definitive guide to dimensional modeling (3rd ed.). Wiley.",
    "Larose, D. T., & Larose, C. D. (2019). Discovering knowledge in data: An introduction to data mining (3rd ed.). Wiley.",
    "Sharma, S. (2021). Data engineering with Python. Packt Publishing.",
]):
    doc.add_paragraph(r)

# actualizar campos (indice) al abrir
ajustes = doc.settings.element
uf = OxmlElement("w:updateFields")
uf.set(qn("w:val"), "true")
ajustes.append(uf)
doc.save(OUT)
print("Guardado", OUT)
