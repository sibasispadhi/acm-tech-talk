---
marp: true
theme: acm
paginate: true
size: 16:9
header: '![](assets/acm-techtalks.png) &nbsp;&nbsp;July 16, 2025'
footer: 'Sibasis Padhi'
---

<!-- _paginate: false -->
<!-- _class: title -->

![](assets/acm-techtalks.png)

# Preventing Retry Storms in AI-Assisted Microservices

### End-to-end retry control for stable distributed systems

<div class="who"><b>Sibasis Padhi</b> &nbsp;·&nbsp; Staff Software Engineer</div>
<div class="meta">ACM TechTalks &nbsp;·&nbsp; July 16, 2025 &nbsp;·&nbsp; Moderated by Anusha Nerella</div>

<!--
Speaker notes:
Open with intent. Say verbatim:
"This talk is about retries as a load-generating action."
Retries are usually framed as recovery. Today we frame them as generation.
Timing: 60s.
-->

---

<!-- _class: intro -->

<div class="intro-grid">

  <div class="intro-left">
    <img class="intro-headshot" src="assets/sibasis-headshot.jpg" alt="Sibasis Padhi">
    <div class="intro-name">Sibasis Padhi</div>
    <div class="intro-title">Staff Software Engineer</div>
    <div class="intro-badges">
      <span class="badge badge-forbes">Forbes Tech Council</span>
      <span class="badge badge-ieee">IEEE Speaker</span>
      <span class="badge badge-acm">ACM TechTalks</span>
    </div>
    <div class="intro-creds">
      <p> Forbes Tech Council — Troubleshooting &amp; Debugging Group Leader</p>
      <p> IEEE Cloud Summit · IEEE Ozark Section · Cloud Convergence Summit</p>
      <p> Cloud performance · Distributed systems · Agentic AI governance</p>
    </div>
    <div class="intro-contact">
      <b>linkedin.com/in/sibasis-padhi</b>
    </div>
  </div>

  <div class="intro-right">
    <img class="intro-collage" src="assets/speaking-collage.png" alt="Speaking at IEEE Cloud Summit, IEEE Ozark Section, and other conferences">
    <div class="intro-collage-caption">Speaking at IEEE Cloud Summit · IEEE Ozark Section · Cloud Convergence Summit</div>
  </div>

</div>

<!--
Slide 1b: Speaker intro. 30 SECONDS MAX. Do not dwell.
Mention Forbes and IEEE only to establish credibility on reliability / distributed systems.
End with: "But enough about me — let's get into the problem."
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

<div class="state-strip">
  <div class="state-card state-ok">
    <div class="state-label">Normal</div>
    <div class="state-body">1 request &rarr; 1 attempt</div>
    <div class="state-outcome">recovery is free</div>
  </div>
  <div class="state-card state-warn">
    <div class="state-label">Slow</div>
    <div class="state-body">1 request &rarr; 2-3 attempts</div>
    <div class="state-outcome">retry usually succeeds</div>
  </div>
  <div class="state-card state-bad">
    <div class="state-label">Overloaded</div>
    <div class="state-body">1 request &rarr; N &times; attempts</div>
    <div class="state-outcome">retries deepen the failure</div>
  </div>
</div>

<!--
This is slide 2 + 3 folded together. Buy back 60 seconds for the demo later.
Define "retry storm" verbally: uncontrolled repeated work against a degraded dependency.
Point at the strip during the third bullet: "Same code path. Only difference is capacity."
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

<div class="cadence-strip">
  <div class="cadence-card cadence-human">
    <div class="cadence-label">Human on-call</div>
    <div class="cadence-time">~5 min per decision</div>
    <div class="cadence-flow">alert &rarr; dashboard &rarr; decide &rarr; retry</div>
    <div class="cadence-count">1&ndash;2 retry decisions / incident</div>
  </div>
  <div class="cadence-card cadence-agent">
    <div class="cadence-label">AI agent</div>
    <div class="cadence-time">~2 sec per decision</div>
    <div class="cadence-flow">fail &rarr; retry &rarr; fail &rarr; replan &rarr; retry &rarr; escalate</div>
    <div class="cadence-count">8&ndash;20 retry decisions / incident</div>
  </div>
</div>

