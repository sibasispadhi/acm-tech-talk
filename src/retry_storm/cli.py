"""CLI entry point: run one policy or all three, dump JSON to experiments/results/."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .metrics import RunMetrics
from .policies import POLICIES
from .simulator import SimConfig, Simulator

RESULTS_DIR = Path(__file__).resolve().parents[2] / "experiments" / "results"


def _metrics_to_dict(m: RunMetrics) -> dict:
    return {
        "summary": m.summary(),
        "config": {
            "policy": m.policy,
            "injection_start": m.injection_start,
            "injection_end": m.injection_end,
            "duration": m.duration,
        },
        "results": [asdict(r) for r in m.results],
        "queue_depth": m.queue_depth,
        "attempts_by_bucket": m.attempts_by_bucket,
        "roots_by_bucket": m.roots_by_bucket,
    }


def run_one(policy_name: str, config: SimConfig) -> RunMetrics:
    policy = POLICIES[policy_name]
    sim = Simulator(config, policy)
    return sim.run()


def main() -> None:
    parser = argparse.ArgumentParser(description="Retry-storm simulator.")
    parser.add_argument("--policy", choices=list(POLICIES) + ["all"], default="all")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument("--rate", type=float, default=40.0,
                        help="Root-request arrival rate per second.")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    policies = list(POLICIES) if args.policy == "all" else [args.policy]

    for pname in policies:
        config = SimConfig(
            duration=args.duration,
            arrival_rate_per_sec=args.rate,
            seed=args.seed,
        )
        metrics = run_one(pname, config)
        out_path = RESULTS_DIR / f"{pname}.json"
        out_path.write_text(json.dumps(_metrics_to_dict(metrics), indent=2))
        s = metrics.summary()
        print(f"\n=== {pname} ===")
        print(f"  root requests       : {s['root_requests']}")
        print(f"  completions         : {s['successes']}  ({100*s['completion_rate']:.1f}%)")
        print(f"  SLO goodput (<{metrics.slo_target_seconds}s) : {100*s['slo_goodput']:.1f}%")
        print(f"  expired workflows   : {s['expired']}")
        print(f"  total attempts      : {s['total_attempts']}")
        print(f"  retry amplification : {s['retry_amplification']:.2f}x")
        print(f"  p99 latency         : {s['p99_latency_seconds']*1000:.0f} ms")
        print(f"  stabilization       : {s['stabilization_seconds']}s after injection ends")
        print(f"  -> wrote {out_path.relative_to(RESULTS_DIR.parents[1])}")


if __name__ == "__main__":
    main()
