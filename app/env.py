from __future__ import annotations
import random
from typing import Optional

from app.models import Observation, Action, StepResult, JobDescription, Candidate
from app.grader import grade
from data.candidates import CANDIDATE_POOL, JOB_DESCRIPTIONS

VALID_TASKS = ("easy", "medium", "hard")


class ResumeScreeningEnv:
    """
    OpenEnv-compliant single-step environment for AI resume screening.

    Simulates a real-world hiring pipeline where an agent must select
    the best candidate(s) from a pool based on task difficulty.

    Tasks:
        easy   — Select candidate with highest years_experience (binary reward)
        medium — Optimize 0.6*norm_exp + 0.4*skill_match (partial reward)
        hard   — Select 2 candidates maximizing skill+exp+diversity (continuous reward)
    """

    def __init__(self):
        self._state: Optional[Observation] = None
        self._done: bool = False

    def reset(self, task_id: str = "easy") -> Observation:
        """Start a new episode. Returns the initial observation."""
        if task_id not in VALID_TASKS:
            raise ValueError(f"Invalid task_id '{task_id}'. Must be one of: {VALID_TASKS}")
        self._done  = False
        jd_raw      = random.choice(JOB_DESCRIPTIONS)
        pool        = random.sample(CANDIDATE_POOL, k=min(6, len(CANDIDATE_POOL)))
        self._state = Observation(
            task_id=task_id,
            job_description=JobDescription(**jd_raw),
            candidates=[Candidate(**c) for c in pool],
            budget=2 if task_id == "hard" else 1,
        )
        return self._state

    def step(self, action: Action) -> StepResult:
        """Submit action. Returns reward, done=True, info. Single-step only."""
        if self._state is None:
            raise RuntimeError("Call reset() before step().")
        if self._done:
            raise RuntimeError("Episode done. Call reset() to start a new episode.")
        reward, info = grade(action, self._state)
        self._done   = True
        return StepResult(next_state=None, reward=round(reward, 4), done=True, info=info)

    def state(self) -> Optional[Observation]:
        """Return current observation without advancing the episode."""
        return self._state

    def close(self) -> None:
        """No-op cleanup."""
        pass
