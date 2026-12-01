"""Pantalla de inicio de sesión y configuración rápida de conexión MySQL."""

import streamlit as st

from database.connection import get_db_config, set_runtime_db_config, test_connection
from database.schema import initialize_database
from services.auth_service import autenticar_usuario


def render_login() -> None:
    """Muestra el formulario de autenticación y acceso a configuración MySQL."""
    _, col_centro, _ = st.columns([1, 1.4, 1])
    with col_centro:
        st.markdown("## :material/inventory_2: StockWise")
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

        with st.expander(":material/settings: Configuración de MySQL (Workbench)"):
            cfg = get_db_config()
            with st.form("mysql_cfg_form"):
                host = st.text_input("Host", value=cfg["host"])
                port = st.number_input("Puerto", value=int(cfg["port"]), step=1)
                user = st.text_input("Usuario MySQL", value=cfg["user"])
                pwd = st.text_input("Contraseña MySQL", value=cfg["password"], type="password")
                db_name = st.text_input("Base de datos", value=cfg["database"])
                c1, c2 = st.columns(2)
                if c1.form_submit_button("Probar conexión", use_container_width=True):
                    set_runtime_db_config(host, int(port), user, pwd, db_name)
                    ok, msg = test_connection()
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                if c2.form_submit_button("Inicializar BD MySQL", use_container_width=True):
                    try:
                        set_runtime_db_config(host, int(port), user, pwd, db_name)
                        initialize_database()
                        st.success(f"Base de datos '{db_name}' verificada e inicializada.")
                    except Exception as exc:
                        st.error(str(exc))
