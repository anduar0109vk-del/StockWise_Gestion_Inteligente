# Manual de Usuario – StockWise

1. **Configuración e inicio de sesión**: Antes de iniciar la app, copia `.env.example` como `.env` y configura allí la conexión MySQL. Luego ejecuta `streamlit run app.py`. Ingresa con tu usuario y contraseña o abre la pestaña **Registrarse** para crear una cuenta nueva; el registro asigna el rol Vendedor y requiere una contraseña de al menos 8 caracteres.
2. **Dashboard**: Visualiza KPIs en tiempo real, gráfico de Entradas vs Salidas, distribución por categoría (Dona), ventas de los últimos 7 días, Top 5 productos más vendidos, alertas críticas y actividad reciente. Todos los gráficos se actualizan automáticamente al registrar ventas, productos o movimientos.
3. **Productos**: Busca por código o nombre, filtra por categoría/almacén, registra productos estándar, perecibles o electrónicos, edita o elimina registros, y crea nuevas categorías o almacenes. Al cambiar el stock desde la edición se registra un movimiento de entrada o salida; los productos con ventas o movimientos se desactivan para conservar su historial.
4. **Ventas**: Selecciona cliente, canal y cantidades de productos disponibles. Al confirmar, MySQL registra la venta, el detalle, descuenta el stock y crea el movimiento de salida automáticamente.
5. **Inventario**: Registra movimientos manuales (`ENTRADA`, `SALIDA`, `AJUSTE`, `TRANSFERENCIA`) y consulta la auditoría histórica.
6. **Alertas Inteligentes**: Consulta las conclusiones del motor de reglas lógicas filtrando por severidad (`Crítica`, `Alta`, `Media`, `Baja`).
7. **Reportes**: Revisa métricas estadísticas de NumPy, gráficos comparativos y descarga CSV por conjunto de datos o un reporte completo en Excel (hojas separadas) y PDF.
8. **Roles y Usuarios (Solo Administrador)**: Crea nuevos roles personalizados seleccionando sus módulos permitidos y registra o edita usuarios. Todos los cambios se almacenan en MySQL.
