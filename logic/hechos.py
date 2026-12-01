"""Representación de hechos lógicos a partir de los datos del inventario."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Dict, Iterable, Optional, Tuple


@dataclass(frozen=True)
class HechoProducto:
    """Átomo/hecho inmutable sobre el estado actual de un producto."""

    codigo: str
    nombre: str
    categoria: str
    almacen: str
    stock: int
    minimo: int
    maximo: int
    precio: float
    tipo_producto: str
    dias_vencimiento: Optional[int]


def _calcular_dias_vencimiento(fecha_val: Any) -> Optional[int]:
    if not fecha_val:
        return None
    if isinstance(fecha_val, datetime):
        fecha_obj = fecha_val.date()
    elif isinstance(fecha_val, date):
        fecha_obj = fecha_val
    else:
        try:
            fecha_obj = datetime.strptime(str(fecha_val)[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
    return (fecha_obj - date.today()).days


def hechos_desde_productos(productos: Iterable[Dict[str, Any]]) -> Tuple[HechoProducto, ...]:
    """Transforma registros de productos en una base de hechos consultable."""
    hechos = []
    for p in productos:
        hechos.append(
            HechoProducto(
                codigo=str(p.get("codigo", "")),
                nombre=str(p["nombre"]),
                categoria=str(p.get("categoria_nombre") or p.get("categoria") or "General"),
                almacen=str(p.get("almacen_nombre") or p.get("almacen") or "Central"),
                stock=int(p["stock"]),
                minimo=int(p.get("minimo", 5)),
                maximo=int(p.get("maximo", 100)),
                precio=float(p.get("precio", 0.0)),
                tipo_producto=str(p.get("tipo_producto", "ESTANDAR")),
                dias_vencimiento=_calcular_dias_vencimiento(p.get("fecha_vencimiento")),
            )
        )
    return tuple(hechos)
