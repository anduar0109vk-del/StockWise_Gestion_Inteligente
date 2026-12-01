"""Módulo UI del Motor de Reglas Lógicas (Unidad 2: hechos, predicados, unificación e inferencia)."""

import pandas as pd
import streamlit as st

from logic.motor_inferencia import MotorInferencia
from services.producto_service import listar_productos


def render_alertas() -> None:
    st.title(":material/psychology: Alertas Inteligentes (Motor de Reglas Lógicas)")
    st.caption("Evaluación declarativa de hechos, predicados y reglas con control de prioridad e indeterminismo.")

    productos = listar_productos()
    if not productos:
        st.info("No hay productos registrados para evaluar.")
        return

    severidad = st.selectbox("Filtrar por severidad", ["Todas", "Crítica", "Alta", "Media", "Baja"])
    motor = MotorInferencia()
    conclusiones = motor.consultar_por_severidad(productos, severidad)

    c1, c2, c3 = st.columns(3)
    c1.metric("Hechos evaluados", len(productos))
    c2.metric("Reglas activas", len(motor.reglas))
    c3.metric("Alertas inferidas", len(conclusiones))

    if conclusiones:
        df = pd.DataFrame(conclusiones)[
            ["regla", "severidad", "codigo", "producto", "almacen", "stock", "minimo", "condicion", "conclusion", "recomendacion"]
        ]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.success("No se encontraron alertas para el filtro seleccionado.")

    with st.expander(":material/menu_book: Base de conocimiento y reglas configuradas"):
        reglas_info = [
            {"ID": r.id_regla, "Prioridad": r.prioridad, "Severidad": r.severidad, "Conclusión": r.conclusion}
            for r in motor.reglas
        ]
        st.dataframe(pd.DataFrame(reglas_info), use_container_width=True, hide_index=True)
