#!/bin/bash

# Script para bloquear una direccion IP
# Uso: ./block_ip.sh 192.168.1.100

echo ""
echo "=== BLOQUEO DE DIRECCION IP ==="
echo ""

IP_A_BLOQUEAR=$1

if [ -z "$IP_A_BLOQUEAR" ]; then
    echo "Error: No has especificado una IP"
    echo "Uso correcto: $0 192.168.1.100"
    exit 1
fi

echo "IP a bloquear: $IP_A_BLOQUEAR"
echo ""

# Verificamos si la IP ya esta bloqueada
echo "Comprobando si la IP ya esta bloqueada..."

iptables -C INPUT -s $IP_A_BLOQUEAR -j DROP 2>&1

if [ $? -eq 0 ]; then
    echo "La IP $IP_A_BLOQUEAR ya estaba bloqueada"
    exit 0
fi

# Añadimos la regla de bloqueo
echo ""
echo "Añadiendo regla de bloqueo..."

iptables -A INPUT -s $IP_A_BLOQUEAR -j DROP

if [ $? -eq 0 ]; then
    echo ""
    echo "IP $IP_A_BLOQUEAR bloqueada correctamente"
    echo "$(date) - IP $IP_A_BLOQUEAR bloqueada" >> /var/log/ips_bloqueadas.log
else
    echo ""
    echo "Error: No se pudo bloquear la IP"
    exit 1
fi

# Mostramos la regla añadida
echo ""
echo "Reglas actuales de iptables (filtro INPUT):"
iptables -L INPUT -n | head -10