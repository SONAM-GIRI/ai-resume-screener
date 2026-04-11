from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi import File, UploadFile
from pydantic import BaseModel
import json
import base64


from app.env import ResumeScreeningEnv
from app.models import Observation, Action, StepResult

app = FastAPI(
    title="AI Resume Screening — OpenEnv",
    version="1.0",
    description="Real-world hiring pipeline simulation. OpenEnv-compliant.",
)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

env      = ResumeScreeningEnv()
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ── Request body ──────────────────────────────────────────────────────────────
class ResetRequest(BaseModel):
    task_id: str = "easy"   # default → POST /reset {} still returns 200


# ── Frontend ──────────────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(os.path.join(ROOT_DIR, "index.html"))

@app.get("/app.js", include_in_schema=False)
def serve_js():
    return FileResponse(os.path.join(ROOT_DIR, "app.js"))

@app.get("/style.css", include_in_schema=False)
def serve_css():
    return FileResponse(os.path.join(ROOT_DIR, "style.css"))


# ── OpenEnv API ───────────────────────────────────────────────────────────────
@app.get("/info")
def info():
    """Environment metadata."""
    return {
        "name": "resume_screening_env",
        "version": "1.0",
        "tasks": ["easy", "medium", "hard"],
        "observation_space": "Observation",
        "action_space": "Action",
    }

@app.post("/reset", response_model=Observation)
def reset(req: ResetRequest = ResetRequest()):
    """Start a new episode. Returns initial observation."""
    try:
        return env.reset(req.task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/step", response_model=StepResult)
def step(action: Action):
    """Submit action. Returns reward, done, info."""
    try:
        return env.step(action)
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/state", response_model=Observation)
def state():
    """Return current observation without advancing episode."""
    s = env.state()
    if s is None:
        raise HTTPException(status_code=404, detail="No active episode. Call /reset first.")
    return s


@app.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    \"\"\"Multimodal: PDF resume -> structured candidate via vision LLM.\"\"\"

    # Mock LLM extraction for now (replace with real client)
    contents = await file.read()
    # In production: base64 encode + send to llava/gpt-4v
    mock_candidate = {
        "id": "C_NEW",
        "name": "John Doe (extracted)",
        "years_experience": 5,
        "skills": ["Python", "SQL"],
        "education_level": "Masters",
        "gender": "Male"
    }
    return mock_candidate


def main():
    """Server entrypoint for pyproject scripts."""
    import uvicorn
    uvicorn.run("server.app:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()

