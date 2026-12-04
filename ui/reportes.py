"""Módulo UI de reportes estadísticos y gráficos interactivos basados en MySQL."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.inventario_service import listar_movimientos
from services.producto_service import listar_productos
from services.report_exports import crear_excel_reportes, crear_pdf_reportes
from services.reportes_service import (
    distribucion_por_categoria,
    estadisticas_numpy,
    top_productos_vendidos,
    ventas_por_canal,
)
from services.venta_service import listar_detalle_ventas


def render_reportes() -> None:
    st.title(":material/analytics: Reportes Estadísticos y Ciencia de Datos")
    productos = listar_productos()
    df_prod = pd.DataFrame(productos)
    if df_prod.empty:
        df_prod = pd.DataFrame(columns=["codigo", "nombre", "precio", "stock", "minimo"])
    stats = estadisticas_numpy(productos)

    st.subheader(":material/functions: Métricas Estadísticas (NumPy)")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Media Stock", f"{stats['media_stock']:.2f}")
    m2.metric("Mediana Stock", f"{stats['mediana_stock']:.2f}")
    m3.metric("Desv. Estándar", f"{stats['desviacion_stock']:.2f}")
    m4.metric("Percentil 25 / 75", f"{stats['percentil_25']:.0f} / {stats['percentil_75']:.0f}")
    m5.metric("Precio Promedio", f"S/ {stats['media_precio']:,.2f}")

    st.divider()

    g1, g2 = st.columns(2)
    with g1:
        st.subheader(":material/inventory: Stock Actual vs Mínimo")
        if df_prod.empty:
            st.info("No hay productos activos para comparar niveles de stock.")
        else:
            fig_stock = go.Figure()
            fig_stock.add_bar(
                x=df_prod["codigo"],
                y=df_prod["stock"],
                name="Stock actual",
                marker_color="#0B827A",
            )
            fig_stock.add_scatter(
                x=df_prod["codigo"],
                y=df_prod["minimo"],
                name="Stock mínimo",
                mode="lines+markers",
                line=dict(color="#E5A93B", width=3),
            )
            fig_stock.update_layout(
                height=360,
                margin=dict(l=12, r=12, t=24, b=64),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis_title="Código del producto",
                yaxis_title="Unidades",
            )
            fig_stock.update_xaxes(tickangle=-35)
            st.plotly_chart(fig_stock, use_container_width=True)

    with g2:
        st.subheader(":material/payments: Ingresos por Canal de Venta")
        df_canal = ventas_por_canal()
        if not df_canal.empty:
            fig_c = px.bar(
                df_canal,
                x="canal",
                y="ingresos",
                color="canal",
                text="ingresos",
                labels={"canal": "Canal", "ingresos": "Ingresos (S/)"},
            )
            fig_c.update_traces(texttemplate="S/ %{text:,.2f}", textposition="outside")
            fig_c.update_layout(height=360, showlegend=False)
            st.plotly_chart(fig_c, use_container_width=True)
        else:
            st.info("Registra ventas para analizar ingresos por canal.")

    st.subheader(":material/category: Valorización por Categoría")
    df_cat = distribucion_por_categoria(productos)
    if not df_cat.empty:
        fig_cat = px.bar(
            df_cat,
            x="categoria",
            y="valor",
            color="categoria",
            text="valor",
            labels={"categoria": "Categoría", "valor": "Valor de inventario (S/)"},
        )
        fig_cat.update_traces(texttemplate="S/ %{text:,.0f}", textposition="outside")
        fig_cat.update_layout(height=360, showlegend=False, margin=dict(l=12, r=12, t=24, b=48))
        st.plotly_chart(fig_cat, use_container_width=True)
        st.dataframe(df_cat, use_container_width=True, hide_index=True)
    else:
        st.info("No hay productos activos para valorizar por categoría.")

    df_top = top_productos_vendidos(10)
    if not df_top.empty:
        st.subheader(":material/leaderboard: Ranking de Productos Más Vendidos")
        df_top_chart = df_top.sort_values("unidades_vendidas", ascending=True)
        fig_top = px.bar(
            df_top_chart,
            x="unidades_vendidas",
            y="producto",
            orientation="h",
            color="ingresos",
            text="unidades_vendidas",
            color_continuous_scale=["#B8DAD6", "#0B827A"],
            labels={
                "unidades_vendidas": "Unidades vendidas",
                "producto": "Producto",
                "ingresos": "Ingresos (S/)",
            },
        )
        fig_top.update_layout(
            height=max(320, len(df_top_chart) * 42),
            coloraxis_showscale=False,
            margin=dict(l=12, r=24, t=24, b=32),
        )
        fig_top.update_traces(textposition="outside")
        st.plotly_chart(fig_top, use_container_width=True)
        st.dataframe(df_top, use_container_width=True, hide_index=True)
    else:
        st.info("Aún no hay ventas para generar un ranking de productos.")

    st.divider()
    st.subheader(":material/download: Exportación de Datos")
    detalles = listar_detalle_ventas(500)
    df_ventas = pd.DataFrame(
        detalles,
        columns=[
            "venta_id",
            "fecha",
            "cliente",
            "canal",
            "codigo",
            "producto",
            "categoria",
            "cantidad",
            "precio_unitario",
            "subtotal",
        ],
    )
    movimientos = listar_movimientos(500)
    df_movimientos = pd.DataFrame(
        movimientos,
        columns=["id", "fecha", "tipo", "cantidad", "motivo", "codigo", "producto", "usuario"],
    )

    st.markdown("#### Archivos CSV")
    e1, e2, e3 = st.columns(3)
    e1.download_button(
        "Descargar Inventario CSV",
        df_prod.to_csv(index=False).encode("utf-8-sig"),
        "inventario_stockwise.csv",
        "text/csv",
        use_container_width=True,
    )
    if detalles:
        e2.download_button(
            "Descargar Ventas CSV",
            df_ventas.to_csv(index=False).encode("utf-8-sig"),
            "ventas_stockwise.csv",
            "text/csv",
            use_container_width=True,
        )
    if movimientos:
        e3.download_button(
            "Descargar Movimientos CSV",
            df_movimientos.to_csv(index=False).encode("utf-8-sig"),
            "movimientos_stockwise.csv",
            "text/csv",
            use_container_width=True,
        )

    st.markdown("#### Reporte completo")
    hojas_excel = {
        "Inventario": df_prod,
        "Ventas": df_ventas,
        "Movimientos": df_movimientos,
    }
    columnas_inventario_pdf = [
        "codigo",
        "nombre",
        "categoria_nombre",
        "almacen_nombre",
        "tipo_producto",
        "precio",
        "costo",
        "stock",
        "minimo",
        "maximo",
    ]
    secciones_pdf = {
        "Inventario": df_prod.reindex(
            columns=[col for col in columnas_inventario_pdf if col in df_prod.columns]
        ),
        "Ventas": df_ventas,
        "Movimientos": df_movimientos,
    }
    pdf_columns = st.columns(2)
    pdf_columns[0].download_button(
        "Descargar Excel (.xlsx)",
        crear_excel_reportes(hojas_excel),
        "reportes_stockwise.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
    pdf_columns[1].download_button(
        "Descargar PDF",
        crear_pdf_reportes(secciones_pdf),
        "reportes_stockwise.pdf",
        "application/pdf",
        use_container_width=True,
    )
