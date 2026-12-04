# Documentación Técnica – StockWise

## 1. Problema y Objetivo
Los comercios pequeños y medianos necesitan controlar productos, almacenes, entradas/salidas, ventas transaccionales, alertas de reposición y reportes analíticos con control de acceso por roles. **StockWise** resuelve este problema integrando múltiples paradigmas de programación en Python sobre una base de datos relacional **MySQL**.

## 2. Arquitectura Modular
- `database/`: Conexión transaccional MySQL (`connection.py`), esquema automático (`schema.py`) y script SQL para MySQL Workbench (`stockwise_mysql.sql`).
- `models/`: Entidades POO (`Producto`, `ProductoPerecible`, `ProductoElectronico`, `Rol`, `Usuario`, `Venta`, `MovimientoInventario`), seguridad (`security.py`) y excepciones personalizadas (`exceptions.py`).
- `functional/`: Funciones puras, estructuras inmutables, `lambda`, `map`, `filter`, `reduce`, closures y funciones genéricas (`TypeVar`).
- `logic/`: Motor de reglas lógicas en Python (`HechoProducto`, predicados, reglas con prioridad e inferencia).
- `services/`: Lógica de negocio y transacciones MySQL (`auth_service.py`, `producto_service.py`, `inventario_service.py`, `venta_service.py`, `reportes_service.py`).
- `ui/`: Vistas Streamlit dinámicas filtradas por permisos del rol.
- `tests/`: Pruebas automatizadas con `pytest`.

## 3. Aplicación de Paradigmas (Sílabo y Rúbrica)
1. **Programación Estructurada**: Control secuencial, condicionales, iteraciones, manejo de transacciones SQL (`commit`/`rollback`) y bloques `try/except`.
2. **Programación Orientada a Objetos (POO)**: Encapsulamiento en `Producto`, herencia (`ProductoPerecible`, `ProductoElectronico`), polimorfismo (`requiere_alerta_especial()`) y patrón fábrica (`crear_entidad_producto`).
3. **Programación Funcional**:
   - Inmutabilidad (`SnapshotProducto` con `frozen=True` y retorno de `tuple`).
   - Funciones de orden superior (`filter`, `map`, `reduce`, `filtrar_generico`, `mapear_generico`, `agrupar_generico`).
   - Ámbitos/Closures (`crear_calculador_descuento`).
   - Funciones genéricas con `TypeVar`.
4. **Programación Lógica (Motor de Reglas en Python)**:
   - Hechos (`HechoProducto`), predicados (`stock_agotado`, `stock_bajo`, `sobre_stock`, `producto_vencido`, `proximo_a_vencer`), reglas declarativas con prioridad, control de ejecución e indeterminismo (un producto puede activar múltiples reglas).
   - *Nota:* Es un motor de reglas implementado en Python, no un intérprete Prolog externo.
5. **Ciencia de Datos**: `NumPy` para estadísticos descriptivos (media, mediana, desviación estándar, percentiles) y `Pandas` + `Plotly` para gráficos interactivos generados desde datos actuales de MySQL.
6. **Exportación de Reportes**: `openpyxl` genera un libro Excel con hojas de inventario, ventas y movimientos; `ReportLab` genera un PDF tabular imprimible. Se mantienen las descargas CSV por separado.
