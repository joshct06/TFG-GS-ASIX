-- Creacion de la base de datos para JoshDetects
CREATE DATABASE IF NOT EXISTS joshdetects;
USE joshdetects;

-- Tabla para registrar todas las incidencias detectadas
CREATE TABLE incidencias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    servicio VARCHAR(50),
    tipo VARCHAR(50),
    descripcion TEXT,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    resuelta BOOLEAN DEFAULT FALSE
);

-- Tabla para guardar las IPs que se han bloqueado
CREATE TABLE ips_bloqueadas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ip VARCHAR(45),
    fecha_bloqueo DATETIME DEFAULT CURRENT_TIMESTAMP,
    motivo VARCHAR(255)
);

-- Tabla para el historial de monitorizacion
CREATE TABLE logs_monitorizacion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    evento TEXT,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Algunos registros de prueba para ver que funciona
INSERT INTO logs_monitorizacion (evento) VALUES ('Sistema de monitorizacion iniciado');