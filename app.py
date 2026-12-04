"""Punto de entrada principal de StockWise (Streamlit + MySQL + RBAC)."""

from pathlib import Path

import streamlit as st
from PIL import Image

from database.schema import initialize_database
from ui.acerca import render_acerca
from ui.alertas import render_alertas
from ui.auth import render_login
from ui.dashboard import render_dashboard
from ui.inventario import render_inventario
from ui.productos import render_productos
from ui.reportes import render_reportes
from ui.usuarios import render_usuarios
from ui.ventas import render_ventas

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
SIDEBAR_LOGO = ASSETS_DIR / "stockwise_logo_sidebar.png"
FAVICON = Image.open(ASSETS_DIR / "stockwise_favicon.png").convert("RGBA")

st.set_page_config(page_title="StockWise | Gestión Inteligente", page_icon=FAVICON, layout="wide")

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background: #F3F6FA;
    }

    [data-testid="stHeader"] {
        background: rgba(243, 246, 250, 0.9);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102A43 0%, #173F5F 100%);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] label {
        color: #EAF2F8;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] *,
    [data-testid="stSidebar"] label * {
        color: #EAF2F8 !important;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [data-testid="stImage"] img {
        border-radius: 10px;
    }

    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"],
    [data-testid="stSidebar"] button {
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.28);
        background: rgba(255, 255, 255, 0.12);
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3 {
        color: #12334A;
        letter-spacing: -0.02em;
    }

    [data-testid="stMetric"] {
        padding: 1rem 1.1rem;
        border: 1px solid #DCE6EF;
        border-left: 4px solid #0B827A;
        border-radius: 12px;
        background: #FFFFFF;
        box-shadow: 0 3px 12px rgba(16, 42, 67, 0.05);
    }

    [data-testid="stMetricValue"] {
        color: #12334A;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        font-size: clamp(1.05rem, 2vw, 1.55rem) !important;
        white-space: nowrap;
    }

    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stExpander"] {
        border-color: #DCE6EF;
        border-radius: 12px;
        background: #FFFFFF;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #DCE6EF;
        border-radius: 10px;
        overflow: hidden;
    }

    [data-testid="stBaseButton-primary"] {
        border: 0;
        border-radius: 9px;
        background: #0B827A;
    }

    [data-testid="stBaseButton-primary"]:hover {
        background: #086B65;
        border: 0;
    }

    [data-testid="stTextInput"] input:focus {
        border-color: #0B827A;
        box-shadow: 0 0 0 1px #0B827A;
    }

    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1.25rem 1rem 2rem;
        }

        [data-testid="stMetric"] {
            padding: 0.8rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

MODULOS = {
    "dashboard": (":material/dashboard: Dashboard", render_dashboard),
    "productos": (":material/inventory_2: Productos", render_productos),
    "ventas": (":material/point_of_sale: Ventas", render_ventas),
    "inventario": (":material/inventory: Inventario", render_inventario),
    "alertas": (":material/psychology: Alertas Inteligentes", render_alertas),
    "reportes": (":material/monitoring: Reportes", render_reportes),
    "usuarios": (":material/manage_accounts: Roles y Usuarios", render_usuarios),
    "acerca": (":material/info: Acerca del Proyecto", render_acerca),
}


def main() -> None:
    if "db_initialized" not in st.session_state:
        try:
            initialize_database()
            st.session_state["db_initialized"] = True
        except Exception as exc:
            st.warning(f"No se pudo conectar automáticamente a MySQL: {exc}")

    usuario = st.session_state.get("usuario")
    if usuario is None:
        render_login()
        return

    with st.sidebar:
        st.image(str(SIDEBAR_LOGO), width=220)
        st.markdown(f":material/account_circle: **{usuario.nombre_completo}**")
        st.markdown(f":material/admin_panel_settings: Rol: **{usuario.rol.nombre}**")
        st.divider()

        permitidos = [clave for clave in MODULOS if usuario.tiene_permiso(clave)]
        if not permitidos:
            st.error("Tu rol no tiene módulos asignados. Contacta al administrador.")
        else:
            seleccion = st.radio(
                "Navegación",
                permitidos,
                format_func=lambda k: MODULOS[k][0],
            )

        st.divider()
        if st.button("Cerrar sesión", use_container_width=True):
            st.session_state.pop("usuario", None)
            st.rerun()

    if permitidos:
        _, render_fn = MODULOS[seleccion]
        render_fn()


if __name__ == "__main__":
    main()
