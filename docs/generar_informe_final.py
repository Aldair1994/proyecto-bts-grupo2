#!/usr/bin/env python3
"""Genera docs/Informe_final_Grupo2.docx: informe final del proyecto (carátula y 3 páginas).
Uso (desde docs/): python generar_informe_final.py   (requiere python-docx)
Las cifras salen de docs/analisis/04_hallazgos.md y docs/ingenieria/06_ingenieria.md."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path(__file__).resolve().parent / "Informe_final_Grupo2.docx"
ENLACE = ("https://app.powerbi.com/view?r=eyJrIjoiNDJlODQwZWItYTg4NC00MWNkLWE1OGYtOGFhNGE5NDQ3OTZjIiwidCI6IjIzYjVhMmVmLTM0OTYt"
          "NGEwYy04Y2ExLWI1ODM3OWI3YTQ0YyIsImMiOjR9&disablecdnExpiration=1797072115")

doc = Document()
s = doc.sections[0]
s.left_margin = s.right_margin = Cm(2.5)
s.top_margin = s.bottom_margin = Cm(2.2)
st = doc.styles["Normal"]
st.font.name, st.font.size = "Arial", Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(5)
st.paragraph_format.line_spacing = 1.12
for nombre, tam in (("Heading 1", 14), ("Heading 2", 12)):
    h = doc.styles[nombre]
    h.font.name, h.font.size, h.font.bold = "Arial", Pt(tam), True
    h.font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(4)


def p(texto, centrado=False, negrita=False, tam=None, italica=False):
    par = doc.add_paragraph()
    r = par.add_run(texto)
    r.bold, r.italic = negrita, italica
    if tam:
        r.font.size = Pt(tam)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centrado else WD_ALIGN_PARAGRAPH.JUSTIFY
    return par


def viñetas(items):
    for t in items:
        par = doc.add_paragraph(style="List Bullet")
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if isinstance(t, tuple):
            r = par.add_run(t[0])
            r.bold = True
            par.add_run(t[1])
        else:
            par.add_run(t)


def sombrear(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), color)
    tcPr.append(sh)


def tabla(encabezado, filas, anchos, tam=9.5):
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
            r = cs[i].paragraphs[0].add_run(v)
            r.font.size = Pt(tam)
    for fila in t.rows:
        for i, w in enumerate(anchos):
            fila.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def numero_de_pagina(par):
    for tipo, texto in (("begin", None), (None, "PAGE"), ("end", None)):
        r = par.add_run()
        if tipo:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = texto
            r._r.append(it)


# Encabezado y pie, igual que el documento formal
hp = s.header.paragraphs[0]
hp.text = "Grupo 2"
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
fp = s.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
numero_de_pagina(fp)

# ------------------------------------------------------------------ carátula
for _ in range(2):
    doc.add_paragraph()
p("Universidad de San Carlos de Guatemala", centrado=True)
p("Escuela de Estudios de Postgrado, Maestría en Ingeniería en Ciencias de la Computación", centrado=True)
p("Curso: Introducción al Análisis de Datos", centrado=True)
doc.add_paragraph()
p("Informe final del proyecto integrador (CRISP-DM)", centrado=True, tam=20)
p("Vuelos comerciales de Estados Unidos, 2010 a 2020", centrado=True, tam=14)
p("Fuente: Bureau of Transportation Statistics, TranStats (On-Time Reporting Carrier)", centrado=True, italica=True)
doc.add_paragraph()
p("Grupo 2", centrado=True, negrita=True)
tabla(["Integrante", "Carné", "Rol"], [
    ("Andoni Aldair Rojas Alvarez", "201213180", "Data Engineering"),
    ("Edwin Antonio López Ordóñez", "200313430", "Data Engineering"),
    ("Mynor Joel Lombardo Molina Guevara", "201503392", "Data Analyst"),
    ("Melani Alejandra López de la Roca", "201900172", "BI Analyst"),
    ("Marvin Ariel Lau Aspurez", "009515820", "Data Administrator"),
], [8.0, 3.0, 5.0], tam=10)
doc.add_paragraph()
p("Diciembre de 2026", centrado=True)
doc.add_page_break()

# ------------------------------------------------------------------ 1
doc.add_heading("1. Qué se hizo", 1)
p("Tomamos once años del reporte de puntualidad de BTS, de 2010 a 2020, y los convertimos en una base ordenada y en un tablero "
  "que responde dónde, cuándo y con quién se atrasan más los vuelos. Cargamos 67,249,397 vuelos en una base PostgreSQL con un "
  "modelo en estrella: una tabla de hechos y cinco dimensiones. Sobre ese modelo se publicaron vistas resumidas para un dashboard "
  "de Power BI de 10 páginas y se entrenaron modelos de alerta para el retraso y la cancelación. Todo se reconstruye desde el "
  "repositorio con Docker, y la versión final lleva la etiqueta 2.0.0.")
p("Este informe resume los resultados, la decisión sobre cada pieza y lo que aprendimos. El detalle está en el documento CRISP-DM "
  "del grupo.")

# ------------------------------------------------------------------ 2
doc.add_heading("2. Resultados frente a los objetivos", 1)
p("Trabajamos seis objetivos de negocio y un modelo de retraso. Las metas las propuso el Data Analyst y el equipo las validó.")
tabla(["Objetivo", "Resultado", "Estado"], [
    ("Estacionalidad", "Meses críticos: junio, julio y diciembre. Franja crítica de 17:00 a 21:59", "Cumplida"),
    ("Clima y causas", "71.2 % de los minutos de retraso tiene causas controlables (meta 70 %)", "Cumplida"),
    ("COVID", "Caída máxima de 71.6 % en mayo de 2020; ningún mes llega al 80 % de 2019", "Documentado"),
    ("Modelo de retraso", "AUC-PR 0.592, que supera a la regla de referencia (0.246) por 0.346", "Cumplida"),
    ("Cancelaciones", "El modelo ordena el riesgo (4.9 veces el promedio con clima), pero no alerta vuelo por vuelo", "Parcial"),
    ("Aeropuertos", "El cuartil peor de los 30 grandes está en 21.7 %; la meta era 18.6 %", "No cumplida"),
    ("Aerolíneas", "9 de 17 llegan al 80 % a tiempo en 2019", "No cumplida"),
], [3.2, 10.0, 2.8])
p("Cuatro objetivos se cumplen o quedan documentados, uno es parcial y dos no se cumplen. Los dos que no se cumplen describen el "
  "estado del sistema: dependen de la capacidad de los aeropuertos y de la operación de cada aerolínea, y el análisis no los mueve.")

# ------------------------------------------------------------------ 3
doc.add_heading("3. Hallazgos principales", 1)
viñetas([
    ("La hora pesa más que la época del año. ", "La puntualidad cae de 92.3 % en la salida de las 5 a. m. a 73.5 % en la de las "
     "6 p. m., 19 puntos, contra 8 puntos entre el mejor y el peor mes. La primera causa es el avión tardío, con 40 % de los minutos."),
    ("Casi todo el retraso se puede controlar. ", "El 71 % de los minutos viene de la aerolínea o del avión tardío. El clima explícito "
     "pesa menos del 5 %, aunque causa entre el 42 % y el 59 % de las cancelaciones de cada año."),
    ("La puntualidad no mejoró. ", "Fue de 81 % al inicio y al final del periodo normal, y los retrasos extremos pasaron de 0.60 % "
     "a 1.25 %. El vuelo típico llega con unos minutos de adelanto, pero los retrasos graves son más frecuentes."),
    ("2020 mostró el costo de la congestión. ", "De marzo a diciembre hubo 44.4 % menos vuelos y la puntualidad subió de 81.2 % a "
     "91.8 %, y mejoró en cada franja del día."),
])

# ------------------------------------------------------------------ 4
doc.add_heading("4. Decisión sobre modelos y dashboard", 1)
viñetas([
    ("Modelo operativo de retraso: pasa a piloto. ", "Acierta 53 de cada 100 alertas y el 10 % de vuelos de más riesgo concentra "
     "el 37 % de los retrasos. Sirve horas antes de la salida, con el retraso del tramo anterior del avión."),
    ("Modelo de itinerario: herramienta de planificación. ", "Con solo el horario apenas ordena el riesgo (AUC-PR 0.298)."),
    ("Modelo de cancelación: no se despliega. ", "Sin pronóstico del clima solo 6 de cada 100 alertas son reales; con clima "
     "observado son 27, y eso es un techo, no un pronóstico."),
    ("Dashboard: se publica. ", "Sus cifras se conciliaron con la base en 92 revisiones sin diferencias."),
])
par = p("Enlace público del dashboard: ")
par.add_run(ENLACE).font.size = Pt(7.5)
p("Para operar el piloto hay que medir cada semana la prevalencia, la precisión y el recall, y reentrenar cada año o cuando el "
  "AUC-PR baje de 0.50.")

# ------------------------------------------------------------------ 5
doc.add_heading("5. Lecciones aprendidas", 1)
viñetas([
    ("Cargar todo y filtrar al reportar. ", "Conservamos 2020, los eventos externos y los vuelos con problemas de calidad. La "
     "cuarentena marca los casos y no los borra. Gracias a eso pudimos medir el efecto de la pandemia y decidir en cada informe qué "
     "se excluye."),
    ("Comparar contra una fuente independiente. ", "El propio código no ve ciertos errores. La conciliación año por año encontró 352 "
     "vuelos sin dato que contaban como puntuales, que un mismo código, OH, fue Comair en 2010 y PSA desde 2018 (los unimos por código y "
     "quedan en una sola fila), y que el 94.5 % del salto de volumen de 2018 venía de seis aerolíneas que empezaron a reportar."),
    ("Separar lo que el análisis puede mover de lo que no. ", "Las dos metas que fallaron dependen de la capacidad de los "
     "aeropuertos y de cada aerolínea. Conviene decir de qué depende una meta antes de fijarla."),
    ("Usar solo lo que se sabe al decidir. ", "El retraso de salida y el de llegada se correlacionan en 0.95, así que usarlo habría "
     "sido predecir el retraso con el propio retraso. Por eso separamos tres modelos: itinerario, operativo y con clima."),
    ("Cargar el clima desde el principio. ", "Quedó solo en los modelos, como resumen diario observado, y el dashboard no lo muestra. "
     "En 22 de los 393 aeropuertos con estación, esta queda a más de 15 km."),
    ("Dejar decidido lo que no se rehace en una noche. ", "El pipeline completo tarda unas 2.5 horas en el servidor y pide 45 GB "
     "libres. Por eso el dataset limpio se define como reconstruible desde el repositorio y no se exportó la víspera."),
    ("Hacer cada paso repetible. ", "Cada paso se puede correr dos veces sin duplicar datos: los meses ya procesados se omiten y, "
     "al recargar, se borra lo que se va a cargar antes de cargarlo. Eso permitió cargar los años en paralelo entre dos personas, "
     "recargar meses sin miedo y agregar la cuarentena al final sin cambiar ningún resultado."),
    ("Revisión entre compañeros y versiones claras. ", "Los hashes de los 132 archivos de BTS y los 411 de NOAA, el versionado "
     "semántico y los cambios revisados por otro integrante evitaron que el documento, el dashboard y la base dijeran cosas distintas."),
])

# ------------------------------------------------------------------ 6
doc.add_heading("6. Mejoras futuras", 1)
viñetas([
    "Sustituir el clima observado por el pronóstico del día anterior, para medir el desempeño real y no el techo.",
    "Cargar el clima a la base y al dashboard.",
    "Calibrar los puntajes de los modelos para leerlos como probabilidades y fijar umbrales según el costo de cada error.",
    "Entrenar con la base completa en lugar de una muestra del 5 %.",
    "Exportar el esquema dw a Parquet y publicarlo en Drive, para tener el dataset limpio sin reconstruirlo.",
])

# ------------------------------------------------------------------ 7
doc.add_heading("7. Dónde está todo", 1)
tabla(["Entregable", "Ubicación en el repositorio"], [
    ("Documento CRISP-DM", "docs/Documento_CRISP-DM_Grupo2.pdf"),
    ("Presentación", "docs/Presentacion_Grupo2_BTS.pptx"),
    ("Dataset limpio", "Esquema dw, versión 2.0.0 (ver README)"),
    ("Dashboard", "dashboard/dashboard_bts_grupo2.pbix y enlace público"),
], [5.0, 11.0])
p("Repositorio: github.com/Aldair1994/proyecto-bts-grupo2")

doc.save(OUT)
print("Guardado", OUT)
