"""Pantalla de inicio de sesión de StockWise."""

from pathlib import Path

import streamlit as st

from database.schema import initialize_database
from services.auth_service import autenticar_usuario, registrar_usuario

LOGO_PATH = Path(__file__).resolve().parents[1] / "assets" / "stockwise_wordmark.png"


def render_login() -> None:
    """Muestra el inicio de sesión, registro y cuentas de demostración."""
    _, col_centro, _ = st.columns([1, 1.4, 1])
    with col_centro:
        st.image(str(LOGO_PATH), width=270)
        st.caption("Sistema Inteligente de Gestión y Análisis de Inventario · MySQL + Multiparadigma")

        registro_exitoso = st.session_state.pop("registro_exitoso", None)
        if registro_exitoso:
            st.success(registro_exitoso, icon=":material/check_circle:")

        tab_login, tab_registro = st.tabs(
            [":material/login: Iniciar sesión", ":material/person_add: Registrarse"]
        )

        with tab_login:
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

        with tab_registro:
            st.caption("Las cuentas nuevas se activan con permisos de Vendedor. Para otros accesos, contacta al administrador.")
            with st.form("register_form"):
                nombre_completo = st.text_input("Nombre completo *", max_chars=120)
                usuario_nuevo = st.text_input("Usuario *", max_chars=50, placeholder="Ej. maria.lopez")
                email = st.text_input("Correo electrónico (opcional)", max_chars=120)
                password_nueva = st.text_input("Contraseña *", type="password")
                confirmar_password = st.text_input("Confirmar contraseña *", type="password")
                registro_enviado = st.form_submit_button(
                    "Crear cuenta", use_container_width=True, type="primary"
                )

                if registro_enviado:
                    try:
                        initialize_database()
                        registrar_usuario(
                            usuario_nuevo,
                            nombre_completo,
                            email,
                            password_nueva,
                            confirmar_password,
                        )
                        st.session_state["registro_exitoso"] = (
                            "Cuenta creada correctamente con rol Vendedor. Ya puedes iniciar sesión."
                        )
                        st.rerun()
                    except Exception as exc:
                        st.error(f"No se pudo crear la cuenta. {exc}", icon=":material/error:")
