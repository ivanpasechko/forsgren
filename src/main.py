import asyncio
import json
import logging
import os
import time
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query, Request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

app = FastAPI(title="Forsgren reliability lab")
REQUESTS = Counter("forsgren_requests_total", "Business requests", ["status"])
LATENCY = Histogram("forsgren_request_duration_seconds", "Business latency",
                    buckets=(.005,.01,.025,.05,.1,.25,.5,1,2.5,5))
logger = logging.getLogger("forsgren")
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler(os.getenv("LOG_FILE", "/tmp/forsgren.jsonl"), encoding="utf-8")
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)

@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.monotonic()
    request_id = str(uuid.uuid4())
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        if request.url.path == "/api/work":
            elapsed = time.monotonic() - start
            REQUESTS.labels(str(status)).inc()
            LATENCY.observe(elapsed)
            logger.info(json.dumps({"@timestamp": datetime.now(timezone.utc).isoformat(),
                "request_id": request_id, "status": status, "duration_ms": round(elapsed*1000, 2),
                "path": "/api/work", "level": "ERROR" if status >= 500 else "INFO"}))

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/work")
async def work(delay_ms: int = Query(0, ge=0, le=2000), fail: bool = False):
    if (delay_ms or fail) and os.getenv("DEMO_MODE", "false").lower() != "true":
        raise HTTPException(403, "Fault injection disabled")
    await asyncio.sleep(delay_ms / 1000)
    if fail:
        raise HTTPException(503, "Simulated failure")
    return {"status": "ok"}

@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
