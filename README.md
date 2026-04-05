<div align="center">

# 🧠 AI Resume Screener

### *Intelligent Hiring Pipeline — OpenEnv Compliant*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![OpenEnv](https://img.shields.io/badge/OpenEnv-Compliant-6c63ff?style=for-the-badge)](https://huggingface.co/openenv)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Spaces-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)](https://huggingface.co/spaces)
[![License](https://img.shields.io/badge/License-MIT-00d4aa?style=for-the-badge)](LICENSE)

<br/>

> A real-world hiring pipeline simulation where an LLM agent screens resumes,
> evaluates candidates across multiple dimensions, and is graded on three
> difficulty levels — **easy**, **medium**, and **hard**.

<br/>

```
🥇 Easy: 1.00   🥈 Medium: 0.85   🥉 Hard: 0.92   ⭐ Average: 0.97
```

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Live Demo](#-live-demo)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Web UI](#-web-ui)
- [API Reference](#-api-reference)
- [Task Descriptions](#-task-descriptions)
- [Scoring Formula](#-scoring-formula)
- [Baseline Scores](#-baseline-scores)
- [Environment Variables](#-environment-variables)
- [Docker](#-docker)
- [HuggingFace Deployment](#-huggingface-spaces-deployment)

---

## 🎯 Overview

Hiring is one of the most consequential — and time-consuming — decisions a company makes. This project simulates the **resume screening step** of a real hiring pipeline:

> Given a job description and a pool of candidates, select the best one(s).

This is a task humans perform every day. It demands:

- 📖 Reading and understanding job requirements
- 🔢 Evaluating candidates numerically across multiple dimensions
- ⚖️ Balancing competing objectives — experience vs. skill match vs. diversity

The environment is fully **OpenEnv-compliant**, meaning any LLM agent can plug in, run episodes, and receive structured rewards.

---

## 🌐 Live Demo

```
Web UI  →  http://localhost:8000
API     →  http://localhost:8000/docs
```

The web interface lets you:
- Enter a job title, required skills, and description
- Add multiple candidates manually **or** upload PDF/TXT resumes
- Get AI-powered rankings with match percentages instantly

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **Resume Upload** | Upload PDF or TXT resumes — AI auto-extracts name, skills, experience, education |
| 🤖 **Auto Scoring** | Candidates ranked by skill match, experience, and education automatically |
| 📊 **Visual Rankings** | Donut charts, progress bars, matched/missing skill tags |
| 🔌 **REST API** | Full OpenEnv-compliant `/reset`, `/step`, `/state` endpoints |
| 🧪 **3 Task Levels** | Easy (binary), Medium (partial), Hard (continuous + diversity) |
| 🏆 **LLM Agent** | Baseline inference script using any OpenAI-compatible model |
| 🐳 **Docker Ready** | Single command build and run |
| 🚀 **HF Spaces** | Deploy to Hugging Face Spaces in minutes |

---

## 📁 Project Structure

```
ai-resume-screener/
│
├── 🌐 Frontend
│   ├── index.html          # Web UI — job form + candidate entry + results
│   ├── app.js              # PDF parsing, scoring logic, ranking renderer
│   └── style.css           # Dark theme UI
│
├── ⚙️ Backend (app/)
│   ├── main.py             # FastAPI server — /reset /step /state /info
│   ├── env.py              # OpenEnv environment & episode management
│   ├── grader.py           # Deterministic graders for easy / medium / hard
│   └── models.py           # Pydantic models: Observation, Action, StepResult
│
├── 📦 Data (data/)
│   └── candidates.py       # 10-candidate pool + 5 job descriptions
│
├── 🤖 inference.py         # Baseline LLM agent — OpenEnv stdout format
├── 📋 openenv.yaml         # OpenEnv specification
├── 🐳 Dockerfile           # Container definition
├── 📦 requirements.txt     # Python dependencies
└── 📖 README.md
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/your-username/ai-resume-screener
cd ai-resume-screener
pip install -r requirements.txt
```

### 2. Start the Server

```bash
cd app
python main.py
```

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### 3. Open the Web UI

```
http://localhost:8000
```

### 4. Run the LLM Agent

```bash
# PowerShell
$env:OPENAI_API_KEY = "hf_xxxxxxxxxxxxxxxxxxxx"
python inference.py

# bash / zsh
export OPENAI_API_KEY=hf_xxxxxxxxxxxxxxxxxxxx
python inference.py
```

**Expected output:**

```
[START] task=easy   env=resume_screening_env model=meta-llama/Llama-3.1-8B-Instruct
[STEP]  step=1 action={"selected_candidate_ids":["C3"]} reward=1.00 done=true error=null
[END]   success=true steps=1 score=1.00 rewards=1.00

[START] task=medium env=resume_screening_env model=meta-llama/Llama-3.1-8B-Instruct
[STEP]  step=1 action={"selected_candidate_ids":["C6"]} reward=1.00 done=true error=null
[END]   success=true steps=1 score=1.00 rewards=1.00

[START] task=hard   env=resume_screening_env model=meta-llama/Llama-3.1-8B-Instruct
[STEP]  step=1 action={"selected_candidate_ids":["C1","C2"]} reward=0.92 done=true error=null
[END]   success=true steps=1 score=0.92 rewards=0.92

[SUMMARY] tasks=3 average_score=0.97
```

---

## 🖥️ Web UI

### Step 1 — Enter Job Details

Fill in the job title, minimum experience, required skills, and description.

```
Job Title:        Senior Data Scientist
Min Experience:   5 years
Required Skills:  Python, SQL, Machine Learning, TensorFlow
Description:      Build and deploy ML models for production systems.
```

### Step 2 — Add Candidates

Two ways to add candidates:

**Option A — Upload Resume**
Click `📎 Upload Resume (PDF/TXT)` on any candidate card.
The AI will automatically extract:
- ✅ Full name
- ✅ Years of experience (from explicit mentions or date ranges)
- ✅ Skills (matched against 60+ keyword database)
- ✅ Education level (PhD / Masters / Bachelors / Diploma)
- ✅ Email address

**Option B — Manual Entry**
Fill in the fields directly. Click `＋ Add Another Candidate` for more.

### Step 3 — Calculate & Rank

Click **🤖 Calculate & Rank All Candidates**.

Results show instantly:
- 🥇🥈🥉 Medal rankings
- Overall match % with animated donut chart
- Skill Match / Experience / Education progress bars
- ✓ Matched skills (green) / ✗ Missing skills (red) / Extra skills (purple)
- Experience warning if below minimum requirement

---

## 🔌 API Reference

### `POST /reset`

Start a new episode. Returns the observation (job + candidates).

```bash
curl -X POST http://localhost:8000/reset \
  -H "Content-Type: application/json" \
  -d '{"task_id": "medium"}'
```

```json
{
  "task_id": "medium",
  "job_description": {
    "title": "Senior Data Scientist",
    "required_skills": ["Python", "SQL", "Machine Learning"],
    "min_experience": 5,
    "description": "Build and deploy ML models..."
  },
  "candidates": [...],
  "budget": 1
}
```

---

### `POST /step`

Submit the agent's action. Returns reward and info.

```bash
curl -X POST http://localhost:8000/step \
  -H "Content-Type: application/json" \
  -d '{"selected_candidate_ids": ["C3"]}'
```

```json
{
  "next_state": null,
  "reward": 1.0,
  "done": true,
  "info": {
    "task_score": 1.0,
    "skill_match": 0.75,
    "reason": "Optimal candidate selected",
    "correct_id": "C3",
    "candidate_scores": {"C1": 0.72, "C3": 0.91, "C6": 0.88}
  }
}
```

---

### `GET /state`

Returns the current observation without advancing the episode.

### `GET /info`

Returns environment metadata.

### `GET /docs`

Interactive Swagger UI — test all endpoints in the browser.

---

## 🧩 Task Descriptions

### 🟢 Easy — Highest Experience

Select the **single candidate** with the most `years_experience`.

```
Reward: 1.0 → correct candidate
        0.0 → wrong candidate
```

> **Expected difficulty:** Trivial for any capable LLM.
> **Baseline score:** `1.00`

---

### 🟡 Medium — Weighted Score

Compute and maximize a weighted score:

```
score = 0.6 × (years_experience / max_experience_in_pool)
      + 0.4 × (matched_required_skills / total_required_skills)
```

```
Reward: 1.0 → top-1 candidate
        0.6 → top-2 candidate  (partial credit)
        0.0 → other
```

> **Expected difficulty:** Requires numerical reasoning.
> **Baseline score:** `~0.85`

---

### 🔴 Hard — Multi-Objective Optimization

Select **2 candidates** that maximize:

```
final_score = 0.5 × avg_skill_match
            + 0.3 × avg_normalized_experience
            + 0.2 × diversity_score

diversity_score = 1  if pair differs in gender OR education level
                = 0  otherwise
```

Reward is **continuous**: `pair_score / optimal_pair_score`

```
Reward: 1.0  → optimal pair
        0.7+ → good pair, no diversity bonus
        0.0  → wrong number of candidates
```

> **Expected difficulty:** Requires combinatorial reasoning + diversity awareness.
> **Baseline score:** `~0.92`

---

## 📐 Scoring Formula

### Web UI Scoring (client-side)

```
match_score = 0.50 × skill_match_ratio
            + 0.35 × normalized_experience
            + 0.15 × education_weight

education_weight: PhD=1.0 | Masters=0.85 | Bachelors=0.70 | Diploma=0.50
```

### OpenEnv Grader (server-side)

```
easy:   reward = 1.0 if max(years_experience) else 0.0

medium: reward = 1.0 if top-1
                 0.6 if top-2
                 0.0 otherwise

hard:   reward = pair_score / optimal_pair_score  ∈ [0.0, 1.0]
```

---

## 📊 Baseline Scores

| Task | Model | Score | Status |
|------|-------|-------|--------|
| 🟢 Easy | `meta-llama/Llama-3.1-8B-Instruct` | **1.00** | ✅ Perfect |
| 🟡 Medium | `meta-llama/Llama-3.1-8B-Instruct` | **1.00** | ✅ Perfect |
| 🔴 Hard | `meta-llama/Llama-3.1-8B-Instruct` | **0.92** | ✅ Near-optimal |
| ⭐ **Average** | | **0.97** | |

---

## ⚙️ Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | HuggingFace token or OpenAI API key | — |
| `API_BASE_URL` | LLM API endpoint | `https://router.huggingface.co/v1` |
| `MODEL_NAME` | Model identifier | `meta-llama/Llama-3.1-8B-Instruct` |
| `ENV_URL` | FastAPI server URL | `http://localhost:8000` |
| `TASK_NAME` | Task to run: `easy`, `medium`, `hard`, `all` | `all` |

---

## 🐳 Docker

```bash
# Build the image
docker build -t ai-resume-screener .

# Run the container
docker run -p 7860:7860 ai-resume-screener
```

Open `http://localhost:7860`

---

## 🌐 HuggingFace Spaces Deployment

1. Create a new Space on [huggingface.co/spaces](https://huggingface.co/spaces)
2. Select SDK: **Docker**
3. Push this repository to the Space
4. Add the following secrets in Space Settings:

| Secret | Value |
|--------|-------|
| `OPENAI_API_KEY` | Your HF token |
| `API_BASE_URL` | `https://router.huggingface.co/v1` |
| `MODEL_NAME` | `meta-llama/Llama-3.1-8B-Instruct` |

5. The Space auto-builds and serves on port `7860`

---

## 📦 Observation Space

```json
{
  "task_id": "easy | medium | hard",
  "job_description": {
    "title": "Senior Data Scientist",
    "description": "Build and deploy ML models...",
    "required_skills": ["Python", "SQL", "Machine Learning"],
    "min_experience": 5
  },
  "candidates": [
    {
      "id": "C1",
      "name": "Alice Johnson",
      "years_experience": 7,
      "skills": ["Python", "SQL", "TensorFlow"],
      "education_level": "Masters",
      "gender": "Female"
    }
  ],
  "budget": 1
}
```

## 🎮 Action Space

```json
{ "selected_candidate_ids": ["C1"] }
```

For hard task (`budget=2`):
```json
{ "selected_candidate_ids": ["C1", "C3"] }
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10, FastAPI, Uvicorn |
| Data Models | Pydantic v2 |
| Frontend | Vanilla HTML/CSS/JS |
| PDF Parsing | PDF.js (client-side) |
| LLM Client | OpenAI Python SDK |
| Container | Docker |
| Deployment | HuggingFace Spaces |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

<div align="center">

Built with ❤️ for the OpenEnv community

⭐ Star this repo if you found it useful!

</div>
