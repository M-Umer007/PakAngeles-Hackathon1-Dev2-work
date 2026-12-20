from sqlalchemy.orm import Session
from models import Job
from schemas import JobCreate, JobUpdate


def create_job(db: Session, job: JobCreate):
    db_job = Job(**job.model_dump())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job


def get_job(db: Session, job_id: int):
    return db.query(Job).filter(Job.id == job_id).first()


def get_jobs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Job).offset(skip).limit(limit).all()


def update_job(db: Session, job_id: int, job_update):
    db_job = get_job(db, job_id)
    if not db_job:
        return None
    if hasattr(job_update, "model_dump"):
        update_data = job_update.model_dump(exclude_unset=True)
    else:
        update_data = dict(job_update)
    for key, value in update_data.items():
        setattr(db_job, key, value)
    db.commit()
    db.refresh(db_job)
    return db_job