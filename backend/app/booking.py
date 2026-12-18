import secrets
import io
import base64
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

def initialize_booking(db):
    with db.connection() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,event_id TEXT NOT NULL,seat_id TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id),price_inr INTEGER NOT NULL,token TEXT UNIQUE NOT NULL,joined INTEGER NOT NULL DEFAULT 0,UNIQUE(event_id,seat_id),FOREIGN KEY(event_id,seat_id) REFERENCES seats(event_id,seat_id));
        """)

class SeatRequest(BaseModel):
    seat_id:str=Field(min_length=1,max_length=16)
class TicketRequest(BaseModel):
    token:str=Field(min_length=20,max_length=128)

def booking_router(db,current):
    router=APIRouter(prefix="/api")
    @router.get("/events/{event_id}/seats")
    def seats(event_id:str):
        if not db.event(event_id): raise HTTPException(404,"Event not found")
        with db.connection() as c:
            return [dict(x) for x in c.execute("SELECT s.seat_id,s.price_inr,CASE WHEN b.id IS NULL THEN 0 ELSE 1 END AS booked FROM seats s LEFT JOIN bookings b ON b.event_id=s.event_id AND b.seat_id=s.seat_id WHERE s.event_id=? ORDER BY s.seat_id",(event_id,))]
    @router.post("/events/{event_id}/bookings",status_code=201)
    def book(event_id:str,data:SeatRequest,user=Depends(current)):
        import qrcode
        import sqlite3
        if user["role"]!="attendee": raise HTTPException(403,"Attendee account required")
        token=secrets.token_urlsafe(32)
        buf=io.BytesIO();qrcode.make(token).save(buf,format="PNG")
        with db.connection() as c:
            c.execute("BEGIN IMMEDIATE")
            seat=c.execute("SELECT price_inr FROM seats WHERE event_id=? AND seat_id=?",(event_id,data.seat_id)).fetchone()
            if seat is None: raise HTTPException(404,"Seat not found")
            try: cur=c.execute("INSERT INTO bookings(event_id,seat_id,user_id,price_inr,token) VALUES (?,?,?,?,?)",(event_id,data.seat_id,user["id"],seat[0],token))
            except sqlite3.IntegrityError: raise HTTPException(409,"Seat unavailable")
            return {"id":cur.lastrowid,"event_id":event_id,"seat_id":data.seat_id,"price_inr":seat[0],"token":token,"qr_png_base64":base64.b64encode(buf.getvalue()).decode(),"demo":True}
    @router.get("/bookings")
    def mine(user=Depends(current)):
        with db.connection() as c:
            return [dict(x) for x in c.execute("SELECT id,event_id,seat_id,price_inr,token,joined FROM bookings WHERE user_id=?",(user["id"],))]
    @router.post("/events/{event_id}/join")
    def join(event_id:str,data:TicketRequest,user=Depends(current)):
        with db.connection() as c:
            cur=c.execute("UPDATE bookings SET joined=1 WHERE event_id=? AND token=? AND user_id=? AND joined=0",(event_id,data.token,user["id"]))
            if cur.rowcount!=1: raise HTTPException(409,"Invalid or already used ticket")
        return {"joined":True,"event_id":event_id}
    return router
