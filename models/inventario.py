"""Modelos de dominio para movimientos e inventario."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from models.exceptions import ValidacionError

TIPOS_MOVIMIENTO_VALIDOS = ("ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA")


@dataclass
class MovimientoInventario:
    """Representa un movimiento de entrada, salida, ajuste o transferencia."""

    producto_id: int
    tipo: str
    cantidad: int
    motivo: str = "Movimiento operativo"
    usuario_id: Optional[int] = None
    fecha: Optional[datetime] = None
    id: Optional[int] = None

    def __post_init__(self) -> None:
        self.tipo = self.tipo.strip().upper()
        if self.tipo not in TIPOS_MOVIMIENTO_VALIDOS:
            raise ValidacionError(f"Tipo de movimiento inválido: {self.tipo}.")
        if self.cantidad <= 0:
            raise ValidacionError("La cantidad del movimiento debe ser mayor a cero.")
        self.motivo = self.motivo.strip() or "Movimiento operativo"
