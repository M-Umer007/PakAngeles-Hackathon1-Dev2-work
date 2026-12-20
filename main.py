from fastapi import FastAPI
from routers import jobs
from database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Developer 2 Backend - React to APK Converter")


@app.get("/")
def root():
    return {
        "message": "Developer 2 Backend is running",
        "docs": "/docs",
        "endpoints": {
            "upload": "POST /upload",
            "job_status": "GET /jobs/{job_id}",
            "list_jobs": "GET /jobs",
            "download_apk": "GET /download/{job_id}",
        },
    }


app.include_router(jobs.router)