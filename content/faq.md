---
title: FAQ
description: Answers about SPM hosting, Local Proxy, MCP, provider billing, memory refusal, evidence, compression, privacy, deletion, and availability.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
schema: FAQPage
---

# FAQ

About SPM.

## Do I have to move my model provider account?
No. Keep your provider account and billing. SPM adds memory.

## Which integration should I pick?
Use MCP `remember` for explicit memory, the data plane API for direct calls, `spm-ingest` for past sessions, Hosted Provider Proxy for hosted setup, or Local Proxy to keep your key local.

## Can I use memory without a proxy?
Yes. MCP, the data plane API, and `spm-ingest` reach memory directly. The proxy adds compression.

## Is SPM self-hosted?
No. SPM is hosted. Local Proxy handles credentials and traffic.

## What does SPM save?
SPM saves explicit content and, with automatic capture, eligible messages, replies, and tool results. It excludes reasoning, thinking blocks, tool-call arguments, and partial JSON. Capture is best-effort.

## What happens when I change my mind about something?
State what changed and when, inspect evidence, and delete obsolete material if needed.

## What happens when the answer isn't in memory?
Recall may return no evidence and a machine-readable reason. Check it, then ask or look elsewhere.

## Which recall depth should I use?
Keep `auto` for most questions. Use `deep` for hard questions and `fast` for zero extra model cost.

## How should I phrase a recall question?
Ask for one fact and its qualifiers, such as “What deployment checks are required before changing the Polaris project?” See [Best practices](best-practices.html#ask-one-focused-recall-question).

## Can another account see my memory?
No. Memory belongs to your tenant, and results are checked against it.

## When will I see token savings?
When older history is shortened. Short chats may show no reduction. Memory is not a lossless archive.

## Are the token numbers my provider's bill?
No. SPM figures are estimates; your provider bills separately.

## What does SPM charge for?
Your plan covers memory; see [Plans & quotas](plans.html). Your provider bills usage.

## Must SPM store my provider key?
No. With Local Proxy, the key stays in protected local configuration and goes directly to the provider.

## What still reaches SPM when I use Local Proxy?
Memory lookups, recall results, and eligible saved text reach SPM. The full provider request goes directly to the provider.

## Who selects the model?
Your client selects it. SPM routes it through your provider.

## Can I delete my data?
Yes. Delete one memory, all memory with **Clear memory**, or your account with **Close account**. Deletion produces a signed receipt.

## Why can't I reuse a deleted source ID?
Until you clear memory, the deleted ID stays blocked. Use a new ID.

## Why does `spm doctor` pass while a live request fails?
`doctor` checks local configuration, not key scopes, provider credentials, or a complete live request.

## Where are Local Proxy receipts?
Local Proxy exposes per-request `x-spm-*` headers. It does not create hosted receipts or dashboard savings views.

## Why did my request go through unchanged?
Compression may find nothing eligible or prevent removal. Inspect memory, compression, and continuity state; tool-output shortening is separate.

## Why did a very large Responses request add only a few memory tokens?
With `previous_response_id`, reasoning items, or protected tool state, SPM preserves provider history and injects recall at the tail. The receipt shows `bypassed_protected_context`.

## How do I test compression and folding?
Use a multi-turn history whose older exchanges are searchable memory. Do not use `previous_response_id`; verify a lower forwarded count and `committed` continuity. Test provider-managed Responses separately and expect the protected bypass.
