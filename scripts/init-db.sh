#!/bin/bash

# Script para inicializar la base de datos

echo "🚀 Iniciando base de datos con esquema LogiCore MVP..."

# Levantar solo la base de datos con inicialización
docker-compose up -d db

# Esperar a que la base esté lista
echo "⏳ Esperando a que la base de datos esté lista..."
sleep 10

# Verificar que la base está funcionando
docker-compose exec db pg_isready -U postgres -d logicore_api

if [ $? -eq 0 ]; then
    echo "✅ Base de datos inicializada correctamente"
    echo ""
    echo "📋 Datos creados:"
    echo "   - Usuario admin: admin@logicore.mx"
    echo "   - Cliente demo: Empresa Demo (juan@demo.com)"
    echo "   - Esquema completo LogiCore MVP"
    echo ""
    echo "🔗 Conexión:"
    echo "   Host: localhost"
    echo "   Puerto: 5432"
    echo "   Database: logicore_api"
    echo "   Usuario: postgres"
    echo "   Password: password"
    echo ""
    echo "🎯 Para conectar tu API:"
    echo "   docker-compose up -d"
else
    echo "❌ Error al inicializar la base de datos"
    exit 1
fi