"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
from fastapi import FastAPI, BackgroundTasks, WebSocket, WebSocketDisconnect, Depends, Query
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, text
import os
import asyncio
from threading import Thread
from app.database import Base, engine, SessionLocal
from app.ingest import ingest_csv
from app.grouping import group_trips
from app.analytics import average_weekly_trips_by_region
from app.db import get_db
from app.models import Trip
import time
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

app = FastAPI()



# Configurar archivos estáticos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Directorio de app/

PROJECT_ROOT = os.path.dirname(BASE_DIR)              # Directorio raíz del proyecto


# Montar archivos estáticos
static_path = os.path.join(PROJECT_ROOT, "static")
app.mount("/static", StaticFiles(directory=static_path), name="static")

# Estado global de la ingesta (para referencia rápida)
ingestion_status = {"status": "pending"}

# Cola para comunicar cambios de estado entre hilos y async
status_queue= asyncio.Queue()

# Manager para WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        to_remove = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                to_remove.append(connection)
        for connection in to_remove:
            self.disconnect(connection)

manager = ConnectionManager()

@app.websocket("/ws/status")
async def websocket_status(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Esperamos a que haya un nuevo estado en la cola para enviarlo
            status = await status_queue.get()
            print("pasowebsocket")
            await manager.broadcast(status)
    except WebSocketDisconnect:
        print("se desconecto")
        manager.disconnect(websocket)
        

def run_ingestion_sync():
    ingestion_status["status"] = "in_progress"
    db = SessionLocal()
    try:
        csv_path = os.path.join("data", "trips.csv")
        put_status("Ingesta iniciada")

        ingest_csv(csv_path, db)
        put_status("CSV ingestado")
        time.sleep(2)

        group_trips(db)
        put_status("Viajes agrupados")
        time.sleep(2)

        average_weekly_trips_by_region(db, "Prague")
        put_status("Análisis completado")
        time.sleep(2)

        ingestion_status["status"] = "done"
        put_status("done")

    except Exception as e:
        ingestion_status["status"] = f"error: {str(e)}"
        put_status(ingestion_status["status"])

    finally:
        db.close()

def put_status(msg: str):
    ingestion_status["status"] = msg
    status_queue.put_nowait({"status": msg})  # esto envía el mensaje al WebSocket




@app.post("/ingest")
def start_ingestion(background_tasks: BackgroundTasks):
    if ingestion_status["status"] == "in_progress":
        return {"message": "Ingesta ya está en curso."}

    ingestion_status["status"] = "queued"
    background_tasks.add_task(run_ingestion_sync)

    return {"message": "Ingesta iniciada en segundo plano."}

@app.get("/status")
def get_status():
    # Endpoint REST para obtener estado actual 
    return ingestion_status

@app.get("/bonus-queries")
def run_bonus_queries():
    db = SessionLocal()
    try:
        query1 = text("""
            WITH region_counts AS (
                SELECT region, COUNT(*) AS total
                FROM trips
                GROUP BY region
                ORDER BY total DESC
                LIMIT 2
            ),
            latest_datasource AS (
                SELECT t.region, t.datasource, t.timestamp
                FROM trips t
                JOIN region_counts rc ON t.region = rc.region
            )
            SELECT region, datasource
            FROM (
                SELECT region, datasource, timestamp,
                       ROW_NUMBER() OVER (PARTITION BY region ORDER BY timestamp DESC) AS rn
                FROM latest_datasource
            ) sub
            WHERE rn = 1;
        """)
        result1 = db.execute(query1).fetchall()
        query1_data = [{"region": r[0], "datasource": r[1]} for r in result1]

        query2 = text("""
            SELECT DISTINCT region
            FROM trips
            WHERE datasource = 'cheap_mobile';
        """)
        result2 = db.execute(query2).fetchall()
        query2_data = [r[0] for r in result2]

        return JSONResponse(content={
            "query_1_latest_datasource_for_top_regions": query1_data,
            "query_2_regions_with_cheap_mobile": query2_data
        })

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

    finally:
        db.close()

@app.get("/weekly-average")
def get_weekly_average(
    region: str | None = Query(None),
    lat_min: float | None = Query(None),
    lat_max: float | None = Query(None),
    lon_min: float | None = Query(None),
    lon_max: float | None = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(
        func.date_trunc('week', Trip.timestamp).label('week_start'),
        func.count().label('trips_count')
    )

    if region:
        query = query.filter(Trip.region == region)

    if lat_min is not None and lat_max is not None:
        query = query.filter(Trip.origin_lat.between(lat_min, lat_max))

    if lon_min is not None and lon_max is not None:
        query = query.filter(Trip.origin_lon.between(lon_min, lon_max))

    query = query.group_by('week_start').order_by('week_start')
    results = query.all()

    if not results:
        return {"weekly_average": 0}

    total_trips = sum(r.trips_count for r in results)
    weeks_count = len(results)
    average = total_trips / weeks_count

    return {"weekly_average": average}

@app.get("/status_ws", response_class=HTMLResponse)
def serve_status_ws():
# Ruta ABSOLUTA al archivo HTML en la raíz del proyecto
    html_path = os.path.join(PROJECT_ROOT, "status_ws.html")
    #html_path = "C:/Users/jacqs/Desktop/TripIngestion/status_ws.html"
    
    if not os.path.exists(html_path):
        # Debug: mostrar dónde está buscando
        error_msg = f"Archivo no encontrado: {html_path}<br>"
        error_msg += f"Directorio actual: {os.getcwd()}<br>"
        error_msg += f"Contenido del directorio: {os.listdir(PROJECT_ROOT)}"
        return HTMLResponse(content=error_msg, status_code=404)
    
    return FileResponse(html_path)