<!--
This is your differentiator vs. every "retry patterns" talk on YouTube.
Point at the two cards on the key line: "Same incident. Different cadence. That's the delta."
Timing: 2 min.
-->

---

## One clean example: financial approval

<div class="flow-diagram">
  <div class="flow-node flow-node-user">
    <div class="flow-node-title">User</div>
    <div class="flow-node-sub">submits request</div>
  </div>
  <div class="flow-arrow">&rarr;</div>
  <div class="flow-node flow-node-agent">
    <div class="flow-node-title">Approval Agent</div>
    <div class="flow-node-sub">LLM tool call</div>
  </div>
  <div class="flow-arrow">&rarr;</div>
  <div class="flow-node flow-node-bottleneck">
    <div class="flow-node-title">Risk Service</div>
    <div class="flow-node-sub">bottleneck</div>
  </div>
  <div class="flow-arrow">&rarr;</div>
  <div class="flow-node flow-node-store">
    <div class="flow-node-title">Data Store</div>
    <div class="flow-node-sub">writes</div>
  </div>
</div>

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

![w:880](../charts/output/storm_shape.png)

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

<div class="callout">
A retry storm is a <b>positive-feedback loop</b>: failure triggers retries,
retries add load, and the added load creates more failure.
</div>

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

<div class="loop-diagram">
  <div class="loop-node loop-node-fail">Failure</div>
  <div class="loop-arrow">&rarr;</div>
  <div class="loop-node loop-node-retry">+ Retries</div>
  <div class="loop-arrow">&rarr;</div>
  <div class="loop-node loop-node-load">+ Load</div>
  <div class="loop-arrow">&rarr;</div>
  <div class="loop-node loop-node-fail2">Longer failure</div>
  <div class="loop-return">&#x21ba; runaway</div>
</div>

<!--
Say the math in English first: "When retries push effective load above degraded capacity,
the system can't drain. That's the storm."
Then show the formula. Don't linger on notation.
Timing: 2 min.
-->

---

## Nobody sees the whole workflow

**Each layer only knows its immediate downstream. No layer holds the full picture.**

<div class="visibility-grid">
  <div class="vg-row vg-header">
    <div class="vg-label">The workflow</div>
    <div class="vg-node on">Agent</div>
    <div class="vg-node on">Client</div>
    <div class="vg-node on">Mesh</div>
    <div class="vg-node on">DB</div>
  </div>
  <div class="vg-row">
    <div class="vg-label">Agent sees</div>
    <div class="vg-node self">Agent</div>
    <div class="vg-node on">Client</div>
    <div class="vg-node off">Mesh</div>
    <div class="vg-node off">DB</div>
  </div>
  <div class="vg-row">
    <div class="vg-label">Client sees</div>
    <div class="vg-node off">Agent</div>
    <div class="vg-node self">Client</div>
    <div class="vg-node on">Mesh</div>
    <div class="vg-node off">DB</div>
  </div>
  <div class="vg-row">
    <div class="vg-label">Mesh sees</div>
    <div class="vg-node off">Agent</div>
    <div class="vg-node off">Client</div>
    <div class="vg-node self">Mesh</div>
    <div class="vg-node on">DB</div>
  </div>
  <div class="vg-row">
    <div class="vg-label">DB sees</div>
    <div class="vg-node off">Agent</div>
    <div class="vg-node off">Client</div>
    <div class="vg-node off">Mesh</div>
    <div class="vg-node self">DB</div>
  </div>
</div>

<div class="callout">
You cannot bound what you cannot see. Coordination requires <b>shared context</b>
— a single truth every layer can read.
</div>

<!--
Slide 8: The information problem. Do NOT repeat slide 5's numbers.
Trace the grid vertically with a laser pointer: "Agent only sees Client. Client only sees Mesh.
Nobody sees the whole thing."
Land: "This is why local safety cannot produce global safety — it's not a design failure, it's a visibility failure."
Sets up slide 9 (the fix = shared workflow t).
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

