"""Predicados lógicos evaluables sobre hechos de productos."""

from logic.hechos import HechoProducto


def stock_agotado(hecho: HechoProducto) -> bool:
    """Predicado: el producto no tiene unidades disponibles."""
    return hecho.stock == 0


def stock_bajo(hecho: HechoProducto) -> bool:
    """Predicado: el stock es mayor a 0 pero menor o igual al mínimo."""
    return 0 < hecho.stock <= hecho.minimo


def sobre_stock(hecho: HechoProducto) -> bool:
    """Predicado: el stock supera el máximo recomendado."""
    return hecho.maximo > 0 and hecho.stock > hecho.maximo


def producto_vencido(hecho: HechoProducto) -> bool:
    """Predicado: producto perecible cuya fecha de vencimiento ya expiró."""
    return hecho.dias_vencimiento is not None and hecho.dias_vencimiento < 0


def proximo_a_vencer(hecho: HechoProducto) -> bool:
    """Predicado: producto perecible que vence en los próximos 15 días."""
    return hecho.dias_vencimiento is not None and 0 <= hecho.dias_vencimiento <= 15
