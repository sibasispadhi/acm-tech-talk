"""Workflow context — the one struct that carries budget and deadline everywhere.

This is the concrete artifact behind the talk's thesis:
"One logical request → one retry budget → one absolute deadline,
propagated across services, mesh, and AI-agent tool calls."
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AttemptRecord:
    """One attempt against one hop. Used to detect same-action loops."""

    service: str
    at_time: float
    outcome: str  # "ok" | "fail" | "timeout" | "denied"


@dataclass
class WorkflowContext:
    """The request-scoped envelope every hop must respect.

    Fields map 1:1 with slide 9. If you implement this in a real system,
    ship it as request headers (`x-workflow-*`) or a metadata block on
    every RPC / tool call.
    """

    workflow_id: str
    budget_remaining: int          # attempts left across the *entire* workflow
    absolute_deadline: float       # monotonic seconds; hard stop
    criticality: str = "normal"    # "critical" | "normal" | "best_effort"
    attempt_history: list[AttemptRecord] = field(default_factory=list)

    def record(self, service: str, at_time: float, outcome: str) -> None:
        self.attempt_history.append(AttemptRecord(service, at_time, outcome))

    def deadline_remaining(self, now: float) -> float:
        return self.absolute_deadline - now

    def same_action_repeated(self, service: str, threshold: int = 2) -> bool:
        """Guardrail: has this exact hop already failed `threshold` times?"""
        return sum(
            1
            for r in self.attempt_history
            if r.service == service and r.outcome != "ok"
        ) >= threshold
