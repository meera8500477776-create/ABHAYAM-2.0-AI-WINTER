import sqlite3
import secrets
from contextlib import closing

class Booking:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS seats(id TEXT PRIMARY KEY, price INTEGER NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS tickets(seat TEXT UNIQUE REFERENCES seats(id), token TEXT UNIQUE NOT NULL, used INTEGER DEFAULT 0)")
            db.executemany("INSERT OR IGNORE INTO seats VALUES (?,?)",[(f"{row}{n}",999 if row in "AB" else 599 if row in "CD" else 299) for row in "ABCDEF" for n in range(1,9)])
    def seats(self):
        with closing(sqlite3.connect(self.path)) as db:
            return [{"seat":s,"price_inr":p,"booked":bool(t)} for s,p,t in db.execute("SELECT s.id,s.price,t.token FROM seats s LEFT JOIN tickets t ON s.id=t.seat ORDER BY s.id")]
    def book(self,seat):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT price FROM seats WHERE id=?",(seat,)).fetchone()
            if not row: raise ValueError("Unknown seat")
            token=secrets.token_urlsafe(32)
            try: db.execute("INSERT INTO tickets(seat,token) VALUES (?,?)",(seat,token))
            except sqlite3.IntegrityError: raise ValueError("Seat unavailable")
            return {"seat":seat,"price_inr":row[0],"token":token,"demo":True}
    def verify(self,token):
        with closing(sqlite3.connect(self.path)) as db:
            row=db.execute("SELECT seat,used FROM tickets WHERE token=?",(token,)).fetchone()
            return {"seat":row[0],"used":bool(row[1]),"demo":True} if row else None
    def redeem(self,token):
        with closing(sqlite3.connect(self.path)) as db, db:
            cursor=db.execute("UPDATE tickets SET used=1 WHERE token=? AND used=0",(token,))
            return cursor.rowcount==1

def make_qr(token,output):
    import qrcode
    qrcode.make(token).save(output)
