from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


class JobDescription(BaseModel):
    title: str
    description: str
    required_skills: list[str]
    min_experience: int


class Candidate(BaseModel):
    id: str
    name: str
    years_experience: int
    skills: list[str]
    education_level: str
    gender: str


class Observation(BaseModel):
    task_id: str
    job_description: JobDescription
    candidates: list[Candidate]
    budget: int


class Action(BaseModel):
    selected_candidate_ids: list[str] = Field(
        ..., description="IDs of selected candidates. Length must equal budget."
    )


class RewardInfo(BaseModel):
    task_score: float
    reason: str
    selected_ids: list[str] = []
    correct_id: Optional[str] = None
    skill_match: Optional[float] = None
    candidate_scores: Optional[dict] = None
    avg_skill_match: Optional[float] = None
    avg_normalized_experience: Optional[float] = None
    diversity_score: Optional[float] = None
    diversity_bonus: Optional[float] = None
    optimal_possible_score: Optional[float] = None


class StepResult(BaseModel):
    next_state: Optional[Observation] = None
    reward: float
    done: bool
    info: RewardInfo
