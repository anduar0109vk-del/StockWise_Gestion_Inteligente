"""Módulo de Programación Funcional: funciones puras, inmutabilidad, orden superior y genéricas."""

from dataclasses import dataclass
from functools import reduce
from typing import Callable, Dict, Iterable, List, Tuple, TypeVar, Any

T = TypeVar("T")
U = TypeVar("U")
K = TypeVar("K")


@dataclass(frozen=True)
class SnapshotProducto:
    """Estructura inmutable (frozen dataclass) que representa un producto sin mutación."""

    id: int
    codigo: str
    nombre: str
    categoria: str
    precio: float
    stock: int
    minimo: int


def a_tupla_inmutable(productos: Iterable[Dict[str, Any]]) -> Tuple[SnapshotProducto, ...]:
    """Convierte registros mutables en una tupla inmutable de SnapshotProducto."""
    return tuple(
        SnapshotProducto(
            id=int(p.get("id") or 0),
            codigo=str(p["codigo"]),
            nombre=str(p["nombre"]),
            categoria=str(p.get("categoria_nombre") or p.get("categoria") or "General"),
            precio=float(p["precio"]),
            stock=int(p["stock"]),
            minimo=int(p.get("minimo", 5)),
        )
        for p in productos
    )


def filtrar_generico(coleccion: Iterable[T], predicado: Callable[[T], bool]) -> Tuple[T, ...]:
    """Función genérica de orden superior que filtra sin mutar la colección original."""
    return tuple(filter(predicado, coleccion))


def mapear_generico(coleccion: Iterable[T], transformador: Callable[[T], U]) -> Tuple[U, ...]:
    """Función genérica de orden superior que transforma cada elemento de forma pura."""
    return tuple(map(transformador, coleccion))


def agrupar_generico(coleccion: Iterable[T], extractor_clave: Callable[[T], K]) -> Dict[K, Tuple[T, ...]]:
    """Agrupa elementos genéricos por una clave derivada sin efectos secundarios."""
    acumulado: Dict[K, List[T]] = {}
    for item in coleccion:
        clave = extractor_clave(item)
        acumulado.setdefault(clave, []).append(item)
    return {k: tuple(v) for k, v in acumulado.items()}


def crear_calculador_descuento(porcentaje: float) -> Callable[[float], float]:
    """Demuestra ámbitos (closures): retorna una función configurada con un descuento fijo."""
    factor = 1.0 - (porcentaje / 100.0)

    def aplicar(monto: float) -> float:
        return round(max(0.0, monto * factor), 2)

    return aplicar


def bajo_stock(productos: Iterable[Dict[str, Any]]) -> Tuple[Dict[str, Any], ...]:
    """Selecciona productos con stock menor o igual al mínimo usando filter y lambda."""
    return tuple(filter(lambda p: int(p["stock"]) <= int(p["minimo"]), productos))


def agotados(productos: Iterable[Dict[str, Any]]) -> Tuple[Dict[str, Any], ...]:
    """Selecciona productos sin existencias disponibles."""
    return tuple(filter(lambda p: int(p["stock"]) == 0, productos))


def nombres(productos: Iterable[Dict[str, Any]]) -> Tuple[str, ...]:
    """Extrae los nombres de los productos usando map y lambda."""
    return tuple(map(lambda p: str(p["nombre"]), productos))


def valor_inventario(productos: Iterable[Dict[str, Any]]) -> float:
    """Calcula el valor total del inventario usando reduce."""
    return round(
        reduce(lambda acc, p: acc + float(p["precio"]) * int(p["stock"]), productos, 0.0),
        2,
    )
