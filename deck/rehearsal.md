# Rehearsal Script — 40 min talk + 18 min Q&A

Companion to `deck/slides.md`. Print this or open on your phone.

**Budget:** 33 min of scripted content + ~7 min transition/demo buffer = 40 min. Q&A owns the last 18–20 min.

**Rules of thumb:**
- If you're 90 s over budget at the halfway mark (slide 10 done), **cut slide 9 in half**.
- If a slide starts feeling long, land on its *bold* line and move on. Do not backtrack.
- Live demo runs on `dashboard/storm_shape.html` (slide 6) and `dashboard/full_dashboard.html` (slide 17). Have both open in tabs before starting.

---

## Timing grid

| # | Slide title                             | Target | Running |
|---|-----------------------------------------|--------|---------|
| 1 | Title                                   |  1:00  |  1:00   |
| 2 | Speaker intro                           |  0:30  |  1:30   |
| 3 | The claim (+ what is a retry storm)     |  2:00  |  3:30   |
| 4 | Why this matters now                    |  2:00  |  5:30   |
| 5 | Financial approval example              |  2:00  |  7:30   |
| 6 | Shape of a storm  *(live dashboard)*    |  1:30  |  9:00   |
| 7 | Causal model (formula)                  |  2:00  | 11:00   |
| 8 | Nobody sees the whole workflow          |  1:30  | 12:30   |
| 9 | Backoff helps, not enough               |  1:00  | 13:30   |
| 10 | Contribution: end-to-end admission      |  2:00  | 15:30   |
| 11 | Admission rule checklist                |  2:00  | 17:30   |
| 12 | Agent proposes, policy admits           |  2:30  | 20:00   |
| 13 | Where enforcement lives (diagram)       |  1:30  | 21:30   |
| 14 | Experiment setup                        |  1:30  | 23:00   |
| 15 | Where the storm actually hits (chart)   |  2:00  | 25:00   |
| 16 | Goodput vs throughput  *(pause here)*   |  2:30  | 27:30   |
| 17 | Results summary  *(live dashboard)*     |  3:00  | 30:30   |
| 18 | What this does NOT solve                |  1:30  | 32:00   |
| 19 | Three takeaways + close                 |  1:30  | 33:30   |
| 20 | Thank you  *(backdrop during Q&A)*      |  0:00  | 33:30   |
|   | Buffer / transitions                    |  6:30  | 40:00   |
|   | **Handoff to Anusha for Q&A**           | 18–20  | 58–60   |

---

## Per-slide script

### 1 · Title (1:00)
> *"Welcome. This talk is about retries as a load-generating action. Not as recovery — as generation. We're going to see why that framing changes how we design AI-assisted systems."*

- Introduce yourself in one sentence.
- Preview: "Three ideas — retries amplify, local limits don't bound workflows, AI agents need the same guardrails as any other client."
- Transition: *"Let me start with the claim."*

### 2 · Speaker intro (0:30)
> *"Very quickly — I'm Sibasis, Staff Engineer, 18 years in distributed systems. Forbes Tech Council troubleshooting group leader, IEEE and ACM speaker on reliability. Cloud performance, agentic AI governance. But enough about me — let's get into the problem."*

- 30 seconds MAX. If you're at 45s, you've lost the room.
- Forbes and IEEE = peer-vetted on **reliability**. That's the credibility hook. Don't read your resume.
- Do NOT say "I work at Walmart" — the footer says it if you want it there.

### 3 · The claim (2:00)
> *"Retries recover transient failures. During overload, retries amplify failure."*

- Read the two bullets slowly.
- Land the callout: *"The problem is not one retry. The problem is independent retry decisions."*
- Transition: *"That matters more today because…"*

### 4 · Why this matters now (2:00)
- List the four AI-agent actions (retry, replan, restart, remediate).
- Deliver the key line with a pause: *"An AI action can be locally reasonable — and globally harmful."*
- Transition: *"Here's a concrete example."*

