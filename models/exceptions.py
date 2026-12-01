"""Excepciones personalizadas de dominio para el sistema StockWise."""


class StockWiseError(Exception):
    """Excepción base del sistema StockWise."""


class ValidacionError(StockWiseError):
    """Se lanza cuando los datos ingresados incumplen reglas de validación."""


class StockInsuficienteError(StockWiseError):
    """Se lanza cuando una salida o venta supera el stock disponible."""


class AutenticacionError(StockWiseError):
    """Se lanza cuando las credenciales de acceso son inválidas o el usuario está inactivo."""


class PermisoDenegadoError(StockWiseError):
    """Se lanza cuando el rol del usuario no tiene permiso para ejecutar una acción."""


class DatabaseError(StockWiseError):
    """Se lanza ante errores de conexión o transacciones en MySQL."""
