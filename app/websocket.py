"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
from fastapi import FastAPI, WebSocket

app = FastAPI()

@app.websocket("/ws/status")
async def websocket_status(websocket: WebSocket):
    await websocket.accept()
    await websocket.send_text("Conexión WebSocket establecida")
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Recibido: {data}")
