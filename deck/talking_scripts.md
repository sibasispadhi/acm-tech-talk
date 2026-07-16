# Talking Scripts — Understand-It-First Companion

> Purpose: help **you** internalize the material before rehearsing delivery.
> For each slide you get: (1) what it's really about, (2) the concept unpacked with a concrete example, (3) the natural-language script, (4) things people commonly get confused about.
>
> Use `rehearsal.md` for timing and stage cues on the day.
> Use this doc while you study.

---

## Slide 1 · Title — "Preventing Retry Storms in AI-Assisted Microservices"

### What this slide is really about
You are declaring the *frame* of the talk. Retries are not just "recovery" — they are **work** that hits the same dependency that already failed. And AI agents make more retry-like decisions than any client we've built before.

### The one idea
> A retry is not free. It's a new request against a system that is, by definition, already struggling.

### Concrete example (for your own head)
Your phone loses signal. You mash refresh five times. Each refresh doesn't help you get signal back — it just makes your phone burn more battery trying. Now imagine 10 million phones on the same tower all doing that simultaneously. That's a retry storm at a cellular level. Same shape as microservices.

### What to say (natural)
> "Welcome. This talk is about retries — but not the way we usually think about them. We normally say 'retries help us recover from transient failures.' That's true when there's spare capacity. When there isn't, retries stop being recovery and start being **the thing generating the failure**. And AI-assisted systems make more retry-shaped decisions per second than any client we've built before. So over the next 40 minutes we're going to look at why that happens, what it costs, and how to bound it."

### Watch-outs
- Don't spend more than 60 seconds here. The claim slide does the heavy lifting.
- Do not say "retry patterns" — that's the topic of every other talk on this subject. Say "retries as load."

---

## Slide 2 · Speaker intro (30 s)

### What this slide is really about
Establish credibility in **reliability** and **distributed systems** — not read your resume. Forbes/IEEE = "this person has been vetted by peers." That's it.

### What to say (natural)
> "Very quickly — I'm Sibasis, Staff Engineer, 18 years in distributed systems. I run the troubleshooting group for the Forbes Tech Council and I speak at IEEE and ACM on reliability topics. I've spent the last few years on cloud performance and, more recently, on how to govern agentic AI systems. That's the frame I bring to this. But enough about me — let's get into the problem."

### Watch-outs
- 30 seconds MAX. If you're at 45s you've lost the room.
- Do NOT say "I work at Walmart." It's on the footer only if you want it there.

---

## Slide 3 · The claim

### What this slide is really about
Set up the *tension* between the two truths: retries are useful, AND retries are dangerous. Both true. The difference is spare capacity.

### The concept, unpacked
A retry only helps if the dependency has capacity to serve the retry. During normal operation, spare capacity is huge — a retry is basically free. During overload, spare capacity is zero or negative — a retry is a *cost* the system can't afford.

The **third bullet** is the key differentiator vs. every other retry talk: AI agents don't just retry. They can also **replan** (try a different tool for the same goal) and **invoke other tools** (which triggers new retries). This is why the problem is worse now than it was five years ago.

### Concrete example
Imagine a restaurant kitchen at 8pm on Friday. Normally if an order gets dropped, you say "fire it again" — no problem, the line has slack. Now imagine 8pm on Mother's Day. Every station is 100% loaded. "Fire it again" doesn't produce food faster — it puts a second ticket in a queue that's already 45 minutes deep. Retries in overload aren't recovery. They're queue insertion.

### What to say (natural)
> "Here's the claim in two sentences. **Retries recover transient failures. During overload, they amplify failure.** Both true. The difference is whether there's spare capacity to serve the retry. When there is, retries are almost free. When there isn't, every retry becomes new load against a system that is already, by definition, failing to keep up.
>
> AI-assisted systems make this dramatically worse, because an agent doesn't just retry. It can retry the same tool, or replan and invoke a *different* tool for the same goal, or restart the whole workflow. Every one of those is a *decision*, and every decision produces load.
>
> So the problem isn't one retry. The problem is **independent retry decisions at every layer, all firing against the same degraded dependency**."

### Watch-outs
- People will think "just use backoff" — resist the urge to answer this now. You address it explicitly on slide 9.
- "Retry storm" definition comes on slide 7. Here you just plant the phrase.

---

## Slide 4 · Why this matters now

### What this slide is really about
This is your differentiation. Retry patterns have been discussed for 20 years. What's new is **autonomous agents making retry-shaped decisions faster than a human can intervene**.

### The concept, unpacked
Old world: a human sees dashboards, decides to retry a job, kicks it off. Retry cadence is minutes or hours.
New world: an LLM agent gets a tool-call failure, decides in ~2 seconds to try again — or worse, to try a *different* tool. Retry cadence is seconds. And there's often a supervisor agent that will kick off a whole *new* workflow if it thinks the current one is stuck.

The killer line — **"An AI action can be locally reasonable and globally harmful"** — is the whole talk compressed to nine words. Memorize it.

### Concrete example
An approval agent tries to call `RiskService`. Times out. Agent replans: "let me try `RiskService_v2`" (which is the same backend, different endpoint). Times out. Agent replans: "let me try the async version." Same backend. Times out. Agent now emits a "workflow stuck" event. A supervisor agent picks it up and *restarts the whole approval*. That whole conversation happened in 12 seconds and generated 8 retries against the same degraded service. Every individual decision looked reasonable in isolation.

### What to say (natural)
> "So why now? Because AI-assisted operations can react faster than humans. An agent can retry a failed tool call. It can replan and pick a different tool for the same goal. It can restart a workflow it thinks is stuck. It can trigger a remediation action.
>
> Every one of these is a decision the agent makes locally. Each decision, in isolation, is defensible — often it's exactly what you'd want the agent to do. But when you stack them, they generate load faster than any human operator ever would. And that's the line I want you to leave with: **an AI action can be locally reasonable and globally harmful**. That gap between local reasoning and global effect — that's what we have to close."

### Watch-outs
- People will ask "how do you prevent the LLM from making bad decisions?" — that's slide 12. Defer.

---

## Slide 5 · One clean example: financial approval

### What this slide is really about
Make the abstract *concrete*. Show a real workflow with real retry configs and let the multiplication do the shock work.

### The concept, unpacked
Every layer has a retry policy. Every policy is bounded locally (2 or 3 attempts). But retries **multiply** through the call chain because a retry at layer N doesn't know layer N+1 is also going to retry.

The math: **3 × 2 × 2 × 2 = 24**. Nobody in the org configured "24". Every team configured a reasonable local limit. Nobody looked at the product.

### Concrete example (make the number vivid)
Imagine you're the on-call for `RiskService`. Your service is at 100% CPU. You look at your logs and see one user request hitting you 24 times in 8 seconds. You'd assume someone was DoS-ing you. But no — it's your own coworkers, being careful.

