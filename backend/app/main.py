import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .database import Database

def create_app(db_path=None):
    db=Database(db_path or os.getenv("ABHAYAM_DB","abhayam.sqlite"))
    @asynccontextmanager
    async def lifespan(app):
        db.initialize()
        yield
    app=FastAPI(title="ABHAYAM 2.0 AI WINTER",version="0.1.0",lifespan=lifespan)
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
