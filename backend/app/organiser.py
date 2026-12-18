from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
class EventInput(BaseModel):
    title:str=Field(min_length=1,max_length=120)
    venue:str=Field(min_length=1,max_length=120)
    starts_at:datetime
def organiser_router(db,current):
    router=APIRouter(prefix="/api/organiser")
    def guard(user):
        if user["role"]!="organiser": raise HTTPException(403,"Organiser only")
    @router.get("/events/{event_id}/stats")
    def stats(event_id:str,user=Depends(current)):
        guard(user)
        if not db.event(event_id): raise HTTPException(404,"Event not found")
        with db.connection() as c:
            capacity=c.execute("SELECT COUNT(*) FROM seats WHERE event_id=?",(event_id,)).fetchone()[0]
            booked,joined=c.execute("SELECT COUNT(*),COALESCE(SUM(joined),0) FROM bookings WHERE event_id=?",(event_id,)).fetchone()
            return {"capacity":capacity,"booked":booked,"joined":joined,"available":capacity-booked}
    @router.post("/events")
    def create(data:EventInput,user=Depends(current)):
        guard(user)
        if data.starts_at.utcoffset() is None: raise HTTPException(422,"Timezone required")
        event_id=uuid.uuid4().hex[:12]
        with db.connection() as c:
            c.execute("INSERT INTO events(id,title,venue,starts_at,demo) VALUES (?,?,?,?,1)",(event_id,data.title,data.venue,data.starts_at.isoformat()))
            c.executemany("INSERT INTO seats VALUES (?,?,?)",[(event_id,f"{r}{n}",999 if r in "AB" else 599 if r in "CD" else 299) for r in "ABCDEF" for n in range(1,9)])
        return {"id":event_id}
    return router
