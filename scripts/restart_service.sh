#!/bin/bash

# Script para reiniciar un servicio por nombre
# Uso: ./restart_service.sh dns
# Servicios disponibles: dns, web, ssh, ftp, dhcp

echo ""
echo "=== REINICIO DE SERVICIO ==="
echo ""

SERVICIO=$1

if [ -z "$SERVICIO" ]; then
    echo "Error: No has especificado un servicio"
    echo "Servicios disponibles: dns, web, ssh, ftp, dhcp"
    echo "Uso correcto: $0 dns"
    exit 1
fi

CONTAINER_NAME="joshdetects-$SERVICIO"

echo "Servicio solicitado: $SERVICIO"
echo "Contenedor asociado: $CONTAINER_NAME"
echo ""

# Verificamos que el contenedor existe
echo "Buscando contenedor $CONTAINER_NAME..."

if docker ps -a | grep -q $CONTAINER_NAME; then
    echo "Contenedor encontrado"
else
    echo "Error: No existe el contenedor $CONTAINER_NAME"
    exit 1
fi

# Verificamos el estado actual
echo ""
echo "Estado actual del contenedor:"
docker ps -a --filter "name=$CONTAINER_NAME" --format "table {{.Names}}\t{{.Status}}"

# Realizamos el reinicio
echo ""
echo "Reiniciando contenedor..."

docker restart $CONTAINER_NAME

if [ $? -eq 0 ]; then
    echo ""
    echo "Contenedor $CONTAINER_NAME reiniciado correctamente"
    echo ""
    echo "Nuevo estado del contenedor:"
    docker ps -a --filter "name=$CONTAINER_NAME" --format "table {{.Names}}\t{{.Status}}"
    echo "$(date) - Servicio $SERVICIO reiniciado" >> ./reinicios.log
else
    echo ""
    echo "Error: No se pudo reiniciar el contenedor"
    exit 1
fi