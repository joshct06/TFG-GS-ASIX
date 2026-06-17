#!/bin/bash

# Script para verificar el estado del servidor SSH

SERVICE_NAME="SSH"
PORT="2222"

echo ""
echo "=== Verificando servicio $SERVICE_NAME ==="
echo ""

# Comprobamos si el contenedor esta corriendo
echo "Comprobando contenedor joshdetects-ssh..."

if docker ps | grep -q joshdetects-ssh; then
    echo "Contenedor SSH: ACTIVO"
else
    echo "Contenedor SSH: DETENIDO"
    echo "Resultado: FALLLO"
    exit 1
fi

# Probamos conexion al puerto SSH
echo ""
echo "Probando conexion al puerto $PORT..."

nc -zv localhost $PORT 2>&1

if [ $? -eq 0 ]; then
    echo ""
    echo "Resultado: OK - El servicio SSH acepta conexiones"
    exit 0
else
    echo ""
    echo "Resultado: FALLLO - No se pudo conectar al puerto $PORT"
    exit 1
fi

