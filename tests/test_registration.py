"""Pruebas del registro público y sus permisos limitados."""

import json

import pytest

import services.auth_service as auth_service
from models.exceptions import ValidacionError


class FakeCursor:
    def __init__(self, role):
        self.role = role
        self.query = None

    def execute(self, query, params):
        self.query = (query, params)

    def fetchone(self):
        return self.role

    def close(self):
        pass


class FakeConnection:
    def __init__(self, role):
        self.cursor_instance = FakeCursor(role)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def cursor(self, dictionary=False):
        assert dictionary is True
        return self.cursor_instance


def test_registro_crea_usuario_con_rol_vendedor(monkeypatch):
    role = {
        "id": 7,
        "permisos": json.dumps(["dashboard", "productos", "ventas", "acerca"]),
    }
    connection = FakeConnection(role)
    monkeypatch.setattr(auth_service, "connect", lambda: connection)
    calls = []
    monkeypatch.setattr(auth_service, "crear_usuario", lambda *args, **kwargs: calls.append((args, kwargs)) or 19)

    user_id = auth_service.registrar_usuario(
        "Maria.Lopez",
        "María López",
        "maria@example.com",
        "ClaveSegura123",
        "ClaveSegura123",
    )

    assert user_id == 19
    assert calls == [
        (("maria.lopez", "María López", "maria@example.com", "ClaveSegura123", 7), {"activo": True})
    ]


def test_registro_rechaza_rol_vendedor_con_permisos_administrativos(monkeypatch):
    role = {
        "id": 7,
        "permisos": json.dumps(["dashboard", "productos", "ventas", "usuarios"]),
    }
    monkeypatch.setattr(auth_service, "connect", lambda: FakeConnection(role))
    monkeypatch.setattr(auth_service, "crear_usuario", lambda *args, **kwargs: pytest.fail("No debe crear la cuenta"))

    with pytest.raises(ValidacionError, match="permisos adicionales"):
        auth_service.registrar_usuario(
            "maria", "María López", "", "ClaveSegura123", "ClaveSegura123"
        )


@pytest.mark.parametrize(
    ("password", "confirmation", "expected_message"),
    [
        ("corta", "corta", "al menos 8 caracteres"),
        ("ClaveSegura123", "OtraClave123", "no coinciden"),
    ],
)
def test_registro_valida_contrasena_antes_de_conectar(
    monkeypatch, password, confirmation, expected_message
):
    monkeypatch.setattr(auth_service, "connect", lambda: pytest.fail("No debe conectar a MySQL"))

    with pytest.raises(ValidacionError, match=expected_message):
        auth_service.registrar_usuario("maria", "María López", "", password, confirmation)
