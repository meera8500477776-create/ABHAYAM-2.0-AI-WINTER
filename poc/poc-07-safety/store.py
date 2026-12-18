import sqlite3
from contextlib import closing

class Store:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, message TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS acknowledgements(alert_id INTEGER, attendee TEXT, PRIMARY KEY(alert_id,attendee))")
    def create(self,message):
        message=message.strip()
        if not 1<=len(message)<=500: raise ValueError("Invalid message")
        with closing(sqlite3.connect(self.path)) as db, db:
            cursor=db.execute("INSERT INTO alerts(message) VALUES (?)",(message,))
            return {"id":cursor.lastrowid,"message":message,"demo":True}
    def list(self):
        with closing(sqlite3.connect(self.path)) as db:
            return [{"id":i,"message":m,"demo":True} for i,m in db.execute("SELECT id,message FROM alerts ORDER BY id")]
    def ack(self,id,attendee):
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute("SELECT 1 FROM alerts WHERE id=?",(id,)).fetchone(): raise KeyError(id)
            db.execute("INSERT OR IGNORE INTO acknowledgements VALUES (?,?)",(id,attendee))
