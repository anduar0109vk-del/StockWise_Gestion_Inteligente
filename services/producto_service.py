"""Servicio CRUD de productos, categorías y almacenes conectado a MySQL."""

from typing import Any, Dict, List, Optional

from database.connection import connect
from models.exceptions import ValidacionError
from models.producto import crear_entidad_producto


def listar_categorias() -> List[Dict[str, Any]]:
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre ASC")
        rows = cur.fetchall()
        cur.close()
    return rows


def crear_categoria(nombre: str, descripcion: str = "") -> int:
    nom = nombre.strip()
    if not nom:
        raise ValidacionError("El nombre de la categoría es obligatorio.")
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM categorias WHERE LOWER(nombre)=LOWER(%s)", (nom,))
        if cur.fetchone():
            cur.close()
            raise ValidacionError(f"La categoría '{nom}' ya existe.")
        cur.execute("INSERT INTO categorias (nombre, descripcion) VALUES (%s, %s)", (nom, descripcion.strip()))
        cid = cur.lastrowid
        cur.close()
        return cid


def listar_almacenes() -> List[Dict[str, Any]]:
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM almacenes ORDER BY nombre ASC")
        rows = cur.fetchall()
        cur.close()
    return rows


def crear_almacen(nombre: str, ubicacion: str = "") -> int:
    nom = nombre.strip()
    if not nom:
        raise ValidacionError("El nombre del almacén es obligatorio.")
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM almacenes WHERE LOWER(nombre)=LOWER(%s)", (nom,))
        if cur.fetchone():
            cur.close()
            raise ValidacionError(f"El almacén '{nom}' ya existe.")
        cur.execute("INSERT INTO almacenes (nombre, ubicacion) VALUES (%s, %s)", (nom, ubicacion.strip()))
        aid = cur.lastrowid
        cur.close()
        return aid


def listar_productos(solo_activos: bool = True) -> List[Dict[str, Any]]:
    """Lista productos con nombres de categoría y almacén desde MySQL."""
    filtro = "WHERE p.activo = 1" if solo_activos else ""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            f"""
            SELECT p.*, c.nombre AS categoria_nombre, a.nombre AS almacen_nombre
            FROM productos p
            JOIN categorias c ON c.id = p.categoria_id
            JOIN almacenes a ON a.id = p.almacen_id
            {filtro}
            ORDER BY p.nombre ASC
            """
        )
        rows = cur.fetchall()
        cur.close()
    for r in rows:
        r["precio"] = float(r["precio"])
        r["costo"] = float(r["costo"])
    return rows


def crear_producto(data: Dict[str, Any], usuario_id: Optional[int] = None) -> int:
    """Valida mediante entidades POO e inserta el producto en MySQL."""
    entidad = crear_entidad_producto(data)
    fecha_venc = getattr(entidad, "fecha_vencimiento", None)
    garantia = getattr(entidad, "garantia_meses", None)

    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM productos WHERE codigo=%s", (entidad.codigo,))
        if cur.fetchone():
            cur.close()
            raise ValidacionError(f"El código '{entidad.codigo}' ya está registrado.")
        cur.execute(
            """
            INSERT INTO productos
            (codigo, nombre, categoria_id, almacen_id, tipo_producto, precio, costo, stock, minimo, maximo, fecha_vencimiento, garantia_meses)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                entidad.codigo,
                entidad.nombre,
                entidad.categoria_id,
                entidad.almacen_id,
                entidad.tipo_producto,
                entidad.precio,
                entidad.costo,
                entidad.stock,
                entidad.minimo,
                entidad.maximo,
                fecha_venc,
                garantia,
            ),
        )
        pid = cur.lastrowid
        if entidad.stock > 0:
            cur.execute(
                """
                INSERT INTO movimientos_inventario (producto_id, usuario_id, tipo, cantidad, motivo)
                VALUES (%s, %s, 'ENTRADA', %s, 'Stock inicial de registro')
                """,
                (pid, usuario_id, entidad.stock),
            )
        cur.close()
        return pid


def actualizar_producto(
    pid: int, data: Dict[str, Any], usuario_id: Optional[int] = None
) -> None:
    """Valida y actualiza un producto existente en MySQL."""
    entidad = crear_entidad_producto({**data, "id": pid})
    fecha_venc = getattr(entidad, "fecha_vencimiento", None)
    garantia = getattr(entidad, "garantia_meses", None)

    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT stock FROM productos WHERE id=%s FOR UPDATE", (int(pid),))
        producto_actual = cur.fetchone()
        if not producto_actual:
            cur.close()
            raise ValidacionError("El producto que intentas actualizar ya no existe.")

        stock_anterior = int(producto_actual[0])
        cur.execute(
            """
            UPDATE productos
            SET codigo=%s, nombre=%s, categoria_id=%s, almacen_id=%s, tipo_producto=%s,
                precio=%s, costo=%s, stock=%s, minimo=%s, maximo=%s,
                fecha_vencimiento=%s, garantia_meses=%s
            WHERE id=%s
            """,
            (
                entidad.codigo,
                entidad.nombre,
                entidad.categoria_id,
                entidad.almacen_id,
                entidad.tipo_producto,
                entidad.precio,
                entidad.costo,
                entidad.stock,
                entidad.minimo,
                entidad.maximo,
                fecha_venc,
                garantia,
                int(pid),
            ),
        )
        diferencia_stock = entidad.stock - stock_anterior
        if diferencia_stock:
            tipo_movimiento = "ENTRADA" if diferencia_stock > 0 else "SALIDA"
            cur.execute(
                """
                INSERT INTO movimientos_inventario (producto_id, usuario_id, tipo, cantidad, motivo)
                VALUES (%s, %s, %s, %s, 'Ajuste de stock al editar producto')
                """,
                (int(pid), usuario_id, tipo_movimiento, abs(diferencia_stock)),
            )
        cur.close()


def eliminar_producto(pid: int) -> str:
    """Elimina o desactiva un producto según tenga historial de ventas."""
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM productos WHERE id=%s FOR UPDATE", (int(pid),))
        if not cur.fetchone():
            cur.close()
            raise ValidacionError("El producto que intentas eliminar ya no existe.")

        cur.execute(
            """
            SELECT EXISTS(
                SELECT 1 FROM detalle_ventas WHERE producto_id=%s
            ) OR EXISTS(
                SELECT 1 FROM movimientos_inventario WHERE producto_id=%s
            )
            """,
            (int(pid), int(pid)),
        )
        tiene_historial = bool(cur.fetchone()[0])
        if tiene_historial:
            cur.execute("UPDATE productos SET activo=0 WHERE id=%s", (int(pid),))
            cur.close()
            return "Producto desactivado (conserva su historial de movimientos y ventas)."
        cur.execute("DELETE FROM productos WHERE id=%s", (int(pid),))
        cur.close()
        return "Producto eliminado permanentemente."
