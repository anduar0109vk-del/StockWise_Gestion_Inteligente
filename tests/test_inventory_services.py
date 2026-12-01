"""Pruebas de integridad para los servicios de inventario y productos."""

from contextlib import contextmanager
from unittest.mock import MagicMock

import pytest

from services import inventario_service, producto_service


def _mock_connection(monkeypatch, module, cursor):
    connection = MagicMock()
    connection.cursor.return_value = cursor

    @contextmanager
    def connect(*args, **kwargs):
        yield connection

    monkeypatch.setattr(module, "connect", connect)
    return cursor


def test_movimiento_bloquea_producto_antes_de_actualizar_stock(monkeypatch):
    cursor = MagicMock()
    cursor.fetchone.return_value = {"id": 7, "nombre": "Producto", "stock": 5}
    _mock_connection(monkeypatch, inventario_service, cursor)

    inventario_service.registrar_movimiento(7, 2, "SALIDA", "Prueba")

    select_query = cursor.execute.call_args_list[0].args[0]
    assert "FOR UPDATE" in select_query
    assert cursor.execute.call_args_list[1].args[1] == (3, 7)


@pytest.mark.parametrize(
    ("stock_inicial", "stock_nuevo", "tipo_movimiento", "cantidad"),
    [(10, 14, "ENTRADA", 4), (10, 7, "SALIDA", 3), (10, 10, None, None)],
)
def test_editar_producto_registra_solo_la_diferencia_de_stock(
    monkeypatch, stock_inicial, stock_nuevo, tipo_movimiento, cantidad
):
    cursor = MagicMock()
    cursor.fetchone.return_value = (stock_inicial,)
    _mock_connection(monkeypatch, producto_service, cursor)

    producto_service.actualizar_producto(
        7,
        {
            "codigo": "SKU-7",
            "nombre": "Producto",
            "categoria_id": 1,
            "almacen_id": 1,
            "tipo_producto": "ESTANDAR",
            "precio": 20,
            "stock": stock_nuevo,
        },
        usuario_id=3,
    )

    if tipo_movimiento:
        assert cursor.execute.call_args_list[2].args[1] == (
            7,
            3,
            tipo_movimiento,
            cantidad,
        )
    else:
        assert cursor.execute.call_count == 2


@pytest.mark.parametrize(
    ("tiene_historial", "statement"),
    [(True, "UPDATE productos SET activo=0"), (False, "DELETE FROM productos")],
)
def test_eliminar_producto_preserva_historial(
    monkeypatch, tiene_historial, statement
):
    cursor = MagicMock()
    cursor.fetchone.side_effect = [(7,), (int(tiene_historial),)]
    _mock_connection(monkeypatch, producto_service, cursor)

    producto_service.eliminar_producto(7)

    executed_queries = [call.args[0] for call in cursor.execute.call_args_list]
    assert "FOR UPDATE" in executed_queries[0]
    assert any(statement in query for query in executed_queries)
