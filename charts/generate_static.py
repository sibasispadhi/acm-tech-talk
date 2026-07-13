"""Generate static PNG charts for slides 14, 15, 16.

Reads experiments/results/*.json and writes charts/output/*.png.
Run after the simulator has produced results.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments" / "results"
OUT = ROOT / "charts" / "output"
OUT.mkdir(parents=True, exist_ok=True)

# Consistent colors across all charts. Slide-friendly (color-blind safe-ish).
COLORS = {
    "independent":   "#d62728",  # red — the disaster policy
    "backoff":       "#ff7f0e",  # orange — better but not enough
    "shared_budget": "#2ca02c",  # green — the win
}
LABELS = {
    "independent":   "Independent retries",
    "backoff":       "Backoff + jitter",
    "shared_budget": "Shared budget + deadline",
}

plt.rcParams.update({
    "font.size": 12,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.dpi": 140,
    "savefig.bbox": "tight",
})

# Legends placed below the chart so they never obscure the data.
LEGEND_KW = dict(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.15),
    ncol=3,
    frameon=False,
    fontsize=11,
)


def _load_all() -> dict[str, dict]:
    data = {}
    for name in ("independent", "backoff", "shared_budget"):
        p = RESULTS / f"{name}.json"
        if p.exists():
            data[name] = json.loads(p.read_text())
    return data


def _series_amplification(bucketed_attempts: dict, bucketed_roots: dict):
    times = sorted(float(t) for t in bucketed_attempts.keys())
    xs, ys = [], []
    for t in times:
        attempts = bucketed_attempts[str(t)] if str(t) in bucketed_attempts else bucketed_attempts.get(t, 0)
        roots = bucketed_roots.get(str(t), bucketed_roots.get(t, 0)) or 1
        xs.append(t)
        ys.append(attempts / roots)
    return xs, ys


def _shade_injection(ax, cfg):
    ax.axvspan(cfg["injection_start"], cfg["injection_end"],
               color="#ffcccc", alpha=0.35, label="_nolegend_")
    ax.text(
        (cfg["injection_start"] + cfg["injection_end"]) / 2,
        ax.get_ylim()[1] * 0.95,
        "latency injection",
        ha="center", va="top", fontsize=10, color="#a00", alpha=0.9,
    )


def chart_amplification_over_time(data: dict) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    cfg = next(iter(data.values()))["config"]
    for name, blob in data.items():
        xs, ys = _series_amplification(blob["attempts_by_bucket"], blob["roots_by_bucket"])
        ax.plot(xs, ys, label=LABELS[name], color=COLORS[name], linewidth=2)
    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Attempts per root request (bucketed)")
    ax.set_title("Retry amplification over time")
    ax.set_ylim(bottom=0)
    _shade_injection(ax, cfg)
    ax.legend(**LEGEND_KW)
    out = OUT / "amplification_over_time.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  wrote {out.relative_to(ROOT)}")


def chart_queue_depth_storm(data: dict) -> None:
    """Slide-5 anchor: queue depth at the bottleneck under IndependentPolicy."""
    if "independent" not in data:
        return
    fig, ax = plt.subplots(figsize=(10, 5))
    blob = data["independent"]
    samples = blob["queue_depth"]["risk_service"]
    xs = [s[0] for s in samples]
    ys = [s[1] for s in samples]
    ax.plot(xs, ys, color=COLORS["independent"], linewidth=2, label="risk_service depth")
    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("In-flight + queued at risk_service")
    ax.set_title("What a retry storm looks like  (independent retries)")
    ax.set_ylim(bottom=0)
    _shade_injection(ax, blob["config"])
    ax.legend(**{**LEGEND_KW, "ncol": 1})
    out = OUT / "storm_shape.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  wrote {out.relative_to(ROOT)}")


def chart_queue_depth_comparison(data: dict) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    cfg = next(iter(data.values()))["config"]
    for name, blob in data.items():
        samples = blob["queue_depth"]["risk_service"]
        xs = [s[0] for s in samples]
        ys = [s[1] for s in samples]
        ax.plot(xs, ys, color=COLORS[name], label=LABELS[name], linewidth=2)
    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Depth at bottleneck (risk_service)")
    ax.set_title("Bottleneck depth: policy comparison")
    ax.set_ylim(bottom=0)
    _shade_injection(ax, cfg)
    ax.legend(**LEGEND_KW)
    out = OUT / "queue_depth_comparison.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  wrote {out.relative_to(ROOT)}")


def chart_headline_bars(data: dict) -> None:
    """Slide-16 payoff: 4-panel bar chart of the headline metrics."""
    names = list(data.keys())
    summaries = {n: data[n]["summary"] for n in names}

    fig, axes = plt.subplots(1, 4, figsize=(15, 4.5))
    metrics = [
        ("retry_amplification", "Retry amplification (x)", 1.0),
        ("p99_latency_seconds", "p99 latency (s)", 1.0),
        ("slo_goodput", "SLO goodput (fraction)", 1.0),
        ("expired", "Expired workflows", 1.0),
    ]
    for ax, (key, title, scale) in zip(axes, metrics):
        vals = [summaries[n][key] * scale for n in names]
        colors = [COLORS[n] for n in names]
        bars = ax.bar([LABELS[n] for n in names], vals, color=colors)
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=20)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(),
                    f"{v:.2f}" if isinstance(v, float) else f"{v}",
                    ha="center", va="bottom", fontsize=10)
        ax.set_ylim(bottom=0, top=max(vals) * 1.20 if max(vals) > 0 else 1)
    fig.suptitle("Headline metrics: independent vs backoff vs shared budget",
                 fontsize=14, y=1.02)
    out = OUT / "headline_metrics.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  wrote {out.relative_to(ROOT)}")


def main() -> None:
    data = _load_all()
    if not data:
        raise SystemExit("No results found. Run `retry-storm --policy all` first.")
    print("Generating slide charts...")
    chart_amplification_over_time(data)
    chart_queue_depth_storm(data)
    chart_queue_depth_comparison(data)
    chart_headline_bars(data)
    print("Done.")


if __name__ == "__main__":
    main()
