from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import shutil
import os

from database import get_db
from models import Job
from schemas import JobCreate, JobRead, UploadResponse
from zip_handler import safe_extract
from stubs.ai_stub import analyze_project
from stubs.build_stub import build_apk

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
APK_DIR = os.getenv("APK_DIR", "apks")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(APK_DIR, exist_ok=True)


def run_pipeline(job_id: int):
    """Run the full fake pipeline: AI analysis -> Android build."""
    analyze_project(job_id)
    build_apk(job_id)


@router.post("/upload", response_model=UploadResponse)
async def upload_project(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only ZIP files are allowed")

    # Create job record
    job = JobCreate(original_filename=file.filename)
    db_job = Job(**job.model_dump())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    job_id = db_job.id
    job_upload_dir = os.path.join(UPLOAD_DIR, str(job_id))
    os.makedirs(job_upload_dir, exist_ok=True)

    # Save uploaded ZIP
    zip_path = os.path.join(job_upload_dir, file.filename)
    with open(zip_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Safe extraction (blocks zip-slip / path traversal)
    try:
        safe_extract(zip_path, job_upload_dir)
    except Exception as e:
        db_job.status = "failed"
        db_job.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=400, detail=str(e))

    # Trigger background pipeline (AI analysis -> Android build)
    background_tasks.add_task(run_pipeline, job_id)

    return UploadResponse(job_id=job_id, message="ZIP uploaded and extracted successfully. Pipeline started.")


@router.get("/jobs", response_model=list[JobRead])
def list_jobs(db: Session = Depends(get_db)):
    return db.query(Job).all()


@router.get("/jobs/{job_id}", response_model=JobRead)
def get_job_status(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/download/{job_id}")
def download_apk(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if not job.apk_path or not os.path.exists(job.apk_path):
        raise HTTPException(status_code=404, detail="APK not ready yet")
    return FileResponse(job.apk_path, filename=os.path.basename(job.apk_path))