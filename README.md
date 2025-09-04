# TripIngestion
Sistema automatizado para la ingesta, procesamiento y análisis de datos de viajes vehiculares con capacidad de escalabilidad y monitoreo en tiempo real.
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder

# TripIngestion - Sistema de Ingesta de Datos de Viajes

Sistema automatizado para la ingesta, procesamiento y análisis de datos de viajes vehiculares con capacidad de escalabilidad y monitoreo en tiempo real.

## Características Principales

 Funcionalidades Implementadas
    - **Proceso automatizado de ingesta**: Sistema de ingesta de datos CSV con procesamiento optimizado
    - **Agrupamiento de viajes similares**: Agrupamiento por origen, destino y hora del día
    - **Promedio semanal de viajes**: Cálculo por región o área geográfica (bounding box)
    - **Monitoreo sin polling**: WebSocket para notificaciones en tiempo real del estado de ingesta
    - **Escalabilidad a 100M+ registros**: Modelo de datos optimizado con índices y operaciones bulk
    - **Base de datos SQL**: PostgreSQL con modelo relacional optimizado

 Funcionalidades Adicionales (Bonus)
    - **Containerización**: Docker Compose para despliegue consistente
    - **API REST**: Endpoints para todas las operaciones requeridas
    - **Consultas bonus**: Implementadas como endpoints API
    - **Interfaz web**: Dashboard para monitoreo en tiempo real

## Arquitectura Técnica

    ### Stack Tecnológico
    - **Backend**: Python 3.11, FastAPI, SQLAlchemy
    - **Base de datos**: PostgreSQL 15
    - **Procesamiento de datos**: Pandas para ETL inicial
    - **Comunicación en tiempo real**: WebSockets
    - **Containerización**: Docker, Docker Compose

    ### Estructura del Proyecto
TRIPINGESTION/
app/ # Código de la aplicación
    analytics.py # Análisis y cálculos de promedios
    api.py # Endpoints FastAPI y WebSocket
    create_db.py #creacion de tablas
    database.py # Configuración de base de datos
    db.py #Dependencia para obtener sesión en FastAPI
    grouping.py # Lógica de agrupamiento de viajes
    ingest.py # Proceso de ingesta de CSV
    main.py # Script principal (modo consola)
    models.py # Modelos de SQLAlchemy
    utils.py # Utilidades auxiliares
    websocket.py #manejo de socket
data/
    trips.csv # Datos de ejemplo
sql/
    queries.sql # Consultas SQL adicionales
    schema.sql # Esquema de base de datos
docker-compose.yml # Orquestación de contenedores
Dockerfile # Contenedor de la aplicación
requirements.txt # Dependencias de Python
status_ws.html # Dashboard de monitoreo

## Instalación y Ejecución

    ### Prerrequisitos
    - Docker y Docker Compose
    - Python 3.11+ (para ejecución sin Docker)

    ### Ejecución con Docker (Recomendado)

    # Clonar repositorio
    git clone <repository-url>
    cd TRIPINGESTION

    # Iniciar servicios
docker-compose up -d

    # La API estará disponible en http://localhost:8000
    # La base de datos en localhost:5432
Ejecución sin Docker

    # Instalar dependencias
pip install -r requirements.txt

    # Configurar variables de entorno
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/trips_db"

    # Iniciar base de datos PostgreSQL localmente
    # Ejecutar aplicación
uvicorn app.api:app --host 0.0.0.0 --port 8000 --reload
Uso de la API
Endpoints Principales
Iniciar proceso de ingesta

POST /ingest
Obtener estado actual

GET /status
Promedio semanal por región

GET /weekly-average?region=<nombre_region>
Promedio semanal por área geográfica

GET /weekly-average?lat_min=<valor>&lat_max=<valor>&lon_min=<valor>&lon_max=<valor>
Consultas bonus

GET /bonus-queries
WebSocket para monitoreo en tiempo real

WS /ws/status
Dashboard de monitoreo

GET /status_ws

Ejemplos de Uso:

    # Iniciar ingesta
curl -X POST <http://localhost:8000/ingest>

    # Obtener promedio semanal para Prague
curl "<http://localhost:8000/weekly-average?region=Prague>"

    # Obtener promedio para área geográfica
curl "<http://localhost:8000/weekly-average?lat_min=44.99&lat_max=45.1&lon_min=7.67&lon_max=7.75>"

Escalabilidad:
Estrategias Implementadas
Operaciones bulk: Ingesta masiva usando bulk_save_objects, para insertar millones de registros en batches sin cargar el ORM completo a memoria.
Índices optimizados: Índices en campos críticos (region, coordenadas, timestamp) para mejorar performance de lectura y filtrado.
La estructura normalizada (`Trip`, `TripGroup`) evita redundancia.
Arquitectura sin estado: API REST permite escalamiento horizontal
Manejo de conexiones: Pool de conexiones a base de datos

Pruebas de Escalabilidad
El modelo está diseñado para manejar 100M+ de registros mediante:
Particionamiento por tiempo o región
Uso de índices compuestos para consultas geográficas
Operaciones por lotes para agrupamiento
Consultas optimizadas con filtros por rangos
Es posible escalar fácilmente a 100M+ de registros con esta estructura, con opciones futuras como particionamiento por fecha o paralelización.

Consultas SQL Bonus
Las consultas requeridas están implementadas en el endpoint /bonus-queries:
Último datasource de las dos regiones más comunes
Regiones donde aparece el datasource "cheap_mobile"
También disponibles en el archivo sql/queries.sql.
Logs y Monitoreo
Dashboard de monitoreo: <http://localhost:8000/status_ws>

