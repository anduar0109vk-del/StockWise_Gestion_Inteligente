"""Dashboard principal dinámico conectado en tiempo real a MySQL."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from logic.motor_inferencia import MotorInferencia
from services.inventario_service import listar_movimientos
from services.producto_service import listar_productos
from services.reportes_service import (
    distribucion_por_categoria,
    obtener_kpis_dashboard,
    serie_movimientos_diarios,
    top_productos_vendidos,
    ventas_ultimos_dias,
)


def render_dashboard() -> None:
    usuario = st.session_state["usuario"]
    st.title(":material/dashboard: Dashboard StockWise")
    st.caption(f"Bienvenido, **{usuario.nombre_completo}** · Rol activo: **{usuario.rol.nombre}** · Datos en tiempo real desde MySQL")

    productos = listar_productos()
    kpis = obtener_kpis_dashboard(productos)

    # Fila 1: 4 KPIs principales (estilo StockPro)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Productos Activos", f"{kpis['total_productos']:,}", f"{kpis['unidades_totales']:,} uds")
    k2.metric(
        "Valor del Inventario",
        f"S/ {kpis['valor_inventario']:,.0f}",
        f"Ingresos: S/ {kpis['ingresos_totales']:,.0f}",
        help=f"Valor exacto: S/ {kpis['valor_inventario']:,.2f}",
    )
    k3.metric("Entradas (30 días)", f"{kpis['entradas_mes']:,}", "Stock In")
    k4.metric("Salidas (30 días)", f"{kpis['salidas_mes']:,}", f"{kpis['num_ventas']} ventas", delta_color="inverse")

    # Fila 2: Alertas rápidas
    s1, s2, s3 = st.columns(3)
    s1.metric("Stock Bajo", kpis["stock_bajo"])
    s2.metric("Productos Agotados", kpis["agotados"])
    s3.metric("Ventas Registradas", kpis["num_ventas"])

    st.divider()

    # Fila 3: Stock Overview (Entradas vs Salidas) + Stock por Categoría (Donut)
    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        st.subheader(":material/monitoring: Resumen de Movimientos (Entradas vs Salidas)")
        df_movs = serie_movimientos_diarios(30)
        if not df_movs.empty:
            fig_mov = go.Figure()
            fig_mov.add_trace(
                go.Scatter(
                    x=df_movs["dia"],
                    y=df_movs["entradas"],
                    mode="lines+markers",
                    name="Entradas (Stock In)",
                    fill="tozeroy",
                    line=dict(color="#10B981", width=3),
                )
            )
            fig_mov.add_trace(
                go.Scatter(
                    x=df_movs["dia"],
                    y=df_movs["salidas"],
                    mode="lines+markers",
                    name="Salidas (Stock Out)",
                    fill="tozeroy",
                    line=dict(color="#EF4444", width=3),
                )
            )
            fig_mov.update_layout(
                height=340,
                margin=dict(l=10, r=10, t=20, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis_title="Fecha",
                yaxis_title="Unidades",
            )
            st.plotly_chart(fig_mov, use_container_width=True)
        else:
            st.info("Registra movimientos o ventas para visualizar la serie temporal.")

    with col_right:
        st.subheader(":material/category: Inventario por Categoría")
        df_cat = distribucion_por_categoria(productos)
        if not df_cat.empty:
            fig_cat = px.pie(
                df_cat,
                values="unidades",
                names="categoria",
                hole=0.55,
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig_cat.update_traces(textposition="inside", textinfo="percent+label")
            fig_cat.update_layout(height=340, margin=dict(l=10, r=10, t=20, b=10), showlegend=False)
            st.plotly_chart(fig_cat, use_container_width=True)
        else:
            st.info("Agrega productos para ver la distribución por categoría.")

    # Fila 4: Ventas últimos 7 días + Top 5 Productos Más Vendidos (estilo Stockify)
    v_left, v_right = st.columns(2)

    with v_left:
        st.subheader(":material/payments: Ventas de los últimos 7 días")
        df_v7 = ventas_ultimos_dias(7)
        if not df_v7.empty:
            fig_v7 = px.bar(
                df_v7,
                x="dia",
                y="ingresos",
                text="ingresos",
                color_discrete_sequence=["#3B82F6"],
                labels={"dia": "Día", "ingresos": "Ingresos (S/)"},
            )
            fig_v7.update_traces(texttemplate="S/ %{text:,.0f}", textposition="outside")
            fig_v7.update_layout(height=320, margin=dict(l=10, r=10, t=20, b=10))
            st.plotly_chart(fig_v7, use_container_width=True)
        else:
            st.info("Aún no hay ventas en los últimos 7 días.")

    with v_right:
        st.subheader(":material/leaderboard: Top 5 Productos Más Vendidos")
        df_top = top_productos_vendidos(5)
        if not df_top.empty:
            df_top_sorted = df_top.sort_values("unidades_vendidas", ascending=True)
            fig_top = px.bar(
                df_top_sorted,
                x="unidades_vendidas",
                y="producto",
                orientation="h",
                color="ingresos",
                text="unidades_vendidas",
                color_continuous_scale="Viridis",
                labels={"unidades_vendidas": "Unidades", "producto": "Producto", "ingresos": "Ingresos (S/)"},
            )
            fig_top.update_traces(textposition="outside")
            fig_top.update_layout(height=320, margin=dict(l=10, r=10, t=20, b=10), coloraxis_showscale=False)
            st.plotly_chart(fig_top, use_container_width=True)
        else:
            st.info("Registra ventas para ver el ranking de productos.")

    st.divider()

    # Fila 5: Alertas de Stock Crítico + Actividad Reciente
    b_left, b_right = st.columns([1.2, 1])

    with b_left:
        st.subheader(":material/warning: Alertas de Stock Crítico")
        alertas = MotorInferencia().evaluar(productos)
        if alertas:
            df_al = pd.DataFrame(alertas)[["codigo", "producto", "almacen", "stock", "minimo", "severidad", "conclusion"]]
            st.dataframe(df_al, use_container_width=True, hide_index=True)
        else:
            st.success("Todos los productos mantienen niveles óptimos de stock.")

    with b_right:
        st.subheader(":material/history: Actividad Reciente")
        movs = listar_movimientos(8)
        if movs:
            df_rec = pd.DataFrame(movs)[["fecha", "tipo", "producto", "cantidad", "usuario"]]
            st.dataframe(df_rec, use_container_width=True, hide_index=True)
        else:
            st.info("Sin movimientos recientes.")