<div class="contrast-strip">
  <div class="contrast-card contrast-safe">
    <div class="contrast-label">What backoff fixes</div>
    <div class="contrast-rows">
      <div><span class="tick">&#x2713;</span> Spreads retries across time</div>
      <div><span class="tick">&#x2713;</span> De-synchronizes client fleets</div>
      <div><span class="tick">&#x2713;</span> Caps attempts per rolling window</div>
    </div>
  </div>
  <div class="contrast-card contrast-unsafe">
    <div class="contrast-label">What backoff does not fix</div>
    <div class="contrast-rows">
      <div><span class="cross">&#x2717;</span> Reducing total attempts</div>
      <div><span class="cross">&#x2717;</span> Coordinating across layers</div>
      <div><span class="cross">&#x2717;</span> Respecting the workflow deadline</div>
    </div>
  </div>
</div>

<!--
Keep this to ~60s. Audience knows this stuff. Don't linger.
Point at the two panels: "Backoff fixes the timing. It doesn't fix the total."
Set up the pivot: "Coordination requires shared context."
Timing: 60s.
-->

---

## Contribution: end-to-end retry admission

**Every retry consumes the same workflow-level budget and deadline.**

<div class="contrib-grid">

  <div class="contrib-code">

```python
@dataclass
class WorkflowContext:
    workflow_id:        str
    budget_remaining:   int    # attempts left
    absolute_deadline:  float  # monotonic; hard stop
    criticality:        str    # critical | normal | best_effort
    attempt_history:    list[AttemptRecord]
```

  </div>

  <div class="contrib-journey">
    <div class="cj-title">One context, in flight</div>
    <div class="cj-hop">
      <div class="cj-hop-layer">Agent wrapper</div>
      <div class="cj-hop-action">reads &amp; decrements</div>
      <div class="cj-hop-budget"><b>10</b> &rarr; 9</div>
    </div>
    <div class="cj-hop">
      <div class="cj-hop-layer">HTTP client</div>
      <div class="cj-hop-action">reads &amp; decrements</div>
      <div class="cj-hop-budget"><b>9</b> &rarr; 8</div>
    </div>
    <div class="cj-hop">
      <div class="cj-hop-layer">Service mesh</div>
      <div class="cj-hop-action">reads &amp; decrements</div>
      <div class="cj-hop-budget"><b>8</b> &rarr; 7</div>
    </div>
    <div class="cj-hop">
      <div class="cj-hop-layer">DB driver</div>
      <div class="cj-hop-action">reads &amp; decrements</div>
      <div class="cj-hop-budget"><b>7</b> &rarr; 6</div>
    </div>
    <div class="cj-note">Same struct. Same numbers. Every hop.</div>
  </div>

</div>

- Ships as request headers (`x-workflow-budget`, `x-workflow-deadline`).
- Every layer sees the **same** truth about how much work is left to spend.

<div class="wire-strip">
  <div class="wire-label">On the wire</div>
  <pre class="wire-body">POST /risk/score  HTTP/1.1
x-workflow-id:       wf-8a2c9
x-workflow-budget:   7           <span class="wire-note"># decremented at each hop</span>
x-workflow-deadline: 1737051612  <span class="wire-note"># monotonic seconds, hard stop</span>
x-criticality:       critical</pre>
</div>

<!--
This is your original contribution. Slide 9 in the spine.
The struct is real code from the demo. Screenshot-friendly.
Trace the right column top-to-bottom: "Same context. Every layer reads. Every layer decrements. No independent counters."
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

<div class="outcome-strip">
  <div class="outcome-card outcome-retry">
    <div class="outcome-label">Retry</div>
    <div class="outcome-when">All 6 gates pass</div>
    <div class="outcome-what">attempt again, decrement budget</div>
  </div>
  <div class="outcome-card outcome-degrade">
    <div class="outcome-label">Degrade</div>
    <div class="outcome-when">gate 5 trips (overloaded)</div>
    <div class="outcome-what">return partial or cached result</div>
  </div>
  <div class="outcome-card outcome-failfast">
    <div class="outcome-label">Fail fast</div>
    <div class="outcome-when">gate 3 or 4 fails (budget/deadline)</div>
    <div class="outcome-what">reject at boundary, don't call downstream</div>
  </div>
  <div class="outcome-card outcome-escalate">
    <div class="outcome-label">Escalate</div>
    <div class="outcome-when">gate 6 or critical workflow</div>
    <div class="outcome-what">hand off to supervisor or human</div>
  </div>
</div>

