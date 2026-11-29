---
title: MCP server
description: Connect an MCP client to SPM memory tools for governed remember, recall, read, delete, and status operations.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
---

# MCP server

MCP gives a compatible agent five tools to save, find, read, and delete memory, without changing how the agent talks to its model.

```text
https://api.spmos.ai/mcp
Authorization: Bearer spm_live_...
```

The server is named **SPM**. The aliases `add_memory`, `search_memory`, and `delete_memory` behave exactly like `remember`, `recall`, and `delete`.

## Tools

| Tool | What it does | Parameters |
|------|--------------|------------|
| `remember` | Saves one memory, idempotently | `text`, `idempotency_key`, optional `source_id`, `topic`, `source_timestamp`, `user_partition` |
| `status` | Says whether saved memories are ready to recall | optional `source_ids[]`, `wait_seconds` (up to 30) |
| `recall` | Answers a question with the strongest saved evidence | `question` (one intent, with every qualifier it depends on), optional `top_k` (default 20), `depth`, `lane_policy`, `user_partition` |
| `read` | Fetches a selected span or its backing source | `read_tokens[]`, `source_ids[]`, or both; optional `user_partition` |
| `delete` | Removes one memory and everything derived from it | `source_id`, `idempotency_key` |

Scopes: `remember` needs `memory:write`; `recall`, `read` and `status` need `memory:read`; `delete` needs `memory:delete`. Using `user_partition` also needs `memory:partition`.

## What recall returns

`answer` is the single strongest saved line, not a rewritten summary. `evidence_refs` holds the wider supporting set, each with a short-lived read token. Pass tokens or source IDs back to `read` verbatim.

Every span `read` returns carries a `provenance` label — `user`, `assistant_proposal`, `system_constraint`, `external_observed`, `expert_advisor`, `admin` or `derived` — saying what kind of statement it is. The label is signed into the token, so it cannot be relabelled.

When nothing qualifies you get an explicit no-evidence result with a machine-readable reason, never an invented answer. `evidence_decision` says how well the returned evidence is backed; [Recall verdicts](verdicts.html) lists its fields.

Captures whose speaker cannot be attributed still appear in `source_ids` but cannot support an answer alone. Save the fact with `remember` if it matters.

A `supported` verdict means the evidence passed the support check. It is not proof the claim is true in the world. Check facts that may have changed.

## Recall depth

Omit `depth` to use your account default (`auto` until you change it in **Settings → Memory**).

- `fast` — one bounded lookup, no provider tokens. Good for simple, well-named questions.
- `auto` — fast first, deeper gathering only when needed. A no-evidence result is not a reason to keep repeating paid deep calls.
- `deep` — multi-round gathering from the start, for hard multi-part questions. The response reports rounds, tokens, latency, why it stopped, and an estimated cost, which is not your provider bill.

Without a configured deep selector, `deep` fails closed with `DEEP_RECALL_UNAVAILABLE`.

## Recall lane

`explicit_first` (default) prefers things you saved over things the proxy captured. `blended` ranks one shared pool by relevance. `observed_only` answers only from captures, which suits "what did I say in chat" questions.

## Client configuration

Codex, using the [official Streamable HTTP configuration](https://developers.openai.com/codex/mcp#streamable-http-servers). Keep the key in the environment, not the file:

```bash
export SPM_API_KEY="<your SPM API key>"
```

```toml
[mcp_servers.spm]
url = "https://api.spmos.ai/mcp"
bearer_token_env_var = "SPM_API_KEY"
```

Claude Code and generic MCP JSON:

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

## Round trip

1. `remember` with a stable idempotency key.
2. `status` with the returned source ID until it is searchable. Stop and look at `failed`, `dead_letter` or `not_found` instead of polling forever.
3. `recall` with one focused question: the single fact you need, with every qualifier the answer depends on.
4. `read` when you need the exact original text.
5. `delete` test data when you are done.

Reusing a deleted `source_id` returns `409 SOURCE_ID_PURGED` until you clear memory. Use a new ID for new content.

The MCP service is memory-only: it does not proxy model requests and needs no provider key. `/health`, `/livez` and `/readyz` are unauthenticated; the endpoint itself is not.

## Check it with your own key

The probe writes a canary in an isolated partition, exercises the whole tool surface, checks the verdict rules, and cleans up:

```bash
curl -fsSLO https://docs.spmos.ai/assets/mcp-conformance.py
export SPM_API_KEY=spm_live_...
python3 mcp-conformance.py           # scorecard
python3 mcp-conformance.py --json    # CI output, exits 1 on a break
```

## One key, many end users

Keep one application key and send a stable opaque partition per end user, normally your internal user ID:

```json
{
  "question": "Which writing style do I prefer?",
  "user_partition": "user-123"
}
```

Partitions are isolated inside the tenant, and a read token from one partition does not work in another. Omitting the field uses the tenant default.

`status` and `delete` take no partition; target them with source IDs. Your application still has to authenticate end users and keep the key private: a partition is a routing label, not an authorization check.

Next: [Recall verdicts](verdicts.html).
