import time
import os
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import update_job

APK_DIR = os.getenv("APK_DIR", "apks")


def build_apk(job_id: int):
    """Placeholder for Developer 4 Android build worker."""
    db = SessionLocal()
    try:
        update_job(db, job_id, {"status": "building"})
        time.sleep(3)  # Simulate Gradle build time

        os.makedirs(APK_DIR, exist_ok=True)
        dummy_apk = os.path.join(APK_DIR, f"job_{job_id}.apk")
        with open(dummy_apk, "wb") as f:
            f.write(b"DUMMY_APK_PLACEHOLDER")

        update_job(
            db,
            job_id,
            {"status": "completed", "apk_path": dummy_apk},
        )
        print(f"[Build Stub] Job {job_id}: APK created at {dummy_apk}")
    finally:
        db.close()