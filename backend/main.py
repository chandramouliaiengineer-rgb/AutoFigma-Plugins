from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import json
import zipfile
import tempfile
from dotenv import load_dotenv
from agents.iris import run_iris
from agents.archie import run_archie
from agents.cody import run_cody
from agents.bruno import run_bruno
from agents.tessa import run_tessa_playwright
from agents.reviewers import run_reviewers
from agents.penny import run_penny
from agents.parker import run_parker
from database import SessionLocal, Job

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class IdeaRequest(BaseModel):
    idea: str


@app.get("/")
def root():
    key = os.getenv("OPENROUTER_API_KEY")
    return {"status": "running", "key_loaded": bool(key)}


@app.post("/analyze")
def analyze(req: IdeaRequest):
    db = SessionLocal()

    job = Job(idea=req.idea, status="analyzing")
    db.add(job)
    db.commit()
    db.refresh(job)
    job_id = job.id

    prd = run_iris(req.idea)
    spec = run_archie(prd)
    code = run_cody(prd, spec)
    build = run_bruno(job_id, code)
    ui_test = run_tessa_playwright(job_id)
    review = run_reviewers(code)
    pdr = run_penny(prd, review)
    listing = run_parker(prd, review, pdr)

    job.prd = json.dumps(prd)
    job.spec = json.dumps(spec)
    job.code = json.dumps(code)
    job.status = "complete"
    db.commit()
    db.close()

    return {
        "job_id": job_id,
        "prd": prd,
        "spec": spec,
        "code": code,
        "build": build,
        "ui_test": ui_test,
        "review": review,
        "pdr": pdr,
        "listing": listing
    }


@app.get("/job/{job_id}")
def get_job(job_id: str):
    db = SessionLocal()
    job = db.query(Job).filter(Job.id == job_id).first()
    db.close()
    if not job:
        return {"error": "job not found"}
    return {
        "job_id": job.id,
        "status": job.status,
        "prd": json.loads(job.prd) if job.prd else None,
        "spec": json.loads(job.spec) if job.spec else None
        ,"code": json.loads(job.code) if job.code else None
    }


@app.get("/download/{job_id}")
def download(job_id: str):
    build_dir = f"/builds/{job_id}"

    if not os.path.exists(build_dir):
        return {"error": "build not found"}

    zip_path = f"/builds/{job_id}.zip"

    with zipfile.ZipFile(zip_path, "w") as zf:
        for fname in ["code.js", "ui.html", "manifest.json"]:
            fpath = f"{build_dir}/{fname}"
            if os.path.exists(fpath):
                zf.write(fpath, fname)

    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename="plugin.zip"
    )