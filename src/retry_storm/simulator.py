"""Discrete-event simulator.

Deterministic given a seed. Fast: 30 seconds of simulated time runs in <1s of wall time.

Workflow model (matches slide 5):
    User -> Approval Agent -> Risk Service -> Data Store
    hop 0: "agent tool call" (approval)
    hop 1: risk evaluation
    hop 2: data-store write

The `local_retry_limit` on each hop is what an IndependentPolicy considers
"safe". The SharedBudgetPolicy also respects those limits but adds an
end-to-end budget + deadline that spans *all* hops.
"""

from __future__ import annotations

import heapq
import itertools
import random
from dataclasses import dataclass, field
from typing import Any

from .context import WorkflowContext
from .metrics import RunMetrics, WorkflowResult
from .policies import RetryPolicy
from .services import LatencyProfile, Service

BUCKET_SIZE = 0.5  # seconds; for time-series aggregation


# ---------------------------------------------------------------------------
# Event types (kept as small dataclasses; priority queue orders by (time, seq))
# ---------------------------------------------------------------------------
@dataclass
class Event:
    time: float
    kind: str      # "new_root" | "try_admit" | "attempt_complete" | "sample"
    payload: dict


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
@dataclass
class SimConfig:
    duration: float = 40.0
    arrival_rate_per_sec: float = 50.0
    injection_start: float = 8.0
    injection_end: float = 24.0
    workflow_deadline: float = 5.0     # per-workflow absolute deadline (seconds)
    workflow_budget: int = 4           # attempts allowed under SharedBudgetPolicy
    seed: int = 42

    def build_services(self) -> list[Service]:
        # Provisioned for steady load. Risk service is the bottleneck during injection.
        return [
            Service(
                name="approval_agent",
                max_concurrent=120,
                latency=LatencyProfile(mean=0.04, std=0.01,
                                       inject_extra=0.01,
                                       fail_prob_base=0.001,
                                       fail_prob_under_injection=0.02),
                local_retry_limit=3,   # agent tool retry
                timeout=1.5,
            ),
            Service(
                name="risk_service",
                max_concurrent=20,
                latency=LatencyProfile(mean=0.15, std=0.04,
                                       inject_extra=0.30,      # mean 0.45s during injection
                                       fail_prob_base=0.005,
                                       fail_prob_under_injection=0.55),
                local_retry_limit=2,
                timeout=1.2,
            ),
            Service(
                name="data_store",
                max_concurrent=60,
                latency=LatencyProfile(mean=0.03, std=0.005,
                                       inject_extra=0.02,
                                       fail_prob_base=0.001,
                                       fail_prob_under_injection=0.04),
                local_retry_limit=2,
                timeout=1.0,
            ),
        ]


