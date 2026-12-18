import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .database import Database
from .auth import auth_router, initialize_auth
from .booking import booking_router, initialize_booking
from .alerts import alerts_router, initialize_alerts
from .captions import captions_router
from .radar import radar_router
from .speech import speech_router
from .assistant import assistant_router
from .organiser import organiser_router

def create_app(db_path=None):
    db=Database(db_path or os.getenv("ABHAYAM_DB","abhayam.sqlite"))
    @asynccontextmanager
    async def lifespan(app):
        db.initialize()
        initialize_auth(db)
        initialize_booking(db)
        initialize_alerts(db)
        yield
    app=FastAPI(title="ABHAYAM 2.0 AI WINTER",version="0.1.0",lifespan=lifespan)
    router, current_user = auth_router(db)
    app.include_router(router)
    app.include_router(booking_router(db,current_user))
    app.include_router(alerts_router(db,current_user))
    app.include_router(captions_router(current_user))
    app.include_router(radar_router(current_user))
    app.include_router(speech_router(current_user))
    app.include_router(assistant_router(db,current_user))
    app.include_router(organiser_router(db,current_user))
    app.state.current_user = current_user
    @app.get("/health")
    def health(): return {"status":"ok","mode":"local"}
    @app.get("/ready")
    def ready():
        try: db.check()
        except Exception: raise HTTPException(503,"Database unavailable")
        return {"status":"ready"}
    @app.get("/api/events")
    def events(): return db.events()
    @app.get("/api/events/{event_id}")
    def event(event_id:str):
        result=db.event(event_id)
        if result is None: raise HTTPException(404,"Event not found")
        return result
    return app

app=create_app()
