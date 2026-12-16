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

I led the conversational stack for BRONE (Universitas Brawijaya's campus social robot) as Team Lead and LLM Engineer. I coordinated the STT, TTS, and RAG workstreams behind fixed interfaces and built the DeepSeek answer layer with hybrid retrieval, chunk similarity gating, and anti-hallucination grounding checks.

Building a voice assistant for a physical robot in a busy campus room is a completely different game from a web chatbot. Six subsystems fire in sequence on every turn, and every single one adds latency or a weird physical failure mode. Before we added wake-word gating, BRONE constantly jumped into background conversations: 18 of 67 logged answers came from teammates casually mentioning the robot's name mid-sentence.

## I. Running the whole stack inside 2.5 GB on an Intel NUC

The production stack runs as a user systemd service (`brone-talk.service`) on an Intel NUC i7-1260P (30 GB RAM) alongside a local {{< tip id="llamacpp" num="01" title="llama.cpp" note="C/C++ inference engine running our local bge-m3 embedding server (brone-v4-embed on port 8082) with low memory overhead." url="https://github.com/ggml-org/llama.cpp" url_label="github.com/ggml-org" />}} embedding server (`brone-v4-embed`), publishing per-stage telemetry over {{< tip id="mqtt" num="02" title="MQTT" note="Lightweight pub/sub messaging protocol used here to stream turn state, latency, and audio telemetry from the NUC to the robot's Jetson." />}} to the robot's Jetson. Over time we pruned both the reranker (Nov 12) and the local LLM (Nov 24), trimming the live footprint down to roughly 2.5 GB of RAM while keeping the fast offline path intact.

<div class="pipeline">"halo brone" (openWakeWord) -&gt; 60s window -&gt; STT (MAI / Whisper) -&gt; layered QA (FAQ / hybrid RAG + DeepSeek) -&gt; grounding check -&gt; Piper D21 TTS -&gt; speaker</div>

To stop random room chatter from waking the robot, {{< tip id="oww" num="03" title="openWakeWord" note="Lightweight on-device keyword spotter listening continuously for 'halo brone' while keeping STT completely off during sleep." />}} listens continuously for *"halo brone"* while STT stays off. Once awake, BRONE replies *"Ya?"* and opens a 60-second conversation window (`BRONE_KWS_WINDOW_SECONDS=60`) so follow-up questions work naturally without repeating the wake phrase, including single-turn follow-up context (like asking *"kalau FT?"* after a tuition question).

Every stage has a hardware or network fallback. Speech-to-text tries cloud MAI-Transcribe-2 first and falls back automatically to local {{< tip id="whisper" num="04" title="faster-whisper" note="CTranslate2-accelerated local Whisper small model that takes over automatically if cloud STT times out or Wi-Fi drops." />}} (`small`). Audio input prefers a wireless mic and falls back to a reSpeaker XVF3800 array, outputting through a USB CS202 speaker using a fine-tuned {{< tip id="piper" num="05" title="Piper TTS" note="Fast local neural text-to-speech engine running our custom fine-tuned D21 Indonesian voice completely on-device." />}} D21 voice.

## II. Layered answers so routine questions never touch the LLM

Most campus visitors ask the same core questions (faculties, admissions, 2026 UKT/IPI tuition, clock, greetings), so sending every turn to a cloud LLM wastes latency and money. Our answer engine checks cheap local layers first: clock and 43 fixed small-talk responses, then semantic FAQ matching using {{< tip id="bgem3" num="06" title="bge-m3" note="Multilingual dense embedding model hosted locally via llama.cpp for semantic FAQ matching and hybrid RAG retrieval." />}} across 141 FAQs (659 phrasing variations). Those turns skip the LLM completely and keep working even when campus Wi-Fi drops.

Only open-ended questions hit the hybrid BM25 + embedding RAG layer (226 chunks covering campus docs and 2026 UKT/IPI tables). Retrieved chunks pass through a similarity gate before reaching DeepSeek, and the generated reply passes a grounding check so the robot refuses to invent tuition numbers or outdated graduation schedules (`make kb-check` flags stale KB entries).

<details class="post-details">
  <summary>System breakdown &amp; measured production logs</summary>
  <div class="post-details-body">

| Stage | Component | Runs on |
| --- | --- | --- |
| Wake word | openWakeWord ("halo brone", 60s window) | Device (NUC) |
| STT | MAI-Transcribe-2, faster-whisper small fallback | Hybrid |
| FAQ &amp; Retrieval | bge-m3 semantic FAQ (141 FAQs) + BM25/dense RAG (226 chunks) | Device (NUC) |
| LLM | DeepSeek + chunk gate + grounding check | Cloud (FAQ offline) |
| TTS &amp; Telemetry | Fine-tuned Piper D21 + MQTT telemetry to Jetson | Device (NUC) |

Codebase &amp; telemetry snapshot (~3,900 lines of Python, 90 passing unit tests, `BRONE_*` env config):
- Wake-word production logs (~2.3 hours): 18 wakes detected (confidence `0.62–0.94`), 21 answers delivered, 0 false triggers from background team chatter (down from 18/67 in the old mode).
- Compute latency: ~60 ms for FAQ and fixed small-talk (~2 to 2.5 s end-to-end question-to-speech); median 3.1 s cloud LLM call (~5 to 7 s end-to-end).

  </div>
</details>

## III. What broke in real campus testing

The most useful engineering work happened after the first live tests, when real-world edge cases showed up in the logs.

On flaky campus Wi-Fi, MAI's internal 3.5-second timeout didn't actually cap total request time, so STT occasionally hung for 7 to 26 seconds. Wrapping the cloud call in a worker thread with a hard 3.5-second total deadline fixed it cleanly and handed control straight to local `faster-whisper` whenever the network stalled. We also fixed two sneaky conversation-window bugs: utterances could stretch to ~16 seconds instead of the 8-second cap because leftover window time got tacked on, and closing remarks like *"Udah, BRONE."* were falsely triggering *"Ya?"* until we required the full wake phrase.

## IV. The one problem still open: hardware barge-in

Saying *"halo brone"* while BRONE is mid-sentence (barge-in interruption) works in software, but still fails on the physical robot. BRONE's own speaker blasts the nearby mic (RMS 0.05 to 0.17, clipping), and the XVF3800's hardware echo cancellation has no clean playback reference. We tried routing an AEC reference through a combined PulseAudio/PipeWire sink; it reduced echo, yet the chip aggressively muted the mic too, leaving barge-in at 0/7, so we rolled that back. Fixing it properly will take either physical speaker-mic separation, retraining the wake-word model with BRONE's own echo, or a simple physical/screen interrupt button.