<!--
Slide 10. Frame the checklist as: "Six admission gates. Fail any of them, no retry."
Emphasize items 3, 4, 5 — those are the ones that most systems get wrong.
Then point at the four cards: "Four outcomes, each with a trigger and an action. Every outcome is auditable."
Timing: 2 min.
-->

---

## The agent proposes. The policy admits.

<div class="propose-admit">
  <div class="pa-node pa-agent">
    <div class="pa-node-title">AI Agent</div>
    <div class="pa-node-sub">LLM plans, may want to retry, replan, or fall back</div>
  </div>
  <div class="pa-arrow">
    <div class="pa-arrow-top">proposes &rarr;</div>
    <div class="pa-arrow-bot">&larr; decision</div>
  </div>
  <div class="pa-node pa-gate">
    <div class="pa-node-title">Admission Gate</div>
    <div class="pa-node-sub">deterministic · auditable · outside the model</div>
  </div>
  <div class="pa-arrow">
    <div class="pa-arrow-top">admits &rarr;</div>
    <div class="pa-arrow-bot">&larr; result</div>
  </div>
  <div class="pa-node pa-service">
    <div class="pa-node-title">Service / tool call</div>
    <div class="pa-node-sub">the side-effect the agent wants</div>
  </div>
</div>

<div class="callout">
Your defense against "why trust AI to prevent AI-driven failure?"
<br>
Answer: <b>The safety boundary is outside the model.</b>
</div>

<div class="contrast-strip">
  <div class="contrast-card contrast-unsafe">
    <div class="contrast-label">Safety inside the model (anti-pattern)</div>
    <div class="contrast-rows">
      <div><span class="cross">&#x2717;</span> Retry logic lives in system prompt</div>
      <div><span class="cross">&#x2717;</span> Nondeterministic across runs</div>
      <div><span class="cross">&#x2717;</span> Bypassable via prompt injection</div>
    </div>
  </div>
  <div class="contrast-card contrast-safe">
    <div class="contrast-label">Safety outside the model (this talk)</div>
    <div class="contrast-rows">
      <div><span class="tick">&#x2713;</span> Retry logic lives in tool wrapper</div>
      <div><span class="tick">&#x2713;</span> Same input &rarr; same decision</div>
      <div><span class="tick">&#x2713;</span> Model cannot reach around it</div>
    </div>
  </div>
</div>

<div class="wire-strip">
  <div class="wire-label">What auditable looks like &mdash; gate decision log</div>
  <pre class="wire-body">[gate] wf-8a2c9 attempt=3  budget=T deadline=T overload=T  <span class="wire-note">&rarr; DEGRADE (overload)</span>
[gate] wf-8a2c9 attempt=4  budget=T deadline=T overload=F  <span class="wire-note">&rarr; RETRY</span>
[gate] wf-4c3d1 attempt=5  budget=F deadline=T             <span class="wire-note">&rarr; FAIL_FAST (budget=0)</span>
[gate] wf-9e2b7 attempt=2  budget=T deadline=F             <span class="wire-note">&rarr; ESCALATE (deadline blown)</span></pre>
</div>

<!--
Slide 11. This is the money slide for the AI-ops angle.
Analogy: think of it as a mesh policy for agent actions. Agents propose; policy enforces.
Land on "outside the model" — pause — then point at the two contrast panels:
"Anti-pattern on the left. What we're proposing on the right. Same failure modes ruled out."
Timing: 2.5 min.
-->

---

## Where enforcement lives

![w:1000](assets/enforcement-flow.svg)

<div class="enforce-code">

```python
# The agent tool wrapper is a decorator. That's the whole intrusion.
@admission_gate(criticality="critical")
def risk_service_score(ctx: WorkflowContext, req: RiskRequest) -> Score:
    return httpx.post("/risk/score", json=req.dict()).json()
```

</div>

<div class="enforce-reuse">
  <b>Reuses your existing stack:</b>
  service mesh &nbsp;·&nbsp; rate limiter &nbsp;·&nbsp; OpenTelemetry baggage &nbsp;·&nbsp; SLO metrics
</div>

