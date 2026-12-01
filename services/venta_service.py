"""Servicio transaccional de ventas en MySQL."""

from typing import Any, Dict, List, Optional, Tuple

from database.connection import connect
from models.exceptions import StockInsuficienteError, ValidacionError


def registrar_venta(
    items: Dict[int, int],
    cliente: str = "Público General",
    canal: str = "Tienda Física",
    usuario_id: Optional[int] = None,
) -> Tuple[int, float]:
    """Registra una venta, sus detalles, descuenta stock y crea movimientos de salida en una transacción."""
    if not items:
        raise ValidacionError("Agrega al menos un producto con cantidad mayor a 0.")

    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        total = 0.0
        filas = []

        for pid, qty in items.items():
            cantidad = int(qty)
            if cantidad <= 0:
                raise ValidacionError("Las cantidades deben ser mayores a cero.")
            cur.execute(
                "SELECT id, nombre, precio, stock FROM productos WHERE id=%s AND activo=1 FOR UPDATE",
                (int(pid),),
            )
            prod = cur.fetchone()
            if not prod:
                raise ValidacionError(f"Producto ID {pid} no encontrado o inactivo.")
            if int(prod["stock"]) < cantidad:
                raise StockInsuficienteError(
                    f"Stock insuficiente para '{prod['nombre']}': disponible {prod['stock']}, solicitado {cantidad}."
                )
            precio_u = float(prod["precio"])
            subtotal = round(precio_u * cantidad, 2)
            total += subtotal
            filas.append((int(prod["id"]), cantidad, precio_u, subtotal))

        total = round(total, 2)
        cur.execute(
            "INSERT INTO ventas (usuario_id, cliente, canal, total) VALUES (%s, %s, %s, %s)",
            (usuario_id, cliente.strip() or "Público General", canal, total),
        )
        venta_id = cur.lastrowid

        for pid, cantidad, precio_u, subtotal in filas:
            cur.execute("UPDATE productos SET stock = stock - %s WHERE id=%s", (cantidad, pid))
            cur.execute(
                """
                INSERT INTO detalle_ventas (venta_id, producto_id, cantidad, precio_unitario, subtotal)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (venta_id, pid, cantidad, precio_u, subtotal),
            )
            cur.execute(
                """
                INSERT INTO movimientos_inventario (producto_id, usuario_id, tipo, cantidad, motivo)
                VALUES (%s, %s, 'SALIDA', %s, %s)
                """,
                (pid, usuario_id, cantidad, f"Venta #{venta_id}"),
            )

        cur.close()
        return venta_id, total


def listar_ventas(limite: int = 100) -> List[Dict[str, Any]]:
    """Lista las ventas registradas con el usuario responsable."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT v.id, v.fecha, v.cliente, v.canal, v.total,
                   COALESCE(u.username, 'sistema') AS vendedor
            FROM ventas v
            LEFT JOIN usuarios u ON u.id = v.usuario_id
            ORDER BY v.fecha DESC, v.id DESC
            LIMIT %s
            """,
            (int(limite),),
        )
        rows = cur.fetchall()
        cur.close()
    for r in rows:
        r["total"] = float(r["total"])
    return rows


def listar_detalle_ventas(limite: int = 250) -> List[Dict[str, Any]]:
    """Retorna el detalle completo de ventas para reportes y exportación."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT v.id AS venta_id, v.fecha, v.cliente, v.canal,
                   p.codigo, p.nombre AS producto, c.nombre AS categoria,
                   d.cantidad, d.precio_unitario, d.subtotal
            FROM detalle_ventas d
            JOIN ventas v ON v.id = d.venta_id
            JOIN productos p ON p.id = d.producto_id
            JOIN categorias c ON c.id = p.categoria_id
            ORDER BY v.fecha DESC, v.id DESC
            LIMIT %s
            """,
            (int(limite),),
        )
        rows = cur.fetchall()
        cur.close()
    for r in rows:
        r["precio_unitario"] = float(r["precio_unitario"])
        r["subtotal"] = float(r["subtotal"])
    return rows
