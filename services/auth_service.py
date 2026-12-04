"""Servicio de autenticación y gestión dinámica de Roles y Usuarios (RBAC) en MySQL."""

import json
import re
from typing import Any, Dict, List, Optional

from database.connection import connect
from models.exceptions import AutenticacionError, ValidacionError
from models.security import hash_password, verify_password
from models.usuario import Rol, Usuario

PERMISOS_REGISTRO = {"dashboard", "productos", "ventas", "acerca"}


def _parse_permisos(raw: str) -> List[str]:
    try:
        data = json.loads(raw)
        return [str(x) for x in data] if isinstance(data, list) else []
    except Exception:
        return [p.strip() for p in raw.split(",") if p.strip()]


def autenticar_usuario(username: str, password: str) -> Usuario:
    """Valida credenciales contra MySQL y retorna la entidad Usuario con su Rol."""
    uname = (username or "").strip().lower()
    if not uname or not password:
        raise AutenticacionError("Ingresa tu usuario y contraseña.")

    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT u.id, u.username, u.nombre_completo, u.email, u.password_hash, u.activo,
                   r.id AS rol_id, r.nombre AS rol_nombre, r.descripcion AS rol_desc,
                   r.permisos AS rol_permisos, r.es_sistema AS rol_sistema
            FROM usuarios u
            JOIN roles r ON r.id = u.rol_id
            WHERE LOWER(u.username) = %s
            LIMIT 1
            """,
            (uname,),
        )
        row = cur.fetchone()
        cur.close()

    if not row:
        raise AutenticacionError("Usuario o contraseña incorrectos.")
    if not bool(row["activo"]):
        raise AutenticacionError("Tu cuenta está desactivada. Contacta al administrador.")
    if not verify_password(password, row["password_hash"]):
        raise AutenticacionError("Usuario o contraseña incorrectos.")

    rol = Rol(
        id=row["rol_id"],
        nombre=row["rol_nombre"],
        descripcion=row["rol_desc"] or "",
        permisos=_parse_permisos(row["rol_permisos"]),
        es_sistema=bool(row["rol_sistema"]),
    )
    return Usuario(
        id=row["id"],
        username=row["username"],
        nombre_completo=row["nombre_completo"],
        email=row["email"] or "",
        rol=rol,
        activo=bool(row["activo"]),
    )


def listar_roles() -> List[Dict[str, Any]]:
    """Lista todos los roles registrados en MySQL."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT r.*, COUNT(u.id) AS total_usuarios
            FROM roles r
            LEFT JOIN usuarios u ON u.rol_id = r.id
            GROUP BY r.id
            ORDER BY r.id ASC
            """
        )
        rows = cur.fetchall()
        cur.close()
    for r in rows:
        r["permisos_lista"] = _parse_permisos(r["permisos"])
    return rows


def crear_rol(nombre: str, descripcion: str, permisos: List[str]) -> int:
    """Crea un nuevo rol en MySQL con sus permisos asignados."""
    rol = Rol(nombre=nombre, descripcion=descripcion.strip(), permisos=permisos)
    if not rol.permisos:
        raise ValidacionError("Selecciona al menos un módulo permitido para el rol.")
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM roles WHERE LOWER(nombre)=LOWER(%s)", (rol.nombre,))
        if cur.fetchone():
            cur.close()
            raise ValidacionError(f"Ya existe un rol llamado '{rol.nombre}'.")
        cur.execute(
            "INSERT INTO roles (nombre, descripcion, permisos, es_sistema) VALUES (%s, %s, %s, 0)",
            (rol.nombre, rol.descripcion, json.dumps(rol.permisos)),
        )
        new_id = cur.lastrowid
        cur.close()
        return new_id


def actualizar_rol(rol_id: int, nombre: str, descripcion: str, permisos: List[str]) -> None:
    """Actualiza nombre, descripción y permisos de un rol en MySQL."""
    rol = Rol(id=rol_id, nombre=nombre, descripcion=descripcion.strip(), permisos=permisos)
    if not rol.permisos:
        raise ValidacionError("El rol debe tener al menos un módulo permitido.")
    with connect() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE roles SET nombre=%s, descripcion=%s, permisos=%s WHERE id=%s",
            (rol.nombre, rol.descripcion, json.dumps(rol.permisos), rol_id),
        )
        cur.close()


def eliminar_rol(rol_id: int) -> None:
    """Elimina un rol personalizado si no tiene usuarios asignados."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT es_sistema, nombre FROM roles WHERE id=%s", (rol_id,))
        rol = cur.fetchone()
        if not rol:
            cur.close()
            raise ValidacionError("El rol no existe.")
        if rol["es_sistema"]:
            cur.close()
            raise ValidacionError(f"No se puede eliminar el rol base '{rol['nombre']}'.")
        cur.execute("SELECT COUNT(*) AS cnt FROM usuarios WHERE rol_id=%s", (rol_id,))
        if cur.fetchone()["cnt"] > 0:
            cur.close()
            raise ValidacionError("No se puede eliminar un rol que tiene usuarios asignados.")
        cur.execute("DELETE FROM roles WHERE id=%s", (rol_id,))
        cur.close()


