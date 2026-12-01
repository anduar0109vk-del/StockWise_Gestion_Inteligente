"""Base de reglas lógicas de inventario y compatibilidad con pruebas base."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Any

from logic.hechos import HechoProducto, hechos_desde_productos
from logic.predicados import (
    producto_vencido,
    proximo_a_vencer,
    sobre_stock,
    stock_agotado,
    stock_bajo,
)


@dataclass(frozen=True)
class ReglaLogica:
    """Regla declarativa: SI condición(hecho) ENTONCES conclusión + acción."""

    id_regla: str
    prioridad: int
    severidad: str
    predicado: Callable[[HechoProducto], bool]
    conclusion: str
    recomendacion: Callable[[HechoProducto], str]
    condicion_texto: Callable[[HechoProducto], str]


REGLAS_INVENTARIO: tuple[ReglaLogica, ...] = (
    ReglaLogica(
        id_regla="R1_AGOTADO",
        prioridad=1,
        severidad="Crítica",
        predicado=stock_agotado,
        conclusion="Requiere reposición urgente (Agotado)",
        recomendacion=lambda h: f"Emitir orden de compra inmediata de {max(h.minimo * 2, 10)} unidades.",
        condicion_texto=lambda h: f"stock == 0 (mínimo={h.minimo})",
    ),
    ReglaLogica(
        id_regla="R2_VENCIDO",
        prioridad=1,
        severidad="Crítica",
        predicado=producto_vencido,
        conclusion="Producto vencido en inventario",
        recomendacion=lambda h: "Retirar lote de exhibición y registrar salida por merma.",
        condicion_texto=lambda h: f"vencimiento hace {abs(h.dias_vencimiento or 0)} día(s)",
    ),
    ReglaLogica(
        id_regla="R3_STOCK_BAJO",
        prioridad=2,
        severidad="Alta",
        predicado=stock_bajo,
        conclusion="Requiere reposición",
        recomendacion=lambda h: f"Reponer al menos {max(h.minimo * 2 - h.stock, 5)} unidades.",
        condicion_texto=lambda h: f"{h.stock} <= {h.minimo}",
    ),
    ReglaLogica(
        id_regla="R4_PROXIMO_VENCER",
        prioridad=2,
        severidad="Media",
        predicado=proximo_a_vencer,
        conclusion="Próximo a vencer",
        recomendacion=lambda h: "Aplicar descuento promocional o priorizar despacho FEFO.",
        condicion_texto=lambda h: f"vence en {h.dias_vencimiento} día(s)",
    ),
    ReglaLogica(
        id_regla="R5_SOBRESTOCK",
        prioridad=3,
        severidad="Baja",
        predicado=sobre_stock,
        conclusion="Exceso de inventario (Sobrestock)",
        recomendacion=lambda h: "Pausar compras y evaluar campaña de rotación.",
        condicion_texto=lambda h: f"{h.stock} > {h.maximo}",
    ),
)


def consultar_reposicion(hechos) -> List[Dict[str, Any]]:
    """Consulta reglas de reposición/alerta devolviendo todas las conclusiones verdaderas."""
    respuestas: List[Dict[str, Any]] = []
    for hecho in hechos:
        if not isinstance(hecho, HechoProducto):
            hecho = hechos_desde_productos([hecho])[0]
        if stock_agotado(hecho) or stock_bajo(hecho):
            regla = REGLAS_INVENTARIO[0] if stock_agotado(hecho) else REGLAS_INVENTARIO[2]
            respuestas.append(
                {
                    "codigo": hecho.codigo,
                    "producto": hecho.nombre,
                    "categoria": hecho.categoria,
                    "almacen": hecho.almacen,
                    "stock": hecho.stock,
                    "minimo": hecho.minimo,
                    "severidad": regla.severidad,
                    "conclusion": regla.conclusion,
                    "condicion": regla.condicion_texto(hecho),
                    "recomendacion": regla.recomendacion(hecho),
                }
            )
    return respuestas
