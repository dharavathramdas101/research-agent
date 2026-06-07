import uuid

from fastapi import FastAPI, HTTPException, Request, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from src.config import ConfigError, get_settings
from src.costs import read_costs
from src.job_store import create_job, get_job, list_jobs
from src.tasks import run_research_task

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="AI Research Agent API", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)


def _verify_key(api_key: str = Security(_api_key_header)) -> str:
    if api_key != get_settings().api_key:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key


class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=300)


@app.get("/health")
def health() -> dict:
    try:
        get_settings()
    except ConfigError as exc:
        return {"status": "error", "detail": str(exc)}
    return {"status": "ok"}


@app.post("/research", status_code=202)
@limiter.limit("10/minute")
async def start_research(
    request: Request,
    body: ResearchRequest,
    _key: str = Security(_verify_key),
) -> dict:
    job_id = str(uuid.uuid4())
    create_job(job_id, body.topic.strip())
    run_research_task.delay(job_id, body.topic.strip())
    return {"job_id": job_id, "status": "queued"}


@app.get("/research/{job_id}")
async def get_job_status(
    job_id: str, _key: str = Security(_verify_key)
) -> dict:
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"job_id": job_id, **job}


@app.get("/jobs")
async def get_jobs(_key: str = Security(_verify_key)) -> dict:
    return {"jobs": list_jobs()}


@app.get("/costs")
def get_costs(_key: str = Security(_verify_key)) -> dict:
    entries = read_costs()
    total_cost = sum(e.get("cost_usd", 0) for e in entries)
    total_tokens = sum(e.get("total_tokens", 0) for e in entries)
    return {
        "total_runs": len(entries),
        "total_tokens": total_tokens,
        "total_cost_usd": round(total_cost, 6),
        "runs": entries,
    }
