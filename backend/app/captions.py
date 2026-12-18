import io
import threading
from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.concurrency import run_in_threadpool

_lock=threading.Lock()
_model=None
def transcribe_audio(data,language):
    global _model
    with _lock:
        if _model is None:
            from faster_whisper import WhisperModel
            _model=WhisperModel("base",device="cpu",compute_type="int8")
        segments,_=_model.transcribe(io.BytesIO(data),language=language,vad_filter=True)
        return [{"start":s.start,"end":s.end,"text":s.text.strip()} for s in segments if s.text.strip()]

def captions_router(current):
    router=APIRouter(prefix="/api/captions")
    @router.post("/transcribe")
    async def transcribe(request:Request,language:str="en",user=Depends(current)):
        if language not in ("en","te","hi"): raise HTTPException(422,"Unsupported language")
        if request.headers.get("content-type","").split(";")[0] not in ("audio/webm","audio/ogg","audio/mp4","audio/wav"): raise HTTPException(415,"Unsupported audio")
        data=bytearray()
        async for chunk in request.stream():
            data.extend(chunk)
            if len(data)>2_000_000: raise HTTPException(413,"Audio too large")
        if not data: raise HTTPException(422,"Empty audio")
        try: return {"segments":await run_in_threadpool(transcribe_audio,bytes(data),language)}
        except ImportError: raise HTTPException(503,"Install local AI requirements")
        except Exception: raise HTTPException(503,"Local transcription unavailable")
    return router
