"""Módulo UI de control de inventario y movimientos."""

import pandas as pd
import streamlit as st

from services.inventario_service import listar_movimientos, registrar_movimiento
from services.producto_service import listar_productos


def render_inventario() -> None:
    st.title(":material/inventory_2: Control de Inventario")
    usuario = st.session_state["usuario"]
    productos = listar_productos()

    if not productos:
        st.info("Registra productos primero para gestionar movimientos.")
        return

    with st.form("form_movimiento"):
        st.subheader("Registrar Movimiento de Inventario")
        c1, c2, c3 = st.columns([2, 1, 1])
        prod = c1.selectbox(
            "Producto",
            productos,
            format_func=lambda p: f"{p['codigo']} - {p['nombre']} (Stock actual: {p['stock']})",
        )
        tipo = c2.selectbox("Tipo de movimiento", ["ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"])
        cantidad = c3.number_input("Cantidad", step=1, value=1)
        motivo = st.text_input("Motivo / Referencia", value="Reposición de almacén")

        if st.form_submit_button("Guardar movimiento", type="primary"):
            try:
                mid = registrar_movimiento(prod["id"], int(cantidad), tipo, motivo, usuario_id=usuario.id)
                st.success(f"Movimiento #{mid} ({tipo}) registrado correctamente.", icon=":material/check_circle:")
                st.rerun()
            except Exception as exc:
                st.error(f"No se pudo registrar el movimiento. {exc}", icon=":material/error:")

    st.subheader("Historial de Movimientos")
    movs = listar_movimientos(100)
    if movs:
        st.dataframe(pd.DataFrame(movs), use_container_width=True, hide_index=True)
    else:
        st.info("No hay movimientos registrados.")