### 5 · Financial approval example (2:00)
- Walk left-to-right through the workflow diagram.
- Land the math slowly: **"3 times 2 times 2 times 2 equals 24 downstream attempts. Nobody configured twenty-four. Every layer thought it was being careful."**
- Transition: *"This is what that looks like."*

### 6 · Shape of a storm (1:30) — **DEMO CUE #1**
- Say: *"Same workload. Only the retry policy differs. Watch the queue at the bottleneck."*
- **Switch tab → `dashboard/storm_shape.html`. Click Replay.** Narrate as it climbs.
- Land: *"That is what a retry storm looks like on a Grafana chart at 2 AM. The dependency wasn't broken. The retries broke it."*
- Return to slides. Transition: *"So why does this happen?"*

### 7 · Causal model (2:00)
- Say the math **in English first**: *"When retries push effective load above degraded capacity, the system can't drain."*
- Only then show the formula. Do not linger.
- Cite Google SRE briefly (adds credibility, don't monologue).
- Transition: *"So how do we explain that architecturally?"*

### 8 · Nobody sees the whole workflow (1:30)
> *"You cannot bound what you cannot see."*

- Point at the top row: *"This is the full workflow — Agent, Client, Mesh, DB."*
- Trace the staircase diagonal: *"Agent sees only Client. Client sees only Mesh. Mesh sees only DB. Nobody sees the whole thing."*
- Reframe as a design property, not a design failure: *"That's what encapsulation is. Layered architecture works this way on purpose. Which is fine for most things — fatal for retry policy."*
- Land: *"Coordination requires shared context. The workflow needs a single truth every layer can read."*
- Transition: *"Before we get to that, one word about the fix everyone reaches for first."*

### 9 · Backoff helps, not enough (1:00 — **cut candidate**)
- List controls quickly: backoff, jitter, throttling, deadlines.
- **Do not linger. This is table stakes for the room.**
- **Point at the green panel:** *"Backoff does fix these — spreads retries, de-syncs clients, caps rate."*
- **Point at the red panel:** *"But not these — doesn't reduce total attempts, doesn't coordinate layers, doesn't respect workflow deadline. That's the gap."*
- Pivot: *"Coordination requires shared context."*

### 10 · Contribution: end-to-end admission (2:00) — **the meat**
> *"Every retry consumes the same workflow-level budget and deadline."*

- **Left column, code:** name the fields quickly. Emphasize `budget_remaining` and `absolute_deadline`. Don't monologue.
- **Right column, journey:** trace top to bottom. *"Ten to nine. Nine to eight. Eight to seven. Seven to six. Same number in, same number out. One truth. Every hop."*
- Point out: *"Ships as HTTP headers. Plumbing is trivial."*
- Land: *"When the budget hits zero, nobody gets another attempt. Regardless of what any layer's local policy says."*

### 11 · Admission rule checklist (2:00)
- Read the six admission questions. Emphasize #3 (budget), #4 (deadline), #5 (overload signal).
- **Point at the outcome cards by color:** *"Green: retry. Yellow: degrade. Orange: fail fast. Red: escalate."*
- Land: *"Four outcomes. Most retry libraries give you one. That's the practitioner takeaway."*

### 12 · Agent proposes, policy admits (2:30) — **your thesis slide, SLOW DOWN**
> *"The safety boundary is outside the model."*

- **Walk the top diagram:** Agent (blue) proposes → Gate (yellow, popping) admits → Service (green). Note the gate is visually distinct — that's the safety layer.
- **The three adjectives, one at a time, slow:** *deterministic. auditable. outside the model.*
- **Pause** before AND after landing the callout.
- **Point at the two contrast panels:** *"Anti-pattern on the left — retry logic in the prompt, nondeterministic, bypassable via prompt injection. What we're proposing on the right — logic in the tool wrapper, deterministic, model can't reach around it."*
- **Point at the dark log strip at the bottom:** *"And this is what 'auditable' actually looks like. Structured. Grep-able. Every decision has its trigger. Try getting that from an LLM's chain of thought."*
- Anticipate the pushback: *"Why trust AI to prevent AI-driven failure? Answer: don't. The gate isn't AI. It's a deterministic admission check the model cannot bypass."*
- MCP pushback: *"MCP standardizes tool discovery, not admission control. You still have to put the gate somewhere."*

### 13 · Where enforcement lives (1:30)
- Trace the diagram left-to-right with a laser pointer.
- Emphasize the **red** `budget=N-2 (agent retry)` under the Agent Tool Wrapper.
- Land the callout: *"Do NOT put admission logic in the LLM. Put it in the tool wrapper."*
- **Point at the code block:** *"And here's the whole intrusion — a decorator. Four lines."*
- **Point at the reuse strip:** *"Everything else this needs, you already have. Mesh, rate limiter, OpenTelemetry baggage, SLO metrics. This is a synthesis, not a runtime."*

### 14 · Experiment setup (1:30)
- Set expectations: *"Reproducible demo, not a marketing benchmark. All code is public."*
- **Point at the two setup panels** (workflow / injection profile). Read fast.
- **Point at the three color cards:** *"Red, orange, green. Remember these colors."*
- **Point at the yellow SLO primer:** *"SLO goodput = completes within 1.5s. Not raw completion. Watch this metric."*

### 15 · Where the storm actually hits (2:00) — **the money chart**
- Say: *"Same workload. Same failure injection. Same code path. Only the retry policy differs."*
- Point at red and orange: *"Independent and backoff climb together."*
- Point at green: *"Shared budget plateaus. Nothing else is different."*
- Land: *"Backoff plus jitter buys you nothing here. That's the counter-intuitive punch."*
- **Point at the green takeaway pill:** *"Roughly four times lower peak queue depth."*

### 16 · Goodput vs throughput (2:30) — **PAUSE at the pivot**
> *"Completed late work is still wasted work."*

- Read the table row by row. **Pause** before revealing the SLO goodput column.
- Deliver the pivot: *"Independent wins on paper. Now look at SLO goodput. Would you rather ship 81 percent of requests with a 4.4-second tail, or 76 percent where 72 percent are on time?"*
- **Point at the three green hero cards:** *"Plus 22 points goodput. Minus 42 percent p99 latency. Fail fast, not fail slow."*
- Let it sit. Don't fill the silence.

### 17 · Results summary (3:00) — **DEMO CUE #2**
- Walk the table row by row. Highlight the green cells.
- **Switch tab → `dashboard/full_dashboard.html`.** Show the four panels and the color-coded summary cards at top.
- **Point at the yellow insight strip:** *"Amplification barely moved. Peak depth dropped 77 percent. Same retries, different where they land."*
- Land: *"These are reproducible numbers. Reset the seed, get the same story."*

### 18 · What this does NOT solve (1:30)
- Frame it up front: *"I do not believe this technique is a silver bullet."*
- Read the five limitations quickly.
- **Point at the stack diagram:** *"This talk sits on top. Data plane, reliability primitives, then retry admission. You need all three — the bottom two are prerequisites."*
- Close: *"Shared budget and deadline are a control-plane fix. They don't compensate for a broken data plane or a mis-designed workflow."*

### 19 · Three takeaways + close (1:30)
- Read the three takeaways **slowly, one at a time**. Long pauses between.
- Deliver the final line with weight: *"Reliable autonomy requires bounded action."*
- **Point at the four blue pills:** *"22 points goodput. 43 percent less latency. 95 percent fewer expired workflows. One decorator per tool call. That's it."*
- Pause. Then: *"Anusha, over to you."*

### 20 · Thank you (backdrop during Q&A)
- **Nothing to say.** This slide is scenery.
- Stays on screen for the full 18–20 minutes of Q&A. Audience takes photos of it. That's its job.
- Do NOT read it aloud. The previous slide already did the human handoff.
- Contact info + credentials strip is available if someone asks during Q&A — keep any callout to it under 10 seconds.

---

## Q&A pre-baked answers

## Fintech example — credit-limit-increase (extended, for Q&A or a 45s deep-dive on slide 13)

**Setup:** customer taps "increase credit limit," AI agent orchestrates 7 hops (fraud, bureau, income, risk, underwriting, limit calc, account update). `budget = 12`, `deadline = +3.0s`.

**Without shared budget/deadline:** bureau 503 → client retries 3× → agent LLM tries alternative bureau → that retries 3× → 6 bureau attempts, response at T+7.2s, user already closed the app at T+3.0s. Bureau retry storm at 1000 concurrent users.

**With shared budget/deadline:** at T+2.5s the gate returns FAIL_FAST (deadline < expected bureau latency). Agent wrapper triggers DEGRADE → return cached bureau score, mark response `provisional`. User answered at T+2.7s. 3 bureau attempts instead of 6.

**Four outcomes mapped:**
- **Retry** = fraud check transient timeout, budget healthy → retry
- **Degrade** = bureau overloaded → return cached score, mark provisional, reconcile async
- **Fail fast** = 4th retry would blow SLO → refuse at the boundary
- **Escalate** = 3 failed attempts on a $5M critical workflow → page human underwriter

**Q&A shields for this example:**
- *"How do you pick budget=12?"* → empirical, tune from production. Not a formula.
- *"What if LLM invokes a tool the gate never saw?"* → that's the "poorly scoped agent authority" limitation on slide 19. Solve at tool-registration layer.

Full walkthrough in `talking_scripts.md` slide 12 section ("Extended fintech example").

---

### Prior-art / novelty pressure tests (READ BEFORE THE TALK)

ACM audiences know their distributed systems. Expect challenges on the novelty of slide 11. **The mechanism is not novel. The synthesis and empirical results are.** Answer honestly — do not over-claim.

**Q: How is this different from OpenTelemetry baggage?**
A: Structurally it isn't. Baggage is the wire format — you can implement this exact pattern on OTel baggage today. What's new is the **enforcement semantics**: admission control, not observation. Baggage passes data; admission decides what to do with it.

**Q: Isn't this just gRPC deadline propagation extended with a counter?**
A: Semantically close for the deadline half — yes. What gRPC deadlines don't give you: the retry counter, the four outcomes, and the treatment of an agent tool call as a first-class hop. Deadlines are necessary but not sufficient.

**Q: Doesn't Temporal already do workflow-scoped retry budgets?**
A: Yes, for activities within a Temporal workflow. What Temporal doesn't do: govern LLM tool calls or arbitrary HTTP clients living outside its runtime. The contribution is making the pattern portable across runtimes and treating the agent hop as a first-class participant.

**Q: This is just Google SRE Book Chapter 22 with a header, right?**
A: The retry-budget idea is straight from Chapter 22 — credit where due. What Chapter 22 doesn't cover: how to apply it when one of the hops is an LLM agent whose retry behavior is emergent rather than configured. That's the delta.

**Q: So what's actually new?**
A: Three things. One: treating agent tool calls as first-class hops in the retry budget. Two: the four-outcome admission model (retry / degrade / fail fast / escalate) applied uniformly to agent and service. Three: reproducible empirical results — open simulator, three policies, +21 percentage points SLO goodput and −95% expired workflows vs. backoff. The rest is honest synthesis of well-understood parts.

---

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

## One prepared response for networking / control-theory questions

If someone raises route flapping, BGP dampening, SPF cost metrics, or any other networking or control-theory analogy:

> *"That is a useful historical analogy. My focus today is the same feedback mechanism as it appears in microservices: timeouts trigger retries, retries increase load, and the additional load extends the failure. I am addressing how to constrain that behavior across application clients, infrastructure, and AI-assisted workflows."*

Then return to the subject. Do not chase the analogy.
