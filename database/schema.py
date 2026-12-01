"""Inicialización del esquema MySQL y datos semilla para StockWise."""

import json
from datetime import date, datetime, timedelta

from database.connection import connect, get_db_config
from models.security import hash_password

PERMISOS_DISPONIBLES = [
    "dashboard",
    "productos",
    "ventas",
    "inventario",
    "alertas",
    "reportes",
    "usuarios",
    "acerca",
]


def initialize_database() -> None:
    """Crea la base de datos, tablas e información inicial en MySQL si no existen."""
    db_name = get_db_config()["database"]

    with connect(use_database=False) as conn:
        cur = conn.cursor()
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cur.close()

    with connect(use_database=True) as conn:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS roles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(60) NOT NULL UNIQUE,
                descripcion VARCHAR(255) DEFAULT '',
                permisos TEXT NOT NULL,
                es_sistema TINYINT(1) NOT NULL DEFAULT 0,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                nombre_completo VARCHAR(120) NOT NULL,
                email VARCHAR(120) DEFAULT '',
                password_hash VARCHAR(255) NOT NULL,
                rol_id INT NOT NULL,
                activo TINYINT(1) NOT NULL DEFAULT 1,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_usuario_rol FOREIGN KEY (rol_id) REFERENCES roles(id)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(80) NOT NULL UNIQUE,
                descripcion VARCHAR(255) DEFAULT ''
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS almacenes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(80) NOT NULL UNIQUE,
                ubicacion VARCHAR(150) DEFAULT ''
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                codigo VARCHAR(30) NOT NULL UNIQUE,
                nombre VARCHAR(120) NOT NULL,
                categoria_id INT NOT NULL,
                almacen_id INT NOT NULL,
                tipo_producto ENUM('ESTANDAR', 'PERECIBLE', 'ELECTRONICO') NOT NULL DEFAULT 'ESTANDAR',
                precio DECIMAL(10, 2) NOT NULL CHECK (precio >= 0),
                costo DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (costo >= 0),
                stock INT NOT NULL CHECK (stock >= 0),
                minimo INT NOT NULL DEFAULT 5 CHECK (minimo >= 0),
                maximo INT NOT NULL DEFAULT 100 CHECK (maximo >= 0),
                fecha_vencimiento DATE NULL,
                garantia_meses INT NULL,
                activo TINYINT(1) NOT NULL DEFAULT 1,
                actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                CONSTRAINT fk_prod_cat FOREIGN KEY (categoria_id) REFERENCES categorias(id)
                    ON UPDATE CASCADE ON DELETE RESTRICT,
                CONSTRAINT fk_prod_alm FOREIGN KEY (almacen_id) REFERENCES almacenes(id)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                usuario_id INT NULL,
                cliente VARCHAR(120) NOT NULL DEFAULT 'Público General',
                canal ENUM('Tienda Física', 'Online', 'Mayorista') NOT NULL DEFAULT 'Tienda Física',
                total DECIMAL(12, 2) NOT NULL CHECK (total >= 0),
                fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_venta_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    ON UPDATE CASCADE ON DELETE SET NULL
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS detalle_ventas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                venta_id INT NOT NULL,
                producto_id INT NOT NULL,
                cantidad INT NOT NULL CHECK (cantidad > 0),
                precio_unitario DECIMAL(10, 2) NOT NULL CHECK (precio_unitario >= 0),
                subtotal DECIMAL(12, 2) NOT NULL CHECK (subtotal >= 0),
                CONSTRAINT fk_det_venta FOREIGN KEY (venta_id) REFERENCES ventas(id)
                    ON UPDATE CASCADE ON DELETE CASCADE,
                CONSTRAINT fk_det_prod FOREIGN KEY (producto_id) REFERENCES productos(id)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            ) ENGINE=InnoDB
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS movimientos_inventario (
                id INT AUTO_INCREMENT PRIMARY KEY,
                producto_id INT NOT NULL,
                usuario_id INT NULL,
                tipo ENUM('ENTRADA', 'SALIDA', 'AJUSTE', 'TRANSFERENCIA') NOT NULL,
                cantidad INT NOT NULL CHECK (cantidad > 0),
                motivo VARCHAR(255) NOT NULL DEFAULT 'Movimiento operativo',
                fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_mov_prod FOREIGN KEY (producto_id) REFERENCES productos(id)
                    ON UPDATE CASCADE ON DELETE CASCADE,
                CONSTRAINT fk_mov_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    ON UPDATE CASCADE ON DELETE SET NULL
            ) ENGINE=InnoDB
        """)

        _seed_initial_data(cur)
        cur.close()


def _seed_initial_data(cur) -> None:
    """Inserta roles, usuarios, categorías, almacenes y datos iniciales si la BD está vacía."""
    cur.execute("SELECT COUNT(*) FROM roles")
    if cur.fetchone()[0] == 0:
        roles_seed = [
            ("Administrador", "Acceso total al sistema, configuración, usuarios y roles.", json.dumps(PERMISOS_DISPONIBLES), 1),
            ("Vendedor", "Acceso a Dashboard, Ventas y consulta de Productos.", json.dumps(["dashboard", "productos", "ventas", "acerca"]), 1),
            ("Almacenero", "Gestión de Productos, Inventario y Alertas inteligentes.", json.dumps(["dashboard", "productos", "inventario", "alertas", "acerca"]), 1),
            ("Analista", "Visualización de Dashboard, Alertas y Reportes estadísticos.", json.dumps(["dashboard", "alertas", "reportes", "acerca"]), 1),
        ]
        cur.executemany(
            "INSERT INTO roles (nombre, descripcion, permisos, es_sistema) VALUES (%s, %s, %s, %s)",
            roles_seed,
        )

    cur.execute("SELECT COUNT(*) FROM usuarios")
    if cur.fetchone()[0] == 0:
        cur.execute("SELECT id, nombre FROM roles")
        role_map = {nombre: rid for rid, nombre in cur.fetchall()}
        users_seed = [
            ("admin", "Administrador Demo", "admin@example.com", hash_password("admin123"), role_map["Administrador"], 1),
            ("vendedor", "Vendedor Demo", "vendedor@example.com", hash_password("venta123"), role_map["Vendedor"], 1),
            ("almacen", "Almacenero Demo", "almacen@example.com", hash_password("almacen123"), role_map["Almacenero"], 1),
            ("analista", "Analista Demo", "analista@example.com", hash_password("analista123"), role_map["Analista"], 1),
        ]
        cur.executemany(
            "INSERT INTO usuarios (username, nombre_completo, email, password_hash, rol_id, activo) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            users_seed,
        )

    cur.execute("SELECT COUNT(*) FROM categorias")
    if cur.fetchone()[0] == 0:
        cats = [
            ("Electrónica", "Dispositivos, periféricos y accesorios tecnológicos"),
            ("Abarrotes", "Productos de consumo diario y despensa"),
            ("Bebidas", "Bebidas embotelladas e hidratación"),
            ("Limpieza", "Artículos de higiene y limpieza"),
            ("Ropa y Hogar", "Prendas y artículos para el hogar"),
        ]
        cur.executemany("INSERT INTO categorias (nombre, descripcion) VALUES (%s, %s)", cats)

    cur.execute("SELECT COUNT(*) FROM almacenes")
    if cur.fetchone()[0] == 0:
        alms = [
            ("Almacén Central", "Lima - Cercado"),
            ("Sucursal Norte", "Lima - Los Olivos"),
            ("Tienda Principal", "Miraflores"),
        ]
        cur.executemany("INSERT INTO almacenes (nombre, ubicacion) VALUES (%s, %s)", alms)

    cur.execute("SELECT COUNT(*) FROM productos")
    if cur.fetchone()[0] == 0:
        cur.execute("SELECT id, nombre FROM categorias")
        cat_map = {nombre: cid for cid, nombre in cur.fetchall()}
        cur.execute("SELECT id, nombre FROM almacenes")
        alm_map = {nombre: aid for aid, nombre in cur.fetchall()}

        hoy = date.today()
        prods = [
            ("ELEC-001", "Audífonos Inalámbricos Pro", cat_map["Electrónica"], alm_map["Almacén Central"], "ELECTRONICO", 189.90, 110.00, 4, 10, 80, None, 12),
            ("ELEC-002", "Teclado Mecánico RGB", cat_map["Electrónica"], alm_map["Tienda Principal"], "ELECTRONICO", 249.00, 145.00, 28, 8, 60, None, 24),
            ("ELEC-003", "Mouse Ergonómico USB-C", cat_map["Electrónica"], alm_map["Tienda Principal"], "ELECTRONICO", 85.00, 42.00, 45, 10, 100, None, 12),
            ("ABAR-001", "Arroz Extra Costeño 5kg", cat_map["Abarrotes"], alm_map["Almacén Central"], "PERECIBLE", 22.50, 16.00, 62, 15, 150, (hoy + timedelta(days=90)).isoformat(), None),
            ("ABAR-002", "Aceite Vegetal Premium 1L", cat_map["Abarrotes"], alm_map["Sucursal Norte"], "PERECIBLE", 11.90, 8.20, 6, 12, 120, (hoy + timedelta(days=12)).isoformat(), None),
            ("BEB-001", "Café Molido Gourmet 250g", cat_map["Bebidas"], alm_map["Tienda Principal"], "PERECIBLE", 29.90, 17.50, 0, 8, 80, (hoy + timedelta(days=45)).isoformat(), None),
            ("BEB-002", "Agua Mineral Pack x12", cat_map["Bebidas"], alm_map["Almacén Central"], "PERECIBLE", 18.00, 10.50, 110, 20, 100, (hoy + timedelta(days=180)).isoformat(), None),
            ("LIMP-001", "Detergente Líquido 3L", cat_map["Limpieza"], alm_map["Sucursal Norte"], "ESTANDAR", 34.50, 21.00, 19, 10, 90, None, None),
            ("HOG-001", "Taza Térmica Acero", cat_map["Ropa y Hogar"], alm_map["Tienda Principal"], "ESTANDAR", 45.00, 22.00, 3, 8, 70, None, None),
            ("HOG-002", "Polera Algodón Unisex", cat_map["Ropa y Hogar"], alm_map["Sucursal Norte"], "ESTANDAR", 79.90, 40.00, 34, 10, 80, None, None),
        ]
        cur.executemany(
            """INSERT INTO productos
            (codigo, nombre, categoria_id, almacen_id, tipo_producto, precio, costo, stock, minimo, maximo, fecha_vencimiento, garantia_meses)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            prods,
        )

        # Semilla de movimientos y ventas recientes (últimos 7 días) para gráficos iniciales reales
        cur.execute("SELECT id FROM usuarios WHERE username='admin' LIMIT 1")
        admin_id = cur.fetchone()[0]
        cur.execute("SELECT id, codigo, precio FROM productos")
        prod_rows = cur.fetchall()
        prod_by_code = {codigo: (pid, float(precio)) for pid, codigo, precio in prod_rows}

        ahora = datetime.now()
        mov_seed = [
            (prod_by_code["ELEC-002"][0], admin_id, "ENTRADA", 35, "Compra proveedor TechPeru", ahora - timedelta(days=6)),
            (prod_by_code["ABAR-001"][0], admin_id, "ENTRADA", 80, "Reposición semanal", ahora - timedelta(days=5)),
            (prod_by_code["BEB-002"][0], admin_id, "ENTRADA", 120, "Ingreso lote bebidas", ahora - timedelta(days=4)),
            (prod_by_code["HOG-002"][0], admin_id, "ENTRADA", 40, "Ingreso temporada", ahora - timedelta(days=3)),
            (prod_by_code["ELEC-001"][0], admin_id, "SALIDA", 12, "Despacho pedido corporativo", ahora - timedelta(days=2)),
            (prod_by_code["BEB-001"][0], admin_id, "SALIDA", 8, "Agotamiento en tienda", ahora - timedelta(days=1)),
            (prod_by_code["LIMP-001"][0], admin_id, "ENTRADA", 25, "Reposición almacén norte", ahora - timedelta(hours=10)),
        ]
        cur.executemany(
            "INSERT INTO movimientos_inventario (producto_id, usuario_id, tipo, cantidad, motivo, fecha) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            mov_seed,
        )

        ventas_demo = [
            (ahora - timedelta(days=6), "Empresa Alpha SAC", "Mayorista", [("ELEC-002", 4), ("ELEC-003", 5)]),
            (ahora - timedelta(days=5), "María Torres", "Tienda Física", [("ABAR-001", 6), ("LIMP-001", 2)]),
            (ahora - timedelta(days=4), "Juan Pérez", "Online", [("ELEC-001", 3), ("HOG-001", 2)]),
            (ahora - timedelta(days=3), "Bodega San Martín", "Mayorista", [("ABAR-002", 8), ("BEB-002", 10)]),
            (ahora - timedelta(days=2), "Camila Rojas", "Online", [("HOG-002", 4), ("ELEC-003", 3)]),
            (ahora - timedelta(days=1), "Restaurante El Sol", "Mayorista", [("ABAR-001", 10), ("BEB-001", 5)]),
            (ahora - timedelta(hours=5), "Público General", "Tienda Física", [("ELEC-002", 2), ("HOG-001", 3)]),
        ]
        for fecha_v, cliente, canal, items in ventas_demo:
            total = sum(prod_by_code[cod][1] * qty for cod, qty in items)
            cur.execute(
                "INSERT INTO ventas (usuario_id, cliente, canal, total, fecha) VALUES (%s, %s, %s, %s, %s)",
                (admin_id, cliente, canal, round(total, 2), fecha_v),
            )
            vid = cur.lastrowid
            for cod, qty in items:
                pid, pu = prod_by_code[cod]
                sub = round(pu * qty, 2)
                cur.execute(
                    "INSERT INTO detalle_ventas (venta_id, producto_id, cantidad, precio_unitario, subtotal) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (vid, pid, qty, pu, sub),
                )
                cur.execute(
                    "INSERT INTO movimientos_inventario (producto_id, usuario_id, tipo, cantidad, motivo, fecha) "
                    "VALUES (%s, %s, 'SALIDA', %s, %s, %s)",
                    (pid, admin_id, qty, f"Venta #{vid}", fecha_v),
                )
