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

Five tools cover the round trip: `remember`, `status`, `recall`, `read`, `delete`. Each needs its own scope. [MCP tool reference](mcp-tools.html) lists every parameter, default and result field.

## 3. Run a memory round trip

1. Call `remember` with a stable idempotency key.
2. Call `status` with the returned source ID until it is searchable. Stop and inspect `failed`, `dead_letter`, or `not_found` instead of polling forever.
3. Call `recall` with one focused question: the single fact you need, with every qualifier the answer depends on.
4. Call `read` when you need the exact original text.
5. Call `delete` when you are done with test data.

Reusing a deleted `source_id` returns `409 SOURCE_ID_PURGED` until you clear memory. Use a new ID for new content.

## Verify

Watch the same thing in the console: [Connect a client](https://app.spmos.ai/api) — sign in with the same account.

Run the conformance probe with your own key. It writes a canary in an isolated partition, exercises the whole tool surface, checks the verdict rules, and cleans up:

```bash
curl -fsSLO https://docs.spmos.ai/assets/mcp-conformance.py
export SPM_API_KEY=spm_live_...
python3 mcp-conformance.py           # scorecard
python3 mcp-conformance.py --json    # CI output, exits 1 on a break
```

Expected: the conformance command exits with status 0.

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
