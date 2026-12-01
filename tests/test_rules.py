"""Pruebas unitarias del motor de reglas lógicas (Unidad 2)."""

from datetime import date, timedelta

from logic.hechos import hechos_desde_productos
from logic.motor_inferencia import MotorInferencia
from logic.reglas import consultar_reposicion


def test_detecta_stock_bajo():
    data = [{"codigo": "P1", "nombre": "Arroz", "stock": 2, "minimo": 5}]
    res = consultar_reposicion(hechos_desde_productos(data))
    assert len(res) == 1
    assert res[0]["producto"] == "Arroz"
    assert res[0]["severidad"] == "Alta"


def test_no_alerta_stock_suficiente():
    data = [{"codigo": "P2", "nombre": "Azúcar", "stock": 15, "minimo": 5, "maximo": 100}]
    assert consultar_reposicion(hechos_desde_productos(data)) == []


def test_motor_inferencia_indeterminismo_y_prioridad():
    hoy = date.today()
    data = [
        {
            "codigo": "P3",
            "nombre": "Leche Evaporada",
            "stock": 2,
            "minimo": 10,
            "maximo": 100,
            "tipo_producto": "PERECIBLE",
            "fecha_vencimiento": (hoy + timedelta(days=5)).isoformat(),
        },
        {"codigo": "P4", "nombre": "Café", "stock": 0, "minimo": 5, "maximo": 50},
    ]
    conclusiones = MotorInferencia().evaluar(data)
    reglas_leche = [c["regla"] for c in conclusiones if c["codigo"] == "P3"]
    assert "R3_STOCK_BAJO" in reglas_leche
    assert "R4_PROXIMO_VENCER" in reglas_leche
    assert conclusiones[0]["codigo"] == "P4"
    assert conclusiones[0]["severidad"] == "Crítica"
