"""Pipelines funcionales de análisis sobre inventario y ventas."""

from functools import reduce
from typing import Dict, Iterable, Tuple, Any

from functional.operations import agrupar_generico, mapear_generico, valor_inventario


def resumen_por_categoria(productos: Iterable[Dict[str, Any]]) -> Tuple[Dict[str, Any], ...]:
    """Genera un resumen inmutable por categoría usando funciones puras."""
    grupos = agrupar_generico(
        productos,
        lambda p: str(p.get("categoria_nombre") or p.get("categoria") or "Otros"),
    )

    def resumir(par: Tuple[str, Tuple[Dict[str, Any], ...]]) -> Dict[str, Any]:
        categoria, items = par
        unidades = reduce(lambda acc, p: acc + int(p["stock"]), items, 0)
        return {
            "categoria": categoria,
            "productos": len(items),
            "unidades": unidades,
            "valor_total": valor_inventario(items),
        }

    return mapear_generico(grupos.items(), resumir)


def margen_potencial_total(productos: Iterable[Dict[str, Any]]) -> float:
    """Calcula la ganancia potencial acumulada del inventario actual."""
    return round(
        reduce(
            lambda acc, p: acc + (float(p["precio"]) - float(p.get("costo") or 0.0)) * int(p["stock"]),
            productos,
            0.0,
        ),
        2,
    )
