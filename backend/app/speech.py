import io
import os
import wave
import threading
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
_lock=threading.Lock()
_voice=None
class Speech(BaseModel):
    text:str=Field(min_length=1,max_length=500)
def synthesize(text):
    global _voice
    from piper import PiperVoice
    with _lock:
        if _voice is None:
            path=os.environ.get("ABHAYAM_PIPER_MODEL")
            if not path: raise RuntimeError("Configure local voice model")
            _voice=PiperVoice.load(path)
        buf=io.BytesIO()
        with wave.open(buf,"wb") as output: _voice.synthesize_wav(text,output)
        return buf.getvalue()
def speech_router(current):
    router=APIRouter(prefix="/api/communication")
    @router.post("/speak")
    async def speak(data:Speech,user=Depends(current)):
        if not data.text.strip(): raise HTTPException(422,"Blank text")
        try: audio=await run_in_threadpool(synthesize,data.text.strip())
        except Exception: raise HTTPException(503,"Local Piper voice unavailable")
        return Response(audio,media_type="audio/wav",headers={"Cache-Control":"no-store"})
    return router
