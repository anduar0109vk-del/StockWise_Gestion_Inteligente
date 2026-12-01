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

def get_db_config() -> Dict[str, Any]:
    """Obtiene la configuración de conexión MySQL desde .env y el entorno."""
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "stockwise_db"),
    }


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
