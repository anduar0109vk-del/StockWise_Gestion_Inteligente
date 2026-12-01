"""Servicio de movimientos de inventario en MySQL."""

from typing import Any, Dict, List, Optional

from database.connection import connect
from models.exceptions import StockInsuficienteError, ValidacionError
from models.inventario import MovimientoInventario


def registrar_movimiento(
    producto_id: int,
    cantidad: int,
    tipo: str,
    motivo: str,
    usuario_id: Optional[int] = None,
) -> int:
    """Registra una entrada, salida, ajuste o transferencia actualizando el stock en transacción."""
    mov = MovimientoInventario(
        producto_id=int(producto_id),
        tipo=tipo,
        cantidad=int(cantidad),
        motivo=motivo,
        usuario_id=usuario_id,
    )
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id, nombre, stock FROM productos WHERE id=%s AND activo=1 FOR UPDATE",
            (mov.producto_id,),
        )
        prod = cur.fetchone()
        if not prod:
            cur.close()
            raise ValidacionError("El producto seleccionado no existe o está inactivo.")

        stock_actual = int(prod["stock"])
        if mov.tipo == "ENTRADA":
            nuevo_stock = stock_actual + mov.cantidad
        elif mov.tipo in ("SALIDA", "TRANSFERENCIA"):
            nuevo_stock = stock_actual - mov.cantidad
            if nuevo_stock < 0:
                cur.close()
                raise StockInsuficienteError(
                    f"Stock insuficiente para '{prod['nombre']}' (actual: {stock_actual}, solicitado: {mov.cantidad})."
                )
        else:  # AJUSTE: establece el nuevo stock al valor indicado
            nuevo_stock = mov.cantidad

        cur.execute("UPDATE productos SET stock=%s WHERE id=%s", (nuevo_stock, mov.producto_id))
        cur.execute(
            """
            INSERT INTO movimientos_inventario (producto_id, usuario_id, tipo, cantidad, motivo)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (mov.producto_id, mov.usuario_id, mov.tipo, mov.cantidad, mov.motivo),
        )
        mid = cur.lastrowid
        cur.close()
        return mid


def listar_movimientos(limite: int = 100) -> List[Dict[str, Any]]:
    """Obtiene el historial reciente de movimientos con producto y usuario."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT m.id, m.fecha, m.tipo, m.cantidad, m.motivo,
                   p.codigo, p.nombre AS producto,
                   COALESCE(u.username, 'sistema') AS usuario
            FROM movimientos_inventario m
            JOIN productos p ON p.id = m.producto_id
            LEFT JOIN usuarios u ON u.id = m.usuario_id
            ORDER BY m.fecha DESC, m.id DESC
            LIMIT %s
            """,
            (int(limite),),
        )
        rows = cur.fetchall()
        cur.close()
    return rows
