import json
from datetime import timedelta

import redis as redis_lib

from src.config import get_settings

_client: redis_lib.Redis | None = None
_JOB_TTL = int(timedelta(hours=24).total_seconds())


def _get_client() -> redis_lib.Redis:
    global _client
    if _client is None:
        _client = redis_lib.from_url(get_settings().redis_url, decode_responses=True)
    return _client


def create_job(job_id: str, topic: str) -> None:
    data = {"status": "queued", "topic": topic, "result": None, "error": None}
    _get_client().setex(f"job:{job_id}", _JOB_TTL, json.dumps(data))


def update_job(job_id: str, **fields) -> None:
    client = _get_client()
    key = f"job:{job_id}"
    raw = client.get(key)
    if raw:
        data = json.loads(raw)
        data.update(fields)
        client.setex(key, _JOB_TTL, json.dumps(data))


def get_job(job_id: str) -> dict | None:
    raw = _get_client().get(f"job:{job_id}")
    return json.loads(raw) if raw else None


def list_jobs() -> list[dict]:
    client = _get_client()
    return [
        {"job_id": key.removeprefix("job:"), "status": json.loads(client.get(key)).get("status")}
        for key in client.scan_iter("job:*")
        if client.get(key)
    ]