<!--
Slide 12. Practical implementation guidance.
Trace the context left-to-right with a laser pointer:
"Gateway sets the budget. Workflow engine sizes it. Agent tool wrapper checks it
BEFORE calling out. Client library decrements it. Telemetry feeds the overload signal."
End on: "Do not put admission logic in the LLM. Put it in the tool wrapper — and the wrapper is a decorator.
Everything else already exists in your stack."
Timing: 90s.
-->

---

## Experiment: controlled degradation test

<div class="exp-grid">
  <div class="exp-panel">
    <div class="exp-panel-label">Workflow</div>
    <div class="exp-panel-body">
      3 services: <code>Approval &rarr; Risk &rarr; Data Store</code><br>
      Synthetic AI-agent tool call at the front<br>
      Load: <b>50 root req/sec for 40 s</b>
    </div>
  </div>
  <div class="exp-panel">
    <div class="exp-panel-label">Injection profile</div>
    <div class="exp-panel-body">
      Latency injected at Risk service, <code>t &isin; [8 s, 24 s]</code><br>
      Failure probability rises: <b>0.5 % &rarr; 55 %</b> during window<br>
      Everything else held constant across policies
    </div>
  </div>
</div>

**Compare three policies (same code path, same seed):**

<div class="policy-strip">
  <div class="policy-card policy-independent">
    <div class="policy-name">Independent retries</div>
    <div class="policy-desc">every layer decides in isolation</div>
  </div>
  <div class="policy-card policy-backoff">
    <div class="policy-name">Backoff + jitter</div>
    <div class="policy-desc">same limits, spread over time</div>
  </div>
  <div class="policy-card policy-shared">
    <div class="policy-name">Shared budget + deadline</div>
    <div class="policy-desc">workflow-scoped admission</div>
  </div>
</div>

<b>Metrics:</b> amplification &nbsp;·&nbsp; p99 latency &nbsp;·&nbsp; <b>SLO goodput</b> &nbsp;·&nbsp; expired workflows &nbsp;·&nbsp; stabilization time

<div class="small center">
Full simulator + charts + dashboards: <b>Repo link posted in the ACM Discourse discussion for this talk.</b>
</div>

<div class="exp-primer">
  <div class="exp-primer-row">
    <div class="exp-primer-label">SLO goodput =</div>
    <div class="exp-primer-def">fraction of completions finishing <b>within the 1.5 s SLO</b></div>
  </div>
  <div class="exp-primer-row">
    <div class="exp-primer-label">Not the same as =</div>
    <div class="exp-primer-def">raw completion rate (a request that finishes at 4.4 s still counts as "completed", but nobody uses it)</div>
  </div>
  <div class="exp-primer-note">Watch this metric. It's the one where the policies diverge.</div>
</div>

<!--
Slide 13. Set expectations for the audience: this is a reproducible demo,
not a marketing benchmark. Code is public.
Point at the three policy cards: "Remember these colors — red, orange, green.
You'll see them again on the next slide."
Timing: 90s.
-->

---

## Where the storm actually hits

![w:720](../charts/output/queue_depth_comparison.png)

<div class="chart-takeaway">
  <div class="chart-takeaway-stat">~4&times; lower peak queue depth</div>
  <div class="chart-takeaway-note">Same workload &nbsp;·&nbsp; same failure injection &nbsp;·&nbsp; same code path. Only the retry policy changed. <b>Backoff (orange) tracks independent (red)</b> — that's the counter-intuitive punch.</div>
</div>

<!--
Slide 14. THE money chart. Point at all three lines simultaneously:
"Same workload. Same failure injection. Same code path. Only the retry policy differs."
Then point at green: "This is what bounded action looks like. Nothing else is different."
Backoff+jitter is basically identical to independent here — that's the counter-intuitive punch.
Timing: 2 min.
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

<div class="hero-stats">
  <div class="hero-stat">
    <div class="hero-stat-delta">+22 pp</div>
    <div class="hero-stat-label">SLO goodput</div>
    <div class="hero-stat-detail">50.2% &rarr; 72.3%</div>
  </div>
  <div class="hero-stat">
    <div class="hero-stat-delta">−42 %</div>
    <div class="hero-stat-label">p99 latency</div>
    <div class="hero-stat-detail">4333 ms &rarr; 2521 ms</div>
  </div>
  <div class="hero-stat">
    <div class="hero-stat-delta">visible</div>
    <div class="hero-stat-label">failure mode</div>
    <div class="hero-stat-detail">fail fast, not fail slow</div>
  </div>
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

