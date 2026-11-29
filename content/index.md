---
title: SPM Documentation
description: Official documentation for SPM and SPM-Polaris, including Hosted Provider Proxy, Local Proxy, MCP, governed memory, evidence, and operations.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
schema: WebPage
---

# SPM Documentation

After this page you can connect your MCP client to SPM memory at `https://api.spmos.ai/mcp` and use five memory tools.

## Connect your MCP client

Add `https://api.spmos.ai/mcp` to Codex, Claude Code, or any MCP client. Sign in once at `https://app.spmos.ai` to create a key. Your agent gets five tools: `remember`, `recall`, `read`, `delete`, and `status`.

That is the normal path. Choose another path when your setup needs something else.

## Choose another path

| Path | Use it when |
|---|---|
| Hosted Provider Proxy | Point an OpenAI- or Anthropic-compatible app at `https://api.spmos.ai/v1` and let SPM forward the calls. Memory, smaller prompts, and receipts are applied in flight. |
| Local Proxy | Use the same provider-compatible path while keeping the provider key on your machine. |
| Capture or call memory directly | Use `spm-ingest` for sessions that already ran without an integration, or use `/v2` when a service needs to call memory directly instead of through MCP. |

## Know SPM

SPM — StellarPath Memory Operating System — gives your agent memory that survives the session: facts, decisions, and preferences come back when they matter. Earlier values stay as history, and you can delete any of it with a signed record of what went.

You keep your own model provider. SPM sits beside it, not in front of your choice of model.

SPMOS.ai is the official site and canonical public source for SPMOS. The current production product is SPM-Polaris.

## Next

- [Quickstart](quickstart.html) — first request in a few minutes
- [MCP server](mcp.html) — the five tools in detail
- [Your memory](memory.html) — save, recall, and delete
- [Plans & quotas](plans.html) — limits and billing
- [FAQ](faq.html) — short answers to the usual questions
