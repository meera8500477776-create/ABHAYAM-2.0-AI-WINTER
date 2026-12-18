import asyncio
import time
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from .auth import digest

def initialize_alerts(db):
    with db.connection() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY,event_id TEXT NOT NULL REFERENCES events(id),message TEXT NOT NULL,kind TEXT NOT NULL,created_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS alert_acknowledgements(alert_id INTEGER REFERENCES alerts(id),user_id INTEGER REFERENCES users(id),PRIMARY KEY(alert_id,user_id));
        """)

class Notice(BaseModel):
    message:str=Field(min_length=1,max_length=500)
    kind:str=Field(default="announcement",pattern="^(announcement|safety)$")

def alerts_router(db,current):
    router=APIRouter()
    clients={}
    lock=asyncio.Lock()
    def allowed(event,user):
        if not db.event(event): raise HTTPException(404,"Event not found")
        if user["role"]=="organiser": return
        with db.connection() as c:
            if not c.execute("SELECT 1 FROM bookings WHERE event_id=? AND user_id=? AND joined=1",(event,user["id"])).fetchone(): raise HTTPException(403,"Join event first")
    def history(event):
        with db.connection() as c:
            return [dict(x) for x in c.execute("SELECT * FROM alerts WHERE event_id=? ORDER BY id",(event,))]
    @router.get("/api/events/{event}/alerts")
    def get_alerts(event:str,user=Depends(current)):
        allowed(event,user);return history(event)
    @router.post("/api/events/{event}/alerts",status_code=201)
    async def publish(event:str,data:Notice,user=Depends(current)):
        if user["role"]!="organiser": raise HTTPException(403,"Organiser required")
        allowed(event,user)
        if not data.message.strip(): raise HTTPException(422,"Blank message")
        async with lock:
            now=int(time.time())
            with db.connection() as c:
                cur=c.execute("INSERT INTO alerts(event_id,message,kind,created_at) VALUES (?,?,?,?)",(event,data.message.strip(),data.kind,now))
                item={"id":cur.lastrowid,"event_id":event,"message":data.message.strip(),"kind":data.kind,"created_at":now}
            for ws,token in list(clients.get(event,{}).items()):
                try:
                    with db.connection() as c:
                        valid=c.execute("SELECT 1 FROM sessions WHERE token_hash=? AND expires>?",(token,int(time.time()))).fetchone()
                    if not valid:
                        await asyncio.wait_for(ws.close(code=4401),2);clients[event].pop(ws,None);continue
                    await asyncio.wait_for(ws.send_json({"type":"alert","data":item}),2)
                except Exception: clients[event].pop(ws,None)
        return item
    @router.post("/api/events/{event}/alerts/{alert_id}/ack")
    def ack(event:str,alert_id:int,user=Depends(current)):
        allowed(event,user)
        if user["role"]!="attendee": raise HTTPException(403,"Attendee required")
        with db.connection() as c:
            if not c.execute("SELECT 1 FROM alerts WHERE id=? AND event_id=?",(alert_id,event)).fetchone(): raise HTTPException(404,"Alert not found")
            c.execute("INSERT OR IGNORE INTO alert_acknowledgements VALUES (?,?)",(alert_id,user["id"]))
        return {"acknowledged":True}
    @router.get("/api/events/{event}/alerts/{alert_id}/acknowledgements")
    def counts(event:str,alert_id:int,user=Depends(current)):
        if user["role"]!="organiser": raise HTTPException(403,"Organiser required")
        with db.connection() as c:
            if not c.execute("SELECT 1 FROM alerts WHERE id=? AND event_id=?",(alert_id,event)).fetchone(): raise HTTPException(404,"Alert not found")
            return {"count":c.execute("SELECT COUNT(*) FROM alert_acknowledgements WHERE alert_id=?",(alert_id,)).fetchone()[0]}
    @router.websocket("/ws/events/{event}")
    async def socket(ws:WebSocket,event:str):
        await ws.accept()
        try:
            token=await asyncio.wait_for(ws.receive_text(),5)
            if len(token)>128: await ws.close(code=4401);return
            hashed=digest(token)
            with db.connection() as c:
                row=c.execute("SELECT u.id,u.role FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires>?",(hashed,int(time.time()))).fetchone()
            if row is None: await ws.close(code=4401);return
            try: allowed(event,dict(row))
            except HTTPException: await ws.close(code=4403);return
            async with lock:
                await ws.send_json({"type":"history","data":history(event)})
                clients.setdefault(event,{})[ws]=hashed
            while True: await ws.receive_text()
        except (WebSocketDisconnect,asyncio.TimeoutError): pass
        finally: clients.get(event,{}).pop(ws,None)
    return router