### What to say (natural)
> "Here's a real workflow. A user submits a financial approval. The approval agent calls a risk service. The risk service writes to a data store. Simple three-hop chain.
>
> Now suppose the risk service gets slow. Maybe GC, maybe a hot partition, doesn't matter — latency jumps. What happens?
>
> The agent's tool wrapper retries the tool call three times. The approval service's HTTP client retries the RPC twice. The service mesh retries the upstream call twice. The database driver retries the connection twice.
>
> Now do the multiplication: three times two times two times two equals **twenty-four**. One user request can generate up to twenty-four attempts against the bottleneck. Nobody configured twenty-four. Every team on this chain thought they were being careful. Local limits were sensible. But nobody looked at the product."

### Watch-outs
- Land on the number "twenty-four" *slowly*. Let people do the math in their heads first.
- If someone says "well, mesh retries respect an outer budget" — that's Envoy retry budgets, and you handle it in Q&A ("Doesn't Envoy solve this?"). Don't derail here.

---

## Slide 6 · Shape of a storm (chart / live demo)

### What this slide is really about
Show, don't tell. Give people a visual anchor for what "amplification" looks like on a monitoring dashboard.

### The concept, unpacked
A storm doesn't look like a spike — it looks like a **linear ramp** in queue depth or in-flight requests. Baseline sits at ~5 in-flight. During injection, retries pile on and the queue climbs to ~220 (well over 20-slot capacity). The queue only drains after the injection ends because there's nothing left to spend attempts on.

### Concrete example
Think of a highway toll booth. Normal traffic: 5 cars queued. Now a lane closes (capacity drops). Cars keep arriving. The queue doesn't spike — it *ramps*. Same shape. Same math.

### What to say (natural)
> "Let me show you what this actually looks like. This is the queue depth at the risk service during a controlled latency injection. Baseline is about five in-flight requests. Capacity is twenty slots.
>
> [If demoing live: switch tab, hit Replay.]
>
> Watch the shape. That's not a spike. It's a **linear ramp**. Every time a request times out, the layers above start their retries — and those retries add to the queue that was already full. The queue keeps climbing until we hit two hundred and twenty in-flight against a twenty-slot capacity.
>
> If you've ever been on-call and stared at a Grafana chart at 2 AM going 'why is this line just… going up?' — that's what this is. The dependency wasn't broken. It was slow. The retries broke it."

### Watch-outs
- If demo fails, the static chart tells the same story. Do not fuss with the demo on stage.

---

## Slide 7 · How retry storms form (the formula)

### What this slide is really about
Give the audience a mental model with a *name*: positive feedback loop. Then hand them the formula so they can reason about it in their own systems.

### The concept, unpacked
A positive-feedback loop = the output of a process becomes an input that amplifies the same process.
- Failure triggers retries.
- Retries add load.
- Added load causes more failure.
- More failure triggers more retries. → runaway.

Formula in English: *effective load = original rate × amplification factor*. When that product exceeds *degraded* capacity, the queue can't drain.

**Key subtlety:** μ (capacity) is *degraded*, not steady-state. During overload, μ drops. So even modest amplification can push you over the edge.

### Concrete example
Microphone feedback. Speaker plays sound → mic picks it up → amplifier makes it louder → speaker plays louder → mic picks up louder → runaway squeal. Same math. Same runaway.

### What to say (natural)
> "So what is a retry storm, formally? It's a **positive-feedback loop**. Failure triggers retries. Retries add load. Added load causes more failure. And the loop runs away.
>
> Let me put a formula on that so you can reason about it in your own systems. Effective load equals original request rate times amplification — that is, attempts per root request. When that product is greater than or equal to degraded capacity, the queue can't drain. More attempts arrive than the system can process. Depth grows without bound.
>
> Google's SRE book calls this **overload-driven positive feedback**. It's one of the classic cascading failure modes. And the fix is exactly two things: **cap A**, the amplification factor. And **shed early** when μ drops."

### Watch-outs
- If someone raises route flapping / BGP dampening — use the pre-baked networking response from `rehearsal.md`. Do NOT chase the analogy.
- Don't spend more than 15 seconds on the LaTeX. Say it in English first.

---

## Slide 8 · Nobody sees the whole workflow *(was: Every layer thinks it is safe)*

### What this slide is really about
Explain **why** local safety cannot compose into global safety. It's not laziness or a design failure — it's an **information failure**. No layer has the visibility needed to bound the workflow. Slide 6 showed *what* happens (24 attempts). This slide shows *why* it happens (nobody has the full picture).

### The concept, unpacked
Every layer's retry policy is defined against the **one downstream neighbor it knows about**. Agent knows about Client. Client knows about Mesh. Mesh knows about DB. Nobody knows about the whole chain.

That's not sloppy design — that's a fundamental property of layered architectures. Each layer is a black box to the ones above and below it. Encapsulation is the whole reason we build systems in layers in the first place. So the visibility gap isn't a bug in the design; it's a *consequence* of the design.

The implication: **you cannot bound what you cannot see**. If no single component can observe the workflow end-to-end, no single component can bound the workflow end-to-end. Coordination requires something that spans all the layers — a shared context. Which is exactly what slide 9 introduces.

### Concrete example
Think of a game of telephone with four people in a line. Person 1 whispers to Person 2, who whispers to Person 3, etc. Person 1 has no idea what Person 3 heard. Even if every person promises to whisper accurately, the *end-to-end message* isn't bounded by any individual's care — because nobody has the full audit trail.

Or: OSI network layers. TCP doesn't know what HTTP is doing above it. IP doesn't know what TCP is doing above it. Every layer optimizes what it can see. That's why we have end-to-end principles — you have to explicitly design for global properties, they don't emerge from local ones.

### What to say (natural)
> "Here's the *why* underneath what we just saw. Look at the diagonal in this grid. The top row shows the full workflow — Agent, Client, Mesh, DB. Everybody's there. Every other row shows what one specific layer can actually see.
>
> The Agent sees the Client. That's it. The Client sees the Mesh. That's it. Mesh sees the DB. Every layer has exactly one neighbor of visibility.
>
> That's not carelessness. That's what layered architecture *is*. Encapsulation is why we build systems this way — each layer is a black box to its neighbors. And that's fine for most things. But for retry policy, it's fatal. Because if no single layer can see the workflow, no single layer can bound the workflow.
>
> **You cannot bound what you cannot see.** So the fix has to come from somewhere outside the layers — a shared context that every layer can consult. That's where we're going next."

### Watch-outs
- Do NOT repeat the 24-attempts math from slide 6. This slide is the *architectural reason*, not a re-shock.
- If someone asks "why not just have every layer know about every other layer?" — answer: "That's the anti-pattern of tight coupling. You'd break encapsulation and get a distributed monolith. The right fix is a shared context, not shared knowledge."
- The staircase pattern in the grid is the visual takeaway. Point at the diagonal with your laser pointer.

---

## Slide 9 · Backoff helps. It is not enough. (cut candidate)

### What this slide is really about
Acknowledge what the room already knows. Show you're not a naive presenter. Then pivot to why it's insufficient.

### The concept, unpacked
Backoff + jitter spread retries *across time* so they don't all arrive at once. But they don't reduce the **total number** of retries. If A · λ₀ > μ, spreading them out doesn't help — the queue still grows, it just grows more slowly.

