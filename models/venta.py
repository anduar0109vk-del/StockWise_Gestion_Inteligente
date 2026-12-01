"""Modelos de dominio para ventas y detalle de ventas."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from models.exceptions import ValidacionError


@dataclass
class DetalleVenta:
    """Línea de detalle de una venta."""

    producto_id: int
    producto_nombre: str
    cantidad: int
    precio_unitario: float

    def __post_init__(self) -> None:
        if self.cantidad <= 0:
            raise ValidacionError("La cantidad vendida debe ser mayor a cero.")
        if self.precio_unitario < 0:
            raise ValidacionError("El precio unitario no puede ser negativo.")

    @property
    def subtotal(self) -> float:
        return round(self.cantidad * self.precio_unitario, 2)


@dataclass
class Venta:
    """Entidad agregada de una venta transaccional."""

    cliente: str = "Público General"
    canal: str = "Tienda Física"
    usuario_id: Optional[int] = None
    detalles: List[DetalleVenta] = field(default_factory=list)
    fecha: Optional[datetime] = None
    id: Optional[int] = None

    def agregar_detalle(self, detalle: DetalleVenta) -> None:
        self.detalles.append(detalle)

    @property
    def total(self) -> float:
        return round(sum(d.subtotal for d in self.detalles), 2)
