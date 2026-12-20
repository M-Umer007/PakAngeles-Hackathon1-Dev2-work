import time
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import update_job


def analyze_project(job_id: int):
    """Placeholder for Developer 3 AI analysis engine."""
    db = SessionLocal()
    try:
        update_job(db, job_id, {"status": "analyzing"})
        time.sleep(2)  # Simulate AI analysis time
        update_job(db, job_id, {"status": "analyzed"})
        print(f"[AI Stub] Job {job_id}: analysis complete")
    finally:
        db.close()