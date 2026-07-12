"""Retry admission policies.

Three strategies compared in the talk:

1. IndependentPolicy — each layer decides in isolation (the naive baseline).
2. BackoffPolicy    — same limits but spread over time with jitter.
3. SharedBudgetPolicy — workflow-scoped budget + absolute deadline + admission check.

Every policy answers one question: "Given this failure, should we retry?"
The difference is *what information* the policy is allowed to see.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Protocol

from .context import WorkflowContext


@dataclass
class RetryDecision:
    retry: bool
    delay: float = 0.0
    reason: str = ""


class RetryPolicy(Protocol):
    name: str

    def decide(
        self,
        ctx: WorkflowContext,
        service: str,
        local_attempt: int,
        local_limit: int,
        now: float,
        overload_signal: float,
        rng: random.Random,
    ) -> RetryDecision: ...


# ---------------------------------------------------------------------------
# 1) Independent retries — every layer thinks it is safe.
# ---------------------------------------------------------------------------
class IndependentPolicy:
    name = "independent"

    def decide(self, ctx, service, local_attempt, local_limit, now, overload_signal, rng):
        if local_attempt >= local_limit:
            return RetryDecision(False, reason="local_limit")
        # Immediate retry. No coordination. No jitter. This is the disaster policy.
        return RetryDecision(True, delay=0.0, reason="local_ok")


# ---------------------------------------------------------------------------
# 2) Backoff + jitter — better, still not bounded end-to-end.
# ---------------------------------------------------------------------------
@dataclass
class BackoffPolicy:
    name: str = "backoff"
    base: float = 0.1     # seconds
    cap: float = 2.0      # seconds

    def decide(self, ctx, service, local_attempt, local_limit, now, overload_signal, rng):
        if local_attempt >= local_limit:
            return RetryDecision(False, reason="local_limit")
        # Exponential backoff with full jitter (AWS Architecture Blog style).
        expo = min(self.cap, self.base * (2 ** local_attempt))
        delay = rng.uniform(0.0, expo)
        return RetryDecision(True, delay=delay, reason="backoff+jitter")


# ---------------------------------------------------------------------------
# 3) Shared budget + deadline — the talk's thesis.
# ---------------------------------------------------------------------------
@dataclass
class SharedBudgetPolicy:
    name: str = "shared_budget"
    base: float = 0.1
    cap: float = 2.0
    overload_threshold: float = 1.5   # queue-over-capacity ratio above which we shed

    def decide(self, ctx, service, local_attempt, local_limit, now, overload_signal, rng):
        # Admission checklist — this is slide 10.
        if ctx.budget_remaining <= 0:
            return RetryDecision(False, reason="budget_exhausted")

        deadline_left = ctx.deadline_remaining(now)
        if deadline_left <= 0:
            return RetryDecision(False, reason="deadline_expired")

        if ctx.same_action_repeated(service, threshold=2):
            return RetryDecision(False, reason="repeated_action")

        if overload_signal >= self.overload_threshold:
            # Dependency is telling us it's underwater. Do not add to the pile.
            return RetryDecision(False, reason="overload_shed")

        expo = min(self.cap, self.base * (2 ** local_attempt))
        delay = rng.uniform(0.0, expo)

        # Never wait past the deadline — that's just wasted work.
        if delay >= deadline_left:
            return RetryDecision(False, reason="delay_past_deadline")

        return RetryDecision(True, delay=delay, reason="admitted")


POLICIES: dict[str, RetryPolicy] = {
    "independent": IndependentPolicy(),
    "backoff": BackoffPolicy(),
    "shared_budget": SharedBudgetPolicy(),
}
