"""Servicio de analítica y ciencia de datos (Pandas + NumPy) en tiempo real desde MySQL."""

from typing import Any, Dict, List

import numpy as np
import pandas as pd

from database.connection import connect
from functional.operations import bajo_stock, agotados, valor_inventario


def obtener_kpis_dashboard(productos: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calcula KPIs en tiempo real combinando programación funcional y consultas MySQL."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN tipo = 'ENTRADA' THEN cantidad ELSE 0 END), 0) AS total_entradas,
                COALESCE(SUM(CASE WHEN tipo IN ('SALIDA', 'TRANSFERENCIA') THEN cantidad ELSE 0 END), 0) AS total_salidas
            FROM movimientos_inventario
            WHERE fecha >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            """
        )
        movs = cur.fetchone()
        cur.execute("SELECT COUNT(*) AS num_ventas, COALESCE(SUM(total), 0) AS ingresos FROM ventas")
        vstats = cur.fetchone()
        cur.close()

    return {
        "total_productos": len(productos),
        "unidades_totales": sum(int(p["stock"]) for p in productos),
        "valor_inventario": valor_inventario(productos),
        "stock_bajo": len(bajo_stock(productos)),
        "agotados": len(agotados(productos)),
        "entradas_mes": int(movs["total_entradas"]),
        "salidas_mes": int(movs["total_salidas"]),
        "num_ventas": int(vstats["num_ventas"]),
        "ingresos_totales": float(vstats["ingresos"]),
    }


def serie_movimientos_diarios(dias: int = 30) -> pd.DataFrame:
    """Genera serie temporal de Entradas vs Salidas para el gráfico Stock Overview."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT DATE(fecha) AS dia,
                   SUM(CASE WHEN tipo = 'ENTRADA' THEN cantidad ELSE 0 END) AS entradas,
                   SUM(CASE WHEN tipo IN ('SALIDA', 'TRANSFERENCIA') THEN cantidad ELSE 0 END) AS salidas
            FROM movimientos_inventario
            WHERE fecha >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            GROUP BY DATE(fecha)
            ORDER BY dia ASC
            """,
            (int(dias),),
        )
        rows = cur.fetchall()
        cur.close()
    if not rows:
        return pd.DataFrame(columns=["dia", "entradas", "salidas"])
    df = pd.DataFrame(rows)
    df["dia"] = pd.to_datetime(df["dia"]).dt.strftime("%d %b")
    df["entradas"] = df["entradas"].astype(int)
    df["salidas"] = df["salidas"].astype(int)
    return df


def distribucion_por_categoria(productos: List[Dict[str, Any]]) -> pd.DataFrame:
    """Agrupa unidades y valor de inventario por categoría usando Pandas."""
    if not productos:
        return pd.DataFrame(columns=["categoria", "unidades", "valor"])
    df = pd.DataFrame(productos)
    df["categoria"] = df["categoria_nombre"]
    df["valor"] = df["precio"].astype(float) * df["stock"].astype(int)
    grouped = (
        df.groupby("categoria", as_index=False)
        .agg(unidades=("stock", "sum"), valor=("valor", "sum"), productos=("id", "count"))
        .sort_values("valor", ascending=False)
    )
    return grouped


def ventas_ultimos_dias(dias: int = 7) -> pd.DataFrame:
    """Retorna ingresos y cantidad de ventas por día."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT DATE(fecha) AS dia, COUNT(*) AS cantidad_ventas, COALESCE(SUM(total), 0) AS ingresos
            FROM ventas
            WHERE fecha >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            GROUP BY DATE(fecha)
            ORDER BY dia ASC
            """,
            (int(dias),),
        )
        rows = cur.fetchall()
        cur.close()
    if not rows:
        return pd.DataFrame(columns=["dia", "cantidad_ventas", "ingresos"])
    df = pd.DataFrame(rows)
    df["dia"] = pd.to_datetime(df["dia"]).dt.strftime("%d/%m")
    df["ingresos"] = df["ingresos"].astype(float)
    return df


def top_productos_vendidos(limite: int = 5) -> pd.DataFrame:
    """Top N productos más vendidos por unidades e ingresos."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT p.nombre AS producto,
                   SUM(d.cantidad) AS unidades_vendidas,
                   SUM(d.subtotal) AS ingresos
            FROM detalle_ventas d
            JOIN productos p ON p.id = d.producto_id
            GROUP BY p.id, p.nombre
            ORDER BY unidades_vendidas DESC, ingresos DESC
            LIMIT %s
            """,
            (int(limite),),
        )
        rows = cur.fetchall()
        cur.close()
    if not rows:
        return pd.DataFrame(columns=["producto", "unidades_vendidas", "ingresos"])
    df = pd.DataFrame(rows)
    df["unidades_vendidas"] = df["unidades_vendidas"].astype(int)
    df["ingresos"] = df["ingresos"].astype(float)
    return df


def ventas_por_canal() -> pd.DataFrame:
    """Agrupa las ventas por canal comercial."""
    with connect() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT canal, COUNT(*) AS operaciones, COALESCE(SUM(total), 0) AS ingresos
            FROM ventas
            GROUP BY canal
            ORDER BY ingresos DESC
            """
        )
        rows = cur.fetchall()
        cur.close()
    if not rows:
        return pd.DataFrame(columns=["canal", "operaciones", "ingresos"])
    df = pd.DataFrame(rows)
    df["ingresos"] = df["ingresos"].astype(float)
    return df


def estadisticas_numpy(productos: List[Dict[str, Any]]) -> Dict[str, float]:
    """Calcula métricas estadísticas con NumPy sobre el inventario actual."""
    if not productos:
        return {
            "media_stock": 0.0,
            "mediana_stock": 0.0,
            "desviacion_stock": 0.0,
            "percentil_25": 0.0,
            "percentil_75": 0.0,
            "media_precio": 0.0,
        }
    stocks = np.array([int(p["stock"]) for p in productos], dtype=float)
    precios = np.array([float(p["precio"]) for p in productos], dtype=float)
    return {
        "media_stock": round(float(np.mean(stocks)), 2),
        "mediana_stock": round(float(np.median(stocks)), 2),
        "desviacion_stock": round(float(np.std(stocks)), 2),
        "percentil_25": round(float(np.percentile(stocks, 25)), 2),
        "percentil_75": round(float(np.percentile(stocks, 75)), 2),
        "media_precio": round(float(np.mean(precios)), 2),
    }
