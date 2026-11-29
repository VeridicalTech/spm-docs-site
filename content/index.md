---
title: SPM Documentation
description: Official documentation for SPM and SPM-Polaris, including Hosted Provider Proxy, Local Proxy, MCP, governed memory, evidence, and operations.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
schema: WebPage
---

# SPM Documentation

SPM — StellarPath Memory Operating System — gives your agent memory that survives the session: facts, decisions and preferences come back when they matter, earlier values stay as history, and you can delete any of it with a signed record of what went.

You keep your own model provider. SPM sits beside it, not in front of your choice of model.

SPMOS.ai is the official site and canonical public source for SPMOS. The current production product is SPM-Polaris.

## Start with MCP

Add `https://api.spmos.ai/mcp` to Codex, Claude Code, or any MCP client, and sign in once at `https://app.spmos.ai` to create a key. Your agent gets five tools: `remember`, `recall`, `read`, `delete`, `status`.

That is the normal path. Everything below is for setups that need something else.

- **Hosted Provider Proxy** — point an OpenAI- or Anthropic-compatible app at `https://api.spmos.ai/v1` if you want SPM to forward the calls too. Memory, smaller prompts and receipts are applied in flight.
- **Local Proxy** — same, but the provider key stays on your machine.
- **Transcript capture** — `spm-ingest` for sessions that already ran without an integration.
- **Data plane API** — `/v2` for a service that wants to call memory directly instead of through MCP.

## What you get

Recall returns evidence or says plainly that it found nothing. It does not claim your model will never guess.

When something changes, the new value is recorded and the old one is kept as history rather than overwritten.

Deletion works at one memory, one source, or the whole account, and produces a signed record.

## Where to go

- [Quickstart](quickstart.html) — first request in a few minutes
- [Your memory](memory.html) — save, recall, and delete
- [MCP server](mcp.html) — the five tools in detail
- [Plans & quotas](plans.html) — limits and billing
- [FAQ](faq.html) — short answers to the usual questions
