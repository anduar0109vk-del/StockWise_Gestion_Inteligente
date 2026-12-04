"""Pantalla de inicio de sesión de StockWise."""

from pathlib import Path

import streamlit as st

from database.schema import initialize_database
from services.auth_service import autenticar_usuario

LOGO_PATH = Path(__file__).resolve().parents[1] / "assets" / "stockwise_wordmark.png"


def render_login() -> None:
    """Muestra el formulario de autenticación y las cuentas de demostración."""
    _, col_centro, _ = st.columns([1, 1.4, 1])
    with col_centro:
        st.image(str(LOGO_PATH), width=270)
        st.caption("Sistema Inteligente de Gestión y Análisis de Inventario · MySQL + Multiparadigma")

        with st.form("login_form"):
            username = st.text_input("Usuario", placeholder="Ej. admin")
            password = st.text_input("Contraseña", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Iniciar sesión", use_container_width=True, type="primary")

            if submitted:
                try:
                    initialize_database()
                    usuario = autenticar_usuario(username, password)
                    st.session_state["usuario"] = usuario
                    st.success(f"Bienvenido, {usuario.nombre_completo}")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

        with st.expander(":material/key: Usuarios de prueba por rol"):
            cuentas = [
                ("admin_panel_settings", "Administrador", "admin", "admin123", "Acceso total a todos los módulos."),
                ("storefront", "Vendedor", "vendedor", "venta123", "Dashboard, productos y ventas."),
                ("warehouse", "Almacenero", "almacen", "almacen123", "Dashboard, productos, inventario y alertas."),
                ("query_stats", "Analista", "analista", "analista123", "Dashboard, alertas y reportes."),
            ]
            columnas = st.columns(2)
            for indice, (icono, rol, usuario_demo, clave_demo, acceso) in enumerate(cuentas):
                with columnas[indice % 2]:
                    with st.container(border=True):
                        st.markdown(f"#### :material/{icono}: {rol}")
                        st.markdown(f"**Usuario:** `{usuario_demo}`  \n**Contraseña:** `{clave_demo}`")
                        st.caption(acceso)
