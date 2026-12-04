"""Pruebas de exportación de reportes a Excel y PDF."""

from io import BytesIO

import pandas as pd
from openpyxl import load_workbook

from services.report_exports import crear_excel_reportes, crear_pdf_reportes


def test_excel_reportes_incluye_hojas_y_encabezados():
    datos = {
        "Inventario": pd.DataFrame([{"codigo": "SKU-1", "nombre": "Café"}]),
        "Ventas": pd.DataFrame(columns=["venta_id", "total"]),
    }

    libro = load_workbook(BytesIO(crear_excel_reportes(datos)))

    assert libro.sheetnames == ["Inventario", "Ventas"]
    assert libro["Inventario"]["A1"].value == "codigo"
    assert libro["Inventario"]["B2"].value == "Café"
    assert libro["Inventario"].freeze_panes == "A2"
    assert libro["Ventas"]["A1"].value == "venta_id"


def test_pdf_reportes_genera_documento_para_datos_y_secciones_vacias():
    datos = {
        "Inventario": pd.DataFrame([{"nombre": "Café molido", "stock": 4}]),
        "Ventas": pd.DataFrame(columns=["venta_id", "total"]),
    }

    pdf = crear_pdf_reportes(datos)

    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 500
