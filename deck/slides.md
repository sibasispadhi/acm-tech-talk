---
marp: true
theme: default
paginate: true
size: 16:9
header: '![height:36px](assets/acm-logo.svg) &nbsp;&nbsp;ACM TechTalks &nbsp;·&nbsp; July 16, 2025'
footer: 'Sibasis Padhi &nbsp;·&nbsp; Walmart Global Tech'
style: |
  :root {
    --wm-blue: #0071dc;
    --wm-yellow: #ffc220;
    --acm-blue: #0033a0;
    --ink: #1a1a1a;
    --muted: #5f6368;
    --red: #c62828;
    --green: #2e7d32;
  }
  section {
    font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
    color: var(--ink);
    padding: 44px 60px 32px;
    font-size: 20px;
    line-height: 1.45;
  }
  section > h1:first-child,
  section > h2:first-child { margin-top: 0 !important; }
  h1 { color: var(--acm-blue); font-size: 30px; margin-bottom: 8px; margin-top: 0; }
  h2 { color: var(--acm-blue); font-size: 24px;
       border-bottom: 2px solid var(--wm-yellow); padding-bottom: 4px;
       margin-bottom: 14px; margin-top: 0; }
  h3 { color: var(--acm-blue); font-size: 20px; margin: 8px 0 4px; }
  p, li { font-size: 18px; margin: 4px 0; }
  strong { color: var(--acm-blue); }
  code { background: #f4f6f8; padding: 1px 5px; border-radius: 3px; font-size: 0.88em; }
  pre { background: #0e1116; color: #e6edf3; padding: 12px 14px; border-radius: 6px;
        font-size: 14px; line-height: 1.35; overflow-x: auto; }
  blockquote { border-left: 3px solid var(--wm-yellow); color: var(--muted);
               font-style: italic; font-size: 18px; margin: 8px 0; padding-left: 12px; }
  table { border-collapse: collapse; margin: 10px auto; font-size: 15px; }
  th { background: var(--acm-blue); color: white; padding: 6px 12px; font-weight: 600; }
  th strong, th b { color: white; }        /* keep bolded header text readable */
  td { padding: 6px 12px; border-bottom: 1px solid #e0e0e0; }
  .callout {
    background: #fff8dc; border-left: 4px solid var(--wm-yellow);
    padding: 10px 14px; margin: 10px 0; border-radius: 3px; font-size: 17px;
  }
  .win  { color: var(--green); font-weight: 700; }
  .lose { color: var(--red); font-weight: 700; }
  .center { text-align: center; }
  .small { font-size: 13px; color: var(--muted); }
  header, footer {
    color: var(--muted); font-size: 12px;
  }
  header img { vertical-align: middle; }
  section::after { color: var(--muted); font-size: 12px; }  /* page number */
---

<!-- _paginate: false -->
<!-- _header: '' -->
<!-- _footer: '' -->
<!-- _class: title -->

<style scoped>
  section.title { text-align: center; padding-top: 90px; }
  section.title img { margin-bottom: 32px; }
  section.title h1 { font-size: 42px; margin: 0 0 12px; }
  section.title h3 { font-size: 22px; color: var(--muted); font-weight: 400; margin: 0 0 60px; }
  section.title .who { font-size: 20px; margin-top: 40px; }
  section.title .meta { font-size: 15px; color: var(--muted); margin-top: 8px; }
</style>

![height:80px](assets/acm-logo.svg)

# Preventing Retry Storms in AI-Assisted Microservices

### End-to-end retry control for stable distributed systems

<div class="who"><b>Sibasis Padhi</b> &nbsp;·&nbsp; Staff Software Engineer, Walmart Global Tech</div>
<div class="meta">ACM TechTalks &nbsp;·&nbsp; July 16, 2025 &nbsp;·&nbsp; Moderated by Anusha Nerella</div>

<!--
Speaker notes:
Open with intent. Say verbatim:
"This talk is about retries as a load-generating action."
Retries are usually framed as recovery. Today we frame them as generation.
Timing: 60s.
-->

---

## The claim

> Retries recover transient failures.
> During overload, retries **amplify** failure.

- Retries are useful when spare capacity exists.
- Retries are dangerous when the dependency is already saturated.
- AI-assisted systems add another decision layer that can **retry, replan, or invoke tools**.

<div class="callout">
The problem is not one retry. The problem is <b>independent retry decisions
at every layer</b> against the same degraded dependency.
</div>

<!--
This is slide 2 + 3 folded together. Buy back 60 seconds for the demo later.
Define "retry storm" verbally: uncontrolled repeated work against a degraded dependency.
Timing: 2 min.
-->

---

## Why this matters now

**AI-assisted operations can react faster than humans.**

An autonomous agent may:

- Retry a failed tool call
- Replan and invoke a *different* tool
- Restart a workflow it thinks is stuck
- Trigger remediation actions

<div class="callout">
Every one of these is a <b>local</b> decision that can be correct in isolation
and catastrophic in aggregate.
</div>

**Key line:** *An AI action can be locally reasonable and globally harmful.*

<!--
This is your differentiator vs. every "retry patterns" talk on YouTube.
Timing: 2 min.
-->

---

## One clean example: financial approval

```
User ──▶ Approval Agent ──▶ Risk Service ──▶ Data Store
           (LLM tool call)     (bottleneck)       (writes)
```

**Failure mode:** Risk service latency jumps (GC, hot partition, dependency slow).

Then, without coordination:

| Layer | What it does on failure |
|-------|-------------------------|
| Agent tool wrapper | Retries the tool call **3×** |
| Approval HTTP client | Retries the RPC **2×** |
| Service mesh | Retries the upstream call **2×** |
| DB driver | Retries the connection **2×** |

**Worst case: one user request → up to 24 downstream attempts.**

<!--
The math on the last line is the shock moment. 3 × 2 × 2 × 2 = 24.
Nobody configured "24". Every layer thought it was being careful.
Timing: 2 min.
-->

---

## Shape of a storm

![w:1000](../charts/output/storm_shape.png)

<div class="small center">
Bottleneck queue depth (<code>risk_service</code>) under independent retries.
Latency injection window shaded. Baseline: ~5 in-flight. Peak: ~220. Capacity: 20 slots.
</div>

<!--
Play the animated dashboard here: dashboard/storm_shape.html
Point at the linear ramp: "This is what retry amplification looks like on a Grafana chart at 2am."
Then say: "The dependency wasn't broken. It was slow. The retries broke it."
Timing: 90s.
-->

---

## How retry storms form

$$
\text{Effective Load} = \lambda_0 \times A \;\; \geq \;\; \mu
$$

- $\lambda_0$ — original request rate
- $A$ — retry amplification (attempts / root request)
- $\mu$ — degraded capacity

<div class="callout">
When <b>A · λ<sub>0</sub> ≥ μ</b>, the queue can't drain.
More attempts arrive than the system can process → depth grows without bound.
</div>

Google SRE calls this **overload-driven positive feedback** — a cascading failure mode.
The fix is to **cap A** and to **shed early** when μ drops.

<!--
Say the math in English first: "When retries push effective load above degraded capacity,
the system can't drain. That's the storm."
Then show the formula. Don't linger on notation.
Timing: 2 min.
-->

---

## Every layer thinks it is safe

| Layer                  | Local policy               | Combined effect |
|------------------------|----------------------------|-----------------|
| Agent tool wrapper     | Retry tool call 3×         | ×3 |
| Service HTTP client    | Retry API 2×               | ×2 |
| Service mesh (Envoy)   | Retry gateway call 2×      | ×2 |
| DB client              | Retry connection 2×        | ×2 |

**Each policy is bounded locally. The workflow is not bounded end-to-end.**

<div class="callout">
Local safety ≠ global safety. This is the core failure of layered retry design.
</div>

<!--
Slide 7 in the spine. Reinforce the multiplication.
Timing: 90s.
-->

---

## Backoff helps. It is not enough.

**Known controls:**

- **Exponential backoff** — spreads retries across time
- **Jitter** — reduces synchronization across clients
- **Retry throttling** — caps attempts per rolling window
- **Deadlines** — stops useless work

<div class="callout">
gRPC and AWS Architecture Blog both document these well.
<br><br>
But none of them <b>coordinate across the layers</b> of a call chain.
Each layer still decides independently.
</div>

<!--
Keep this to ~60s. Audience knows this stuff. Don't linger.
Set up the pivot: "Coordination requires shared context."
Timing: 60s.
-->

---

## Contribution: end-to-end retry admission

**Every retry consumes the same workflow-level budget and deadline.**

```python
@dataclass
class WorkflowContext:
    workflow_id:        str
    budget_remaining:   int     # attempts left across the entire workflow
    absolute_deadline:  float   # monotonic seconds; hard stop
    criticality:        str     # "critical" | "normal" | "best_effort"
    attempt_history:    list[AttemptRecord]
```

- Ship it as request headers (`x-workflow-budget`, `x-workflow-deadline`).
- Every hop — service, mesh, agent tool call — reads and decrements it.
- Every layer sees the **same** truth about how much work is left to spend.

<!--
This is your original contribution. Slide 9 in the spine.
The struct is real code from the demo. Screenshot-friendly.
Say: "The point isn't the exact field list. The point is that ONE context travels
with the request from user through agent through database."
Timing: 2 min.
-->

---

## Admission rule: when is another attempt allowed?

**Ask six questions before every retry:**

1.  Failure is transient (not a 4xx, not a validation error)
2.  Operation is idempotent or safely repeatable
3.  **Workflow budget remains** (`budget_remaining > 0`)
4.  **Workflow deadline remains** (`now < absolute_deadline`)
5.  Dependency is not overloaded (`overload_signal < threshold`)
6.  Same failed action has not already repeated

<div class="callout">
Decision: <b>retry</b> · <b>degrade</b> · <b>fail fast</b> · <b>escalate</b>
<br>
Not just "retry vs. give up". Four outcomes. This is the practitioner takeaway.
</div>

<!--
Slide 10. Frame the checklist as: "Six admission gates. Fail any of them, no retry."
Emphasize items 3, 4, 5 — those are the ones that most systems get wrong.
Timing: 2 min.
-->

---

## The agent proposes. The policy admits.

```
┌─────────────┐   proposes    ┌──────────────────────┐   admits    ┌──────────┐
│  AI Agent   │──────────────▶│ Deterministic retry  │────────────▶│ Service  │
│ (LLM plans, │               │ gate (admission rule)│             │ or tool  │
│  may retry) │◀──────────────│                      │◀────────────│  call    │
└─────────────┘   decision    └──────────────────────┘   result    └──────────┘
```

- The **agent** may want to retry, replan, or fall back.
- The **admission gate** decides whether the environment can absorb the action.
- The gate is **deterministic**, **auditable**, and **outside the model**.

<div class="callout">
This is your defense against "why trust AI to prevent AI-driven failure?"
<br>
Answer: <b>The safety boundary is outside the model.</b>
</div>

<!--
Slide 11. This is the money slide for the AI-ops angle.
Analogy: think of it as a mesh policy for agent actions. Agents propose; policy enforces.
Timing: 2.5 min.
-->

---

## Where enforcement lives

**The budget must travel with the request context.** Enforcement points:

| Component | Enforcement responsibility |
|-----------|----------------------------|
| **Gateway / service mesh** | Reject retries that would exceed workflow budget |
| **Client library** | Decrement budget on each attempt |
| **Workflow engine** | Compute initial budget + deadline from SLO |
| **Agent tool wrapper** | Same admission check as any other client |
| **Telemetry** | Expose `overload_signal` per dependency |

<div class="callout">
Do <b>not</b> put admission logic in the LLM. Put it in the tool wrapper.
</div>

<!--
Slide 12. Practical implementation guidance.
Timing: 90s.
-->

---

## Experiment: controlled degradation test

**Setup:**
- 3-service workflow: `Approval → Risk → Data Store`
- Synthetic AI-agent tool call at the front
- Load: 50 root req/sec for 40 seconds
- Latency injection at Risk service: t ∈ [8s, 24s]
- Failure probability rises from 0.5% → 55% during injection

**Compare three policies:**
1. **Independent retries** — every layer decides in isolation
2. **Backoff + jitter** — same limits, spread over time
3. **Shared budget + deadline** — workflow-scoped admission

**Metrics:** amplification, p99 latency, **SLO goodput**, expired workflows, stabilization.

<div class="small">
Full simulator + charts + dashboards: <b>github.com/&lt;you&gt;/retry-storm-demo</b>
</div>

<!--
Slide 13. Set expectations for the audience: this is a reproducible demo,
not a marketing benchmark. Code is public.
Timing: 90s.
-->

---

## Retry amplification over time

![w:1000](../charts/output/amplification_over_time.png)

<div class="small center">
Attempts per root request, bucketed by 500 ms.
Independent (red) and backoff (orange) climb together during injection.
Shared budget (green) stays bounded.
</div>

<!--
Slide 14. Point out: backoff spreads pain across time but doesn't reduce total pain.
Only shared budget bounds the effective load.
Timing: 90s.
-->

---

## Goodput ≠ throughput

**Completed late work is still wasted work.** — Google SRE

<div class="center">

| Policy | Completions | **SLO goodput (<1.5s)** | p99 latency |
|--------|-------------|-------------------------|-------------|
| Independent retries        | 81.1%   | <span class="lose">51.4%</span> | 4400 ms |
| Backoff + jitter           | 80.8%   | <span class="lose">50.2%</span> | 4333 ms |
| **Shared budget + deadline** | 76.2% | <span class="win">72.3%</span> | <span class="win">2521 ms</span> |

</div>

<div class="callout">
Independent retries have <b>higher raw completion</b> — but 40% of those
completions miss the 1.5s SLO. They're user-visible failures dressed as successes.
</div>

<!--
Slide 15. This is the nuance moment.
Say: "Look at the completion column — independent wins on paper. Now look at goodput.
Would you rather ship 81% of requests with a 4.4-second tail, or 76% of requests
where 72% are on time?"
Timing: 2.5 min.
-->

---

## Results summary

<div class="center">

| Metric | Independent | Backoff | **Shared budget** |
|--------|-------------|---------|-------------------|
| Retry amplification    | 3.07× | 3.07× | <span class="win">2.87×</span> |
| p99 latency            | 4400 ms | 4333 ms | <span class="win">2521 ms  (−43%)</span> |
| SLO goodput (<1.5s)    | 51.4% | 50.2% | <span class="win">72.3%  (+21 pp)</span> |
| Expired workflows      | 146 | 156 | <span class="win">8  (−95%)</span> |
| Bottleneck peak depth  | ~220 | ~230 | <span class="win">~52  (−77%)</span> |

</div>

![bg right:35% w:450](../charts/output/queue_depth_comparison.png)

<!--
Slide 16. Land the plane. This is the numeric proof for the thesis.
The queue-depth chart on the right IS the story: red and orange grow linearly,
green plateaus.
Live: switch to full_dashboard.html for the interactive version.
Timing: 3 min.
-->

---

## What this does NOT solve

-  Bad capacity planning (μ is too small in the first place)
-  Incorrect timeout values (per-hop timeout > workflow deadline)
-  Non-idempotent operations (retries create duplicate state)
-  Missing overload signals (the gate needs `overload_signal` from telemetry)
-  Poorly scoped agent authority (agent invents new call graphs the gate never saw)

<div class="callout">
Shared budget + deadline is a <b>control-plane fix</b>.
It does not compensate for a broken data plane or a mis-designed workflow.
</div>

<!--
Slide 17. Earns credibility. Say: "I do not believe this technique is a silver bullet."
Timing: 90s.
-->

---

## Three takeaways

<br>

### 1. Retries are load, not free recovery.

### 2. Local retry limits do not bound workflow amplification.

### 3. AI-agent tool calls must share the same retry budget and deadline as the services they invoke.

<br>

<div class="callout center">
<b>Reliable autonomy requires bounded action.</b>
</div>

<br>

<div class="small center">
Simulator, charts, dashboards, deck: <b>github.com/&lt;you&gt;/retry-storm-demo</b>
<br>
Questions? Discourse discussion continues at learning.acm.org.
</div>

<!--
Slide 18. Close strong. Read the three lines slowly.
Then land: "Reliable autonomy requires bounded action."
Pause. Turn it over to Anusha for Q&A.
Timing: 90s + Q&A.
-->
