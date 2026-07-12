# Rehearsal Script — 40 min talk + 18 min Q&A

Companion to `deck/slides.md`. Print this or open on your phone.

**Budget:** 33 min of scripted content + ~7 min transition/demo buffer = 40 min. Q&A owns the last 18–20 min.

**Rules of thumb:**
- If you're 90 s over budget at the halfway mark (slide 9 done), **cut slide 8 in half**.
- If a slide starts feeling long, land on its *bold* line and move on. Do not backtrack.
- Live demo runs on `dashboard/storm_shape.html` (slide 5) and `dashboard/full_dashboard.html` (slide 16). Have both open in tabs before starting.

---

## Timing grid

| # | Slide title                             | Target | Running |
|---|-----------------------------------------|--------|---------|
| 1 | Title                                   |  1:00  |  1:00   |
| 2 | The claim (+ what is a retry storm)     |  2:00  |  3:00   |
| 3 | Why this matters now                    |  2:00  |  5:00   |
| 4 | Financial approval example              |  2:00  |  7:00   |
| 5 | Shape of a storm  *(live dashboard)*    |  1:30  |  8:30   |
| 6 | Causal model (formula)                  |  2:00  | 10:30   |
| 7 | Every layer thinks it is safe           |  1:30  | 12:00   |
| 8 | Backoff helps, not enough               |  1:00  | 13:00   |
| 9 | Contribution: end-to-end admission      |  2:00  | 15:00   |
| 10 | Admission rule checklist                |  2:00  | 17:00   |
| 11 | Agent proposes, policy admits           |  2:30  | 19:30   |
| 12 | Where enforcement lives (diagram)       |  1:30  | 21:00   |
| 13 | Experiment setup                        |  1:30  | 22:30   |
| 14 | Where the storm actually hits (chart)   |  2:00  | 24:30   |
| 15 | Goodput vs throughput  *(pause here)*   |  2:30  | 27:00   |
| 16 | Results summary  *(live dashboard)*     |  3:00  | 30:00   |
| 17 | What this does NOT solve                |  1:30  | 31:30   |
| 18 | Three takeaways + close                 |  1:30  | 33:00   |
|   | Buffer / transitions                    |  7:00  | 40:00   |
|   | **Handoff to Anusha for Q&A**           | 18–20  | 58–60   |

---

## Per-slide script

### 1 · Title (1:00)
> *"Welcome. This talk is about retries as a load-generating action. Not as recovery — as generation. We're going to see why that framing changes how we design AI-assisted systems."*

- Introduce yourself in one sentence.
- Preview: "Three ideas — retries amplify, local limits don't bound workflows, AI agents need the same guardrails as any other client."
- Transition: *"Let me start with the claim."*

### 2 · The claim (2:00)
> *"Retries recover transient failures. During overload, retries amplify failure."*

- Read the two bullets slowly.
- Land the callout: *"The problem is not one retry. The problem is independent retry decisions."*
- Transition: *"That matters more today because…"*

### 3 · Why this matters now (2:00)
- List the four AI-agent actions (retry, replan, restart, remediate).
- Deliver the key line with a pause: *"An AI action can be locally reasonable — and globally harmful."*
- Transition: *"Here's a concrete example."*

### 4 · Financial approval example (2:00)
- Walk left-to-right through the workflow diagram.
- Land the math slowly: **"3 times 2 times 2 times 2 equals 24 downstream attempts. Nobody configured twenty-four. Every layer thought it was being careful."**
- Transition: *"This is what that looks like."*

### 5 · Shape of a storm (1:30) — **DEMO CUE #1**
- Say: *"Same workload. Only the retry policy differs. Watch the queue at the bottleneck."*
- **Switch tab → `dashboard/storm_shape.html`. Click Replay.** Narrate as it climbs.
- Land: *"That is what a retry storm looks like on a Grafana chart at 2 AM. The dependency wasn't broken. The retries broke it."*
- Return to slides. Transition: *"So why does this happen?"*

