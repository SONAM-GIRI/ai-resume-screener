import os
import json
import traceback
from typing import List, Optional

import requests
from openai import OpenAI

# ── Config ────────────────────────────────────────────────────────────────────
API_BASE_URL = os.environ.get("API_BASE_URL")
API_KEY = os.environ.get("API_KEY")
if not API_BASE_URL or not API_KEY:
    raise ValueError("Missing API_BASE_URL or API_KEY")

MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
ENV_URL = os.getenv("ENV_URL", "http://127.0.0.1:7860")
TASK_NAME = os.getenv("TASK_NAME", "all")

BENCHMARK = "resume_screening_env"
MAX_STEPS = 1
TEMPERATURE = 0.0
MAX_TOKENS = 256
SUCCESS_THRESHOLD = 0.5

client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)

# ── Logging ───────────────────────────────────────────────────────────────────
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

# ── Environment ───────────────────────────────────────────────────────────────
def env_reset(task_id: str) -> dict:
    r = requests.post(f"{ENV_URL}/reset", json={"task_id": task_id}, timeout=15)
    r.raise_for_status()
    return r.json()

def env_step(ids: List[str]) -> dict:
    r = requests.post(f"{ENV_URL}/step",
                      json={"selected_candidate_ids": ids}, timeout=15)
    r.raise_for_status()
    return r.json()

# ── LLM call (fallback only) ───────────────────────────────────────────────────
def call_llm(prompt: str) -> dict:
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )

    raw = (resp.choices[0].message.content or "").strip()
    start = raw.find("{")
    end = raw.rfind("}") + 1

    if start == -1 or end == 0:
        raise ValueError(f"No JSON in response: {raw}")

    return json.loads(raw[start:end])

# ── Core Logic ────────────────────────────────────────────────────────────────
def run_task(task_id: str) -> float:
    rewards: List[float] = []
    steps = 0
    success = False
    score = 0.0

    log_start(task=task_id, env=BENCHMARK, model=MODEL_NAME)

    try:
        state = env_reset(task_id)
        done = False

        while not done and steps < MAX_STEPS:
            steps += 1
            error_msg = None
            reward = 0.0
            action_str = "null"

            try:
                candidates = state["candidates"]

                # ✅ EASY
                if task_id == "easy":
                    best = max(candidates, key=lambda x: x["years_experience"])
                    action = {"selected_candidate_ids": [best["id"]]}

                # ✅ MEDIUM
                elif task_id == "medium":
                    max_exp = max(c["years_experience"] for c in candidates)
                    required_skills = len(state["job_description"]["required_skills"])

                    def compute_score(c):
                        exp_score = c["years_experience"] / max_exp if max_exp else 0
                        skill_score = len(c["matched_skills"]) / required_skills if required_skills else 0
                        return 0.6 * exp_score + 0.4 * skill_score

                    best = max(candidates, key=compute_score)
                    action = {"selected_candidate_ids": [best["id"]]}

                # ✅ HARD
                elif task_id == "hard":
                    required_skills = len(state["job_description"]["required_skills"])
                    max_exp = max(c["years_experience"] for c in candidates)

                    def norm_exp(c):
                        return c["years_experience"] / max_exp if max_exp else 0

                    def skill_match(c):
                        return len(c["matched_skills"]) / required_skills if required_skills else 0

                    best_pair = None
                    best_score = -1

                    for i in range(len(candidates)):
                        for j in range(i + 1, len(candidates)):
                            c1, c2 = candidates[i], candidates[j]

                            avg_skill = (skill_match(c1) + skill_match(c2)) / 2
                            avg_exp = (norm_exp(c1) + norm_exp(c2)) / 2

                            diversity = 1 if (
                                c1["gender"] != c2["gender"] or
                                c1["education_level"] != c2["education_level"]
                            ) else 0

                            score_pair = 0.5 * avg_skill + 0.3 * avg_exp + 0.2 * diversity

                            if score_pair > best_score:
                                best_score = score_pair
                                best_pair = [c1["id"], c2["id"]]

                    action = {"selected_candidate_ids": best_pair}

                else:
                    action = call_llm("fallback")

                action_str = json.dumps(action)
                result = env_step(action["selected_candidate_ids"])

                reward = float(result["reward"])
                done = bool(result["done"])
                state = result.get("next_state")

            except Exception as e:
                error_msg = str(e)
                done = True

            rewards.append(reward)
            log_step(steps, action_str, reward, done, error_msg)

        score = sum(rewards) / len(rewards) if rewards else 0.0
        success = score >= SUCCESS_THRESHOLD

    except Exception:
        print("[DEBUG]", traceback.format_exc())

    finally:
        log_end(success, steps, score, rewards)

    return score

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    tasks = ["easy", "medium", "hard"] if TASK_NAME == "all" else [TASK_NAME]
    scores = []

    for task in tasks:
        scores.append(run_task(task))

    avg = sum(scores) / len(scores)
    print(f"\n[SUMMARY] tasks={len(tasks)} average_score={avg:.2f}")

if __name__ == "__main__":
    main()
