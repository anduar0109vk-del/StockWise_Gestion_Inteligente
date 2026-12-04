"""Módulo UI transaccional de registro e historial de ventas."""

import pandas as pd
import streamlit as st

from services.producto_service import listar_productos
from services.venta_service import listar_detalle_ventas, listar_ventas, registrar_venta


def render_ventas() -> None:
    st.title(":material/point_of_sale: Gestión de Ventas")
    usuario = st.session_state["usuario"]
    productos = [p for p in listar_productos() if int(p["stock"]) > 0]

    tab_reg, tab_hist = st.tabs(
        [":material/add_shopping_cart: Registrar Venta", ":material/receipt_long: Historial y Detalle"]
    )

    with tab_reg:
        if not productos:
            st.info("No hay productos con stock disponible para vender.")
        else:
            with st.form("form_venta"):
                c1, c2 = st.columns(2)
                cliente = c1.text_input("Cliente", value="Público General")
                canal = c2.selectbox("Canal de venta", ["Tienda Física", "Online", "Mayorista"])

                st.markdown("#### Selecciona las cantidades")
                items = {}
                total_preview = 0.0
                cantidad_negativa = False
                for p in productos:
                    qty = st.number_input(
                        f"{p['codigo']} · {p['nombre']} | S/ {p['precio']:.2f} | Stock: {p['stock']}",
                        step=1,
                        key=f"venta_qty_{p['id']}",
                    )
                    cantidad_negativa = cantidad_negativa or qty < 0
                    if qty > 0:
                        items[p["id"]] = int(qty)
                        total_preview += float(p["precio"]) * int(qty)

                st.info(f"Total estimado de la venta: **S/ {total_preview:,.2f}**")
                if st.form_submit_button("Confirmar venta", type="primary"):
                    if cantidad_negativa:
                        st.error("No se registró la venta. Las cantidades no pueden ser negativas.", icon=":material/error:")
                    elif not items:
                        st.warning("Selecciona al menos un producto con una cantidad mayor que cero.", icon=":material/warning:")
                    else:
                        try:
                            vid, total = registrar_venta(items, cliente=cliente, canal=canal, usuario_id=usuario.id)
                            st.success(f"Venta #{vid} registrada por S/ {total:,.2f}. Stock y gráficos actualizados.", icon=":material/check_circle:")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"No se pudo registrar la venta. {exc}", icon=":material/error:")

    with tab_hist:
        ventas = listar_ventas()
        if ventas:
            st.subheader("Ventas recientes")
            st.dataframe(pd.DataFrame(ventas), use_container_width=True, hide_index=True)
            detalles = listar_detalle_ventas()
            if detalles:
                st.subheader("Detalle por producto vendido")
                st.dataframe(pd.DataFrame(detalles), use_container_width=True, hide_index=True)
        else:
            st.info("Aún no se han registrado ventas.")
