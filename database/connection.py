"""Gestión de conexiones a MySQL compatible con MySQL Workbench."""

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Any, Optional

import mysql.connector
from mysql.connector import Error as MySQLError
from dotenv import load_dotenv

from models.exceptions import DatabaseError

# Carga variables de entorno desde .env si existe en la raíz del proyecto
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Configuración activa en memoria (puede actualizarse desde la UI si el usuario cambia credenciales)
_RUNTIME_CONFIG: Dict[str, Any] = {}


def get_db_config(overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Obtiene la configuración de conexión MySQL combinando .env y overrides."""
    config = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "stockwise_db"),
    }
    config.update(_RUNTIME_CONFIG)
    if overrides:
        config.update(overrides)
    return config


def set_runtime_db_config(host: str, port: int, user: str, password: str, database: str) -> None:
    """Permite ajustar los parámetros de conexión MySQL en tiempo de ejecución."""
    _RUNTIME_CONFIG.update(
        {
            "host": host.strip() or "localhost",
            "port": int(port),
            "user": user.strip() or "root",
            "password": password,
            "database": database.strip() or "stockwise_db",
        }
    )


@contextmanager
def connect(use_database: bool = True):
    """Proporciona una conexión transaccional a MySQL (commit, rollback y cierre seguro)."""
    cfg = get_db_config()
    conn_kwargs = {
        "host": cfg["host"],
        "port": cfg["port"],
        "user": cfg["user"],
        "password": cfg["password"],
        "charset": "utf8mb4",
        "autocommit": False,
    }
    if use_database:
        conn_kwargs["database"] = cfg["database"]

    conn = None
    try:
        conn = mysql.connector.connect(**conn_kwargs)
        yield conn
        conn.commit()
    except MySQLError as exc:
        if conn is not None and conn.is_connected():
            conn.rollback()
        raise DatabaseError(
            f"Error de MySQL ({exc.errno}): {exc.msg}. "
            "Verifica que MySQL Server esté iniciado y las credenciales en .env sean correctas."
        ) from exc
    except Exception:
        if conn is not None and conn.is_connected():
            conn.rollback()
        raise
    finally:
        if conn is not None and conn.is_connected():
            conn.close()


def test_connection() -> tuple[bool, str]:
    """Prueba la conectividad con el servidor MySQL."""
    try:
        with connect(use_database=False) as conn:
            cur = conn.cursor()
            cur.execute("SELECT VERSION()")
            version = cur.fetchone()[0]
            cur.close()
        return True, f"Conectado a MySQL {version}"
    except Exception as exc:
        return False, str(exc)