### Concrete example
Ten people all trying to walk through a doorway at once = jam. Ten people walking through with a 1-second gap between them = same ten people, still slower than the doorway allows, still creates a queue. Backoff spaces arrivals; it doesn't reduce them.

### What to say (natural)
> "Now — everyone in this room knows about backoff. Exponential backoff spreads retries across time. Jitter reduces synchronization. Retry throttling caps attempts per window. Deadlines stop useless work. gRPC and the AWS Architecture Blog document these well.
>
> Here's the thing though. [Point at the green panel.] Backoff *does* fix these things — it spreads retries in time, it de-synchronizes client fleets, it caps the rate per window. Real value.
>
> [Point at the red panel.] But it does not reduce the *total* number of attempts. It does not coordinate across layers. It does not respect the workflow deadline. Each layer still decides independently.
>
> That means the total attempts can still exceed degraded capacity — you've just spread them out over a longer window. So the pivot is: **coordination requires shared context**."

### Watch-outs
- Keep it under 60 seconds. If you're behind on time, this is the slide to compress.
- The green/red panel visual carries the argument — you don't need to read every item aloud. Point and paraphrase.

---

## Slide 10 · Contribution: end-to-end retry admission (the meat)

### What this slide is really about
This is *your* idea and the whole reason for the talk. State it clearly and slow down. Two-column layout: **the struct on the left** (what it is) and **the budget-in-flight journey on the right** (how it actually behaves). The visual on the right does more work than the code on the left.

### The concept, unpacked
The problem — which slide 9 just established — is a **visibility problem**. Each layer has its own retry counter because each layer only sees its neighbor. The fix is to route around that visibility gap: put the budget somewhere every layer can read, and require every layer to decrement it.

- **workflow_id** — identity: know which workflow you belong to
- **budget_remaining** — how many attempts are left, across all layers
- **absolute_deadline** — a monotonic timestamp; hard stop
- **criticality** — how important is this workflow (drives shed decisions)
- **attempt_history** — audit trail

Shipping mechanism: HTTP headers `x-workflow-budget` and `x-workflow-deadline`. Every hop reads them, decides, decrements, forwards.

**The critical visual on the right column:** notice that the number *leaving* one row (`10 -> 9`) is the same number *entering* the next row (`9 -> 8`). No independent counters. No per-hop bookkeeping. One truth, decremented in sequence. That is the entire innovation.

### CRITICAL FRAMING (ACM audience — read this first)
ACM audiences know their distributed systems. Somebody in this room WILL know about OpenTelemetry baggage, gRPC deadline propagation, Envoy retry budgets, Google SRE Book Ch. 22 (per-request retry budgets), and Temporal workflow-scoped retries. If you frame this slide as "look at this new struct I invented," you will get destroyed in Q&A. The mechanism is **not** novel. The synthesis and the empirical demonstration are.

**Open slide 11 with this exact sentence — verbatim if you can:**

> "I'm going to show you a pattern that reuses well-understood ideas — baggage propagation, deadline decrement, workflow-scoped budgets. The contribution isn't the mechanism. It's that agent tool calls have to sit under the same budget as the services they invoke — and that changes how you have to build the admission gate."

That one sentence gives you complete Q&A cover. Then walk the struct, the journey, the wire snippet.

Where the real contribution lives (say these if pressed):
1. **Framing agent tool calls as first-class workflow hops** subject to the same admission gate as any RPC. Most AI-agent frameworks today (LangChain, LlamaIndex, AutoGPT, OpenAI Assistants) do NOT put agent retries under the same budget as the services those retries hit. That's the genuine gap.
2. **The four-outcome admission model** applied uniformly to agent + service layer. The "degrade" outcome for an AI agent — return a partial or cached result instead of firing another LLM call — is a governance move very few production systems do today.
3. **Reproducible empirical results** — open-source simulator, three policies compared under identical injection, +21pp SLO goodput and −95% expired workflows vs backoff.

### Concrete example
Think of it like a shared fuel gauge for a road trip. Currently every layer has its own gauge and pretends the tank is full. What we're doing is putting **one gauge in the dashboard** that everyone consults. Agent burns fuel, gauge goes down. Mesh burns fuel, gauge goes down. When the gauge hits zero, nobody gets to burn more — regardless of what their local policy says.

### What to say (natural)
> "[FRAMING SENTENCE FIRST — see above.]
>
> Here's the contribution. **Every retry consumes the same workflow-level budget and deadline.**
>
> [Point at the struct on the left.] Concretely: we attach a small context object to the workflow when it starts. Workflow ID. Budget remaining — attempts left across the *entire* workflow, not per hop. Absolute deadline — a monotonic timestamp, hard stop. Criticality tier. An attempt history for audit.
>
> [Now point at the right column, and trace it top to bottom.] This is what it looks like in flight. Same workflow, four hops. Watch the number. Ten, decrements to nine. Nine, decrements to eight. Eight to seven. Seven to six.
>
> The number leaving one row is the number entering the next. Every layer reads it. Every layer decrements it. Nobody keeps a private counter. That's the whole trick. **One truth. Every hop.**
>
> Ships as HTTP headers so the plumbing is trivial. And when the number reaches zero — which we'll cover on the next slide — the answer is no. Regardless of what any layer's local policy says."

### Watch-outs
- The right column is doing the work. Don't monologue the struct — point at it, name the fields, then move to t visual.
- If someone asks "isn't this just distributed tracing context?" — answer: **structurally yes, semantically no**. Tracing is for *observation*. This is for *admission control*. The header format could reuse OpenTelemetry baggage — but the enforcement semantics are new.
- If someone asks "what happens when a hop forgets to decrement?" — answer: same failure mode as any missing middleware. Use a linting/CI check. This is a coordination protocol, not a magic runtime.
- Do NOT get into the admission rules here (slide 11 territory). Just: context travels, layers read/decrement.>
> The point isn't the exact field list. The point is that **one context travels with the request** from user through agent through database. There's no independent decision-making because there's no independent state."

### Watch-outs
- If someone says "isn't this just distributed tracing context?" — yes, structurally. The novelty is that we're using it for *admission control*, not observation.

---

## Slide 11 · Admission rule checklist

### What this slide is really about
This is the *practitioner takeaway*. Six yes/no questions. Fail any one → no retry.

### The concept, unpacked
Six gates, in the order you should evaluate them:
1. **Transient?** — 4xx errors, validation errors don't retry. Waste of budget.
2. **Idempotent?** — retrying a non-idempotent op can create duplicate state (double charges). Fail fast.
3. **Budget?** — `budget_remaining > 0`. This is one of the two new gates.
4. **Deadline?** — `now < absolute_deadline`. The other new gate. Even with budget, don't retry if it can't complete in time.
5. **Overload?** — check `overload_signal`. If the dependency is already melting, adding load makes it worse.
6. **Duplicate?** — same failed action already tried recently → probably won't succeed now.

And **the four outcomes matter**: not just retry vs. give-up. `retry · degrade · fail fast · escalate`.
- **Degrade** = return a partial or cached result.
- **Fail fast** = tell the caller immediately.
- **Escalate** = kick it to a human, or to a supervisor workflow.

