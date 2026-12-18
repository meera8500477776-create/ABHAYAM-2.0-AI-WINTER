import sqlite3
from contextlib import contextmanager

class Database:
    def __init__(self,path): self.path=path
    @contextmanager
    def connection(self):
        db=sqlite3.connect(self.path,timeout=10)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db: yield db
        finally: db.close()
    def initialize(self):
        with self.connection() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,title TEXT NOT NULL,venue TEXT NOT NULL,starts_at TEXT NOT NULL,demo INTEGER NOT NULL DEFAULT 1);
            CREATE TABLE IF NOT EXISTS seats(event_id TEXT REFERENCES events(id),seat_id TEXT,price_inr INTEGER NOT NULL CHECK(price_inr>=0),PRIMARY KEY(event_id,seat_id));
            """)
            db.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?)",("aurora","Aurora Winter Music Festival","Demo Winter Arena","2026-12-20T18:00:00+05:30",1))
            db.executemany("INSERT OR IGNORE INTO seats VALUES (?,?,?)",[("aurora",f"{r}{n}",999 if r in "AB" else 599 if r in "CD" else 299) for r in "ABCDEF" for n in range(1,9)])
    def check(self):
        with self.connection() as db: db.execute("SELECT 1 FROM events LIMIT 1").fetchall()
    def events(self):
        with self.connection() as db: return [dict(row) for row in db.execute("SELECT * FROM events ORDER BY starts_at")]
    def event(self,event_id):
        with self.connection() as db:
            row=db.execute("SELECT * FROM events WHERE id=?",(event_id,)).fetchone()
            return dict(row) if row else None
