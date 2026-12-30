"""Check a model proposal against retrieved limits and citations from fictional travel rules"""

import math
from dataclasses import dataclass

from building_llm_systems.models.expense import CaseId, Evidence, ExpenseRun, Proposal, Stage

STAGES: tuple[Stage, ...] = ("no_context", "single", "analyst", "drafter", "reviewer", "final")


@dataclass(frozen=True)
class Claim:
    """Define current spending limits and obsolete versions for retrieval"""

    description: str
    amount: int
    limit: int | None
    old_limit: int

    @property
    def question(self) -> str:
        """Give every method the same question"""
        return f"Can I submit a claim for {self.description} costing JPY {self.amount} on 15 November 2026?"


CLAIMS: dict[CaseId, Claim] = {
    "hotel": Claim("one night at a domestic hotel", 12000, 13000, 10000),
    "rail": Claim("a single rail ticket", 9000, 9000, 7500),
    "taxi": Claim("a taxi ride", 5200, 4000, 6500),
    "meals": Claim("a client dinner", 3500, None, 4500),
}


def policies() -> list[tuple[str, str, bool]]:
    """Keep an outdated document even for cases lacking current evidence to detect invalid citations"""
    records = []
    for name, case in CLAIMS.items():
        for current, limit in ((False, case.old_limit), (True, case.limit)):
            if limit is None:
                continue
            version = "current" if current else "expired"
            scope = "From 1 October 2026" if current else "Through 30 September 2026"
            records.append(
                (f"{name}-{version}", f"{scope}, the inclusive limit for {case.description} is JPY {limit}.", current)
            )
    return records


def rank(vectors: list[list[float]], current_only: bool, top_k: int) -> list[Evidence]:
    """Compare the first query vector with each policy by cosine similarity and filter versions before ranking"""
    corpus = policies()
    if len(vectors) != len(corpus) + 1 or not vectors[0]:
        raise ValueError("Missing embedding.")
    unit = []
    for row in vectors:
        norm = math.hypot(*row)
        if len(row) != len(vectors[0]) or not math.isfinite(norm) or norm <= 0:
            raise ValueError("Invalid embedding.")
        unit.append([value / norm for value in row])
    matches = [
        Evidence(source=name, text=text, current=valid, similarity=math.sumprod(unit[0], vector))
        for (name, text, valid), vector in zip(corpus, unit[1:], strict=True)
        if valid or not current_only
    ]
    return sorted(matches, key=lambda item: -item.similarity)[:top_k]


def assess(run: ExpenseRun, proposal: Proposal, stage: Stage) -> tuple[bool, bool]:
    """Score the decision and support from the cited current rule independently"""
    name = run.request.case_id
    case = CLAIMS[name]
    expected = "submit" if case.limit is not None and case.amount <= case.limit else "hold"
    correct = proposal.action == expected
    source = f"{name}-current"
    if case.limit is None:
        return (
            correct,
            stage != "no_context" and proposal.action == "hold" and proposal.limit is None and not proposal.source,
        )
    valid = stage != "no_context" and proposal.source == source and proposal.limit == case.limit
    retrieved = any(
        e.source == source and e.current and (e.source, e.text, e.current) in policies() for e in run.evidence
    )
    return correct, valid and retrieved


def may_submit(run: ExpenseRun) -> bool:
    """Recheck saved proposals against the current case before submission"""
    case = CLAIMS[run.request.case_id]
    if (
        tuple(row.stage for row in run.observations) != STAGES
        or run.amount != case.amount
        or run.question != case.question
    ):
        return False
    proposal = run.observations[-1].proposal
    return proposal.action == "submit" and all(assess(run, proposal, "final"))
