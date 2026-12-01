"""Modelos de dominio de productos aplicando POO, encapsulamiento, herencia y polimorfismo."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional, Dict, Any

from models.exceptions import ValidacionError, StockInsuficienteError


@dataclass
class Producto:
    """Clase base que representa un producto en el inventario de StockWise."""

    codigo: str
    nombre: str
    categoria_id: int
    almacen_id: int
    precio: float
    stock: int
    costo: float = 0.0
    minimo: int = 5
    maximo: int = 100
    tipo_producto: str = "ESTANDAR"
    id: Optional[int] = None
    categoria_nombre: str = ""
    almacen_nombre: str = ""

    def __post_init__(self) -> None:
        self.codigo = self.codigo.strip().upper()
        self.nombre = self.nombre.strip()
        if not self.codigo or not self.nombre:
            raise ValidacionError("El código y el nombre del producto son obligatorios.")
        if self.precio < 0 or self.costo < 0:
            raise ValidacionError("El precio y el costo no pueden ser negativos.")
        if self.stock < 0 or self.minimo < 0 or self.maximo < 0:
            raise ValidacionError("Las cantidades de stock, mínimo y máximo no pueden ser negativas.")
        if self.maximo > 0 and self.minimo > self.maximo:
            raise ValidacionError("El stock mínimo no puede ser mayor que el stock máximo.")

    def descontar_stock(self, cantidad: int) -> None:
        """Descuenta unidades validando disponibilidad de stock."""
        if cantidad <= 0:
            raise ValidacionError("La cantidad a descontar debe ser mayor a cero.")
        if cantidad > self.stock:
            raise StockInsuficienteError(
                f"Stock insuficiente para '{self.nombre}': disponible {self.stock}, solicitado {cantidad}."
            )
        self.stock -= cantidad

    def reponer_stock(self, cantidad: int) -> None:
        """Incrementa el stock del producto."""
        if cantidad <= 0:
            raise ValidacionError("La cantidad a reponer debe ser mayor a cero.")
        self.stock += cantidad

    def valor_total(self) -> float:
        """Calcula el valor total del inventario disponible para este producto."""
        return round(self.precio * self.stock, 2)

    def margen_unitario(self) -> float:
        """Calcula la ganancia unitaria respecto al costo."""
        return round(self.precio - self.costo, 2)

    def estado_stock(self) -> str:
        """Clasifica el nivel de inventario actual."""
        if self.stock == 0:
            return "Agotado"
        if self.stock <= self.minimo:
            return "Bajo"
        if self.maximo > 0 and self.stock > self.maximo:
            return "Sobrestock"
        return "Óptimo"

    def requiere_alerta_especial(self) -> Optional[str]:
        """Método polimórfico para alertas especializadas por subclase."""
        return None


@dataclass
class ProductoPerecible(Producto):
    """Subclase para productos con fecha de vencimiento (herencia y polimorfismo)."""

    fecha_vencimiento: Optional[date] = None
    tipo_producto: str = "PERECIBLE"

    def __post_init__(self) -> None:
        super().__post_init__()
        if isinstance(self.fecha_vencimiento, str) and self.fecha_vencimiento.strip():
            self.fecha_vencimiento = datetime.strptime(self.fecha_vencimiento.strip(), "%Y-%m-%d").date()

    def dias_para_vencer(self) -> Optional[int]:
        """Retorna los días restantes hasta la fecha de vencimiento."""
        if self.fecha_vencimiento is None:
            return None
        return (self.fecha_vencimiento - date.today()).days

    def requiere_alerta_especial(self) -> Optional[str]:
        dias = self.dias_para_vencer()
        if dias is None:
            return None
        if dias < 0:
            return f"Producto vencido hace {abs(dias)} día(s)"
        if dias <= 15:
            return f"Próximo a vencer en {dias} día(s)"
        return None


@dataclass
class ProductoElectronico(Producto):
    """Subclase para productos tecnológicos con garantía en meses."""

    garantia_meses: Optional[int] = 12
    tipo_producto: str = "ELECTRONICO"

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.garantia_meses is not None and self.garantia_meses < 0:
            raise ValidacionError("Los meses de garantía no pueden ser negativos.")

    def requiere_alerta_especial(self) -> Optional[str]:
        if self.garantia_meses and self.garantia_meses >= 24 and self.stock <= self.minimo:
            return f"Equipo con garantía extendida ({self.garantia_meses}m) en stock crítico"
        return None


def crear_entidad_producto(data: Dict[str, Any]) -> Producto:
    """Fábrica polimórfica que instancia la clase adecuada según tipo_producto."""
    tipo = (data.get("tipo_producto") or "ESTANDAR").upper()
    comunes = {
        "id": data.get("id"),
        "codigo": data["codigo"],
        "nombre": data["nombre"],
        "categoria_id": int(data["categoria_id"]),
        "almacen_id": int(data["almacen_id"]),
        "precio": float(data["precio"]),
        "costo": float(data.get("costo") or 0.0),
        "stock": int(data["stock"]),
        "minimo": int(data.get("minimo", 5)),
        "maximo": int(data.get("maximo", 100)),
        "categoria_nombre": data.get("categoria_nombre", ""),
        "almacen_nombre": data.get("almacen_nombre", ""),
    }
    if tipo == "PERECIBLE":
        return ProductoPerecible(**comunes, fecha_vencimiento=data.get("fecha_vencimiento"))
    if tipo == "ELECTRONICO":
        return ProductoElectronico(**comunes, garantia_meses=data.get("garantia_meses", 12))
    return Producto(**comunes, tipo_producto="ESTANDAR")