def listar_usuarios() -> List[Dict[str, Any]]:
    """Lista los usuarios y su rol asociado desde MySQL."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT u.id, u.username, u.nombre_completo, u.email, u.rol_id,
                   r.nombre AS rol_nombre, u.activo, u.creado_en
            FROM usuarios u
            JOIN roles r ON r.id = u.rol_id
            ORDER BY u.id ASC
            """
        )
        rows = cur.fetchall()
        cur.close()
    return rows


def crear_usuario(
    username: str,
    nombre_completo: str,
    email: str,
    password: str,
    rol_id: int,
    activo: bool = True,
) -> int:
    """Registra un nuevo usuario en MySQL."""
    uname = (username or "").strip().lower()
    if not uname or not nombre_completo.strip():
        raise ValidacionError("El usuario y nombre completo son obligatorios.")
    pwd_hash = hash_password(password)
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM usuarios WHERE LOWER(username)=%s", (uname,))
        if cur.fetchone():
            cur.close()
            raise ValidacionError(f"El nombre de usuario '{uname}' ya está en uso.")
        cur.execute(
            """
            INSERT INTO usuarios (username, nombre_completo, email, password_hash, rol_id, activo)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (uname, nombre_completo.strip(), email.strip(), pwd_hash, int(rol_id), int(activo)),
        )
        uid = cur.lastrowid
        cur.close()
        return uid


def registrar_usuario(
    username: str,
    nombre_completo: str,
    email: str,
    password: str,
    confirmar_password: str,
) -> int:
    """Registra una cuenta pública activa con permisos limitados al rol Vendedor."""
    uname = (username or "").strip().lower()
    nombre = (nombre_completo or "").strip()
    correo = (email or "").strip()

    if not re.fullmatch(r"[a-z0-9._-]{3,50}", uname):
        raise ValidacionError(
            "El usuario debe tener entre 3 y 50 caracteres: letras, números, punto, guion o guion bajo."
        )
    if not nombre or len(nombre) > 120:
        raise ValidacionError("Ingresa un nombre completo de hasta 120 caracteres.")
    if correo and (len(correo) > 120 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo)):
        raise ValidacionError("Ingresa un correo electrónico válido de hasta 120 caracteres.")
    if len(password or "") < 8:
        raise ValidacionError("La contraseña debe tener al menos 8 caracteres.")
    if password != confirmar_password:
        raise ValidacionError("Las contraseñas no coinciden.")

    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id, permisos FROM roles WHERE LOWER(nombre)=%s AND es_sistema=1 LIMIT 1",
            ("vendedor",),
        )
        rol_vendedor = cur.fetchone()
        cur.close()

    if not rol_vendedor:
        raise ValidacionError("No se encontró el rol base de Vendedor. Contacta al administrador.")

    permisos = set(_parse_permisos(rol_vendedor["permisos"]))
    if not permisos.issubset(PERMISOS_REGISTRO):
        raise ValidacionError(
            "El registro está temporalmente deshabilitado porque el rol Vendedor tiene permisos adicionales."
        )

    return crear_usuario(uname, nombre, correo, password, int(rol_vendedor["id"]), activo=True)


def actualizar_usuario(
    user_id: int,
    nombre_completo: str,
    email: str,
    rol_id: int,
    activo: bool,
    nueva_password: Optional[str] = None,
) -> None:
    """Actualiza datos, rol o contraseña de un usuario en MySQL."""
    if not nombre_completo.strip():
        raise ValidacionError("El nombre completo es obligatorio.")
    with connect() as conn:
        cur = conn.cursor()
        if nueva_password and nueva_password.strip():
            pwd_hash = hash_password(nueva_password.strip())
            cur.execute(
                """
                UPDATE usuarios
                SET nombre_completo=%s, email=%s, rol_id=%s, activo=%s, password_hash=%s
                WHERE id=%s
                """,
                (nombre_completo.strip(), email.strip(), int(rol_id), int(activo), pwd_hash, int(user_id)),
            )
        else:
            cur.execute(
                """
                UPDATE usuarios
                SET nombre_completo=%s, email=%s, rol_id=%s, activo=%s
                WHERE id=%s
                """,
                (nombre_completo.strip(), email.strip(), int(rol_id), int(activo), int(user_id)),
            )
        cur.close()


def eliminar_usuario(user_id: int, current_user_id: Optional[int] = None) -> None:
    """Elimina un usuario evitando eliminar al administrador principal o al usuario en sesión."""
    if current_user_id and int(user_id) == int(current_user_id):
        raise ValidacionError("No puedes eliminar tu propio usuario mientras estás conectado.")
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT username FROM usuarios WHERE id=%s", (int(user_id),))
        row = cur.fetchone()
        if not row:
            cur.close()
            raise ValidacionError("Usuario no encontrado.")
        if row["username"].lower() == "admin":
            cur.close()
            raise ValidacionError("No se puede eliminar la cuenta principal 'admin'.")
        cur.execute("DELETE FROM usuarios WHERE id=%s", (int(user_id),))
        cur.close()