### Concrete example
Think of admission in a hospital ER. When someone shows up you don't just say "treat them" or "turn them away." You triage: treat now (retry), treat with what we can (degrade), tell them to go elsewhere (fail fast), or call the trauma surgeon (escalate). Same four outcomes. Same admission logic.

### What to say (natural)
> "OK, so how do we actually decide? Six admission questions before every retry.
>
> One: is the failure transient? If it's a 4xx or a validation error, retrying is just wasted budget. Two: is the operation idempotent, or otherwise safely repeatable? If not, don't retry — you'll create duplicate state. Three: does the workflow have budget remaining? Four: does the workflow have deadline remaining? Even with budget, if you can't finish in time, don't try. Five: is the dependency overloaded? If it's already melting, adding load makes it worse. Six: has this same failed action already repeated? Probably not going to succeed now either.
>
> [Point at the four outcome cards.] And here's the important part — the outcome isn't binary. Four outcomes.
>
> **Retry** (green): all six gates pass. Attempt again, decrement the budget. **Degrade** (yellow): gate five trips — dependency is overloaded. Return a partial or cached result. **Fail fast** (orange): gate three or four fails — budget or deadline is gone. Reject at the boundary; don't even make the call. **Escalate** (red): gate six trips, or the workflow is critical. Hand it off to a supervisor or a human.
>
> Most retry libraries give you the first outcome only. Some give you the third. The other two — degrade and escalate — are what separate a mature system from a naive one."

### Watch-outs
- The four cards tie gates to outcomes visually. Don't monologue each card; point and paraphrase.
- Emphasize gates 3, 4, 5 — those are the ones most systems get wrong.
- If asked "what if two gates fail at once?" — answer: outcome cards are ordered by severity. Whichever gate fires the more severe outcome wins.

---

## Slide 12 · The agent proposes. The policy admits. (AI-ops thesis slide)

