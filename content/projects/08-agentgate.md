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

**Role:** Co-developer (Basic Computing Community, FILKOM Universitas Brawijaya). Co-developed the Python guardrail runtime integrating pre-execution policy enforcement, human-in-the-loop approval flows, and structured audit logging.

## I. Problem

Autonomous agents are increasingly wired into real side-effecting tools: reading local files, sending Telegram messages, creating calendar events, clicking buttons in a browser, or initiating Stripe checkouts. Relying on prompt instructions alone ("please don't do anything dangerous") provides no enforceable boundary, no human checkpoint for irreversible actions, and no verifiable audit trail after the fact.

## II. Runtime Architecture

AgentGate sits between the LLM planner and every tool executor. The planner only *proposes* structured `ActionRequest` objects; AgentGate evaluates each request **before** execution and routes it to one of five explicit outcomes: **execute**, **block**, **ask a human**, **ask the user for missing/sensitive input**, or **redact first**.

<div class="pipeline">User prompt -> LLM planner -> ActionRequest -> Guardrail -> Decision router -> API / Browser executor -> ExecutionResult -> AuditEvent -> ActionTrace</div>

Every evaluated action — whether allowed, blocked, redacted, or approved by a human — produces an `AuditEvent` stitched into an end-to-end `ActionTrace`.

## III. Two Deployment Modes

Both modes share the exact same planner, guardrail policy engine, connectors (Gmail, GitHub, Google Calendar, Telegram, Stripe), and approval semantics:

| Mode | Stack | Best for |
| --- | --- | --- |
| **Local CLI** (`agentgate`) | Python 3.11+, LLM key, local Ollama detector | Guarded agent runs directly from a terminal with no database or server |
| **Server** | FastAPI, PostgreSQL, Ollama, Docker Compose | HTTP API, SSE streaming, OAuth, Stripe/Telegram webhooks, and browser demo |

## IV. Engineering Focus

Rather than tying safety logic to a single agent framework, AgentGate treats policy evaluation and human-in-the-loop approval as a framework-agnostic runtime boundary — making risky tool calls inspectable, interruptible, and auditable by default.
