from src.job_store import update_job
from src.worker import celery_app


@celery_app.task(bind=True, max_retries=1)
def run_research_task(self, job_id: str, topic: str) -> None:
    from src.graph.workflow import run_research

    update_job(job_id, status="running")
    try:
        result = run_research(topic)
        update_job(
            job_id,
            status="complete",
            result={
                "topic": result.get("topic", topic),
                "subtasks": result.get("subtasks", []),
                "report": result.get("report", ""),
                "sources": result.get("sources", []),
                "errors": result.get("errors", []),
            },
        )
    except Exception as exc:
        update_job(job_id, status="failed", error=str(exc))
        raise self.retry(exc=exc, countdown=5)
