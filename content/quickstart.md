---
title: Quickstart
description: Start with SPM Hosted Provider Proxy, Local Proxy, or MCP and verify the chosen credential and memory boundary.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Quickstart

Get your agent a memory it keeps: create a key, connect it, then check that a saved fact comes back.

## 1. Create a key

Sign in at `https://app.spmos.ai`, open **API Keys**, and create a key. It is shown once.

Give the key `memory:read` and `memory:write`. Add `memory:delete` only if the agent should delete memories. For one key across several end users, add `memory:partition` and send a stable `user_partition` value.

## 2. Connect your agent

### MCP

Set the key in the environment that launches your client, not in the config file:

```bash
export SPM_API_KEY="spm_live_..."
```

```toml
[mcp_servers.spm]
url = "https://api.spmos.ai/mcp"
bearer_token_env_var = "SPM_API_KEY"
```

Restart the client. The server is named **SPM** and offers `remember`, `recall`, `read`, `delete`, and `status`. The aliases `add_memory`, `search_memory`, and `delete_memory` may also appear.

### Hosted Provider Proxy

Use this when you want SPM to forward the model calls too. In the console open **Settings → Providers**, add your provider and models, then point your client at SPM:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.spmos.ai/v1",
    api_key="spm_live_...",
)

response = client.chat.completions.create(
    model="your-configured-model",
    messages=[{"role": "user", "content": "Remember that our deploy window is Friday."}],
)
print(response.choices[0].message.content)
```

The key needs `gateway:invoke` as well, which the console pre-selects.

### Local Proxy

Same as above, but the provider key stays on your machine. Needs Node.js `>=22.15`.

```bash
npm install --global @spmos/local-proxy@0.1.2
spm setup
spm doctor
spm start
```

Then, in another terminal:

```bash
export SPM_LOCAL_PROXY_TOKEN="$(spm config token)"
spm print-config codex   # or: spm print-config claude
```

See [Local Proxy](local-proxy.html) before using custom headers.

## 3. Check that it works

Save something with `remember`, using a fresh `source_id` and `idempotency_key`:

```json
{
  "text": "The docs-smoke project deployment window is Friday at 16:00 UTC.",
  "source_id": "docs-smoke-20261020-01",
  "idempotency_key": "docs-smoke-20261020-01-save"
}
```

Call `status` with `{"source_ids":["docs-smoke-20261020-01"]}` until that source is searchable. Then call `recall` with `{"question":"When is the docs-smoke project deployment window?"}` and check the evidence against what you saved. Pass the returned `read_token` values to `read` to see the original text. Delete the test source afterwards.

The conformance probe does the same round trip, checks the verdicts, and cleans up:

```bash
curl -fsSLO https://docs.spmos.ai/assets/mcp-conformance.py
export SPM_API_KEY=spm_live_...
python3 mcp-conformance.py
```

It exits non-zero on a failed check, so it also works as a CI smoke test.

## When you will see token savings

Only when older exchanges are stored as sources and left out of a later prompt. Short or new conversations can correctly show none.

Next: [Your memory](memory.html).