### What this slide is really about
This is your thesis. The whole talk is aimed at this sentence: **the safety boundary is outside the model**. Everything before this slide (retries amplify, layers can't see each other, shared context) exists to justify this claim. Everything after (enforcement, experiments, results) exists to demonstrate it.

### The concept, unpacked
Three actors, not two. Slide layout mirrors that:
- **Agent (LLM, blue):** decides *what* it wants to do. May want to retry. May want to replan. May want to fall back.
- **Admission gate (yellow, thick border):** decides *whether the environment can absorb the action*. This is the safety layer.
- **Service / tool call (green):** the actual side-effect the agent wants.

The gate visually pops with a yellow border and shadow because that's the whole point — the safety layer is a distinct, separate thing, not a property of either the agent or the service.

The gate is: **deterministic** (same input → same output, no LLM in the loop), **auditable** (every decision logged with reason — see the log strip at the bottom of the slide), and **outside the model** (the LLM cannot bypass it because the tool wrapper enforces admission before the tool call ever fires).

### The anti-pattern vs pattern contrast (bottom of slide)
The two panels at the bottom directly answer "how do you know if someone got this wrong?":
- **Left panel (red — anti-pattern):** retry logic in the system prompt. Nondeterministic across runs. Bypassable via prompt injection. This is what most current AI-agent frameworks do.
- **Right panel (green — this talk):** retry logic in the tool wrapper. Same input, same decision. Model literally cannot reach around it because the code path doesn't route through the LLM.

**The prompt injection line is your strongest defense against AI-safety questioners.** If you get pushback on "can't the LLM just decide to override the gate?", answer: "only if you put the gate in the prompt. We don't."

### Concrete example
Airplane fly-by-wire. The pilot (agent) decides where to fly. The flight computer (admission gate) enforces the envelope — angle of attack, airspeed, g-load. Pilot proposes; envelope protection admits. Fly-by-wire doesn't trust the pilot to always be right, and it doesn't need to — because the safety layer isn't the pilot.

Another one, closer to home: OS system calls. Your program can *want* to open any file. The `open()` call goes through the kernel, which enforces permissions. Application proposes; kernel admits. Nobody suggests putting the permission check inside the application code — for exactly the same reason we don't put admission inside the LLM prompt.

### Extended fintech example (use in Q&A or if you have 45s to spare)

**Scenario:** Customer opens the mobile banking app, taps "increase my credit limit," types "raise it to $15k because I have a new job." Waits, staring at a spinner.

**AI agent's job:** Read the natural-language request, decide what to check, orchestrate downstream calls, return an answer.

**Downstream services the agent might call (7 hops):**
- `fraud_service` — account takeover check
- `credit_bureau` — pull current bureau score
- `income_verification` — check payroll deposits
- `risk_service` — compute default probability
- `underwriting_rules` — apply bank policy
- `limit_calculator` — turn inputs into a new limit
- `account_service` — actually set the new limit

Each call can transiently fail. The AI agent itself might want to retry its own reasoning.

**Setup:** `budget_remaining = 12` (7 happy-path hops + 5 spare retries), `absolute_deadline = now + 3.0 seconds` (the user's tap-to-answer SLO).

**WITHOUT shared budget/deadline (naive):**
- T+0.6s: bureau returns 503. Client library retries.
- T+1.4s: 503 again. Retries.
- T+2.5s: 503 again. Client throws.
- T+2.5s: Agent LLM reasons: *"try alternative_bureau."* Alternative bureau client independently retries 3 times.
- T+4.8s: Alternative bureau succeeds.
- T+7.2s: Response finally sent.
- **User closed the app at T+3.0s.** Bureau saw 6 attempts from one request. Multiply by 1000 concurrent users → retry storm on the bureau service during its slow moment.

**WITH shared budget/deadline:**
- T+2.5s: 3rd 503 from bureau. Client asks gate for retry admission. Gate checks: `deadline = +0.5s remaining, expected bureau latency > 1s`. **FAIL_FAST.**
- T+2.5s: Agent proposes trying alternative_bureau. Gate: `deadline = +0.5s remaining`. **FAIL_FAST.**
- T+2.5s: Agent wrapper triggers **DEGRADE outcome** — return the answer using the 47-day-old cached bureau score, mark response `provisional`.
- T+2.7s: Response sent: *"Provisional: your limit can be increased to $12k. We'll confirm the full increase within 24h once we finish verification."*
- **User got an answer at T+2.7s.** No churn. No retry storm. Bureau saw 3 attempts instead of 6.

**The four outcomes mapped to this scenario:**

| Outcome | Fintech trigger |
|---|---|
| **Retry** | Fraud check timeout on attempt 1. Budget healthy, deadline healthy, fraud service not overloaded → retry, `budget → 11`. |
| **Degrade** | Bureau is melting. Return cached score, mark `provisional`, reconcile async with compliance. User still gets an answer. |
| **Fail fast** | 4th retry would blow the 3s SLO. Refuse. Don't queue work that will finish after the user has left. |
| **Escalate** | Same failed action 3 times on a $5M business-line-of-credit request (`criticality=critical`) → page a human underwriter. |

**Verbal delivery of the fintech example (~45s if you use it in the talk, longer if in Q&A):**

> *"Let me make this concrete with a fintech example. A customer taps 'increase my credit limit' in the mobile app. An AI agent has to orchestrate seven downstream calls — fraud, bureau, income verification, risk, underwriting, limit calc, account update. Each can fail. The agent itself might want to retry its own reasoning.*
>
> *Without shared context, every layer retries independently. The bureau call fails? Bureau client retries three times. Agent sees the exception, decides to try an alternative bureau, that retries three times. You've hit the bureau six times from one request. Multiply by a thousand concurrent users and you've built a retry storm on your credit bureau — during the exact moment it was already slow.*
>
> *With shared budget and deadline: the whole workflow starts with, say, twelve total retry attempts and a three-second wall-clock deadline. Every hop reads them. Every retry decrements them. When the deadline is almost gone, the gate returns fail-fast — the agent doesn't get to spin up another tool call that will finish after the user has already left the app. And when the bureau is overloaded, the gate returns **degrade** — return a cached bureau score, mark the answer provisional. User gets an answer. Bureau doesn't melt. Nobody amplifies the storm.*
>
> *That's why the safety boundary sits in the wrapper, not in the LLM prompt. The wrapper knows the budget. The wrapper knows the deadline. The wrapper knows the overload signal. The prompt doesn't — and even if you put those numbers into the prompt, the LLM will hallucinate around them under pressure. Deterministic code makes the call."*

**Two Q&A anticipations for this example:**

**Q: How do you pick the initial budget of 12?**
> A: *"Empirically. Start with a rough count of your happy-path hops plus a small margin — for us, seven hops plus five spare attempts. Then tune it in production: if you're seeing lots of degrade/escalate outcomes, budget's too small. If your bottleneck queues are still growing, budget's too big. It's a knob, not a formula."*

**Q: What if the LLM decides to invoke a tool the gate never saw?**
> A: *"That's the 'poorly scoped agent authority' item from the limitations slide — this technique doesn't solve it. You need capability restriction at the tool-registration layer. The gate can only bound what's declared. If your agent can invoke arbitrary shell commands, you have a bigger problem than retry storms."*

### What to say (natural)
> "Here's the architectural pattern that makes all this work. Three actors.
>
> [Point at the blue box.] The **agent** — the LLM — *proposes*. It decides it wants to retry. Or it decides it wants to try a different tool. Or it wants to fall back. That's the agent's job.
>
> [Point at the yellow box.] The **admission gate** — deterministic code — *admits*. It runs the six checks from the last slide. Budget? Deadline? Overload signal? All of them.
>
> [Point at the green box.] And then the **service** or tool call actually runs — or doesn't. But not because the agent decided. Because the gate decided.
>
> The gate is **deterministic**. Same input, same output. No LLM in this loop. It's **auditable** — every allow, every deny, logged with a reason. And crucially, it's **outside the model**. The LLM cannot bypass it, because the tool wrapper enforces admission before the tool call ever fires.
>
> [Land on the callout.] This is my defense against the hardest question people ask me: *why would you trust AI to prevent AI-driven failure?* You don't. **The safety boundary is outside the model.**
>
> [Point at the two contrast panels.] And here's how you can tell if someone got this wrong. Anti-pattern on the left: retry logic in the system prompt. Nondeterministic. Bypassable via prompt injection. Whatever the model wants, the model gets. What we're proposing on the right: retry logic in the tool wrapper. Same input, same decision. The model can't reach around it because the code path doesn't go through the LLM.
>
> [Point at the dark log strip at the bottom.] And this is what 'auditable' actually looks like. Four gate decisions from a real run. Structured. Deterministic. Every decision has its trigger — overload signal, budget zero, deadline blown — right there in the line. No prose. No reasoning trace. Just conditions and outcomes. **That** is what you get when the safety layer is outside the model. You can grep it. You can alert on it. You can put it in a compliance report. Try doing that with an LLM's chain of thought."

### Watch-outs
- **Slow down here.** This is the thesis slide. If you rush this one, the rest of the talk doesn't land.
- Do NOT rush the callout — pause before AND after "outside the model."
- Expected pushback: *"but agents built on frameworks like LangChain / AutoGPT do have retry loops in the model — doesn't that work?"* Answer: *"It works when nothing is on fire. It fails exactly when you need it most — during overload, when the agent's reasoning starts hallucinating recoveries that make things worse."*
- If someone raises MCP: *"MCP standardizes tool discovery and invocation. It does not standardize admission control. You still have to put the gate somewhere — and if you put it in the model, you have the anti-pattern."*>
> This is the answer to the hardest question people ask me: 'why would you trust AI to prevent AI-driven failure?' You don't. **The safety boundary is outside the model.**"

### Watch-outs
- This is the money slide for the AI angle. Slow down. Do not rush.

---

## Slide 13 · Where enforcement lives (diagram + code + reuse)

### What this slide is really about
Practical guidance. Show *where* in a real system this admission logic gets wired, *what* the wrapper actually looks like in code, and *what already exists* in your stack that gets reused. This slide is the answer to "OK, cool talk — how do I ship it Monday?"

### The concept, unpacked
The context flows left → right through: gateway (sets initial budget) → workflow engine (sizes it based on criticality) → agent tool wrapper (checks before every tool call) → client library (decrements on every hop) → telemetry (feeds `overload_signal` back).

**Key architectural point:** admission logic does NOT live in the LLM's prompt or reasoning. It lives in the **tool wrapper** — the code that stands between the LLM and the actual side-effect. That's the only place you can guarantee enforcement.

**The code snippet** below the diagram is deliberately tiny. It shows the wrapper is literally a decorator on top of an ordinary function. Four lines. The audience needs to see that this doesn't require a rewrite — it's a middleware, not a runtime.

**The reuse line** at the bottom names OpenTelemetry baggage explicitly. This is important because it *pre-empts* the "isn't this just baggage?" objection from Q&A. You've already conceded the wire format is baggage — which is true and honest. That reframes the contribution as *what you gate on and what outcomes you allow*, not the wire.

### Concrete example
Same as an OS syscall. Your program can *want* to open any file. The actual `open()` call goes through the kernel, which checks permissions. Application proposes; kernel admits. Nobody suggests putting the file-permission check inside the application code — for exactly the same reason we don't put admission inside the LLM prompt.

### What to say (natural)
> "Where does this actually live in a real system? Let me trace it left to right.
>
> The **gateway** sets the initial budget based on the workflow type. The **workflow engine** may resize it based on criticality — a critical workflow gets more budget than a best-effort one. The **agent tool wrapper** — this is the important box — checks admission *before* the agent's tool call ever fires. The **client library** decrements the budget on every hop. And **telemetry** feeds the overload signal back to the gate, so it can react to real-time capacity.
>
> [Point at the callout.] The one thing I want you to leave with from this slide: **do not put admission logic in the LLM prompt.** Put it in the tool wrapper. The prompt is not a safety boundary. The wrapper is.
>
> [Point at the code block.] And here's what that wrapper actually looks like. It's a decorator. Four lines. `@admission_gate(criticality=critical)` on top of a function that makes an ordinary HTTP call. That's the whole intrusion. No new runtime, no rewrite, no framework.
>
> [Point at the gray strip.] And everything else this pattern needs — the mesh, the rate limiter, the baggage propagation, the SLO metrics — you already have. If you're running production microservices in 2025, you have all four. The contribution is stitching them together with the same budget."

### Watch-outs
- If time-pressed, skip the box-by-box trace and just say the callout + point at the code block + say the reuse line.
- The reuse line is your **pre-emptive** Q&A shield. Do NOT skip it — it's what protects you from "isn't this just OTel baggage?" without you having to defend on the back foot.
- If someone asks *"but how does the wrapper know the current budget?"* — answer: *"It reads it from the request context. Contextvars in Python, AsyncLocal in Node, whatever your language does for request-scoped state. Same pattern as tracing."*
---

## Slide 14 · Experiment: controlled degradation test

### What this slide is really about
This is the **setup slide** before the payoff. In the next 3 slides you're going to show charts and numbers that prove your idea works. But numbers only mean something if the audience trusts the experiment that produced them.

Slide 14 buys that trust. It says: *"Here's exactly what I ran. Here's what varied. Here's what stayed constant. Here's what I measured. You can rerun this yourself."*

Think of it as the **methods section** of a research paper — boring on its own, but the whole rest of the talk collapses without it.

### First: what is a "controlled degradation test"?

Plain English: **you deliberately break something in a repeatable way, watch how the system reacts, then let it recover.**

Analogy: it's like a **stress test for a bridge**. Civil engineers don't wait for a random truck to overload the bridge. They roll a controlled amount of weight on, measure the deformation, roll it off, see if it snaps back. That gives them numbers they can trust — because they know exactly what caused the stress.

Same idea here. You inject a **known amount of pain** (latency + failures) into a **known part of the system** (the risk service) for a **known window** (16 seconds). Then you watch what your retry policy does. Then you let it recover. Repeat with a different policy. Compare.

**Why not just point at a production outage and analyze it?** Because you can't rerun a production outage with a different retry policy. In a simulator you can. Same seed, same load, same injection — change only the policy. That's what "controlled" means.

### The experiment setup, unpacked

**The workflow** — 3 microservices in a chain:
```
Agent tool call → Approval → Risk → Data Store
```
Why this shape? Because it's the **minimum viable retry-storm target**. You need at least 3 hops for cascading retries to compound (3 layers, each retrying 2×, gives you 2³ = 8 downstream attempts per root request). Add the agent at the front so we can measure **agent-driven amplification** too — that's the AI-specific point of the whole talk.

**The load** — 50 root requests/second for 40 seconds:
- 50/s is enough to expose queueing behavior but small enough to run on a laptop
- 40s is enough to see the system pre-injection (healthy), during injection (stressed), and post-injection (recovering)

**The injection** — latency + failures at the risk service, from t=8s to t=24s:
- The **first 8 seconds** are the "healthy baseline" — you should see all policies look identical here
- **Seconds 8–24** are the storm window — latency climbs, failure probability climbs from 0.5% to 55%
- After **t=24s** you're watching **recovery** — does the system snap back or stay broken?

**Why the risk service specifically?** Because in the workflow it's a **middle hop** with dependents (Data Store) and callers (Approval). Breaking a middle hop is the worst case — it makes both the upstream caller AND the downstream chain retry. If your policy handles this, it handles everything.

### The three policies, and why each exists

You're comparing three policies on the SAME code path with the SAME random seed. The only thing that changes is the retry-decision logic. This is the scientific-method part.

| Color | Policy | What it represents in the real world |
|---|---|---|
|  **Red** | **Independent retries** | The naive default. Every layer has its own retry counter, no coordination. This is what 90% of production code does today. Baseline for "what happens without any coordination." |
|  **Orange** | **Backoff + jitter** | The industry "best practice" answer. Still independent retries — just spread them out over time so they don't all hit at once. Represents everyone who says *"we already handle this, we use exponential backoff."* |
|  **Green** | **Shared budget + deadline** | Your contribution. Workflow-scoped admission control — all layers read the same budget, decrement it, and refuse when it's exhausted. |

**Why include red AND orange?** Because if you only compared "naive" vs "your fancy thing," the audience would object: *"of course yours wins, you compared it to the worst baseline."* Adding orange (backoff+jitter) is the honest comparison — you're beating the *industry-recommended* answer, not just the strawman.

### The five metrics you're measuring

These five numbers are the vocabulary for the next 3 slides. If the audience doesn't understand them here, they won't understand the payoff charts.

| Metric | Plain English | Why it matters |
|---|---|---|
| **Amplification** | Total downstream attempts ÷ root requests. If 100 users clicked "submit" and the system made 300 downstream calls, amplification = 3.0. | Direct measure of "how much extra load did retries create?" Higher = worse. |
| **p99 latency** | The 99th-percentile response time. 99% of users saw a response at or under this number. | Tells you the "long-tail" pain. Averages lie during storms; p99 tells the truth about the users having a bad time. |
| **SLO goodput** | Percentage of requests that finished within the 1.5-second SLO. NOT raw completion rate. | This is the headline. A request that finishes at 4.4s is "complete" but the user has already left the app. Goodput is what actually matters. |
| **Expired workflows** | Requests where the wall-clock deadline blew past. The system tried, but the deadline was already dead. | Direct measure of user-visible failure. Every expired workflow is a churned user. |
| **Stabilization** | Did the system recover after the injection window ended, or is it still ringing? | Tests whether the policy is stable or metastable. Some policies survive the storm but stay broken afterward. |

### The mental model to hold in your head

Imagine you're running this experiment on your laptop right now. What you'd see is a 40-second video with three lines overlaid:

- **Seconds 0–8:** all three lines are on top of each other, boring flat line. Everything's healthy.
- **Seconds 8–24:** injection starts. Red climbs steeply. Orange climbs almost as steeply (backoff didn't save it). **Green plateaus.**
- **Seconds 24–40:** injection ends. Red and orange are still elevated — they're still working through the retry backlog they created. Green is already back to baseline.

That's the story. Slide 14 sets up the experiment. Slide 15 shows the video's peak moment. Slide 16 shows the pivot from "who finished" to "who finished *in time*." Slide 17 shows the final numbers.

### What to say (natural)

> "Before I show you any numbers, I want to be clear about what I ran, because numbers without methodology are marketing.
>
> This is a controlled degradation test. Think of it as a stress test for a bridge — you roll a known weight onto the bridge, watch how it deforms, roll it off, see if it snaps back. Same idea here, but for a distributed system.
>
> [Point at the top-left workflow panel.] Three services in a chain. Approval, Risk, Data Store. A synthetic agent tool call at the front — so we can measure agent-driven amplification, not just service-driven. Fifty root requests per second for forty seconds. Runs on a laptop.
>
> [Point at the top-right injection panel.] From second eight to second twenty-four, I inject latency and failures into the risk service. Failure rate climbs from half a percent to fifty-five percent. That's the storm window. Before second eight, everything's healthy. After second twenty-four, we watch recovery.
>
> Why the risk service? Because it's a middle hop — breaking a middle hop is the worst case, it stresses both the upstream caller and the downstream chain.
>
> [Point at the three color cards.] Three policies, same code path, same random seed. Only the retry logic changes.
>
> Red: **independent retries** — every layer decides in isolation. This is your naive baseline.
>
> Orange: **backoff plus jitter** — still independent, just spread over time. This is the industry-recommended answer that most people already have.
>
> Green: **shared budget plus deadline** — the workflow-scoped admission we just built. All layers read the same budget.
>
> **Remember these colors.** Red, orange, green. You're going to see them on the next three slides.
>
> [Point at the yellow SLO primer at the bottom.] One definition before we look at charts — **SLO goodput**. That's completions inside the 1.5-second SLO. Not raw completion rate. A request that finishes at 4.4 seconds is technically complete — but the user has already closed the app. Watch this metric. It's the one where the policies actually diverge.
>
> All the code is public. Repo is at github dot com slash sibasispadhi slash acm dash tech dash talk. You can rerun everything I'm about to show you."

### Watch-outs
- **Do NOT show any numbers on this slide.** Numbers come in slides 15–17. This slide is *setup*. If you leak the answer here, you kill the reveal.
- **Anchor the colors HARD.** Say "red, orange, green" three times if you have to. The next 3 slides are impossible to follow if the audience doesn't map colors to policies now.
- **The SLO primer is not a footnote — it's a plant.** If you skip the definition here, slide 16's "81% completed vs 72% on-time" pivot lands weaker because the audience doesn't have the vocabulary yet.
- **The bridge analogy is optional.** Use it only if you feel the audience needs a mental model. If they nod at "controlled degradation test," skip the analogy — you'll save 15 seconds.
- **Don't defend the load number (50 req/s).** If someone asks "why not 5000?" in Q&A, the answer is: *"the shape is what matters — the storm dynamics look the same at 5000, I just can't run 5000 on a laptop."* But don't preempt this on the slide.
- **Don't get pulled into a math discussion of the failure probability curve.** If asked, say: *"linear ramp from 0.5% to 55% over the 16-second window. Chosen to look like a realistic degradation, not a step function."*

### If someone asks in Q&A

**Q: Is this simulated or a real deployment?**
> *"Simulated. Discrete-event simulator, Python. The advantage is reproducibility — same seed, same result. The disadvantage is it can't catch real-world weirdness like GC pauses or noisy neighbors. For our question — does workflow-scoped admission bound amplification — simulation is the right tool."*

**Q: Would the results change at higher load?**
> *"The shape wouldn't. The absolute numbers would. Amplification and goodput are ratios — they should hold across load levels. Peak queue depth and p99 latency scale with load, but the *relative* differences between policies stay."*

**Q: Why 1.5 seconds for the SLO?**
> *"Rough approximation of a user-facing tap-to-response budget in mobile fintech. If your SLO is different, the goodput numbers change but the direction doesn't — the shared-budget policy wins at every SLO I tested."*

**Q: What's the failure model? Are the failures independent?**
> *"Bernoulli per-request during the injection window — each request has an independent probability of failure, drawn from the ramp curve. Not fully realistic (real outages are correlated) but a fair worst-case for retry-storm dynamics."*

---

## Slide 15 · Where the storm actually hits (the money chart)

### What this slide is really about
The single most important visual in the deck. Three lines. Same workload. Different retry policy. Two of them are indistinguishable disasters. One is bounded.

### The concept, unpacked
- **Red (independent):** climbs to ~220 in-flight. Storm.
- **Orange (backoff+jitter):** also climbs to ~220. Same storm, spread over slightly more time.
- **Green (shared budget):** plateaus at ~50 and holds. Not a spike, not a ramp. A ceiling.

**The counter-intuitive punch:** backoff+jitter looks *identical* to independent. This is the moment you challenge the audience's default assumption.

### What to say (natural)
> "OK, here it is. Same workload. Same failure injection. Same code path. Only the retry policy differs.
>
> Look at red — that's independent retries. Climbs to about two hundred and twenty in-flight against a twenty-slot capacity. Now look at orange — that's backoff plus jitter, the industry-standard fix. It's… basically identical. Same shape, same peak. That's the counter-intuitive punch. Backoff plus jitter, on its own, buys you almost nothing here. Because it spreads retries out — it doesn't *reduce* them.
>
> Now look at green. Shared budget plus deadline. It plateaus at about fifty in-flight. Not a ramp. A ceiling. That is what bounded action looks like. Nothing else in the system is different.
>
> [Point at the green takeaway pill.] Roughly four times lower peak queue depth. Same workload, same failures, same code. Only the policy changed."

### Watch-outs
- People will assume backoff fixes this. Their surprise is the whole point of the slide.
- Land the "4×" number verbally — it's the memorable stat from this chart. Point at the pill as you say it.

---

## Slide 16 · Goodput ≠ throughput

### What this slide is really about
Nuance. The naive metric (completions) makes independent retries look OK. The right metric (goodput within SLO) tells the actual story.

### The concept, unpacked
- **Completion** = the request eventually finished.
- **Goodput** = the request finished *in time to be useful*.

"Completed late work is still wasted work" — that's SRE Book, canonical. A payment approval that returns after 4.4 seconds is functionally a failure — the user has already retried, closed the tab, or given up.

Independent completes 81% of requests but only 51% are on time. Shared completes 76% but 72% are on time. **On-time absolute goodput** — the thing that actually matters to users — goes from ~42% to ~55%.

### Concrete example
A pizza delivery place that delivers 100% of pizzas has 100% completion. If half of them arrive an hour late and cold, their *useful* completion rate is 50%. Same food, same driver — but only the on-time deliveries count. This is why "throughput" is a lying metric during overload.

### What to say (natural)
> "Now here's the nuance. If you just look at total completions, independent retries look fine — 81 percent. Shared budget only completes 76 percent. On paper, independent wins.
>
> But Google's SRE book has this line: **completed late work is still wasted work.** Now look at SLO goodput — the fraction that finished under one and a half seconds. Independent drops to 51 percent. Shared budget is at 72 percent.
>
> [Point at the three green hero-stat cards at the bottom.] Here's the delta. Plus twenty-two percentage points of SLO goodput. Minus forty-two percent on p99 latency. And the failure mode itself changes — from *fail slow* (looks like success, isn't) to *fail fast* (visible, alertable, actionable).
>
> So the question I want to leave you with: would you rather ship 81 percent of requests with a 4.4-second tail? Or 76 percent of requests where 72 percent are on time?
>
> [PAUSE. Do not fill the silence.]"

### Watch-outs
- The pause matters. Let people do the mental math themselves.
- The "fail slow vs fail fast" framing on the third stat card is genuinely important — don't skip it. Alerting on a request that took 4.4s is *much* harder than alerting on an explicit fail-fast rejection.

---

## Slide 17 · Results summary

### What this slide is really about
Land the plane. Full numeric proof, condensed into one table.

### The concept, unpacked
Every metric that matters, side by side:
- Amplification: **-7%** — not the headline
- p99 latency: **-43%** — huge
- SLO goodput: **+21 percentage points** — the headline
- Expired workflows: **-95%** — dramatic
- Bottleneck peak depth: **-77%** — visually obvious in the chart

### What to say (natural)
> "OK, here's the whole story in one table.
>
> Amplification: only a modest drop, from 3.07 to 2.87 — this is not the story. The story is what those retries buy you.
>
> P99 latency: forty-three percent lower. Four point four seconds down to two and a half.
>
> SLO goodput: twenty-one percentage points higher. This is the headline.
>
> Expired workflows — the ones that blew their deadline — down ninety-five percent. From 146 to 8.
>
> Bottleneck peak depth: seventy-seven percent lower. That's the chart on the right, in miniature. Red and orange grow linearly. Green plateaus.
>
> [Point at the yellow insight strip below the table.] Now here's the counter-intuitive part: raw amplification barely moved. 3.07 to 2.87 — essentially the same number of retry attempts. But peak queue depth dropped seventy-seven percent. **Same retries. Different where they land.** Shared budget refuses the retries that would hit the overloaded bottleneck — they never make the call. That's the mechanism.
>
> [If demoing live: switch to full_dashboard.html.]
>
> These are reproducible numbers. Reset the random seed, run it again, get the same story."

### Watch-outs
- Amplification is a distraction. Do not dwell on it. Land on goodput and expired workflows.
- The yellow insight strip is subtle but important — it's the mechanism explanation. If asked "why doesn't amplification move much?" answer from that strip.

---

## Slide 18 · What this does NOT solve

### What this slide is really about
Earn credibility by disclaiming. If you claim your technique solves everything, no engineer in the room will trust you.

### The concept, unpacked
Five things this technique **cannot** fix:
1. **Bad capacity planning** — if μ is too small, admission just makes you drop requests more gracefully.
2. **Incorrect timeouts** — per-hop timeouts must be less than the workflow deadline.
3. **Non-idempotent operations** — admission gates the retry, but the operation still has to be safe to repeat.
4. **Missing overload signals** — the gate needs telemetry to consult.
5. **Poorly scoped agent authority** — if the agent can invent new call graphs the gate never saw, all bets are off.

Frame it as: this is a **control-plane** fix. It doesn't compensate for a broken data plane.

### What to say (natural)
> "I don't believe this technique is a silver bullet, and I want to be explicit about what it doesn't fix.
>
> It doesn't fix bad capacity planning. If μ is too small in the first place, all admission does is drop requests more gracefully. It doesn't fix incorrect timeouts — your per-hop timeouts have to be less than the workflow deadline, or the deadline is a lie. It doesn't fix non-idempotent operations — the gate lets you retry safely, but the operation still has to be safe to repeat.
>
> It requires telemetry — the overload signal has to come from somewhere real. And it requires **scoped** agent authority — if the agent can invent new call graphs the gate never saw, none of this applies.
>
> Shared budget plus deadline is a **control-plane fix**. It does not compensate for a broken data plane or a mis-designed workflow.
>
> [Point at the stack diagram.] Here's where this talk sits in a healthy stack. Bottom layer: data plane — capacity, autoscaling, idempotency. Middle: reliability primitives — per-hop timeouts, circuit breakers, telemetry. Top layer: retry admission coordination. **You need all three.** This talk adds the top one — the others are prerequisites. If you don't have the bottom two, fix those first."

### Watch-outs
- Do NOT extemporize additional limitations here — you'll open Q&A doors you don't want opened. Stick to the five listed.
- The stack diagram protects you from "but you didn't cover X" pushback — you've explicitly named X as a prerequisite.

---

## Slide 19 · Three takeaways + close

### What this slide is really about
The three sentences your audience will remember in a week. Everything else is fog.

### The concept, unpacked
1. **Retries are load, not free recovery.** — reframes retries from safety to cost.
2. **Local retry limits do not bound workflow amplification.** — kills the "we already have retries capped" objection.
3. **AI-agent tool calls must share the same retry budget and deadline as the services they invoke.** — the AI-specific point that makes this talk timely.

Then the close: **"Reliable autonomy requires bounded action."** Six words. Says everything.

### What to say (natural)
> "Three things to leave with.
>
> One. **Retries are load, not free recovery.** Every retry is new work against the system that just failed. Treat it that way.
>
> [Pause.]
>
> Two. **Local retry limits do not bound workflow amplification.** Every layer can be bounded. The product across layers is not.
>
> [Pause.]
>
> Three. **AI-agent tool calls must share the same retry budget and deadline as the services they invoke.** Otherwise your agent is just a very fast source of independent retry decisions.
>
> [Pause. Then land it.]
>
> **Reliable autonomy requires bounded action.**
>
> [Pause. Then point at the four blue pills.] Twenty-two points of goodput. Forty-three percent less p99 latency. Ninety-five percent fewer expired workflows. One decorator per tool call. That's it.
>
> [Then:] Anusha, over to you."

### Watch-outs
- Long pauses between the three takeaways. Silence is your friend here.
- The final line — do not soften it, do not add a "thank you" until after. Land the sentence *first*.
- The four blue pills are the tweetable recap. Read them out loud — audience takes photos of exactly this slide for their social feed.
- The "one decorator per tool call" line is the money implementation-cost claim. Do NOT skip it.

---

## Slide 20 · Thank you (closing slide, displayed during Q&A)

### What this slide is really about
Nothing to *say*. This slide stays on screen while Anusha runs Q&A. Its job is to reinforce your brand + thesis + contact info for the audience taking photos.

### What to say (natural)
Nothing verbal on this slide. Land the previous slide's takeaways and hand off to Anusha — the thank-you slide appears behind you as the Q&A begins.

### Watch-outs
- Do NOT read the slide aloud ("thank you, my name is Sibasis..."). The previous slide already did the human handoff. This slide is a **backdrop**, not content.
- If your last takeaway lands with silence, resist the urge to fill it. The thank-you slide behind you is doing the work.
- If someone asks about the credentials strip on this slide during Q&A, keep it under 10 seconds — you already established credibility on slide 2.

---

## Meta-notes for your own study

### The four sentences that carry the whole talk
1. *An AI action can be locally reasonable and globally harmful.* (slide 4)
2. *Local safety is not global safety.* (slide 8)
3. *The safety boundary is outside the model.* (slide 12)
4. *Reliable autonomy requires bounded action.* (slide 19)

If you can only get these four sentences across, the talk has done its job.

### The one number that carries the whole demo
**+21 percentage points of on-time SLO goodput** (slide 16 & 17). Everything else is supporting evidence.

### The one chart that carries the whole demo
**Slide 15 queue-depth chart.** Three lines, same workload, only the policy differs. This is the visual people will remember.

### What to do if you're going long
- Cut slide 9 to 30 seconds. ("Backoff, jitter, throttling, deadlines — well-documented. But they don't coordinate across layers. Moving on.")
- Skip slide 13 diagram narration. Just say the last line: "put admission in the tool wrapper, not the LLM prompt."
- Compress slide 18 to two of the five limitations.

### What to do if you're going short
- Add a real-world war story on slide 6 (30–60s). Any 2 AM outage where you saw the linear ramp.
- Expand the "why now" section on slide 4 — talk about how many tool calls a modern agent makes in a minute.
