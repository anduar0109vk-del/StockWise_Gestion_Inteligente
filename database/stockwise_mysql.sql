-- ============================================================================
-- StockWise - Script de Base de Datos MySQL (Compatible con MySQL Workbench)
-- Curso: Lenguajes de Programación (100000SI68) - UTP
-- ============================================================================

CREATE DATABASE IF NOT EXISTS stockwise_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE stockwise_db;

-- 1. Tabla de Roles (Control de Acceso Basado en Roles - RBAC)
CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(60) NOT NULL UNIQUE,
    descripcion VARCHAR(255) DEFAULT '',
    permisos TEXT NOT NULL COMMENT 'Lista JSON de módulos permitidos',
    es_sistema TINYINT(1) NOT NULL DEFAULT 0,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. Tabla de Usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    nombre_completo VARCHAR(120) NOT NULL,
    email VARCHAR(120) DEFAULT '',
    password_hash VARCHAR(255) NOT NULL,
    rol_id INT NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_usuario_rol FOREIGN KEY (rol_id) REFERENCES roles(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 3. Tabla de Categorías
CREATE TABLE IF NOT EXISTS categorias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    descripcion VARCHAR(255) DEFAULT ''
) ENGINE=InnoDB;

-- 4. Tabla de Almacenes
CREATE TABLE IF NOT EXISTS almacenes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    ubicacion VARCHAR(150) DEFAULT ''
) ENGINE=InnoDB;

-- 5. Tabla de Productos (Soporta herencia: ESTANDAR, PERECIBLE, ELECTRONICO)
CREATE TABLE IF NOT EXISTS productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nombre VARCHAR(120) NOT NULL,
    categoria_id INT NOT NULL,
    almacen_id INT NOT NULL,
    tipo_producto ENUM('ESTANDAR', 'PERECIBLE', 'ELECTRONICO') NOT NULL DEFAULT 'ESTANDAR',
    precio DECIMAL(10, 2) NOT NULL CHECK (precio >= 0),
    costo DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (costo >= 0),
    stock INT NOT NULL CHECK (stock >= 0),
    minimo INT NOT NULL DEFAULT 5 CHECK (minimo >= 0),
    maximo INT NOT NULL DEFAULT 100 CHECK (maximo >= 0),
    fecha_vencimiento DATE NULL,
    garantia_meses INT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_prod_cat FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_prod_alm FOREIGN KEY (almacen_id) REFERENCES almacenes(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 6. Tabla de Ventas
CREATE TABLE IF NOT EXISTS ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NULL,
    cliente VARCHAR(120) NOT NULL DEFAULT 'Público General',
    canal ENUM('Tienda Física', 'Online', 'Mayorista') NOT NULL DEFAULT 'Tienda Física',
    total DECIMAL(12, 2) NOT NULL CHECK (total >= 0),
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_venta_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- 7. Detalle de Ventas
CREATE TABLE IF NOT EXISTS detalle_ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venta_id INT NOT NULL,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL CHECK (cantidad > 0),
    precio_unitario DECIMAL(10, 2) NOT NULL CHECK (precio_unitario >= 0),
    subtotal DECIMAL(12, 2) NOT NULL CHECK (subtotal >= 0),
    CONSTRAINT fk_det_venta FOREIGN KEY (venta_id) REFERENCES ventas(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_det_prod FOREIGN KEY (producto_id) REFERENCES productos(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 8. Movimientos de Inventario
CREATE TABLE IF NOT EXISTS movimientos_inventario (
    id INT AUTO_INCREMENT PRIMARY KEY,
    producto_id INT NOT NULL,
    usuario_id INT NULL,
    tipo ENUM('ENTRADA', 'SALIDA', 'AJUSTE', 'TRANSFERENCIA') NOT NULL,
    cantidad INT NOT NULL CHECK (cantidad > 0),
    motivo VARCHAR(255) NOT NULL DEFAULT 'Movimiento operativo',
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_mov_prod FOREIGN KEY (producto_id) REFERENCES productos(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_mov_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- ============================================================================
-- Datos iniciales (Roles y Usuarios por defecto)
-- Contraseñas demo: admin123, venta123, almacen123, analista123
-- ============================================================================
INSERT IGNORE INTO roles (nombre, descripcion, permisos, es_sistema) VALUES
('Administrador', 'Acceso total al sistema, configuración, usuarios y roles.', '["dashboard","productos","ventas","inventario","alertas","reportes","usuarios","acerca"]', 1),
('Vendedor', 'Acceso a Dashboard, Ventas y consulta de Productos.', '["dashboard","productos","ventas","acerca"]', 1),
('Almacenero', 'Gestión de Productos, Inventario y Alertas inteligentes.', '["dashboard","productos","inventario","alertas","acerca"]', 1),
('Analista', 'Visualización de Dashboard, Alertas y Reportes estadísticos.', '["dashboard","alertas","reportes","acerca"]', 1);

INSERT IGNORE INTO usuarios (username, nombre_completo, email, password_hash, rol_id, activo)
SELECT 'admin', 'Administrador Demo', 'admin@example.com', CONCAT('sha256$', SHA2('admin123', 256)), id, 1 FROM roles WHERE nombre='Administrador';

INSERT IGNORE INTO usuarios (username, nombre_completo, email, password_hash, rol_id, activo)
SELECT 'vendedor', 'Vendedor Demo', 'vendedor@example.com', CONCAT('sha256$', SHA2('venta123', 256)), id, 1 FROM roles WHERE nombre='Vendedor';

INSERT IGNORE INTO usuarios (username, nombre_completo, email, password_hash, rol_id, activo)
SELECT 'almacen', 'Almacenero Demo', 'almacen@example.com', CONCAT('sha256$', SHA2('almacen123', 256)), id, 1 FROM roles WHERE nombre='Almacenero';

INSERT IGNORE INTO usuarios (username, nombre_completo, email, password_hash, rol_id, activo)
SELECT 'analista', 'Analista Demo', 'analista@example.com', CONCAT('sha256$', SHA2('analista123', 256)), id, 1 FROM roles WHERE nombre='Analista';

INSERT IGNORE INTO categorias (nombre, descripcion) VALUES
('Electrónica', 'Dispositivos, periféricos y accesorios tecnológicos'),
('Abarrotes', 'Productos de consumo diario y despensa'),
('Bebidas', 'Bebidas embotelladas e hidratación'),
('Limpieza', 'Artículos de higiene y limpieza'),
('Ropa y Hogar', 'Prendas y artículos para el hogar');

INSERT IGNORE INTO almacenes (nombre, ubicacion) VALUES
('Almacén Central', 'Lima - Cercado'),
('Sucursal Norte', 'Lima - Los Olivos'),
('Tienda Principal', 'Miraflores');
