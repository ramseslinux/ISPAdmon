CREATE TABLE clientes (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    telefono VARCHAR(30),
    email VARCHAR(150),
    direccion TEXT,
    fecha_alta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE planes (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    velocidad_bajada_mbps INTEGER NOT NULL,
    velocidad_subida_mbps INTEGER NOT NULL,
    precio_mensual NUMERIC(10,2) NOT NULL,
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE servicios (
    id BIGSERIAL PRIMARY KEY,
    cliente_id BIGINT NOT NULL REFERENCES clientes(id),
    plan_id BIGINT REFERENCES planes(id),
    username VARCHAR(100),
    ip_address INET,
    mac_address MACADDR,
    estado VARCHAR(20) DEFAULT 'activo',
    fecha_instalacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE pagos (
    id BIGSERIAL PRIMARY KEY,
    cliente_id BIGINT NOT NULL REFERENCES clientes(id),
    monto NUMERIC(10,2) NOT NULL,
    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metodo VARCHAR(30),
    referencia VARCHAR(100)
);

CREATE TABLE tickets (
    id BIGSERIAL PRIMARY KEY,
    cliente_id BIGINT REFERENCES clientes(id),
    asunto VARCHAR(200) NOT NULL,
    descripcion TEXT,
    estado VARCHAR(30) DEFAULT 'abierto',
    prioridad VARCHAR(20) DEFAULT 'normal',
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cerrado_en TIMESTAMP
);

CREATE TABLE dispositivos (
    id BIGSERIAL PRIMARY KEY,
    cliente_id BIGINT REFERENCES clientes(id),
    tipo VARCHAR(50),
    fabricante VARCHAR(100),
    modelo VARCHAR(100),
    mac_address MACADDR,
    ip_address INET,
    activo BOOLEAN DEFAULT TRUE,
    registrado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_servicios_cliente
ON servicios(cliente_id);

CREATE INDEX idx_pagos_cliente
ON pagos(cliente_id);

CREATE INDEX idx_tickets_cliente
ON tickets(cliente_id);

CREATE INDEX idx_dispositivos_cliente
ON dispositivos(cliente_id);
