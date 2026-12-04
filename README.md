# StockWise – Sistema Inteligente de Gestión y Análisis de Inventario

Proyecto académico para el curso **Lenguajes de Programación (100000SI68)** de la Universidad Tecnológica del Perú (UTP).

## Tecnologías y Herramientas
- **Python 3.10+**
- **MySQL 8.0 + MySQL Workbench** (`mysql-connector-python`)
- **Streamlit** (Interfaz web interactiva con control de acceso por roles)
- **Pandas & NumPy** (Ciencia de datos y métricas estadísticas)
- **Plotly** (Gráficos interactivos construidos con datos actuales de MySQL)
- **openpyxl & ReportLab** (Exportación de reportes a Excel y PDF)
- **Pytest** (Pruebas unitarias)

## Configuración de Base de Datos en MySQL Workbench
1. Abre **MySQL Workbench** y conéctate a tu instancia local (`localhost:3306`).
2. Abre el archivo `database/stockwise_mysql.sql` (`File -> Open SQL Script...`) y ejecútalo.
   - Esto creará la base de datos `stockwise_db`, las 8 tablas relacionales y los roles/usuarios iniciales.
   - *(Opcional: si inicias la app directamente con credenciales válidas en `.env`, `database/schema.py` también crea la base de datos y datos semilla automáticamente).*
3. Configura tus credenciales en el archivo `.env` en la raíz de `StockWise/`:
   ```env
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=tu_password_mysql
   MYSQL_DATABASE=stockwise_db
   ```

## Instalación y Ejecución (Windows PowerShell)
```powershell
cd StockWise
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
Si PowerShell bloquea la activación del entorno virtual:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1
```
Luego abre `http://localhost:8501` en tu navegador.

## Credenciales de Prueba (RBAC)
Estas cuentas son únicamente para la base de datos de demostración local. Cámbialas antes de usar el sistema en un entorno real.

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `admin123` | Administrador (acceso total + creación de roles y usuarios) |
| `vendedor` | `venta123` | Vendedor (Dashboard, Productos, Ventas) |
| `almacen` | `almacen123` | Almacenero (Dashboard, Productos, Inventario, Alertas) |
| `analista` | `analista123` | Analista (Dashboard, Alertas, Reportes) |

También puedes crear una cuenta desde la pestaña **Registrarse** del login. El registro público exige una contraseña de al menos 8 caracteres y asigna automáticamente el rol Vendedor; no permite elegir roles administrativos.

## Pruebas Unitarias
```powershell
python -m pytest -q
```
