import os
import secrets
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Header
from pydantic import BaseModel, Field
from store import Store
app=FastAPI(title="Abhayam safety demo")
store=Store(os.getenv("ABHAYAM_ALERT_DB","alerts.sqlite"))
clients=set()
lock=asyncio.Lock()
class Alert(BaseModel):
    message:str=Field(min_length=1,max_length=500)
class Ack(BaseModel):
    attendee:str=Field(min_length=1,max_length=80)
@app.get("/alerts")
def history(): return store.list()
@app.post("/alerts")
async def publish(alert:Alert,x_demo_token:str=Header(default="")):
    token=os.getenv("ABHAYAM_ORGANISER_TOKEN")
    if not token or not secrets.compare_digest(token,x_demo_token): raise HTTPException(403,"Organiser token required")
    async with lock:
        try: item=store.create(alert.message)
        except ValueError as e: raise HTTPException(422,str(e))
        for ws in list(clients):
            try: await asyncio.wait_for(ws.send_json(item),timeout=2)
            except Exception: clients.discard(ws)
    return item
@app.post("/alerts/{id}/ack")
def acknowledge(id:int,ack:Ack):
    try: store.ack(id,ack.attendee)
    except KeyError: raise HTTPException(404,"Unknown alert")
    return {"acknowledged":True,"demo":True}
@app.websocket("/ws")
async def connect(ws:WebSocket):
    await ws.accept()
    async with lock:
        await ws.send_json({"history":store.list()})
        clients.add(ws)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect: pass
    finally: clients.discard(ws)
