"""Módulo UI de gestión de productos, categorías y almacenes."""

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from functional.operations import filtrar_generico
from services.producto_service import (
    actualizar_producto,
    crear_almacen,
    crear_categoria,
    crear_producto,
    eliminar_producto,
    listar_almacenes,
    listar_categorias,
    listar_productos,
)


def render_productos() -> None:
    st.title(":material/inventory_2: Gestión de Productos")
    usuario = st.session_state["usuario"]
    categorias = listar_categorias()
    almacenes = listar_almacenes()

    tab_lista, tab_nuevo, tab_editar, tab_aux = st.tabs(
        [
            ":material/search: Catálogo y Búsqueda",
            ":material/add_box: Registrar Producto",
            ":material/edit_note: Editar / Eliminar",
            ":material/category: Categorías y Almacenes",
        ]
    )

    productos = listar_productos()

    with tab_lista:
        f1, f2, f3 = st.columns([2, 1, 1])
        busqueda = f1.text_input("Buscar por código o nombre", placeholder="Ej. ELEC-001 o Arroz")
        cat_opts = ["Todas"] + [c["nombre"] for c in categorias]
        cat_sel = f2.selectbox("Categoría", cat_opts)
        alm_opts = ["Todos"] + [a["nombre"] for a in almacenes]
        alm_sel = f3.selectbox("Almacén", alm_opts)

        filtrados = filtrar_generico(
            productos,
            lambda p: (
                (not busqueda.strip() or busqueda.strip().lower() in p["nombre"].lower() or busqueda.strip().lower() in p["codigo"].lower())
                and (cat_sel == "Todas" or p["categoria_nombre"] == cat_sel)
                and (alm_sel == "Todos" or p["almacen_nombre"] == alm_sel)
            ),
        )
        if filtrados:
            df = pd.DataFrame(filtrados)[
                ["codigo", "nombre", "categoria_nombre", "almacen_nombre", "tipo_producto", "precio", "costo", "stock", "minimo", "maximo"]
            ]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No se encontraron productos con los filtros seleccionados.")

    with tab_nuevo:
        if not categorias or not almacenes:
            st.warning("Crea al menos una categoría y un almacén primero.")
        else:
            cat_map = {c["nombre"]: c["id"] for c in categorias}
            alm_map = {a["nombre"]: a["id"] for a in almacenes}
            with st.form("form_nuevo_prod"):
                c1, c2, c3 = st.columns(3)
                codigo = c1.text_input("Código SKU *", placeholder="Ej. TEC-010")
                nombre = c2.text_input("Nombre del producto *", placeholder="Ej. Monitor 24 pulgadas")
                tipo = c3.selectbox("Tipo (Herencia POO)", ["ESTANDAR", "PERECIBLE", "ELECTRONICO"])

                c4, c5, c6 = st.columns(3)
                cat_nom = c4.selectbox("Categoría", list(cat_map.keys()))
                alm_nom = c5.selectbox("Almacén", list(alm_map.keys()))
                precio = c6.number_input("Precio de venta (S/)", step=0.5, format="%.2f")

                c7, c8, c9, c10 = st.columns(4)
                costo = c7.number_input("Costo unitario (S/)", step=0.5, format="%.2f")
                stock = c8.number_input("Stock inicial", step=1, value=10)
                minimo = c9.number_input("Stock mínimo", step=1, value=5)
                maximo = c10.number_input("Stock máximo", step=1, value=100)

                e1, e2 = st.columns(2)
                fecha_venc = e1.date_input("Fecha de vencimiento (si es Perecible)", value=date.today() + timedelta(days=30))
                garantia = e2.number_input("Garantía en meses (si es Electrónico)", step=1, value=12)

                if st.form_submit_button("Registrar producto", type="primary"):
                    try:
                        crear_producto(
                            {
                                "codigo": codigo,
                                "nombre": nombre,
                                "categoria_id": cat_map[cat_nom],
                                "almacen_id": alm_map[alm_nom],
                                "tipo_producto": tipo,
                                "precio": precio,
                                "costo": costo,
                                "stock": stock,
                                "minimo": minimo,
                                "maximo": maximo,
                                "fecha_vencimiento": fecha_venc.isoformat() if tipo == "PERECIBLE" else None,
                                "garantia_meses": int(garantia) if tipo == "ELECTRONICO" else None,
                            },
                            usuario_id=usuario.id,
                        )
                        st.success("Producto registrado correctamente.", icon=":material/check_circle:")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"No se pudo registrar el producto. {exc}", icon=":material/error:")

    with tab_editar:
        if not productos:
            st.info("No hay productos registrados.")
        else:
            cat_map = {c["nombre"]: c["id"] for c in categorias}
            alm_map = {a["nombre"]: a["id"] for a in almacenes}
            elegido = st.selectbox(
                "Selecciona un producto",
                productos,
                format_func=lambda p: f"{p['codigo']} - {p['nombre']} (Stock: {p['stock']})",
            )
            with st.form("form_edit_prod"):
                a1, a2, a3 = st.columns(3)
                e_codigo = a1.text_input("Código", value=elegido["codigo"])
                e_nombre = a2.text_input("Nombre", value=elegido["nombre"])
                tipos = ["ESTANDAR", "PERECIBLE", "ELECTRONICO"]
                e_tipo = a3.selectbox("Tipo", tipos, index=tipos.index(elegido["tipo_producto"]))

                a4, a5, a6 = st.columns(3)
                cat_keys = list(cat_map.keys())
                alm_keys = list(alm_map.keys())
                e_cat = a4.selectbox("Categoría", cat_keys, index=cat_keys.index(elegido["categoria_nombre"]))
                e_alm = a5.selectbox("Almacén", alm_keys, index=alm_keys.index(elegido["almacen_nombre"]))
                e_precio = a6.number_input("Precio (S/)", value=float(elegido["precio"]))

                a7, a8, a9, a10 = st.columns(4)
                e_costo = a7.number_input("Costo (S/)", value=float(elegido["costo"]))
                e_stock = a8.number_input("Stock", step=1, value=int(elegido["stock"]))
                e_min = a9.number_input("Mínimo", step=1, value=int(elegido["minimo"]))
                e_max = a10.number_input("Máximo", step=1, value=int(elegido["maximo"]))

                b1, b2 = st.columns(2)
                if b1.form_submit_button("Guardar cambios", type="primary", use_container_width=True):
                    try:
                        actualizar_producto(
                            elegido["id"],
                            {
                                "codigo": e_codigo,
                                "nombre": e_nombre,
                                "categoria_id": cat_map[e_cat],
                                "almacen_id": alm_map[e_alm],
                                "tipo_producto": e_tipo,
                                "precio": e_precio,
                                "costo": e_costo,
                                "stock": e_stock,
                                "minimo": e_min,
                                "maximo": e_max,
                                "fecha_vencimiento": elegido.get("fecha_vencimiento"),
                                "garantia_meses": elegido.get("garantia_meses"),
                            },
                            usuario_id=usuario.id,
                        )
                        st.success("Producto actualizado correctamente.", icon=":material/check_circle:")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"No se pudieron guardar los cambios. {exc}", icon=":material/error:")
                if b2.form_submit_button("Eliminar producto", use_container_width=True):
                    try:
                        msg = eliminar_producto(elegido["id"])
                        st.warning(msg, icon=":material/warning:")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"No se pudo eliminar el producto. {exc}", icon=":material/error:")

    with tab_aux:
        c_cat, c_alm = st.columns(2)
        with c_cat:
            st.subheader("Nueva Categoría")
            with st.form("new_cat"):
                cn = st.text_input("Nombre categoría")
                cd = st.text_input("Descripción")
                if st.form_submit_button("Crear categoría"):
                    try:
                        crear_categoria(cn, cd)
                        st.success("Categoría agregada.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
        with c_alm:
            st.subheader("Nuevo Almacén")
            with st.form("new_alm"):
                an = st.text_input("Nombre almacén")
                au = st.text_input("Ubicación")
                if st.form_submit_button("Crear almacén"):
                    try:
                        crear_almacen(an, au)
                        st.success("Almacén agregado.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
