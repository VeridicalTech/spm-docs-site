---
title: Your memory
description: How SPM writes, retrieves, admits, reads, and deletes memory with provenance, evidence gates, scopes, and verifiable lifecycle controls.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Your memory

SPM saves useful facts, lets you recall their evidence, and lets you remove them. This page explains what is saved, how recall works, and how deletion is verified.

## What gets saved

Memory enters in four ways:

- Your agent calls MCP `remember`, your service calls `POST /v2/ingest`, or you add a source in the console.
- Hosted Provider Proxy or Local Proxy captures eligible user messages, visible assistant replies, and supported tool-result text when your capture policy allows it.
- `spm-ingest` reads transcripts already written by Claude Code or Codex. See [Capture local transcripts](transcripts.html).

SPM never saves model reasoning or thinking blocks, tool-call arguments, partial streamed JSON, or signatures. Those belong to the provider protocol.

Saving the same content twice does not create duplicates. Re-saving a changed document processes only changed parts. If saving is unavailable, the model request may continue, but critical facts are not guaranteed to retry. Save them with `remember` and check readiness.

MCP `remember`, the console, and the direct API create **committed** memory. Proxy-captured conversation creates **observed** memory. Observed memory can be recalled, but consolidation or an explicit save must promote it.

## How memory changes

SPM can consolidate related facts into **observations**. An observation may connect a changed fact to earlier facts. It records a proof count: distinct saved facts supporting it. Deleting its backing sources removes or retires the derived memory.

## Asking questions

Ask in natural language and name one fact with its important qualifiers. For example: “What deployment checks are required before changing the Polaris project?” See [Best practices](best-practices.html#ask-one-focused-recall-question).

SPM returns saved evidence with references to the original text. When none qualifies, it returns an explicit no-evidence result. Check `evidence_decision.status` and `why_no_answer`; a refusal does not prove the fact was never saved. See [Recall verdicts](verdicts.html).

Recall depth is `auto` by default:

- `fast` does one bounded lookup with no extra model cost.
- `auto` tries a fast lookup, then gathers more evidence only when needed.
- `deep` starts multi-round gathering for difficult questions and has the highest configured cost.

Set the default in **Settings → Memory**. That tab also controls whether proxy conversations, user messages, and assistant replies are saved.

## Reading original text

Recall results include short-lived read tokens and source IDs. Pass them as `read_tokens[]` or `source_ids[]` to `read` when you need the saved span or backing source. The current account, memory generation, partition, and access checks still apply.

## Deleting memory

- **One memory:** Use MCP `delete` or the console. The memory and derived data are removed; repeating the deletion returns the original result.
- **All memory:** Use console **Clear memory**. Active memory is wiped and verified absent.
- **Your account:** Use console **Close account**. SPM runs the tracked deletion workflow, including credential revocation.

A deleted source ID cannot be reused until you clear memory. Each completed purge produces a signed receipt. Deletion removes active memory; older backups age out on their normal retention schedule.

## Privacy and partitions

Only your account can receive your memory. A degraded lookup fails openly or returns less; it never returns another account’s memory.

A namespace is a stored-memory scope. Clearing memory starts a new generation and retires the old source IDs, so a deleted ID cannot come back.

For several end users, use a stable `user_partition` with one SPM key. The key needs `memory:partition`; it travels through `remember`, `recall`, and `read`. MCP `status` and `delete` do not accept `user_partition`; use source IDs instead.

Partition selection is not authentication. Your application must authorize partition and source-ID access and protect its application key. An omitted partition uses the tenant’s default space. Use opaque stable IDs such as application user UUIDs, not secrets or mutable display names.

Next: [Capture local transcripts](transcripts.html).
