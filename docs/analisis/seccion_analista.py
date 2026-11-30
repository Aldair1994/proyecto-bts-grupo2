"""Capítulo del Data Analyst para docs/Documento_CRISP-DM_Grupo2.docx.

Convierte docs/analisis/04_hallazgos.md (única fuente del texto) a Word e inserta las figuras de
docs/analisis/figuras/ y modelos/resultados/. Lo llama docs/generar_documento.py:

    from seccion_analista import agregar
    agregar(doc, raiz_del_repo, numero=6)

Markdown admitido (lo que usa 04_hallazgos.md): títulos #, ##, ###; párrafos; viñetas "- ";
listas "1. "; tablas con |; **negrita** y `código`. Los títulos numerados (2.1, 5.8, "6. ...")
reciben el número del capítulo como prefijo (6.2.1, 6.5.8, 6.6).
"""
import re
from pathlib import Path

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FUENTE_MD = "docs/analisis/04_hallazgos.md"
FIG = "docs/analisis/figuras/"
RES = "modelos/resultados/"
ANCHO_FIGURA_CM = 16.0

# Sección de 04_hallazgos.md (número al inicio del título) -> figuras que van al final de esa sección.
FIGURAS = {
    "2.1": [(FIG + "F01_vuelos_programados_mes.png", "Vuelos programados por mes, 2010-2020.")],
    "2.2": [(FIG + "F03_estados_vuelo_anio.png", "Estado de los vuelos programados por año.")],
    "2.3": [(FIG + "F04_histograma_retraso_llegada.png", "Distribución del retraso de llegada (vuelos operados).")],
    "2.4": [(FIG + "F05_categorias_retraso_anio.png", "Categorías de retraso por año (vuelos operados).")],
    "2.11": [(RES + "correlaciones.png", "Matriz de correlación sobre la muestra de vuelos operados.")],
    "5.1": [(FIG + "F12_aeropuertos_top30_salidas_retrasadas.png",
             "Salidas con retraso de 15 min o más en los 30 aeropuertos más grandes."),
            (FIG + "F13_mapa_estados_salidas_retrasadas.png", "Salidas con retraso de 15 min o más por estado."),
            (FIG + "F17_mapa_aeropuertos_salidas_retrasadas.png",
             "Salidas con retraso de 15 min o más por aeropuerto de origen.")],
    "5.2": [(FIG + "F02_pct_a_tiempo_mes.png", "Vuelos a tiempo por mes, 2010-2020 (vuelos operados)."),
            (FIG + "F08_estacionalidad_mes_anio.png", "Puntualidad y cancelación por mes del año, antes de COVID."),
            (FIG + "F06_puntualidad_cancelacion_hora.png",
             "Puntualidad y cancelación por hora programada de salida."),
            (FIG + "F07_mapa_calor_dia_franja.png", "Vuelos a tiempo por día de la semana y franja horaria.")],
    "5.3": [(FIG + "F11_ranking_aerolineas_2019.png", "Puntualidad por aerolínea en 2019, por tipo.")],
    "5.4": [(FIG + "F09_causas_retraso_anio.png", "Participación de cada causa en los minutos de retraso, por año."),
            (FIG + "F16_clima_por_mes.png", "Minutos de retraso por clima por vuelo operado, según mes.")],
    "5.5": [(FIG + "F10_causas_cancelacion_anio.png", "Causas de cancelación por año.")],
    "5.6": [(FIG + "F14_covid_semanal.png", "Volumen semanal de 2020 frente a 2019 y cancelaciones de 2020."),
            (FIG + "F15_covid_puntualidad_franja.png",
             "Vuelos a tiempo de marzo a diciembre, 2019 frente a 2020, por franja.")],
    "5.8": [(RES + "p24_curvas_pr.png", "Pregunta 24, modelo de itinerario: curvas precisión-recall (prueba 2019)."),
            (RES + "operativa/p24_curvas_pr.png",
             "Pregunta 24, modelo operativo: curvas precisión-recall (prueba 2019)."),
            (RES + "operativa/p24_matriz_confusion.png",
             "Pregunta 24, modelo operativo: matriz de confusión en 2019 y 2020."),
            (RES + "operativa/p24_importancia.png", "Pregunta 24, modelo operativo: importancia de variables."),
            (RES + "p25_curvas_pr.png", "Pregunta 25: curvas precisión-recall (prueba 2019)."),
            (RES + "p25_matriz_confusion.png", "Pregunta 25: matriz de confusión en 2019 y 2020."),
            (RES + "clima/p25_curvas_pr.png",
             "Pregunta 25 con clima observado (NOAA): curvas precisión-recall (prueba 2019)."),
            (RES + "clima/p25_importancia.png",
             "Pregunta 25 con clima observado (NOAA): importancia de variables.")],
}

_NUM = re.compile(r"^(\d+(?:\.\d+)?)\.?(?=\s)")          # "2.1 ", "4. ", "6. "
_CITA = re.compile(r"\s*\[([^\]]+)\]\s*")                   # " [1.1, 1.2]" en los títulos
_TROZOS = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def _texto_con_formato(par, texto, tam=None):
    """Escribe el texto en el párrafo respetando **negrita** y `código`."""
    for trozo in _TROZOS.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**"):
            r = par.add_run(trozo[2:-2])
            r.bold = True
        elif trozo.startswith("`"):
            r = par.add_run(trozo[1:-1])
            r.font.name = "Consolas"
            r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt((tam or 10.5) - 1)
            continue
        else:
            r = par.add_run(trozo)
        if tam:
            r.font.size = Pt(tam)


