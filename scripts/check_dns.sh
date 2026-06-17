#!/bin/bash

# Script para verificar el estado del servidor DNS

SERVICE_NAME="DNS"
CONTAINER_NAME="joshdetects-dns"

echo ""
echo "=== Verificando servicio $SERVICE_NAME ==="
echo ""

# Comprobamos si el contenedor esta corriendo
echo "Comprobando contenedor $CONTAINER_NAME..."

if docker ps | grep -q $CONTAINER_NAME; then
    echo "Contenedor $CONTAINER_NAME: ACTIVO"
else
    echo "Contenedor $CONTAINER_NAME: DETENIDO"
    echo "Resultado: FALLLO"
    exit 1
fi

# Probamos una consulta DNS real
echo ""
echo "Probando resolucion de google.com..."

RESULTADO=$(docker exec $CONTAINER_NAME nslookup google.com 2>&1)

if echo "$RESULTADO" | grep -q "Address:"; then
    echo "Respuesta del servidor DNS:"
    echo "$RESULTADO" | grep "Address:"
    echo ""
    echo "Resultado: OK - El servidor DNS responde correctamente"
    exit 0
else
    echo "Error en la consulta DNS:"
    echo "$RESULTADO"
    echo ""
    echo "Resultado: FALLLO - El servidor DNS no responde"
    exit 1
fi
