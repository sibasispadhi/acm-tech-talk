"""Service model: capacity + latency + failure injection.

Each service has a fixed concurrency limit. Attempts beyond that limit queue.
Latency is drawn from a normal distribution plus optional injected degradation.
"""

from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field


@dataclass
class LatencyProfile:
    """Base latency in seconds. Add `inject_extra` during degradation windows."""

    mean: float
    std: float
    inject_extra: float = 0.0  # extra seconds added while injection is active
    fail_prob_base: float = 0.005    # steady-state noise
    fail_prob_under_injection: float = 0.35

    def sample_latency(self, rng: random.Random, injecting: bool) -> float:
        base = max(0.001, rng.gauss(self.mean, self.std))
        return base + (self.inject_extra if injecting else 0.0)

    def sample_failure(self, rng: random.Random, injecting: bool) -> bool:
        p = self.fail_prob_under_injection if injecting else self.fail_prob_base
        return rng.random() < p


@dataclass
class Service:
    name: str
    max_concurrent: int
    latency: LatencyProfile
    local_retry_limit: int
    timeout: float = 1.5  # per-attempt timeout — attempts longer than this fail

    inflight: int = 0
    queue: deque = field(default_factory=deque)  # waiting attempts
    queue_depth_samples: list[tuple[float, int]] = field(default_factory=list)

    @property
    def overload_signal(self) -> float:
        """0.0 = idle, 1.0 = queue equals capacity, >1 = overwhelmed."""
        return len(self.queue) / max(1, self.max_concurrent)

    def can_admit(self) -> bool:
        return self.inflight < self.max_concurrent

    def sample_depth(self, now: float) -> None:
        self.queue_depth_samples.append((now, self.inflight + len(self.queue)))
