---
title: How SPM works
description: Architecture of SPM-Polaris across hosted memory, provider traffic, recall, compression, storage, deletion, and failure behavior.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
---

# How SPM works

SPM stores eligible text in hosted memory, recalls it, and can shorten history. Use a hosted proxy, local proxy, MCP, data-plane, or transcript capture.

## Request paths

```
Hosted Provider Proxy
client -> api.spmos.ai -> memory lookup -> your provider
                         | receipts + eligible saved text
                         v
                    hosted SPM memory service

Local credential custody
client -> 127.0.0.1 Local Proxy -> your provider
              |
              +---- memory lookup + eligible saving ----> hosted SPM memory service

MCP
agent -> api.spmos.ai/mcp -> hosted SPM memory service

Data plane
your service -> api.spmos.ai/v2 -> hosted SPM memory service

Transcript capture
transcripts on disk -> spm-ingest -> api.spmos.ai/v2 -> hosted SPM memory service
```

Paths share hosted memory. Only a proxy can compress model traffic. Local Proxy keeps your key local; memory stays hosted.

The Console, `app.spmos.ai`, manages sign-in, keys, providers, billing, usage, memories, and deletion. The Request service, `api.spmos.ai`, handles authentication, limits, lookup, forwarding, MCP, and receipts. Existing SPM keys work if the Console is unavailable.

## Memory and compression

SPM can save eligible user messages, visible assistant replies, and supported tool-result text under your capture policy. It never saves reasoning, thinking blocks, tool-call arguments, partial JSON, or signatures.

For long conversations, SPM protects recent and protocol-sensitive context, then may remove older exchanges already stored safely. A large removed range may become a deterministic summary with a reversible reference. Otherwise SPM forwards full history, subject to provider limits. Shorter history does not prove every original detail remains available.

With OpenAI Responses and `previous_response_id`, history stays with the provider. SPM sees only the new tail, does not rewrite that history, and may add recalled memory. The result is `bypassed_protected_context`, not a compression failure.

## Deletion and failures

Deleting removes active memory and verifies removal. **Clear memory** resets stored memory. **Close account** also revokes credentials. Deleted source IDs remain unavailable until you clear memory; older backups expire normally.

- Rate limiter unavailable: request blocked with `503`.
- No evidence: explicit no-evidence result, never an invented answer.
- Provider unavailable: provider-shaped error; memory is unaffected.
- Saving unavailable: forwarding may continue with degraded capture. Save critical facts explicitly.
- Lookup degraded: explicit failure or smaller result, never another account’s memory.

Next: [Choose an integration](integrations.html).
