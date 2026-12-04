"""Pruebas unitarias de POO, excepciones, seguridad y programación funcional."""

from datetime import date, timedelta
import pytest

from functional.operations import (
    agrupar_generico,
    bajo_stock,
    crear_calculador_descuento,
    filtrar_generico,
    mapear_generico,
    valor_inventario,
)
from models.exceptions import StockInsuficienteError, ValidacionError
from models.producto import Producto, ProductoElectronico, ProductoPerecible
from models.security import hash_password, verify_password
from models.usuario import Rol, Usuario


def test_producto_descuento_stock_y_excepcion():
    p = Producto(codigo="p01", nombre="Teclado", categoria_id=1, almacen_id=1, precio=100.0, stock=5)
    assert p.codigo == "P01"
    p.descontar_stock(2)
    assert p.stock == 3
    with pytest.raises(StockInsuficienteError):
        p.descontar_stock(10)


def test_herencia_polimorfismo():
    perecible = ProductoPerecible(
        codigo="PER-1",
        nombre="Yogurt",
        categoria_id=2,
        almacen_id=1,
        precio=8.0,
        stock=10,
        fecha_vencimiento=(date.today() + timedelta(days=3)).isoformat(),
    )
    elec = ProductoElectronico(
        codigo="EL-1", nombre="Laptop", categoria_id=1, almacen_id=1, precio=2500.0, stock=2, minimo=5, garantia_meses=24
    )
    assert "Próximo a vencer" in (perecible.requiere_alerta_especial() or "")
    assert "garantía extendida" in (elec.requiere_alerta_especial() or "")


def test_validacion_negativos():
    with pytest.raises(ValidacionError, match="El precio y el costo no pueden ser negativos"):
        Producto(codigo="X1", nombre="Malo", categoria_id=1, almacen_id=1, precio=-5.0, stock=1)


def test_rbac_permisos():
    rol = Rol(nombre="Vendedor", permisos=["dashboard", "ventas"])
    user = Usuario(username="lucia", nombre_completo="Lucía", rol=rol, activo=True)
    assert user.tiene_permiso("ventas") is True
    assert user.tiene_permiso("usuarios") is False


def test_password_hashing():
    hashed = hash_password("clave123")
    assert verify_password("clave123", hashed) is True
    assert verify_password("otra", hashed) is False


def test_programacion_funcional_pura():
    datos = [
        {"nombre": "A", "categoria_nombre": "Cat1", "precio": 10.0, "stock": 2, "minimo": 5},
        {"nombre": "B", "categoria_nombre": "Cat2", "precio": 20.0, "stock": 10, "minimo": 5},
    ]
    assert len(bajo_stock(datos)) == 1
    assert valor_inventario(datos) == 220.0
    assert filtrar_generico(datos, lambda x: x["stock"] > 5)[0]["nombre"] == "B"
    assert mapear_generico(datos, lambda x: x["nombre"]) == ("A", "B")
    assert len(agrupar_generico(datos, lambda x: x["categoria_nombre"])) == 2
    descuento_10 = crear_calculador_descuento(10)
    assert descuento_10(200.0) == 180.0
