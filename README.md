# Preventing Retry Storms in AI-Assisted Microservices

Companion repository for the [ACM TechTalk](https://learning.acm.org/techtalks) on
**July 16, 2026** by Sibasis Padhi (Walmart Global Tech), moderated by Anusha Nerella.

> **Thesis:** One logical request should carry **one retry budget** and **one absolute deadline**
> across services, infrastructure, and AI-agent tool calls.

This repo contains:

- A deterministic **discrete-event simulator** that reproduces a realistic retry-storm scenario
  across a 3-service financial-approval workflow with a synthetic AI-agent tool call.
- Three retry policies to compare: `independent`, `backoff+jitter`, and `shared_budget+deadline`.
- **Static charts** (matplotlib PNGs) for slides.
- **Live HTML dashboards** (Chart.js) for demo moments during the talk.
- The full **18-slide Marp deck** with speaker notes.

---

## TL;DR — headline numbers from the simulator

Same workload, same failure injection, only the retry policy differs:

| Metric                   | Independent | Backoff | **Shared budget** |
|--------------------------|-------------|---------|-------------------|
| Retry amplification      | 3.07x       | 3.07x   | **2.87x**         |
| p99 latency              | 4400 ms     | 4333 ms | **2521 ms (-43%)**|
| SLO goodput (<1.5s)      | 51.4%       | 50.2%   | **72.3% (+21pp)** |
| Expired workflows        | 146         | 156     | **8 (-95%)**      |
| Bottleneck peak depth    | ~220        | ~230    | **~52 (-77%)**    |

The bottleneck-depth chart alone tells the story:

![](charts/output/queue_depth_comparison.png)

---

## Quick start

```bash
make install     # create .venv and install package
make sim         # run all 3 policies (~1 second)
make charts      # regenerate static PNGs for slides
make serve       # start local server, open both live dashboards
make deck        # render Marp slide deck to HTML
```

Or step-by-step without make:

```bash
uv venv && uv pip install -e .
.venv/bin/retry-storm --policy all
.venv/bin/python charts/generate_static.py
.venv/bin/python dashboard/serve.py
```

---

## Project layout

```
acm-tech-talk/
├── src/retry_storm/
│   ├── context.py          # WorkflowContext dataclass (the slide-9 artifact)
│   ├── policies.py         # Independent / Backoff / SharedBudget strategies
│   ├── services.py         # Capacity + latency model per service
│   ├── metrics.py          # Amplification, p99, SLO goodput, expired, stabilization
│   ├── simulator.py        # Discrete-event engine
│   └── cli.py              # `retry-storm` entry point
├── charts/
│   └── generate_static.py  # -> charts/output/*.png for slides
├── dashboard/
│   ├── storm_shape.html    # Slide 5 anchor: "what a storm looks like"
│   ├── full_dashboard.html # Slide 16 finale: 4-panel policy comparison
│   └── serve.py            # localhost launcher
├── deck/
│   └── slides.md           # 18-slide Marp deck with speaker notes
├── experiments/results/    # Simulator output (JSON, gitignored)
└── Makefile
```

Every source file is under 250 lines. Read them.

---

## How the demo works

The simulator uses **discrete-event simulation** rather than real asyncio, so:

- Runs deterministically given the same seed
- 40 seconds of simulated time completes in ~500 ms of wall time
- No flakiness, no docker, no mesh to babysit during a live talk

Scenario (`SimConfig`):

- 3 services: `approval_agent` (LLM tool wrapper), `risk_service` (bottleneck), `data_store`
- Load: 50 root req/sec for 40 seconds
- Latency injected at `risk_service` during t=8s..24s (mean +300ms, fail_prob 0.5% -> 55%)
- Deadline: 3.0s per workflow, SLO target: 1.5s

The `WorkflowContext` struct is passed through every hop. Under `SharedBudgetPolicy`
it's decremented on each attempt and consulted before every retry via the six-item
admission checklist in `policies.py`.

---

## Rendering the slides

Marp CLI (needs Node):

```bash
npx --yes @marp-team/marp-cli@latest deck/slides.md --html --output deck/slides.html
# or PDF:
npx --yes @marp-team/marp-cli@latest deck/slides.md --pdf --allow-local-files
```

Or use the [Marp for VS Code](https://marketplace.visualstudio.com/items?itemName=marp-team.marp-vscode)
extension for live preview and PDF export.

Slides embed PNGs from `charts/output/` — regenerate with `make charts` after any
tuning changes to the simulator.

---

## License

MIT. See `LICENSE`.

## Talk

- **Title:** Preventing Retry Storms in AI-Assisted Microservices
- **Date:** Thursday, July 16, 2026, 12:00 PM ET / 16:00 UTC
- **Speaker:** Sibasis Padhi, Staff Software Engineer, Walmart Global Tech
- **Moderator:** Anusha Nerella (ACM Practitioner Board)
- **Register / recording:** [learning.acm.org](https://learning.acm.org/techtalks)