def _sombrear(celda, color):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), color)
    celda._tc.get_or_add_tcPr().append(sh)


def _celdas(linea):
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def _tabla(doc, lineas, tam=8):
    encabezado, alineacion, filas = _celdas(lineas[0]), _celdas(lineas[1]), [_celdas(l) for l in lineas[2:]]
    derecha = [a.endswith(":") for a in alineacion]
    t = doc.add_table(rows=1, cols=len(encabezado))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, e in enumerate(encabezado):
        c = t.rows[0].cells[i]
        c.text = ""
        _texto_con_formato(c.paragraphs[0], f"**{e.replace('**', '')}**" if e else "", tam)
        _sombrear(c, "D9E2F3")
    for fila in filas:
        cs = t.add_row().cells
        for i, v in enumerate(fila[:len(encabezado)]):
            cs[i].text = ""
            par = cs[i].paragraphs[0]
            _texto_con_formato(par, v, tam)
            par.paragraph_format.space_after = Pt(0)
            if derecha[i]:
                par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    doc.add_paragraph()


def _figuras(doc, raiz: Path, clave, contador, faltantes):
    for ruta, pie in FIGURAS.get(clave, []):
        archivo = raiz / ruta
        if not archivo.exists():
            faltantes.append(ruta)
            continue
        contador[0] += 1
        doc.add_picture(str(archivo), width=Cm(ANCHO_FIGURA_CM))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = par.add_run(f"Figura {contador[0]}. {pie} Fuente: BTS, cálculo propio.")
        r.italic = True
        r.font.size = Pt(9)


def titulo_numerado(texto: str, numero: int):
    """'2.1 Volumen [1.1, 1.2]' -> ('6.2.1 Volumen', '2.1', '1.1, 1.2'). Sin número: (texto, None, citas)."""
    citas = "; ".join(_CITA.findall(texto))
    texto = _CITA.sub(" ", texto).strip()
    m = _NUM.match(texto)
    if not m:
        return texto, None, citas
    clave = m.group(1)
    resto = texto[m.end():]
    # "2.8 a 2.10 Estacionalidad": el segundo número también lleva el prefijo del capítulo.
    resto = re.sub(r"^(\s+a\s+)(\d+\.\d+)", lambda x: f"{x.group(1)}{numero}.{x.group(2)}", resto)
    return f"{numero}.{clave}{resto}", clave, citas


def agregar(doc, raiz: Path, numero: int = 6):
    """Agrega el capítulo completo al documento. Devuelve (figuras insertadas, figuras faltantes)."""
    lineas = (raiz / FUENTE_MD).read_text(encoding="utf-8").splitlines()
    doc.add_heading(f"{numero}. Análisis de datos, hallazgos e insights (Data Analyst)", 1)
    par = doc.add_paragraph()
    _texto_con_formato(par, (
        "Este capítulo lo redacta el Data Analyst. Reúne la exploración de los datos (Data Understanding), "
        "los hallazgos por objetivo de negocio, los modelos de las preguntas 24 y 25, los insights, las "
        "conclusiones y las recomendaciones. Se genera a partir de `docs/analisis/04_hallazgos.md`. "
        f"Las referencias entre paréntesis a otra sección, como (5.2) o (5.8), corresponden a {numero}.5.2 y "
        f"{numero}.5.8 de este capítulo; los números entre corchetes, como [2.1], identifican la consulta de "
        "`sql/analisis/` de donde sale la cifra."))
    contador, faltantes, pendiente = [0], [], None
    i = 0
    while i < len(lineas):
        l = lineas[i].rstrip()
        if not l.strip() or l.strip() == "---" or l.startswith("# "):
            i += 1
            continue
        if l.startswith("## ") or l.startswith("### "):
            if pendiente:                      # las figuras cierran la sección anterior
                _figuras(doc, raiz, pendiente, contador, faltantes)
            nivel = 2 if l.startswith("## ") else 3
            texto, clave, citas = titulo_numerado(l.lstrip("#").strip(), numero)
            doc.add_heading(texto, nivel)
            if citas:
                r = doc.add_paragraph().add_run(f"Consultas: {citas}.")
                r.italic = True
                r.font.size = Pt(9)
            pendiente = clave
            i += 1
        elif l.startswith("|"):
            j = i
            while j < len(lineas) and lineas[j].startswith("|"):
                j += 1
            _tabla(doc, lineas[i:j])
            i = j
        elif l.startswith("- "):
            _texto_con_formato(doc.add_paragraph(style="List Bullet"), l[2:])
            i += 1
        elif re.match(r"^\d+\. ", l):
            _texto_con_formato(doc.add_paragraph(style="List Number"), re.sub(r"^\d+\. ", "", l))
            i += 1
        else:
            _texto_con_formato(doc.add_paragraph(), l)
            i += 1
    if pendiente:
        _figuras(doc, raiz, pendiente, contador, faltantes)
    return contador[0], faltantes
