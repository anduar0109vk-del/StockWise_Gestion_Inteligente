# Guion de Exposición (10 minutos) – StockWise

- **0:00 – 1:00 | Presentación y Problema**: Presentación del proyecto StockWise para control de inventario, ventas y análisis comercial en tiempo real sobre MySQL.
- **1:00 – 2:00 | Objetivos y Arquitectura**: Explicación de las capas (`database`, `models`, `functional`, `logic`, `services`, `ui`) y su relación con la rúbrica.
- **2:00 – 3:30 | Programación Orientada a Objetos**: Mostrar `models/producto.py` (encapsulamiento, herencia `ProductoPerecible` y `ProductoElectronico`, polimorfismo) y `models/usuario.py` (`Rol`, `Usuario`).
- **3:30 – 5:00 | Programación Funcional y Lógica**: Mostrar `functional/operations.py` (`filter`, `map`, `reduce`, `TypeVar`, inmutabilidad, closures) y `logic/motor_inferencia.py` (hechos, predicados, reglas con prioridad).
- **5:00 – 8:00 | Demostración en Vivo (MySQL + RBAC + Gráficos Dinámicos)**:
  1. Mostrar esquema en **MySQL Workbench** (`stockwise_db`).
  2. Iniciar sesión como `admin`, crear un nuevo rol/usuario y verificar que se guarda en MySQL.
  3. Registrar un producto con stock bajo (`stock=2`, `minimo=8`) y mostrar cómo aparece en **Alertas Inteligentes**.
  4. Registrar una **Venta** y mostrar cómo el **Dashboard** actualiza inmediatamente los KPIs, el gráfico de Entradas vs Salidas, el Top 5 y las ventas de los últimos 7 días.
- **8:00 – 9:15 | Ciencia de Datos**: Mostrar `ui/reportes.py` (NumPy, Pandas, gráficos interactivos con Plotly y descarga CSV).
- **9:15 – 10:00 | Conclusiones**: Evaluación de la pertinencia de combinar 4 paradigmas en Python.
