import asyncio
import logging
import uuid
from datetime import datetime, timezone
from enum import Enum

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from pydantic import BaseModel, EmailStr, HttpUrl
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("notifier")

# ---------- Rate limiting (per client IP) ----------
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Notification Microservice", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ---------- In-memory job store (swap for Redis/DB in real production) ----------
class JobStatus(str, Enum):
    queued = "queued"
    running = "running"
    done = "done"
    failed = "failed"

jobs: dict[str, dict] = {}


def _update(job_id: str, **fields):
    jobs[job_id].update(fields, updated_at=datetime.now(timezone.utc).isoformat())


# ---------- Schemas ----------
class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str


class WebhookRequest(BaseModel):
    url: HttpUrl
    payload: dict = {}


class JobResponse(BaseModel):
    job_id: str
    status: JobStatus


# ---------- Background tasks ----------
async def send_email_task(job_id: str, req: EmailRequest):
    _update(job_id, status=JobStatus.running)
    try:
        # Simulated SMTP call. Replace with aiosmtplib / an email API in production.
        await asyncio.sleep(3)
        log.info("Email sent to=%s subject=%s", req.to, req.subject)
        _update(job_id, status=JobStatus.done)
    except Exception as exc:
        log.exception("Email job failed")
        _update(job_id, status=JobStatus.failed, error=str(exc))


async def dispatch_webhook_task(job_id: str, req: WebhookRequest, retries: int = 3):
    _update(job_id, status=JobStatus.running)
    async with httpx.AsyncClient(timeout=10) as client:
        for attempt in range(1, retries + 1):
            try:
                r = await client.post(str(req.url), json=req.payload)
                r.raise_for_status()
                log.info("Webhook delivered url=%s status=%s", req.url, r.status_code)
                _update(job_id, status=JobStatus.done, attempts=attempt)
                return
            except Exception as exc:
                log.warning("Webhook attempt %d/%d failed: %s", attempt, retries, exc)
                _update(job_id, attempts=attempt, error=str(exc))
                await asyncio.sleep(2 ** attempt)  # exponential backoff
    _update(job_id, status=JobStatus.failed)


def _new_job(kind: str) -> str:
    job_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc).isoformat()
    jobs[job_id] = {"id": job_id, "type": kind, "status": JobStatus.queued,
                    "created_at": now, "updated_at": now}
    return job_id


# ---------- Routes ----------
@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/notify/email", response_model=JobResponse, status_code=202)
@limiter.limit("5/minute")
async def notify_email(request: Request, body: EmailRequest, background_tasks: BackgroundTasks):
    job_id = _new_job("email")
    background_tasks.add_task(send_email_task, job_id, body)
    return JobResponse(job_id=job_id, status=JobStatus.queued)


@app.post("/notify/webhook", response_model=JobResponse, status_code=202)
@limiter.limit("5/minute")
async def notify_webhook(request: Request, body: WebhookRequest, background_tasks: BackgroundTasks):
    job_id = _new_job("webhook")
    background_tasks.add_task(dispatch_webhook_task, job_id, body)
    return JobResponse(job_id=job_id, status=JobStatus.queued)


@app.get("/jobs/{job_id}")
@limiter.limit("30/minute")
async def get_job(request: Request, job_id: str):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
