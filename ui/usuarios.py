"""Módulo UI de administración dinámica de Roles y Usuarios en MySQL."""

import pandas as pd
import streamlit as st

from database.schema import PERMISOS_DISPONIBLES
from services.auth_service import (
    actualizar_rol,
    actualizar_usuario,
    crear_rol,
    crear_usuario,
    eliminar_rol,
    eliminar_usuario,
    listar_roles,
    listar_usuarios,
)


def render_usuarios() -> None:
    st.title(":material/admin_panel_settings: Control de Acceso: Roles y Usuarios (MySQL)")
    st.caption("Cada rol o usuario creado o modificado se guarda inmediatamente en la base de datos MySQL.")

    current_user = st.session_state["usuario"]
    tab_roles, tab_users = st.tabs(
        [":material/security: Roles y Permisos", ":material/groups: Usuarios del Sistema"]
    )

    roles = listar_roles()
    usuarios = listar_usuarios()

    with tab_roles:
        st.subheader("Roles registrados")
        df_roles = pd.DataFrame(
            [
                {
                    "ID": r["id"],
                    "Rol": r["nombre"],
                    "Descripción": r["descripcion"],
                    "Permisos": ", ".join(r["permisos_lista"]),
                    "Usuarios": r["total_usuarios"],
                    "Base": "Sí" if r["es_sistema"] else "Personalizado",
                }
                for r in roles
            ]
        )
        st.dataframe(df_roles, use_container_width=True, hide_index=True)

        c_new, c_edit = st.columns(2)
        with c_new:
            st.markdown("#### :material/add_circle: Crear Nuevo Rol")
            with st.form("form_nuevo_rol"):
                r_nombre = st.text_input("Nombre del rol *", placeholder="Ej. Supervisor")
                r_desc = st.text_input("Descripción", placeholder="Ej. Supervisa ventas y reportes")
                r_perms = st.multiselect(
                    "Módulos permitidos *",
                    PERMISOS_DISPONIBLES,
                    default=["dashboard", "reportes", "acerca"],
                )
                if st.form_submit_button("Crear rol en MySQL", type="primary"):
                    try:
                        crear_rol(r_nombre, r_desc, r_perms)
                        st.success(f"Rol '{r_nombre}' guardado en MySQL.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

        with c_edit:
            st.markdown("#### :material/edit: Editar o Eliminar Rol")
            rol_sel = st.selectbox("Selecciona un rol", roles, format_func=lambda r: f"{r['nombre']} ({r['total_usuarios']} usuarios)")
            with st.form("form_edit_rol"):
                er_nombre = st.text_input("Nombre", value=rol_sel["nombre"])
                er_desc = st.text_input("Descripción", value=rol_sel["descripcion"] or "")
                er_perms = st.multiselect("Permisos", PERMISOS_DISPONIBLES, default=rol_sel["permisos_lista"])
                b1, b2 = st.columns(2)
                if b1.form_submit_button("Actualizar rol", type="primary", use_container_width=True):
                    try:
                        actualizar_rol(rol_sel["id"], er_nombre, er_desc, er_perms)
                        st.success("Rol actualizado en MySQL.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
                if b2.form_submit_button("Eliminar rol", use_container_width=True):
                    try:
                        eliminar_rol(rol_sel["id"])
                        st.warning("Rol eliminado de MySQL.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

    with tab_users:
        st.subheader("Usuarios registrados")
        df_users = pd.DataFrame(
            [
                {
                    "ID": u["id"],
                    "Usuario": u["username"],
                    "Nombre Completo": u["nombre_completo"],
                    "Email": u["email"],
                    "Rol": u["rol_nombre"],
                    "Estado": "Activo" if u["activo"] else "Inactivo",
                }
                for u in usuarios
            ]
        )
        st.dataframe(df_users, use_container_width=True, hide_index=True)

        rol_map = {r["nombre"]: r["id"] for r in roles}
        u_new, u_edit = st.columns(2)

        with u_new:
            st.markdown("#### :material/person_add: Registrar Nuevo Usuario")
            with st.form("form_nuevo_usuario"):
                u_username = st.text_input("Usuario (login) *", placeholder="Ej. jlopez")
                u_nombre = st.text_input("Nombre completo *", placeholder="Ej. Juan López")
                u_email = st.text_input("Correo electrónico", placeholder="usuario@example.com")
                u_pass = st.text_input("Contraseña *", type="password")
                u_rol = st.selectbox("Rol asignado", list(rol_map.keys()))
                u_activo = st.checkbox("Usuario activo", value=True)
                if st.form_submit_button("Crear usuario en MySQL", type="primary"):
                    try:
                        crear_usuario(u_username, u_nombre, u_email, u_pass, rol_map[u_rol], u_activo)
                        st.success(f"Usuario '{u_username}' creado en MySQL.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

        with u_edit:
            st.markdown("#### :material/manage_accounts: Editar o Eliminar Usuario")
            u_sel = st.selectbox("Selecciona un usuario", usuarios, format_func=lambda u: f"{u['username']} - {u['nombre_completo']} ({u['rol_nombre']})")
            with st.form("form_edit_usuario"):
                eu_nombre = st.text_input("Nombre completo", value=u_sel["nombre_completo"])
                eu_email = st.text_input("Correo", value=u_sel["email"] or "")
                rol_keys = list(rol_map.keys())
                eu_rol = st.selectbox("Rol", rol_keys, index=rol_keys.index(u_sel["rol_nombre"]))
                eu_activo = st.checkbox("Activo", value=bool(u_sel["activo"]))
                eu_pass = st.text_input("Nueva contraseña (opcional)", type="password")
                ub1, ub2 = st.columns(2)
                if ub1.form_submit_button("Actualizar usuario", type="primary", use_container_width=True):
                    try:
                        actualizar_usuario(u_sel["id"], eu_nombre, eu_email, rol_map[eu_rol], eu_activo, eu_pass)
                        st.success("Usuario actualizado en MySQL.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
                if ub2.form_submit_button("Eliminar usuario", use_container_width=True):
                    try:
                        eliminar_usuario(u_sel["id"], current_user_id=current_user.id)
                        st.warning("Usuario eliminado de MySQL.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