# ---------------------------------------------------------------------------
# Simulator
# ---------------------------------------------------------------------------
class Simulator:
    def __init__(self, config: SimConfig, policy: RetryPolicy):
        self.config = config
        self.policy = policy
        self.services = config.build_services()
        self.svc_by_name = {s.name: s for s in self.services}
        self.rng = random.Random(config.seed)

        # Priority queue: (time, seq, event) — seq breaks ties deterministically.
        self._queue: list[tuple[float, int, Event]] = []
        self._seq = itertools.count()

        # Workflow state: id -> ctx + tracking
        self.workflows: dict[str, dict[str, Any]] = {}
        self.metrics = RunMetrics(
            policy=policy.name,
            injection_start=config.injection_start,
            injection_end=config.injection_end,
            duration=config.duration,
        )
        for s in self.services:
            self.metrics.queue_depth[s.name] = []

    # ----- event queue helpers --------------------------------------------
    def _push(self, ev: Event) -> None:
        heapq.heappush(self._queue, (ev.time, next(self._seq), ev))

    def _now_is_injecting(self, now: float) -> bool:
        return self.config.injection_start <= now < self.config.injection_end

    # ----- main loop -------------------------------------------------------
    def run(self) -> RunMetrics:
        self._seed_arrivals()
        self._seed_samples()

        while self._queue:
            time, _seq, ev = heapq.heappop(self._queue)
            if time > self.config.duration:
                break
            handler = getattr(self, f"_on_{ev.kind}")
            handler(time, ev.payload)

        self._finalize_unfinished()
        return self.metrics

    def _seed_arrivals(self) -> None:
        # Poisson-ish: uniform spacing based on rate, jittered.
        n = int(self.config.duration * self.config.arrival_rate_per_sec)
        spacing = 1.0 / self.config.arrival_rate_per_sec
        for i in range(n):
            t = i * spacing + self.rng.uniform(0, spacing)
            wid = f"w{i:05d}"
            self._push(Event(t, "new_root", {"workflow_id": wid}))

    def _seed_samples(self) -> None:
        t = 0.0
        while t <= self.config.duration:
            self._push(Event(t, "sample", {}))
            t += 0.1

    # ----- handlers --------------------------------------------------------
    def _on_new_root(self, now: float, p: dict) -> None:
        wid = p["workflow_id"]
        ctx = WorkflowContext(
            workflow_id=wid,
            budget_remaining=self.config.workflow_budget,
            absolute_deadline=now + self.config.workflow_deadline,
        )
        self.workflows[wid] = {
            "ctx": ctx,
            "start": now,
            "hop": 0,
            "attempts_per_hop": [0, 0, 0],
            "total_attempts": 0,
        }
        self._push(Event(now, "try_admit", {"workflow_id": wid}))
        self._bucket_inc(self.metrics.roots_by_bucket, now)

    def _on_try_admit(self, now: float, p: dict) -> None:
        wid = p["workflow_id"]
        state = self.workflows.get(wid)
        if state is None:
            return
        if now >= state["ctx"].absolute_deadline:
            self._finish(wid, now, "expired")
            return

        hop_idx = state["hop"]
        svc = self.services[hop_idx]

        if svc.can_admit():
            self._start_attempt(now, wid, svc)
        else:
            svc.queue.append(wid)

    def _start_attempt(self, now: float, wid: str, svc: Service) -> None:
        state = self.workflows[wid]
        svc.inflight += 1
        state["attempts_per_hop"][state["hop"]] += 1
        state["total_attempts"] += 1
        self._bucket_inc(self.metrics.attempts_by_bucket, now)

        injecting = self._now_is_injecting(now)
        latency = svc.latency.sample_latency(self.rng, injecting)
        will_fail = svc.latency.sample_failure(self.rng, injecting) or latency > svc.timeout
        effective_latency = min(latency, svc.timeout)
        finish_at = now + effective_latency

        self._push(Event(finish_at, "attempt_complete", {
            "workflow_id": wid,
            "service": svc.name,
            "failed": will_fail,
        }))

    def _on_attempt_complete(self, now: float, p: dict) -> None:
        wid = p["workflow_id"]
        svc = self.svc_by_name[p["service"]]
        failed = p["failed"]
        svc.inflight -= 1

        # Drain one queued attempt if any.
        if svc.queue and svc.inflight < svc.max_concurrent:
            next_wid = svc.queue.popleft()
            next_state = self.workflows.get(next_wid)
            if next_state is not None and next_state["hop"] == self.services.index(svc):
                self._start_attempt(now, next_wid, svc)

        state = self.workflows.get(wid)
        if state is None:
            return

        ctx = state["ctx"]
        outcome = "fail" if failed else "ok"
        ctx.record(svc.name, now, outcome)
        if self.policy.name == "shared_budget":
            ctx.budget_remaining -= 1  # every real attempt burns budget

        # Deadline check
        if now >= ctx.absolute_deadline:
            self._finish(wid, now, "expired")
            return

        hop_idx = self.services.index(svc)
        if not failed:
            # Advance to next hop, or complete workflow.
            if hop_idx + 1 >= len(self.services):
                self._finish(wid, now, "success")
            else:
                state["hop"] = hop_idx + 1
                self._push(Event(now, "try_admit", {"workflow_id": wid}))
            return

        # Failure path — ask the policy.
        local_attempt = state["attempts_per_hop"][hop_idx]
        decision = self.policy.decide(
            ctx=ctx,
            service=svc.name,
            local_attempt=local_attempt,
            local_limit=svc.local_retry_limit,
            now=now,
            overload_signal=svc.overload_signal,
            rng=self.rng,
        )
        if not decision.retry:
            self._finish(wid, now, "failed")
            return
        # Schedule retry after `decision.delay`.
        retry_at = now + decision.delay
        self._push(Event(retry_at, "try_admit", {"workflow_id": wid}))

    def _on_sample(self, now: float, _p: dict) -> None:
        for s in self.services:
            self.metrics.queue_depth[s.name].append((round(now, 2), s.inflight + len(s.queue)))

    # ----- helpers ---------------------------------------------------------
    def _bucket_inc(self, target: dict, now: float) -> None:
        key = round((now // BUCKET_SIZE) * BUCKET_SIZE, 2)
        target[key] = target.get(key, 0) + 1

    def _finish(self, wid: str, now: float, outcome: str) -> None:
        state = self.workflows.pop(wid, None)
        if state is None:
            return
        self.metrics.results.append(WorkflowResult(
            workflow_id=wid,
            start_time=state["start"],
            end_time=now,
            outcome=outcome,
            total_attempts=state["total_attempts"],
        ))

    def _finalize_unfinished(self) -> None:
        for wid, state in list(self.workflows.items()):
            self._finish(wid, self.config.duration, "expired")