<div class="ops-insight">
  <b>The subtle point:</b> raw amplification barely changed (3.07× &rarr; 2.87×).
  Peak queue depth dropped 77%. <b>Same number of retry attempts — different where they land.</b>
  Shared budget refuses the retries that would hit the bottleneck; they never make the call.
</div>

<!--
Slide 16. Land the plane. This is the numeric proof for the thesis.
The queue-depth chart on the right IS the story: red and orange grow linearly,
green plateaus.
Live: switch to full_dashboard.html for the interactive version.
Call out the subtle line: amplification barely moved, but where the retries land moved a lot.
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

<div class="stack-diagram">
  <div class="stack-label">Where this talk sits in a healthy stack:</div>
  <div class="stack-layer stack-outer">
    <span class="stack-name">Data plane</span>
    <span class="stack-desc">capacity planning &nbsp;·&nbsp; autoscaling &nbsp;·&nbsp; idempotency keys</span>
  </div>
  <div class="stack-layer stack-mid">
    <span class="stack-name">Reliability primitives</span>
    <span class="stack-desc">per-hop timeouts &nbsp;·&nbsp; circuit breakers &nbsp;·&nbsp; overload telemetry</span>
  </div>
  <div class="stack-layer stack-inner">
    <span class="stack-name">Retry admission coordination</span>
    <span class="stack-desc">this talk &nbsp;—&nbsp; workflow-scoped budget + deadline + four outcomes</span>
  </div>
  <div class="stack-note">You need all three layers. This talk adds the top one — the others are prerequisites.</div>
</div>

<!--
Slide 17. Earns credibility. Say: "I do not believe this technique is a silver bullet."
Point at the stack diagram: "This talk is the top layer. It assumes the two beneath.
If you don't have those, fix them first."
Timing: 90s.
-->

---

## Three takeaways

### 1. Retries are load, not free recovery.

### 2. Local retry limits do not bound workflow amplification.

### 3. AI-agent tool calls must share the same retry budget and deadline as the services they invoke.

<div class="callout center">
<b>Reliable autonomy requires bounded action.</b>
</div>

<div class="final-recap">
  <div class="final-recap-stat">+22 pp goodput</div>
  <div class="final-recap-stat">−43% p99 latency</div>
  <div class="final-recap-stat">−95% expired workflows</div>
  <div class="final-recap-stat">1 decorator per tool call</div>
</div>

<div class="final-connect">
  <b>Ask me anything</b> — Q&amp;A starts now &nbsp;·&nbsp; find me after the session
  <br>
  Repo, simulator, dashboards, deck: <b>github.com/sibasispadhi/acm-tech-talk</b> &nbsp;·&nbsp; learning.acm.org
</div>

<!--
Slide 18. Close strong. Read the three lines slowly.
Then land: "Reliable autonomy requires bounded action."
Pause. Point at the recap band: "22, 43, 95, one decorator. That's it."
Turn it over to Anusha for Q&A.
Timing: 90s + Q&A.
-->

---

<!-- _class: thank-you -->

<div class="thank-you-page">
  <div class="thank-you-hero">Thank you.</div>
  <div class="thank-you-thesis">Reliable autonomy requires bounded action.</div>

  <div class="thank-you-signature">
    <div class="ty-name">Sibasis Padhi</div>
    <div class="ty-role">Distinguished Engineer &nbsp;·&nbsp; Walmart Global Tech</div>
    <div class="ty-credentials">Forbes Technology Council &nbsp;·&nbsp; IEEE Senior Member &nbsp;·&nbsp; ACM Speaker</div>
  </div>

  <div class="thank-you-connect">
    <div class="ty-connect-item"><b>Repo, simulator, dashboards, deck</b><br>github.com/sibasispadhi/acm-tech-talk</div>
    <div class="ty-connect-item"><b>Continue the discussion</b><br>learning.acm.org</div>
    <div class="ty-connect-item"><b>Find me on</b><br>LinkedIn &nbsp;·&nbsp; ACM Community</div>
  </div>
</div>

<!--
Slide 19. Closing slide - display while Q&A runs.
Stays on screen until the session ends. Nothing to read verbally.
-->
