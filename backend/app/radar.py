import io
import csv
import threading
from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.concurrency import run_in_threadpool
_lock=threading.Lock()
_model=None
_labels=None
def detect(data):
    global _model,_labels
    import av
    import numpy as np
    import tensorflow as tf
    import tensorflow_hub as hub
    with _lock:
        if _model is None:
            _model=hub.load("https://tfhub.dev/google/yamnet/1")
            with tf.io.gfile.GFile(_model.class_map_path().numpy().decode()) as f:
                _labels=[row["display_name"] for row in csv.DictReader(f)]
        resampler=av.AudioResampler(format="fltp",layout="mono",rate=16000)
        parts=[]
        with av.open(io.BytesIO(data)) as container:
            for frame in container.decode(audio=0):
                parts.extend(x.to_ndarray().reshape(-1) for x in resampler.resample(frame))
                if sum(len(x) for x in parts)>160000: raise ValueError("Audio too long")
            parts.extend(x.to_ndarray().reshape(-1) for x in resampler.resample(None))
        if not parts: raise ValueError("No audio")
        waveform=np.concatenate(parts).astype(np.float32)
        scores,_,_=_model(waveform)
        mean=np.asarray(scores).mean(axis=0)
        index=int(mean.argmax());confidence=float(mean[index])
        return {"label":_labels[index] if confidence>=.3 else "Uncertain","confidence":confidence,"level":float(np.sqrt(np.mean(waveform**2)))}
def radar_router(current):
    router=APIRouter(prefix="/api/sound")
    @router.post("/detect")
    async def sound(request:Request,user=Depends(current)):
        data=bytearray()
        async for chunk in request.stream():
            data.extend(chunk)
            if len(data)>2000000: raise HTTPException(413,"Audio too large")
        if not data: raise HTTPException(422,"Empty audio")
        try: return await run_in_threadpool(detect,bytes(data))
        except Exception: raise HTTPException(503,"Local sound model unavailable or invalid audio")
    return router
