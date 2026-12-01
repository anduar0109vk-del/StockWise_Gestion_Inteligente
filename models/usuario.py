"""Modelos de dominio para Control de Acceso Basado en Roles (RBAC)."""

from dataclasses import dataclass, field
from typing import List, Optional

from models.exceptions import ValidacionError


@dataclass
class Rol:
    """Representa un rol del sistema con su conjunto de permisos por módulo."""

    nombre: str
    permisos: List[str] = field(default_factory=list)
    descripcion: str = ""
    es_sistema: bool = False
    id: Optional[int] = None

    def __post_init__(self) -> None:
        self.nombre = self.nombre.strip()
        if not self.nombre:
            raise ValidacionError("El nombre del rol es obligatorio.")
        self.permisos = sorted({p.strip().lower() for p in self.permisos if p.strip()})

    def permite(self, modulo: str) -> bool:
        """Verifica si el rol autoriza acceso al módulo indicado."""
        return modulo.strip().lower() in self.permisos


@dataclass
class Usuario:
    """Representa un usuario autenticable dentro de StockWise."""

    username: str
    nombre_completo: str
    rol: Rol
    email: str = ""
    activo: bool = True
    id: Optional[int] = None

    def __post_init__(self) -> None:
        self.username = self.username.strip().lower()
        self.nombre_completo = self.nombre_completo.strip()
        if not self.username or not self.nombre_completo:
            raise ValidacionError("El usuario y nombre completo son obligatorios.")

    def tiene_permiso(self, modulo: str) -> bool:
        """Delega la verificación de permisos al rol asignado."""
        return self.activo and self.rol.permite(modulo)
