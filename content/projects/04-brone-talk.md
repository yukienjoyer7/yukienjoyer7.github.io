+++
title = "BRONE Talk"
slug = "brone-talk"
description = "End-to-end spoken QA pipeline grounded in university facts on Universitas Brawijaya's social robot."
weight = 4

[extra]
num = "04"
short_title = "BRONE Talk"
meta = "LLM & Robotics Engineering, Team Lead & LLM Engineer, 2026"
index_meta = "LLM & Robotics, Team Lead, 2026"
question = "Can a campus social robot answer spoken questions end to end, quickly and grounded in university facts?"
thumb = "assets/projects/brone-talk.webp"
thumb_alt = "BRONE Talk campus social robot"
repo = "https://github.com/yukienjoyer7/brone_talk"
stack = [{ name = "Python", icon = "python" }, { name = "DeepSeek", icon = "deepseek" }, { name = "llama.cpp" }, { name = "MQTT", icon = "mqtt" }]
+++

**Role:** Team Lead and LLM Engineer (Universitas Brawijaya). Coordinated the STT, TTS, and RAG workstreams behind fixed interfaces and built the DeepSeek response layer with hybrid retrieval, chunk similarity gating, and grounding checks.

## I. The Engineering Problem

A campus social robot has to listen in a noisy room, ignore background team chatter, retrieve accurate university facts (tuition/UKT, faculties, campus info) without hallucinating, and speak back fast enough to feel like a real conversation. Six subsystems fire in sequence for every turn, each adding latency and its own failure mode.

Early iterations without wake-word gating triggered constantly on ambient conversation: **18 of 67** logged answers came from people casually saying the robot's name mid-chat.

## II. Production Architecture

The stack runs in production as a user systemd unit (`brone-talk.service`) on an **Intel NUC i7-1260P (30 GB RAM)** alongside a local `llama.cpp` embedding server (`brone-v4-embed`, total footprint **~2.5 GB RAM**), publishing per-stage telemetry over **MQTT** to the robot's Jetson.

<div class="pipeline">"halo brone" (openWakeWord) -&gt; 60s window -&gt; STT (MAI / Whisper) -&gt; layered QA (FAQ / hybrid RAG + DeepSeek) -&gt; grounding check -&gt; Piper D21 TTS -&gt; speaker</div>

- **Wake word & session window:** `openWakeWord` listens continuously for *"halo brone"* (STT stays off while sleeping). Once awake, the robot responds *"Ya?"* and opens a **60-second conversation window** so follow-up questions work naturally without repeating the wake phrase, including single-turn follow-up context (e.g., *"kalau FT?"*).
- **Hybrid STT & hardware fallback:** Cloud **MAI-Transcribe-2** with automatic local **faster-whisper small** fallback, plus wireless mic falling back to a **reSpeaker XVF3800** array and USB CS202 speaker.
- **Layered answer engine:** Checks clock/fixed small-talk (43 entries) and semantic **FAQ matching** (`bge-m3` over 141 FAQs / 659 variations) first so routine questions skip the LLM completely and still work offline. Open-ended questions run hybrid **BM25 + embedding RAG** (226 chunks including 2026 UKT/IPI tables) -> chunk similarity gate -> **DeepSeek** cloud LLM -> anti-hallucination grounding check.
- **Voice output:** Fine-tuned **Piper D21** TTS running locally on-device.

| Stage | Component | Runs on |
| --- | --- | --- |
| Wake word | openWakeWord ("halo brone") | Device (NUC) |
| STT | MAI-Transcribe-2, faster-whisper fallback | Hybrid |
| FAQ & Retrieval | bge-m3 semantic FAQ + BM25/embedding RAG | Device (NUC) |
| LLM | DeepSeek + grounding check | Cloud (FAQ offline) |
| TTS & Telemetry | Fine-tuned Piper D21 + MQTT to Jetson | Device (NUC) |

## III. Measured Performance

The codebase totals **~3,900 lines of Python** with **90 passing unit tests** and environment-driven configuration (`BRONE_*`). In **~2.3 hours** of production wake-word logs:

- **18 wakes** detected (confidence 0.62–0.94), **21 answers** delivered, and **0 false triggers** from background team conversation.
- **FAQ & fixed small-talk latency:** ~60 ms compute (~2–2.5 s end-to-end question-to-speech).
- **LLM turns:** median 3.1 s cloud LLM call (**~5–7 s** end-to-end question-to-speech).

## IV. Known Limits

Latency figures come from internal development and campus-test logs rather than a formal production SLA. Barge-in interruption (saying *"halo brone"* while the robot is still speaking) is implemented in software but not yet working reliably on the physical robot hardware due to acoustic echo.
