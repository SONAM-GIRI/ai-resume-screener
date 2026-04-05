from __future__ import annotations
from itertools import combinations
from typing import Tuple

from app.models import Action, Observation, RewardInfo


def _normalize(value: float, max_value: float) -> float:
    return value / max_value if max_value > 0 else 0.0


def _skill_match(candidate_skills: list[str], required_skills: list[str]) -> float:
    if not required_skills:
        return 1.0
    req  = [s.lower() for s in required_skills]
    cand = [s.lower() for s in candidate_skills]
    return sum(1 for s in req if s in cand) / len(req)


# ── Easy ──────────────────────────────────────────────────────────────────────

def grade_easy(action: Action, state: Observation) -> Tuple[float, RewardInfo]:
    """Binary: 1.0 if highest-experience candidate selected, else 0.0."""
    best    = max(state.candidates, key=lambda c: c.years_experience)
    correct = (len(action.selected_candidate_ids) == 1
               and action.selected_candidate_ids[0] == best.id)
    reward  = 1.0 if correct else 0.0
    return reward, RewardInfo(
        task_score=reward,
        selected_ids=action.selected_candidate_ids,
        correct_id=best.id,
        reason="Correct — highest experience selected" if correct
               else f"Wrong — correct was {best.id} ({best.years_experience} yrs)",
    )


# ── Medium ────────────────────────────────────────────────────────────────────

def grade_medium(action: Action, state: Observation) -> Tuple[float, RewardInfo]:
    """
    Partial reward:
        score = 0.6 * norm_exp + 0.4 * skill_match
    top-1 → 1.0 | top-2 → 0.6 | else → 0.0
    """
    required = state.job_description.required_skills
    max_exp  = max(c.years_experience for c in state.candidates)

    def compute(c):
        return (0.6 * _normalize(c.years_experience, max_exp)
                + 0.4 * _skill_match(c.skills, required))

    ranked   = sorted(state.candidates, key=compute, reverse=True)
    top1_id  = ranked[0].id
    top2_ids = {ranked[0].id, ranked[1].id} if len(ranked) > 1 else {ranked[0].id}
    scores   = {c.id: round(compute(c), 4) for c in state.candidates}

    if not action.selected_candidate_ids:
        return 0.0, RewardInfo(task_score=0.0, reason="No candidate selected", selected_ids=[])

    sel = action.selected_candidate_ids[0]
    if sel == top1_id:
        reward, reason = 1.0, "Optimal candidate selected"
    elif sel in top2_ids:
        reward, reason = 0.6, "Good — within top 2"
    else:
        reward, reason = 0.0, f"Suboptimal — correct was {top1_id}"

    sel_c = next((c for c in state.candidates if c.id == sel), None)
    smr   = _skill_match(sel_c.skills, required) if sel_c else 0.0

    return reward, RewardInfo(
        task_score=reward,
        selected_ids=action.selected_candidate_ids,
        correct_id=top1_id,
        candidate_scores=scores,
        skill_match=round(smr, 4),
        reason=reason,
    )


# ── Hard ──────────────────────────────────────────────────────────────────────

def grade_hard(action: Action, state: Observation) -> Tuple[float, RewardInfo]:
    """
    Continuous reward:
        final = 0.5*avg_skill + 0.3*avg_norm_exp + 0.2*diversity
        diversity = 1 if pair differs in gender OR education_level
        reward = final / optimal_pair_score
    """
    if len(action.selected_candidate_ids) != 2:
        return 0.0, RewardInfo(
            task_score=0.0, reason="Must select exactly 2 candidates",
            selected_ids=action.selected_candidate_ids,
        )

    selected = [c for c in state.candidates if c.id in action.selected_candidate_ids]
    if len(selected) != 2:
        return 0.0, RewardInfo(
            task_score=0.0, reason="One or more candidate IDs not found",
            selected_ids=action.selected_candidate_ids,
        )

    required = state.job_description.required_skills
    max_exp  = max(c.years_experience for c in state.candidates)

    def smr(c):      return _skill_match(c.skills, required)
    def nexp(c):     return _normalize(c.years_experience, max_exp)
    def div(c1, c2): return 1.0 if (c1.gender != c2.gender
                                     or c1.education_level != c2.education_level) else 0.0

    def pair_score(c1, c2):
        return (0.5 * (smr(c1) + smr(c2)) / 2
                + 0.3 * (nexp(c1) + nexp(c2)) / 2
                + 0.2 * div(c1, c2))

    s0, s1      = selected[0], selected[1]
    final       = pair_score(s0, s1)
    best        = max(pair_score(a, b) for a, b in combinations(state.candidates, 2))
    reward      = round(min(final / best, 1.0), 4) if best > 0 else 0.0
    div_score   = div(s0, s1)

    return reward, RewardInfo(
        task_score=round(final, 4),
        selected_ids=action.selected_candidate_ids,
        avg_skill_match=round((smr(s0) + smr(s1)) / 2, 4),
        avg_normalized_experience=round((nexp(s0) + nexp(s1)) / 2, 4),
        diversity_score=div_score,
        diversity_bonus=round(0.2 * div_score, 4),
        optimal_possible_score=round(best, 4),
        reason=f"{'Diverse' if div_score else 'No diversity'} — {final:.3f}/{best:.3f}",
    )


# ── Dispatcher ────────────────────────────────────────────────────────────────

def grade(action: Action, state: Observation) -> Tuple[float, RewardInfo]:
    if state.task_id == "easy":   return grade_easy(action, state)
    if state.task_id == "medium": return grade_medium(action, state)
    if state.task_id == "hard":   return grade_hard(action, state)
    raise ValueError(f"Unknown task_id: {state.task_id}")
