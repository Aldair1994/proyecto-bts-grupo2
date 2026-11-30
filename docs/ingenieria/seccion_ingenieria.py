"""Capítulo de Data Engineering para docs/Documento_CRISP-DM_Grupo2.docx.

Convierte docs/ingenieria/06_ingenieria.md (única fuente del texto) a Word e inserta los diagramas de
docs/ingenieria/figuras/ (se regeneran con docs/ingenieria/generar_diagramas.py). Reutiliza el
conversor de Markdown del capítulo del Data Analyst para que ambos capítulos tengan el mismo formato.
Lo llama docs/generar_documento.py:

    from seccion_ingenieria import agregar
    agregar(doc, raiz_del_repo, numero=6)
"""
import re
import sys
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "analisis"))
from seccion_analista import _tabla, _texto_con_formato, titulo_numerado  # noqa: E402

FUENTE_MD = "docs/ingenieria/06_ingenieria.md"
FIG = "docs/ingenieria/figuras/"
ANCHO_FIGURA_CM = 16.0

# Sección del Markdown -> figuras que van al final de esa sección
FIGURAS = {
    "2": [(FIG + "DE01_arquitectura.png", "Arquitectura de la solución: capas, scripts del pipeline y consumidores.")],
    "4.1": [(FIG + "DE02_modelo_estrella.png", "Modelo estrella: dw.fact_flights y sus cinco dimensiones.")],
}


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
        r = par.add_run(f"Diagrama {contador[0]}. {pie} Fuente: elaboración propia.")
        r.italic = True
        r.font.size = Pt(9)


def agregar(doc, raiz: Path, numero: int = 6):
    """Agrega el capítulo completo. Devuelve (figuras insertadas, figuras faltantes)."""
    lineas = (raiz / FUENTE_MD).read_text(encoding="utf-8").splitlines()
    doc.add_heading(f"{numero}. Data Preparation y modelo de datos (Data Engineering)", 1)
    _texto_con_formato(doc.add_paragraph(), (
        "Este capítulo lo redacta Data Engineering. Describe cómo se ejecutaron la preparación de los datos y "
        "el modelo de datos: el pipeline, las reglas aplicadas, la conciliación, el modelo estrella, la capa de "
        "consumo para el dashboard, la infraestructura y el manual técnico. Se genera a partir de "
        "`docs/ingenieria/06_ingenieria.md`; el código está en `etl/` y `sql/`."))
    contador, faltantes, pendiente = [0], [], None
    i = 0
    while i < len(lineas):
        l = lineas[i].rstrip()
        if not l.strip() or l.strip() == "---" or l.startswith("# "):
            i += 1
            continue
        if l.startswith("## ") or l.startswith("### "):
            if pendiente:
                _figuras(doc, raiz, pendiente, contador, faltantes)
            nivel = 2 if l.startswith("## ") else 3
            texto, clave, _ = titulo_numerado(l.lstrip("#").strip(), numero)
            doc.add_heading(texto, nivel)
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
