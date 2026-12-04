"""Exportación de reportes a Excel y PDF."""

from io import BytesIO
from typing import Mapping
from xml.sax.saxutils import escape

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle


def crear_excel_reportes(hojas: Mapping[str, pd.DataFrame]) -> bytes:
    """Genera un libro Excel con una hoja por conjunto de datos."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for nombre, datos in hojas.items():
            nombre_hoja = nombre[:31]
            datos.to_excel(writer, sheet_name=nombre_hoja, index=False)
            hoja = writer.sheets[nombre_hoja]
            hoja.freeze_panes = "A2"
            if hoja.max_column:
                hoja.auto_filter.ref = hoja.dimensions
            for celda in hoja[1]:
                celda.fill = PatternFill("solid", fgColor="173F5F")
                celda.font = Font(color="FFFFFF", bold=True)
                celda.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            hoja.row_dimensions[1].height = 30
            for columna in hoja.columns:
                ancho = max(
                    (len(str(celda.value)) for celda in columna if celda.value is not None),
                    default=10,
                )
                hoja.column_dimensions[columna[0].column_letter].width = min(max(ancho + 2, 12), 42)
    return buffer.getvalue()


def _texto_celda(valor: object) -> str:
    if valor is None or pd.isna(valor):
        return "—"
    return escape(str(valor)).replace("\n", "<br/>")


def crear_pdf_reportes(secciones: Mapping[str, pd.DataFrame]) -> bytes:
    """Genera un reporte PDF imprimible con tablas separadas por sección."""
    buffer = BytesIO()
    ancho_pagina, _ = landscape(A4)
    margen = 12 * mm
    documento = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=margen,
        leftMargin=margen,
        topMargin=margen,
        bottomMargin=margen,
        title="Reportes de StockWise",
        author="StockWise",
    )
    estilos = getSampleStyleSheet()
    titulo = ParagraphStyle(
        "StockWiseTitle",
        parent=estilos["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        textColor=colors.HexColor("#12334A"),
        spaceAfter=6,
    )
    subtitulo = ParagraphStyle(
        "StockWiseSubtitle",
        parent=estilos["Normal"],
        fontSize=8,
        textColor=colors.HexColor("#526575"),
        spaceAfter=12,
    )
    encabezado = ParagraphStyle(
        "StockWiseTableHeader",
        parent=estilos["Normal"],
        fontName="Helvetica-Bold",
        fontSize=6,
        leading=7,
        textColor=colors.white,
    )
    celda = ParagraphStyle(
        "StockWiseTableCell",
        parent=estilos["Normal"],
        fontSize=6,
        leading=7,
        wordWrap="CJK",
    )
    seccion = ParagraphStyle(
        "StockWiseSection",
        parent=estilos["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        textColor=colors.HexColor("#173F5F"),
        spaceAfter=6,
    )

    contenido = [
        Paragraph("Reportes de datos — StockWise", titulo),
        Paragraph("Inventario, ventas y movimientos registrados en el sistema.", subtitulo),
    ]
    for indice, (nombre, datos) in enumerate(secciones.items()):
        if indice:
            contenido.append(Spacer(1, 8))
        contenido.append(Paragraph(escape(nombre), seccion))
        if datos.empty:
            contenido.append(Paragraph("Sin registros disponibles.", celda))
            contenido.append(Spacer(1, 10))
            continue

        titulos_columnas = [str(columna).replace("_", " ").title() for columna in datos.columns]
        filas = [[Paragraph(escape(texto), encabezado) for texto in titulos_columnas]]
        filas.extend(
            [Paragraph(_texto_celda(valor), celda) for valor in fila]
            for fila in datos.itertuples(index=False, name=None)
        )
        cantidad_columnas = max(len(titulos_columnas), 1)
        tabla = LongTable(
            filas,
            colWidths=[(ancho_pagina - 2 * margen) / cantidad_columnas] * cantidad_columnas,
            repeatRows=1,
            hAlign="LEFT",
        )
        tabla.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173F5F")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#DCE6EF")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        contenido.extend([tabla, Spacer(1, 10)])

    documento.build(contenido)
    return buffer.getvalue()
