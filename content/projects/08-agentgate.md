+++
title = "AgentGate: AI Agent Safety Guardrails"
slug = "agentgate"
description = "Framework-agnostic Python guardrail runtime enforcing pre-execution policies, human approval, and audit trails."
weight = 8

[extra]
num = "08"
short_title = "AgentGate"
meta = "AI Safety Engineering, Basic Computing Community, 2026"
index_meta = "AI Safety Engineering, BCC Filkom, 2026"
question = "How do you let an autonomous LLM agent call real APIs and browsers without handing it unchecked execution?"
thumb_text = "AgentGate"
repo = "https://github.com/yukienjoyer7/agent-gate"
stack = [{ name = "Python", icon = "python" }, { name = "FastAPI", icon = "fastapi" }, { name = "PostgreSQL", icon = "postgresql" }, { name = "Ollama", icon = "ollama" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "FastAPI", icon = "fastapi" }, { name = "PostgreSQL", icon = "postgresql" }]
+++

I co-developed AgentGate at Basic Computing Community (FILKOM Universitas Brawijaya), working on the Python guardrail runtime that enforces pre-execution policies, human-in-the-loop approval flows, and structured audit trails across real external tools.

Once you wire an LLM agent into real side-effecting tools (reading local files, sending Telegram messages, creating calendar events, clicking buttons in a browser, or starting a Stripe checkout), prompt instructions like *"please don't do anything dangerous"* stop being a real safety boundary. Prompts can be overridden, they give you no pause button before an irreversible action, and they leave no structured audit log after something goes wrong.

## I. Separating planning from execution

AgentGate sits as a hard runtime boundary between the LLM planner and every tool executor. The planner is never allowed to execute a tool directly; it can only propose a structured {{< tip id="actionreq" num="01" title="ActionRequest" note="Typed schema representing a proposed tool call (target connector, operation, and arguments) evaluated by the guardrail before any executor runs." />}}.

<div class="pipeline">User prompt -&gt; LLM planner -&gt; ActionRequest -&gt; Guardrail -&gt; Decision router -&gt; API / Browser executor -&gt; ExecutionResult -&gt; AuditEvent -&gt; ActionTrace</div>

Before anything runs, the guardrail inspects the proposed action (combining deterministic policy rules with a local {{< tip id="ollama" num="02" title="Ollama" note="Local LLM runtime hosting the safety detector model (reached from Docker via host.docker.internal) so sensitive payloads don't have to leave the host." url="https://ollama.com/" url_label="ollama.com" />}} detector) and routes it to one of five explicit outcomes: `ALLOW` (execute immediately), `BLOCK` (reject permanently), `NEED_APPROVAL` (pause for {{< tip id="hitl" num="03" title="Human-in-the-loop" note="Execution pauses and waits for an explicit human approve or decline signal before triggering irreversible side effects like payments or outgoing messages." />}}), `SANITIZE` (redact sensitive content or ask the user to supply missing secrets), or `ASK_USER` (request clarification when intent is under-specified).

Every single evaluation, whether allowed, blocked, redacted, or approved by a human, emits an `AuditEvent` stitched into an end-to-end `ActionTrace` so every run is inspectable after the fact.

## II. Two deployment modes, one policy engine

We wanted the exact same safety semantics to work both during quick local prototyping and in a real multi-user web service, so both modes share the same planner, policy engine, approval logic, and seven tool executors (allowlisted local files, GitHub, read-only Gmail, Google Calendar, Telegram, Stripe checkout/refunds, and {{< tip id="playwright" num="04" title="Playwright" note="Browser automation engine wired into AgentGate for guarded open, snapshot, click, type, select, submit, scroll, and screenshot actions." />}} browser automation).

For solo terminal runs, the Local CLI (`agentgate`) only needs Python 3.11+, an LLM API key, and local Ollama, with zero server or database setup. For full deployments, the Server mode runs FastAPI + PostgreSQL (with Alembic migrations auto-applied once Postgres is healthy) + Docker Compose + host Ollama, adding HTTP endpoints, {{< tip id="sse" num="05" title="SSE streaming" note="Server-Sent Events streaming real-time planner proposals, guardrail verdicts, approval pauses, and execution results to clients." />}}, OAuth flows, Stripe/Telegram webhooks, and an interactive browser demo.

<details class="post-details">
  <summary>Decision matrix, supported executors &amp; runtime modes</summary>
  <div class="post-details-body">

Five guardrail decisions:

| Decision | Runtime Behavior |
| --- | --- |
| `ALLOW` | Execute the proposed tool call immediately |
| `BLOCK` | Reject the call and log the violation |
| `NEED_APPROVAL` | Pause execution until a human approves or declines |
| `SANITIZE` | Redact sensitive content or prompt the user for missing/sensitive input |
| `ASK_USER` | Ask a clarifying question when parameters or intent are ambiguous |

Supported connectors &amp; operations:
- Local files: `read` (restricted to allowlisted directories only)
- GitHub: `repo_metadata`
- Gmail: `list_messages` (read-only)
- Google Calendar: `list_events`, `create_event`
- Telegram: `send_message`, `answer_callback_query`, `edit_message_reply_markup`
- Stripe: checkout `create/retrieve/expire`, refund `create/retrieve`
- Browser (Playwright): `open`, `snapshot`, `click`, `type`, `select`, `submit`, `scroll`, `screenshot`

  </div>
</details>

## III. Why keep it framework-agnostic

Agent frameworks churn fast, and baking safety rules inside one framework's callback hooks makes policies hard to test and easy to bypass. Treating policy evaluation, human approval, and audit logging as an explicit pre-execution runtime boundary keeps risky tool calls inspectable and interruptible regardless of which LLM or orchestration loop sits upstream.
