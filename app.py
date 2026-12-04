"""Punto de entrada principal de StockWise (Streamlit + MySQL + RBAC)."""

from pathlib import Path
from urllib.parse import quote
import html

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
SIDEBAR_SYMBOL = ASSETS_DIR / "stockwise_symbol.png"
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
        box-sizing: border-box;
        width: 252px !important;
        min-width: 252px !important;
        max-width: 252px !important;
        background: #0F172A;
        border-right: 1px solid #1E293B;
        transition: width 200ms ease, min-width 200ms ease, max-width 200ms ease;
    }

    [data-testid="stSidebar"] > div:first-child { background: #0F172A; }
    [data-testid="stSidebar"] [data-testid="stSidebarHeader"] { display: none; }
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        display: flex;
        flex-direction: column;
        padding: 14px 12px 12px;
    }
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        display: flex;
        flex: 1 1 auto;
        flex-direction: column;
    }
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"] {
        display: flex;
        flex: 1 1 auto;
        flex-direction: column;
        min-height: 100%;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #CBD5E1; }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.35rem; }
    [data-testid="stSidebar"] .st-key-sw-brand {
        align-items: center;
        min-height: 48px;
        margin: 0 0 8px;
        padding: 0 2px 10px;
        border-bottom: 1px solid #273449;
    }
    [data-testid="stSidebar"] .st-key-sw-brand [data-testid="stHorizontalBlock"] {
        align-items: center;
        gap: 4px;
    }
    [data-testid="stSidebar"] .st-key-sw-brand [data-testid="stImage"] img {
        object-fit: contain;
        width: 22px;
        height: 22px;
        filter: brightness(0) invert(1);
    }
    [data-testid="stSidebar"] .st-key-sw-brand [data-testid="stColumn"]:first-child [data-testid="stImage"] {
        display: grid;
        place-items: center;
        width: 32px;
        height: 32px;
        padding: 4px;
        box-sizing: border-box;
        border-radius: 7px;
        background: #2563EB;
    }
    [data-testid="stSidebar"] .st-key-sw-brand [data-testid="stMarkdownContainer"] p {
        margin: 0;
        color: #F8FAFC;
        font-size: 15px;
        font-weight: 650;
        letter-spacing: -0.02em;
        white-space: nowrap;
    }
    [data-testid="stSidebar"] .st-key-sw-profile {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 0 0 12px;
        padding: 4px 8px;
    }
    [data-testid="stSidebar"] .sw-avatar {
        display: grid;
        place-items: center;
        width: 34px;
        height: 34px;
        flex: 0 0 34px;
        border-radius: 50%;
        background: #334155;
        color: #DBEAFE;
        font-size: 12px;
        font-weight: 650;
    }
    [data-testid="stSidebar"] .sw-profile-name {
        color: #F1F5F9;
        font-size: 13px;
        font-weight: 600;
        line-height: 18px;
    }
    [data-testid="stSidebar"] .sw-profile-role {
        color: #94A3B8;
        font-size: 11px;
        line-height: 16px;
    }
    [data-testid="stSidebar"] .sw-avatar svg {
        width: 17px;
        height: 17px;
        fill: none;
        stroke: currentColor;
        stroke-width: 1.7;
        stroke-linecap: round;
        stroke-linejoin: round;
    }
    [data-testid="stSidebar"] .sw-nav-heading {
        margin: 7px 8px 5px;
        color: #94A3B8;
        font-size: 10px;
        font-weight: 650;
        letter-spacing: 0.09em;
        text-transform: uppercase;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-"] { margin: 1px 0; }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-"] button {
        display: flex;
        align-items: center;
        min-height: 42px;
        height: 42px;
        width: 100%;
        padding: 0 12px;
        gap: 11px;
        border: 0;
        border-radius: 7px;
        background: transparent;
        color: #CBD5E1;
        text-align: left;
        font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 13.5px;
        font-weight: 450;
        box-shadow: none;
        transition: background-color 200ms ease, color 200ms ease;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-"] button:hover {
        border: 0;
        background: #1E293B;
        color: #F8FAFC;
        box-shadow: none;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-"] button:focus-visible,
    [data-testid="stSidebar"] .st-key-sw-toggle button:focus-visible,
    [data-testid="stSidebar"] .st-key-sw-logout button:focus-visible {
        outline: 2px solid #60A5FA;
        outline-offset: 2px;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-"] button::before,
    [data-testid="stSidebar"] .st-key-sw-logout button::before,
    [data-testid="stSidebar"] .st-key-sw-toggle button::before {
        content: "";
        display: inline-block;
        width: 18px;
        height: 18px;
        flex: 0 0 18px;
        background-color: currentColor;
        -webkit-mask: var(--sw-icon) center / contain no-repeat;
        mask: var(--sw-icon) center / contain no-repeat;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-row-active-"] button {
        background: #2563EB;
        color: #FFFFFF;
        font-weight: 550;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-row-active-"] button:hover {
        background: #2563EB;
        color: #FFFFFF;
    }
    [data-testid="stSidebar"] [class*="st-key-sw-nav-row-active-"] button::after {
        content: "›";
        margin-left: auto;
        color: #FFFFFF;
        font-size: 18px;
        line-height: 1;
    }
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-bottom: 72px; box-sizing: border-box; }
    [data-testid="stSidebar"] .st-key-sw-logout {
        position: fixed;
        left: 0;
        bottom: 0;
        z-index: 100;
        box-sizing: border-box;
        width: 252px;
        padding: 10px 14px 14px;
        border-top: 1px solid #273449;
        background: #0F172A;
    }
    [data-testid="stSidebar"] .st-key-sw-logout button {
        display: flex;
        align-items: center;
        min-height: 38px;
        width: 100%;
        padding: 0 12px;
        gap: 11px;
        border: 0;
        border-radius: 7px;
        background: transparent;
        color: #CBD5E1;
        font-size: 13px;
        box-shadow: none;
    }
    [data-testid="stSidebar"] .st-key-sw-logout button:hover {
        border: 0;
        background: #1E293B;
        color: #F8FAFC;
        box-shadow: none;
    }
    [data-testid="stSidebar"] .st-key-sw-toggle { margin: 0 0 5px; }
    [data-testid="stSidebar"] .st-key-sw-toggle button {
        display: grid;
        place-items: center;
        width: 32px;
        min-height: 32px;
        padding: 0;
        border: 0;
        border-radius: 6px;
        background: transparent;
        color: #94A3B8;
        font-size: 19px;
        box-shadow: none;
        transition: background-color 200ms ease, color 200ms ease;
    }
    [data-testid="stSidebar"] .st-key-sw-toggle button:hover {
        border: 0;
        background: #1E293B;
        color: #F8FAFC;
        box-shadow: none;
    }
    [data-testid="stSidebar"] .st-key-sw-toggle button p {
        position: absolute;
        width: 1px;
        height: 1px;
        overflow: hidden;
        clip: rect(0, 0, 0, 0);
        white-space: nowrap;
    }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) {
        width: 72px !important;
        min-width: 72px !important;
        max-width: 72px !important;
    }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) [data-testid="stSidebarContent"] { padding: 12px 8px; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-brand { padding: 0; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-brand [data-testid="stColumn"]:first-child { display: none; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-brand [data-testid="stColumn"]:nth-child(2) { display: none; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-brand [data-testid="stColumn"]:last-child { flex: 1 1 100%; width: 100%; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-profile .sw-profile-meta,
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .sw-nav-heading { display: none; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-profile { justify-content: center; padding: 8px 0; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) [class*="st-key-sw-nav-"] button,
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-logout button { justify-content: center; padding: 0; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) [class*="st-key-sw-nav-"] button p,
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-logout button p {
        position: absolute;
        width: 1px;
        height: 1px;
        overflow: hidden;
        clip: rect(0, 0, 0, 0);
        white-space: nowrap;
    }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-toggle { display: flex; justify-content: center; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-toggle button { width: 40px; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) [class*="st-key-sw-nav-row-active-"] button::after { display: none; }
    [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) .st-key-sw-logout { width: 72px; padding: 10px 8px 14px; }
    @media (max-width: 700px) {
        [data-testid="stSidebar"] { width: min(252px, 84vw) !important; min-width: min(252px, 84vw) !important; max-width: min(252px, 84vw) !important; }
        [data-testid="stSidebar"]:has(.sw-sidebar-collapsed) { width: 72px !important; min-width: 72px !important; max-width: 72px !important; }
        [data-testid="stSidebar"] .st-key-sw-logout { width: min(252px, 84vw); }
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

ICONOS_LUCIDE = {
    "dashboard": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "productos": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 8 9 5 9-5M3 13l9 5 9-5M12 13v8"/>',
    "ventas": '<path d="M6 7h12l1 14H5L6 7Z"/><path d="M9 7a3 3 0 0 1 6 0"/><path d="m9 14 2 2 4-4"/>',
    "inventario": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5M3 16l9 5 9-5M12 8v5"/>',
    "alertas": '<path d="m10.3 3.9-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.7-3.1l-8-14a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4m0 4h.01"/>',
    "reportes": '<path d="M3 3v18h18"/><path d="M18 17V9m-5 8V5m-5 12v-4"/>',
    "usuarios": '<path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 8v6m3-3h-6"/>',
    "acerca": '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3m-.1 4h.01"/>',
    "logout": '<path d="M10 17l5-5-5-5"/><path d="M15 12H3"/><path d="M12 3h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-6"/>',
    "toggle": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18m4-12 3 3-3 3"/>',
}


def _estilos_iconos_sidebar() -> str:
    """Genera iconos Lucide como máscaras SVG, sin añadir dependencias."""
    reglas = []
    for clave, trazos in ICONOS_LUCIDE.items():
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{trazos}</svg>'
        icono = quote(svg, safe="")
        if clave == "logout":
            objetivo = ".st-key-sw-logout button"
        elif clave == "toggle":
            objetivo = ".st-key-sw-toggle button"
        else:
            objetivo = f".st-key-sw-nav-{clave} button"
        reglas.append(f'{objetivo} {{ --sw-icon: url("data:image/svg+xml,{icono}"); }}')
    return "<style>" + "\n".join(reglas) + "</style>"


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

    permitidos = [clave for clave in MODULOS if usuario.tiene_permiso(clave)]
    seleccion = st.session_state.get("stockwise_active_module")
    if seleccion not in permitidos and permitidos:
        seleccion = permitidos[0]
        st.session_state["stockwise_active_module"] = seleccion

    with st.sidebar:
        st.markdown(_estilos_iconos_sidebar(), unsafe_allow_html=True)
        contraido = st.session_state.get("stockwise_sidebar_collapsed", False)
        if contraido:
            st.markdown('<span class="sw-sidebar-collapsed" aria-hidden="true"></span>', unsafe_allow_html=True)

        with st.container(key="sw-brand"):
            logo_col, name_col, toggle_col = st.columns([0.18, 0.58, 0.24], vertical_alignment="center", gap="small")
            with logo_col:
                st.image(str(SIDEBAR_SYMBOL), width=22)
            with name_col:
                st.markdown("StockWise")
            with toggle_col:
                if st.button("Expandir menú" if contraido else "Contraer menú", key="sw-toggle", help="Expandir sidebar" if contraido else "Contraer sidebar"):
                    st.session_state["stockwise_sidebar_collapsed"] = not contraido
                    st.rerun()

        nombre = html.escape(str(usuario.nombre_completo))
        rol = html.escape(str(usuario.rol.nombre))
        with st.container(key="sw-profile"):
            avatar_col, meta_col = st.columns([0.22, 0.78], vertical_alignment="center", gap="small")
            with avatar_col:
                st.markdown(
                    '<div class="sw-avatar"><svg viewBox="0 0 24 24" aria-hidden="true">'
                    '<path d="M20 21a8 8 0 0 0-16 0"/><circle cx="12" cy="8" r="5"/>'
                    '</svg></div>',
                    unsafe_allow_html=True,
                )
            with meta_col:
                st.markdown(
                    f'<div class="sw-profile-meta"><div class="sw-profile-name">{nombre}</div>'
                    f'<div class="sw-profile-role">{rol}</div></div>',
                    unsafe_allow_html=True,
                )

        if not permitidos:
            st.error("Tu rol no tiene módulos asignados. Contacta al administrador.")
        else:
            categorias = (
                ("General", ("dashboard", "productos", "ventas", "inventario", "alertas", "reportes")),
                ("Administración", ("usuarios", "acerca")),
            )
            for titulo, claves in categorias:
                disponibles = [clave for clave in claves if clave in permitidos]
                if not disponibles:
                    continue
                st.markdown(f'<div class="sw-nav-heading">{titulo}</div>', unsafe_allow_html=True)
                for clave in disponibles:
                    etiqueta = MODULOS[clave][0].split(" ", 1)[1]
                    fila = "sw-nav-row-active-" if seleccion == clave else "sw-nav-row-"
                    with st.container(key=f"{fila}{clave}"):
                        if st.button(etiqueta, key=f"sw-nav-{clave}", help=etiqueta):
                            st.session_state["stockwise_active_module"] = clave
                            st.rerun()

        with st.container(key="sw-logout"):
            if st.button("Cerrar sesión", key="sw-logout-button", help="Cerrar sesión"):
                st.session_state.pop("usuario", None)
                st.session_state.pop("stockwise_active_module", None)
                st.rerun()

    if permitidos:
        _, render_fn = MODULOS[seleccion]
        render_fn()


if __name__ == "__main__":
    main()
