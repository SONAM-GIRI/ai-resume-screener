"""
inference.py — Baseline LLM agent for AI Resume Screening OpenEnv
=================================================================
Environment variables:
    OPENAI_API_KEY  API key — HF token or OpenAI key  (REQUIRED)
    API_BASE_URL    LLM endpoint  (default: https://router.huggingface.co/v1)
    MODEL_NAME      Model name    (default: Qwen/Qwen2.5-72B-Instruct)
    ENV_URL         Server URL    (default: http://localhost:8000)
    TASK_NAME       easy|medium|hard|all  (default: all)

Usage:
    $env:OPENAI_API_KEY = "hf_xxxxxxxxxxxx"   # PowerShell
    python inference.py

    export OPENAI_API_KEY=hf_xxxxxxxxxxxx      # bash
    python inference.py
"""

import os
import json
import traceback
from typing import List, Optional

import requests
from openai import OpenAI

# ── Config ────────────────────────────────────────────────────────────────────
API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME   = os.getenv("MODEL_NAME",   "meta-llama/Llama-3.1-8B-Instruct")
API_KEY      = os.getenv("OPENAI_API_KEY") or os.getenv("HF_TOKEN", "")
ENV_URL      = os.getenv("ENV_URL",      "http://localhost:7860")
TASK_NAME    = os.getenv("TASK_NAME",    "all")
BENCHMARK    = "resume_screening_env"
MAX_STEPS    = 1
TEMPERATURE  = 0.0
MAX_TOKENS   = 256
SUCCESS_THRESHOLD = 0.5
# ─────────────────────────────────────────────────────────────────────────────

try:
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY or "no-key")
except Exception:
    client = None
    print("[WARNING] OpenAI client failed to initialize. Using mock actions.")


# ── OpenEnv mandatory stdout format ──────────────────────────────────────────

def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} "
        f"done={str(done).lower()} error={error or 'null'}",
        flush=True,
    )

def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    print(
        f"[END] success={str(success).lower()} steps={steps} "
        f"score={score:.2f} rewards={','.join(f'{r:.2f}' for r in rewards)}",
        flush=True,
    )


# ── Environment calls ─────────────────────────────────────────────────────────

def env_reset(task_id: str) -> dict:
    r = requests.post(f"{ENV_URL}/reset", json={"task_id": task_id}, timeout=15)
    r.raise_for_status()
    return r.json()

def env_step(ids: List[str]) -> dict:
    r = requests.post(f"{ENV_URL}/step",
                      json={"selected_candidate_ids": ids}, timeout=15)
    r.raise_for_status()
    return r.json()


# ── Prompt ────────────────────────────────────────────────────────────────────

RULES = {
    "easy": (
        "Select the 1 candidate with the HIGHEST years_experience.\n"
        "Return exactly 1 ID."
    ),
    "medium": (
        "Compute for each candidate:\n"
        "  score = 0.6*(years_experience/max_exp) + 0.4*(matched_skills/required_skills)\n"
        "Select the 1 candidate with the highest score. Return exactly 1 ID."
    ),
    "hard": (
        "Select exactly 2 candidates maximizing:\n"
        "  score = 0.5*avg_skill_match + 0.3*avg_norm_exp + 0.2*diversity_score\n"
        "  diversity_score=1 if pair differs in gender OR education_level, else 0\n"
        "Return exactly 2 IDs."
    ),
}

def build_prompt(state: dict) -> str:
    task   = state["task_id"]
    budget = state["budget"]
    fmt    = ('{"selected_candidate_ids":["C1"]}' if budget == 1
              else '{"selected_candidate_ids":["C1","C2"]}')
    return (
        f"You are an AI hiring assistant. Task: {task.upper()}\n\n"
        f"JOB DESCRIPTION:\n{json.dumps(state['job_description'], indent=2)}\n\n"
        f"CANDIDATES:\n{json.dumps(state['candidates'], indent=2)}\n\n"
        f"RULES:\n{RULES[task]}\n\n"
        f"Return ONLY valid JSON, no explanation:\n{fmt}"
    )


# ── LLM call ──────────────────────────────────────────────────────────────────

def call_llm(prompt: str) -> dict:
    if client is None:
        # Mock action for no LLM
        budget = json.loads(prompt.split("budget = ")[1].split("\n")[0])['budget'] if 'budget' in prompt else 1
        mock_ids = ["C1"] if budget == 1 else ["C1", "C2"]
        return {"selected_candidate_ids": mock_ids}
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "Return only valid JSON. No explanation."},
            {"role": "user",   "content": prompt},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    raw   = (resp.choices[0].message.content or "").strip()
    start = raw.find("{")
    end   = raw.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError(f"No JSON in response: {raw!r}")
    return json.loads(raw[start:end])


# ── Single task run ───────────────────────────────────────────────────────────

def run_task(task_id: str) -> float:
    rewards: List[float] = []
    steps   = 0
    success = False
    score   = 0.0

    log_start(task=task_id, env=BENCHMARK, model=MODEL_NAME)

    try:
        state = env_reset(task_id)
        done  = False

        while not done and steps < MAX_STEPS:
            steps += 1
            error_msg: Optional[str] = None
            reward     = 0.0
            action_str = "null"

            try:
                action     = call_llm(build_prompt(state))
                action_str = json.dumps(action, separators=(",", ":"))
                result     = env_step(action["selected_candidate_ids"])
                reward     = float(result["reward"])
                done       = bool(result["done"])
                state      = result.get("next_state")
            except Exception as e:
                error_msg = str(e).replace("\n", " ")
                done      = True

            rewards.append(reward)
            log_step(step=steps, action=action_str, reward=reward,
                     done=done, error=error_msg)

        score   = max(0.0, min(1.0, sum(rewards) / len(rewards))) if rewards else 0.0
        success = score >= SUCCESS_THRESHOLD

    except Exception:
        print(f"[DEBUG] {traceback.format_exc()}", flush=True)

    finally:
        log_end(success=success, steps=steps, score=score, rewards=rewards)

    return score


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    tasks  = ["easy", "medium", "hard"] if TASK_NAME == "all" else [TASK_NAME]
    scores: List[float] = []

    for task in tasks:
        try:
            scores.append(run_task(task))
        except requests.exceptions.ConnectionError:
            print(f"[DEBUG] Cannot connect to {ENV_URL} — start server: python -m server",
                  flush=True)
            scores.append(0.0)

    avg = sum(scores) / len(scores) if scores else 0.0
    print(f"\n[SUMMARY] tasks={len(tasks)} average_score={avg:.2f}", flush=True)


if __name__ == "__main__":
    main()
