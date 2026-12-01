# Manual de Usuario – StockWise

1. **Inicio de Sesión**: Ejecuta `streamlit run app.py` e ingresa con tu usuario y contraseña (ej. `admin` / `admin123`). Si tu contraseña de MySQL es distinta a vacío, ajusta los datos en el desplegable **Configuración de MySQL (Workbench)** o en `.env`.
2. **Dashboard**: Visualiza KPIs en tiempo real, gráfico de Entradas vs Salidas, distribución por categoría (Dona), ventas de los últimos 7 días, Top 5 productos más vendidos, alertas críticas y actividad reciente. Todos los gráficos se actualizan automáticamente al registrar ventas, productos o movimientos.
3. **Productos**: Busca por código o nombre, filtra por categoría/almacén, registra productos estándar, perecibles o electrónicos, edita o elimina registros, y crea nuevas categorías o almacenes. Al cambiar el stock desde la edición se registra un movimiento de entrada o salida; los productos con ventas o movimientos se desactivan para conservar su historial.
4. **Ventas**: Selecciona cliente, canal y cantidades de productos disponibles. Al confirmar, MySQL registra la venta, el detalle, descuenta el stock y crea el movimiento de salida automáticamente.
5. **Inventario**: Registra movimientos manuales (`ENTRADA`, `SALIDA`, `AJUSTE`, `TRANSFERENCIA`) y consulta la auditoría histórica.
6. **Alertas Inteligentes**: Consulta las conclusiones del motor de reglas lógicas filtrando por severidad (`Crítica`, `Alta`, `Media`, `Baja`).
7. **Reportes**: Revisa métricas estadísticas de NumPy, gráficos comparativos y descarga archivos CSV de inventario, ventas y movimientos.
8. **Roles y Usuarios (Solo Administrador)**: Crea nuevos roles personalizados seleccionando sus módulos permitidos y registra o edita usuarios. Todos los cambios se almacenan en MySQL.
