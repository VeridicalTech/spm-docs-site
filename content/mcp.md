---
title: Connect an MCP client
description: Connect an MCP client to SPM memory tools for governed remember, recall, read, delete, and status operations.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
mode: how-to
---

# Connect an MCP client

After this page, you can connect your MCP client to SPM at `https://api.spmos.ai/mcp` and verify memory operations.

Prerequisite: Keep an SPM API key available and store it outside committed configuration.

## 1. Configure the client

Use the endpoint and bearer token with your MCP client:

```text
https://api.spmos.ai/mcp
Authorization: Bearer spm_live_...
```

The server is named **SPM**. The aliases `add_memory`, `search_memory`, and `delete_memory` behave exactly like `remember`, `recall`, and `delete`. Your agent keeps its existing model conversation unchanged.

Codex uses the [official Streamable HTTP configuration](https://developers.openai.com/codex/mcp#streamable-http-servers). Keep the key in the environment, not the file:

```bash
export SPM_API_KEY="<your SPM API key>"
```

Then add the server:

```toml
[mcp_servers.spm]
url = "https://api.spmos.ai/mcp"
bearer_token_env_var = "SPM_API_KEY"
```

Claude Code and generic MCP JSON use this configuration:

```json
{
  "mcpServers": {
    "spm": {
      "url": "https://api.spmos.ai/mcp",
      "headers": {
        "Authorization": "Bearer spm_live_..."
      }
    }
  }
}
```

Restart the client after adding a server. A 401 `invalid_token` means the server was reached and the key was missing, malformed, expired, revoked, or from another environment.

The MCP service is memory-only: it does not proxy model requests and needs no provider key. `/health`, `/livez` and `/readyz` are unauthenticated; the endpoint itself is not.

## 2. Call the tools

Use these tools for the memory round trip:

- `remember` saves one memory idempotently. It needs `memory:write`.
- `status` reports whether saved memories are ready to recall. It needs `memory:read`.
- `recall` answers a question with the strongest saved evidence. It needs `memory:read`.
- `read` fetches a selected span or its backing source. It needs `memory:read`.
- `delete` removes one memory and everything derived from it. It needs `memory:delete`.

Using `user_partition`, an opaque per-user routing label, also needs `memory:partition`. The `remember` tool accepts `text`, `idempotency_key` (a key that prevents duplicate writes), and optional `source_id` (the saved-content identifier), `topic`, `source_timestamp` (the original event time), and `user_partition`. The `status` tool accepts optional `source_ids[]` (saved-content identifiers) and `wait_seconds` (the maximum wait) up to 30. The `recall` tool accepts one focused `question`, optional `top_k` (the result count) with default 20, `depth` (the evidence-gathering mode), `lane_policy` (the source-selection mode), and `user_partition`. The `read` tool accepts `read_tokens[]` (selected evidence tokens), `source_ids[]`, or both, plus optional `user_partition`. The `delete` tool accepts `source_id` and `idempotency_key`.

## 3. Run a memory round trip

1. Call `remember` with a stable idempotency key.
2. Call `status` with the returned source ID until it is searchable. Stop and inspect `failed`, `dead_letter`, or `not_found` instead of polling forever.
3. Call `recall` with one focused question: the single fact you need, with every qualifier the answer depends on.
4. Call `read` when you need the exact original text.
5. Call `delete` when you are done with test data.

Reusing a deleted `source_id` returns `409 SOURCE_ID_PURGED` until you clear memory. Use a new ID for new content.

## Verify

Run the conformance probe with your own key. It writes a canary in an isolated partition, exercises the whole tool surface, checks the verdict rules, and cleans up:

```bash
curl -fsSLO https://docs.spmos.ai/assets/mcp-conformance.py
export SPM_API_KEY=spm_live_...
python3 mcp-conformance.py           # scorecard
python3 mcp-conformance.py --json    # CI output, exits 1 on a break
```

Expected: the conformance command exits with status 0.

## `answer`

`answer` is the single strongest saved line, not a rewritten summary. `evidence_refs` holds the wider supporting set, each with a short-lived read token. Pass tokens or source IDs back to `read` verbatim.

Every span `read` returns carries a `provenance` label: `user`, `assistant_proposal`, `system_constraint`, `external_observed`, `expert_advisor`, `admin`, or `derived`. The label is signed into the token, so it cannot be relabelled.

When nothing qualifies, you get an explicit no-evidence result with a machine-readable reason, never an invented answer. `evidence_decision` says how well the returned evidence is backed; [Recall verdicts](verdicts.html) lists its fields.

Captures whose speaker cannot be attributed still appear in `source_ids` but cannot support an answer alone. Save the fact with `remember` if it matters.

A `supported` verdict means the evidence passed the support check. It is not proof the claim is true in the world. Check facts that may have changed.

## `depth`

Omit `depth` to use your account default (`auto` until you change it in **Settings → Memory**).

- `fast` performs one bounded lookup with no provider tokens. Use it for simple, well-named questions.
- `auto` tries the fast path first and gathers more evidence only when needed. A no-evidence result is not a reason to keep repeating paid deep calls.
- `deep` gathers evidence in multiple rounds from the start for hard, multi-part questions. The response reports rounds, tokens, latency, why it stopped, and an estimated cost, which is not your provider bill.

Without a configured deep selector, `deep` fails closed with `DEEP_RECALL_UNAVAILABLE`.

## `lane_policy`

`explicit_first` is the default and prefers things you saved over things the proxy captured. `blended` ranks one shared pool by relevance. `observed_only` answers only from captures, which suits "what did I say in chat" questions.

## Share one key across end users

Keep one application key and send a stable opaque partition per end user, normally your internal user ID:

```json
{
  "question": "Which writing style do I prefer?",
  "user_partition": "user-123"
}
```

Partitions are isolated inside the tenant, the account boundary, and a read token from one partition does not work in another. Omitting the field uses the tenant default.

`status` and `delete` take no partition; target them with source IDs. Your application still has to authenticate end users and keep the key private: a partition is a routing label, not an authorization check.

## Next

- [Recall verdicts](verdicts.html)
