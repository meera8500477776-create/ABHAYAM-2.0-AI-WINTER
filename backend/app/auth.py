import hashlib
import secrets
import time
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

hasher=PasswordHasher()
bearer=HTTPBearer(auto_error=False)
class Credentials(BaseModel):
    username:str=Field(min_length=3,max_length=64,pattern=r"^[a-zA-Z0-9_.-]+$")
    password:str=Field(min_length=12,max_length=128)

def digest(token): return hashlib.sha256(token.encode()).hexdigest()

def initialize_auth(db):
    with db.connection() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL CHECK(role IN ('attendee','organiser')));
        CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),expires INTEGER NOT NULL);
        """)

def create_user(db,credentials,role="attendee"):
    import sqlite3
    password_hash=hasher.hash(credentials.password)
    with db.connection() as c:
        try:
            cur=c.execute("INSERT INTO users(username,password_hash,role) VALUES (?,?,?)",(credentials.username.lower(),password_hash,role))
        except sqlite3.IntegrityError: raise HTTPException(409,"Username unavailable")
        return {"id":cur.lastrowid,"username":credentials.username.lower(),"role":role}

def auth_router(db):
    router=APIRouter(prefix="/api/auth")
    def current(credentials:HTTPAuthorizationCredentials=Depends(bearer)):
        if credentials is None: raise HTTPException(401,"Authentication required")
        with db.connection() as c:
            row=c.execute("SELECT u.id,u.username,u.role FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires>?",(digest(credentials.credentials),int(time.time()))).fetchone()
        if row is None: raise HTTPException(401,"Invalid or expired session")
        return dict(row)
    @router.post("/register",status_code=201)
    def register(data:Credentials): return create_user(db,data)
    @router.post("/login")
    def login(data:Credentials):
        with db.connection() as c:
            row=c.execute("SELECT * FROM users WHERE username=?",(data.username.lower(),)).fetchone()
            try: valid=row is not None and hasher.verify(row["password_hash"],data.password)
            except (VerifyMismatchError,VerificationError): valid=False
            if not valid: raise HTTPException(401,"Invalid credentials")
            token=secrets.token_urlsafe(32)
            c.execute("DELETE FROM sessions WHERE expires<=?",(int(time.time()),))
            c.execute("INSERT INTO sessions VALUES (?,?,?)",(digest(token),row["id"],int(time.time())+3600))
        return {"access_token":token,"token_type":"bearer","expires_in":3600}
    @router.get("/me")
    def me(user=Depends(current)): return user
    @router.post("/logout")
    def logout(credentials:HTTPAuthorizationCredentials=Depends(bearer),user=Depends(current)):
        with db.connection() as c: c.execute("DELETE FROM sessions WHERE token_hash=?",(digest(credentials.credentials),))
        return {"logged_out":True}
    return router,current
