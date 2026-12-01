# Diagramas del Sistema – StockWise

## 1. Diagrama de Clases (POO)
```mermaid
classDiagram
    class Producto {
        +str codigo
        +str nombre
        +float precio
        +int stock
        +descontar_stock(cantidad)
        +reponer_stock(cantidad)
        +estado_stock()
        +requiere_alerta_especial()
    }
    class ProductoPerecible {
        +date fecha_vencimiento
        +dias_para_vencer()
        +requiere_alerta_especial()
    }
    class ProductoElectronico {
        +int garantia_meses
        +requiere_alerta_especial()
    }
    class Rol {
        +str nombre
        +list~str~ permisos
        +permite(modulo)
    }
    class Usuario {
        +str username
        +str nombre_completo
        +Rol rol
        +tiene_permiso(modulo)
    }
    Producto <|-- ProductoPerecible
    Producto <|-- ProductoElectronico
    Usuario --> Rol : tiene
```

## 2. Diagrama Entidad-Relación (MySQL)
```mermaid
erDiagram
    ROLES ||--o{ USUARIOS : asigna
    CATEGORIAS ||--o{ PRODUCTOS : clasifica
    ALMACENES ||--o{ PRODUCTOS : almacena
    USUARIOS ||--o{ VENTAS : registra
    VENTAS ||--|{ DETALLE_VENTAS : contiene
    PRODUCTOS ||--o{ DETALLE_VENTAS : incluido_en
    PRODUCTOS ||--o{ MOVIMIENTOS_INVENTARIO : genera
    USUARIOS ||--o{ MOVIMIENTOS_INVENTARIO : ejecuta
```

## 3. Flujo de Venta y Reposición
```mermaid
flowchart TD
    A[Inicio de Sesión RBAC] --> B{Permiso en Ventas?}
    B -- Sí --> C[Seleccionar Productos y Cantidades]
    C --> D{Stock Suficiente?}
    D -- No --> E[StockInsuficienteError]
    D -- Sí --> F[Transacción MySQL: Venta + Detalle + Descuento + Movimiento]
    F --> G[Actualización automática de Gráficos y Motor de Reglas]
```
