"""Motor de inferencia lógica en Python: unificación de condiciones, control de ejecución e indeterminismo."""

from typing import Any, Dict, Iterable, List, Optional

from logic.hechos import HechoProducto, hechos_desde_productos
from logic.reglas import REGLAS_INVENTARIO, ReglaLogica


class MotorInferencia:
    """Evalúa ordenadamente reglas lógicas sobre hechos de inventario.

    Nota técnica: Implementa un motor de reglas declarativo en Python
    (hechos, predicados, control de prioridad y múltiples soluciones por indeterminismo),
    sin requerir un intérprete externo de Prolog.
    """

    def __init__(self, reglas: tuple[ReglaLogica, ...] = REGLAS_INVENTARIO) -> None:
        self.reglas = tuple(sorted(reglas, key=lambda r: r.prioridad))

    def evaluar(self, productos: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Unifica cada hecho con todas las reglas aplicables (soporta múltiples conclusiones)."""
        hechos = hechos_desde_productos(productos)
        conclusiones: List[Dict[str, Any]] = []
        for hecho in hechos:
            for regla in self.reglas:
                if regla.predicado(hecho):
                    conclusiones.append(
                        {
                            "regla": regla.id_regla,
                            "prioridad": regla.prioridad,
                            "severidad": regla.severidad,
                            "codigo": hecho.codigo,
                            "producto": hecho.nombre,
                            "categoria": hecho.categoria,
                            "almacen": hecho.almacen,
                            "stock": hecho.stock,
                            "minimo": hecho.minimo,
                            "conclusion": regla.conclusion,
                            "condicion": regla.condicion_texto(hecho),
                            "recomendacion": regla.recomendacion(hecho),
                        }
                    )
        return sorted(conclusiones, key=lambda item: (item["prioridad"], item["stock"]))

    def consultar_por_severidad(
        self, productos: Iterable[Dict[str, Any]], severidad: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Filtra las conclusiones inferidas según nivel de severidad."""
        resultados = self.evaluar(productos)
        if not severidad or severidad == "Todas":
            return resultados
        return [r for r in resultados if r["severidad"].lower() == severidad.lower()]