### 6 · Causal model (2:00)
- Say the math **in English first**: *"When retries push effective load above degraded capacity, the system can't drain."*
- Only then show the formula. Do not linger.
- Cite Google SRE briefly (adds credibility, don't monologue).
- Transition: *"And every layer thinks it's being safe."*

### 7 · Every layer thinks it is safe (1:30)
- Read the table row by row: agent 3x, service 2x, mesh 2x, DB 2x.
- Land: *"Local safety is not global safety. Every layer bounded. The workflow, unbounded."*
- Transition: *"So what do we do about it?"*

### 8 · Backoff helps, not enough (1:00 — **cut candidate**)
- List controls quickly: backoff, jitter, throttling, deadlines.
- **Do not linger. This is table stakes for the room.**
- Pivot: *"But none of these coordinate across layers. Each layer still decides independently. That's the gap."*

### 9 · Contribution: end-to-end admission (2:00)
> *"Every retry consumes the same workflow-level budget and deadline."*

- Read the code snippet header by header. Emphasize `budget_remaining` and `absolute_deadline`.
- Point out: *"Ship it as headers — every hop reads it."*
- Land: *"One truth about how much work is left to spend."*

### 10 · Admission rule checklist (2:00)
- Read the six admission questions. Emphasize #3 (budget), #4 (deadline), #5 (overload signal).
- Land the four decisions: **retry · degrade · fail fast · escalate.** *"Not just retry vs. give up. Four outcomes."*

### 11 · Agent proposes, policy admits (2:30) — **your thesis slide**
> *"The safety boundary is outside the model."*

- Walk the diagram left → gate → right → back.
- The three adjectives, one at a time: *deterministic. auditable. outside the model.*
- Anticipate the pushback: *"Why trust AI to prevent AI-driven failure? Answer: don't. The gate isn't AI. It's a deterministic admission check."*

### 12 · Where enforcement lives (1:30)
- Trace the diagram left-to-right with a laser pointer.
- Emphasize the **red** `budget=N-2 (agent retry)` under the Agent Tool Wrapper.
- Close with: *"Do NOT put admission logic in the LLM. Put it in the tool wrapper."*

### 13 · Experiment setup (1:30)
- Set expectations: *"Reproducible demo, not a marketing benchmark. All code is public."*
- Read the three policies clearly. Introduce the five metrics.
- Say: *"You'll see the numbers in three slides. Here's what to look for."*

### 14 · Where the storm actually hits (2:00) — **the money chart**
- Say: *"Same workload. Same failure injection. Same code path. Only the retry policy differs."*
- Point at red and orange: *"Independent and backoff climb together."*
- Point at green: *"Shared budget plateaus. Nothing else is different."*
- Land: *"Backoff plus jitter buys you nothing here. That's the counter-intuitive punch."*

### 15 · Goodput vs throughput (2:30) — **PAUSE at the pivot**
> *"Completed late work is still wasted work."*

- Read the table row by row. **Pause** before revealing the SLO goodput column.
- Deliver the pivot: *"Independent wins on paper. Now look at SLO goodput. Would you rather ship 81 percent of requests with a 4.4-second tail, or 76 percent where 72 percent are on time?"*
- Let it sit. Don't fill the silence.

### 16 · Results summary (3:00) — **DEMO CUE #2**
- Walk the table row by row. Highlight the green cells.
- **Switch tab → `dashboard/full_dashboard.html`.** Show the four panels and the color-coded summary cards at top.
- Land: *"These are reproducible numbers. Reset the seed, get the same story."*

### 17 · What this does NOT solve (1:30)
- Frame it up front: *"I do not believe this technique is a silver bullet."*
- Read the five limitations quickly.
- Close: *"Shared budget and deadline are a control-plane fix. They don't compensate for a broken data plane or a mis-designed workflow."*

### 18 · Three takeaways + close (1:30)
- Read the three takeaways **slowly, one at a time**. Long pauses between.
- Deliver the final line with weight: *"Reliable autonomy requires bounded action."*
- Pause. Then: *"Anusha, over to you."*

---

## Q&A pre-baked answers

**Q: What about idempotency?**
A: Great point. Everything here assumes idempotent-or-safe operations. In payments we use idempotency keys keyed on `workflow_id + attempt_number` so retries never double-charge. Non-idempotent operations should fail-fast rather than retry — that's admission-rule item #2.

**Q: Doesn't Envoy retry budgets already solve this?**
A: Envoy solves it *for the mesh layer*. It doesn't cross the mesh boundary into agent tool calls or database drivers. The contribution here is treating the whole call graph as one budget scope, not just one hop.

**Q: How do you prevent the LLM from bypassing the tool wrapper?**
A: Tool registration. The agent can only invoke tools that are registered — and every registered tool ships with an admission wrapper. If the model tries to call an unregistered tool, the runtime rejects it. Same pattern as sandboxed function-calling.

**Q: What's the failure mode of the admission gate itself?**
A: If the gate throws, treat that as "deny". Fail closed, not open. Never let a bug in the gate become a permission to storm.

**Q: What about long-running workflows where the deadline is minutes, not seconds?**
A: Budget scales, deadline scales. The pattern doesn't care about absolute time. What matters is that budget is *bounded* and deadline is *monotonic* — the workflow can't extend its own deadline.

**Q: Isn't this just circuit breakers with extra steps?**
A: Circuit breakers are dependency-scoped. Admission is workflow-scoped. They compose: a tripped breaker feeds the `overload_signal` the admission gate consults. Two layers, not one.

**Q: How do you tune the budget?**
A: Start conservatively — expected steady-state attempts times 1.5. Then observe the ratio of "budget exhausted" to "success". If it climbs above ~5 percent, raise the budget or investigate capacity.

---

## Q&A answers for expected senior-audience questions

*(These map to the concerns Tracy Mallory raised on the ACM Discourse page and are the sharpest questions you should be ready for.)*

**Q: What if the overload signal itself is broken or lying?**
A: Real risk. My design assumes the signal is at least loosely trustworthy. If it is actively wrong — a stuck metric, a broken exporter — the gate will make bad decisions. Two mitigations: run the signal through multiple independent sources and take the more conservative reading; and treat prolonged "signal absent" as an implicit overload. **Fail closed, not open.**

**Q: The admission gate shares fate with the thing it is protecting — isn't that a problem?**
A: Yes, and this is the sharpest critique of the design. The gate has to live in a separate failure domain from the dependency it is guarding — different process, different node, ideally different region for the durable state. Otherwise you get a BART-style situation where the safety control fails at exactly the wrong moment. I don't think shared-fate is fully solvable; you can only push it down to something you are willing to bet on.

**Q: Who decides which failures are acceptable? The AI can't judge that.**
A: Right — the AI shouldn't be judging that. The `criticality` field on the workflow context is where the operator encodes it up front. Critical workflows might get a larger budget and be allowed to escalate. Best-effort workflows fail fast to preserve capacity for the critical ones. **The judgment is human, applied at workflow start; the enforcement is deterministic, applied at every hop.**

**Q: Isn't this the same problem the networking community solved with route dampening decades ago?**
A: Same pathology, different layer. I am not the person to speak to SPF or BGP dampening in depth — there is a much deeper history there than I can claim. What I can speak to is the AI-agent-era version of the pattern: how do you make workflow-level admission travel across service, mesh, and agent-tool boundaries in a modern microservice stack. Happy to defer to folks who lived through the routing era.
