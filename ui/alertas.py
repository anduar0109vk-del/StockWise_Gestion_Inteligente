"""Módulo UI del Motor de Reglas Lógicas (Unidad 2: hechos, predicados, unificación e inferencia)."""

import pandas as pd
import streamlit as st

from logic.motor_inferencia import MotorInferencia
from services.producto_service import listar_productos


def render_alertas() -> None:
    st.title(":material/psychology: Alertas Inteligentes (Motor de Reglas Lógicas)")
    st.caption("Avisos priorizados para facilitar la revisión y reposición del inventario.")

    productos = listar_productos()
    if not productos:
        st.info("No hay productos activos para evaluar alertas.", icon=":material/info:")
        return

    severidad = st.selectbox("Filtrar por severidad", ["Todas", "Crítica", "Alta", "Media", "Baja"])
    motor = MotorInferencia()
    conclusiones = motor.consultar_por_severidad(productos, severidad)

    c1, c2, c3 = st.columns(3)
    c1.metric("Hechos evaluados", len(productos))
    c2.metric("Reglas activas", len(motor.reglas))
    c3.metric("Alertas inferidas", len(conclusiones))

    if conclusiones:
        conteo_severidad = pd.Series([c["severidad"] for c in conclusiones]).value_counts()
        mensajes = [
            ("Crítica", st.error, ":material/error:", "Atienda estos casos de inmediato."),
            ("Alta", st.warning, ":material/warning:", "Revise y programe acciones prioritarias."),
            ("Media", st.info, ":material/info:", "Se recomienda revisar estos productos."),
            ("Baja", st.info, ":material/notifications:", "Mantenga estos casos bajo seguimiento."),
        ]
        for nivel, mostrar, icono, recomendacion in mensajes:
            cantidad = int(conteo_severidad.get(nivel, 0))
            if cantidad:
                mostrar(
                    f"**Alerta {nivel.lower()}:** {cantidad} caso(s). {recomendacion}",
                    icon=icono,
                )

        df = pd.DataFrame(conclusiones)[
            ["regla", "severidad", "codigo", "producto", "almacen", "stock", "minimo", "condicion", "conclusion", "recomendacion"]
        ].rename(
            columns={
                "regla": "Regla",
                "severidad": "Severidad",
                "codigo": "Código",
                "producto": "Producto",
                "almacen": "Almacén",
                "stock": "Stock actual",
                "minimo": "Stock mínimo",
                "condicion": "Condición detectada",
                "conclusion": "Alerta",
                "recomendacion": "Acción recomendada",
            }
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.success(
            "No se detectaron alertas para el filtro seleccionado. El inventario cumple los criterios configurados.",
            icon=":material/check_circle:",
        )

    with st.expander(":material/menu_book: Base de conocimiento y reglas configuradas"):
        reglas_info = [
            {"ID": r.id_regla, "Prioridad": r.prioridad, "Severidad": r.severidad, "Conclusión": r.conclusion}
            for r in motor.reglas
        ]
        st.dataframe(pd.DataFrame(reglas_info), use_container_width=True, hide_index=True)
