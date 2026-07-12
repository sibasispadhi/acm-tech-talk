"""Metrics aggregation for a simulation run.

Five headline metrics for slides 14-16:

* retry_amplification    = total_attempts / root_requests
* p99_latency            = 99th percentile end-to-end latency of terminal workflows
* goodput_ratio          = success / root_requests   (only successes within deadline count)
* expired_work           = count of workflows that hit deadline without success
* stabilization_time     = seconds after injection ends until amplification returns to <1.2x
"""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import quantiles
from typing import Any


@dataclass
class WorkflowResult:
    workflow_id: str
    start_time: float
    end_time: float
    outcome: str          # "success" | "failed" | "expired"
    total_attempts: int


@dataclass
class RunMetrics:
    policy: str
    injection_start: float
    injection_end: float
    duration: float
    slo_target_seconds: float = 1.5

    results: list[WorkflowResult] = field(default_factory=list)
    # Time series (per service, sampled at 100ms) for the dashboard.
    queue_depth: dict[str, list[tuple[float, int]]] = field(default_factory=dict)
    # Aggregate attempt count by 500ms bucket, for amplification-over-time chart.
    attempts_by_bucket: dict[float, int] = field(default_factory=dict)
    roots_by_bucket: dict[float, int] = field(default_factory=dict)

    # ---- headline metrics -------------------------------------------------
    def summary(self) -> dict[str, Any]:
        n_root = len(self.results)
        n_success = sum(1 for r in self.results if r.outcome == "success")
        n_expired = sum(1 for r in self.results if r.outcome == "expired")
        total_attempts = sum(r.total_attempts for r in self.results)

        latencies = [r.end_time - r.start_time for r in self.results if r.outcome == "success"]
        n_within_slo = sum(1 for lat in latencies if lat <= self.slo_target_seconds)
        p99 = quantiles(latencies, n=100)[98] if len(latencies) >= 100 else (
            max(latencies) if latencies else 0.0
        )

        stabilization = self._stabilization_seconds()

        return {
            "policy": self.policy,
            "root_requests": n_root,
            "successes": n_success,
            "expired": n_expired,
            "total_attempts": total_attempts,
            "retry_amplification": total_attempts / n_root if n_root else 0.0,
            "completion_rate": n_success / n_root if n_root else 0.0,
            "slo_goodput": n_within_slo / n_root if n_root else 0.0,
            "p99_latency_seconds": round(p99, 3),
            "stabilization_seconds": stabilization,
        }

    def _stabilization_seconds(self) -> float:
        """Time from end-of-injection until amplification-per-bucket falls under 1.2x."""
        buckets = sorted(self.attempts_by_bucket.keys())
        for t in buckets:
            if t < self.injection_end:
                continue
            attempts = self.attempts_by_bucket.get(t, 0)
            roots = self.roots_by_bucket.get(t, 0) or 1
            if attempts / roots < 1.2:
                return round(t - self.injection_end, 2)
        return round(self.duration - self.injection_end, 2)
