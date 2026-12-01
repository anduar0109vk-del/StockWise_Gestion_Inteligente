"""Módulo informativo sobre arquitectura, paradigmas del sílabo y datos del proyecto."""

import streamlit as st


def render_acerca() -> None:
    st.title(":material/info: Acerca de StockWise · Proyecto Final UTP")
    st.markdown(
        """
        **Universidad Tecnológica del Perú (UTP)** · Carrera de Ingeniería de Sistemas e Informática
        **Curso:** Lenguajes de Programación (`100000SI68`)

        ---

        ### Paradigmas Aplicados (Rúbrica de Evaluación)
        1. **Programación Estructurada (`services/`, `database/`)**: Control secuencial, condicionales, ciclos, manejo de transacciones MySQL y excepciones personalizadas.
        2. **Programación Orientada a Objetos (`models/`)**: Encapsulamiento, validaciones de dominio, herencia (`Producto` → `ProductoPerecible`, `ProductoElectronico`), polimorfismo y entidades `Rol`, `Usuario`, `Venta`.
        3. **Programación Funcional (`functional/`)**: Funciones puras, estructuras inmutables (`SnapshotProducto`, tuplas), `lambda`, `map()`, `filter()`, `reduce()`, closures y funciones genéricas (`TypeVar`).
        4. **Programación Lógica (`logic/`)**: Motor de reglas declarativo en Python con hechos (`HechoProducto`), predicados (`stock_agotado`, `stock_bajo`, `proximo_a_vencer`, `sobre_stock`), control por prioridad e indeterminismo.
        5. **Ciencia de Datos (`services/reportes_service.py`)**: Análisis estadístico con `NumPy`, transformación tabular con `Pandas` y visualizaciones interactivas con `Plotly`.
        6. **Persistencia y Seguridad (`MySQL` + `RBAC`)**: Base de datos relacional en MySQL (compatible con MySQL Workbench) con roles y permisos dinámicos.
        """
    )
