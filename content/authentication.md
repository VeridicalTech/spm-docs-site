---
title: Authentication & API keys
description: Create and protect SPM API keys, choose least-privilege memory scopes, and configure authentication for hosted proxy and MCP clients.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Authentication & API keys

Give each agent its own API key. The key limits which memory actions it can use; it does not expose your console session or provider keys.

```
Authorization: Bearer spm_live_...
```

Anthropic-dialect clients may use `x-api-key` instead. Both headers work.

## Choose scopes

Grant only what the integration needs:

| Scope | Allows |
|-------|--------|
| `gateway:invoke` | Call `/v1/chat/completions`, `/v1/responses`, or `/v1/messages`. A memory-only key gets `403`. |
| `memory:write` | Save memory through MCP `remember` or automatic ingest |
| `memory:read` | Recall memory, read evidence, and query status |
| `memory:delete` | Delete sources and purge memory |
| `memory:partition` | Select an end-user partition |
| `receipt:read` | Query request receipts |

The [data plane API](data-plane.html) uses `memory:write`, `memory:read`, and `memory:delete` for saving, reading, and purging. A deletion certificate also needs `audit`.

Read and write scopes set the Hosted Provider Proxy's default memory mode. `x-spm-memory-mode` may lower that mode, but cannot raise it above the key's limit.

Console sign-in is separate. A leaked agent key cannot open the console, and a console session cannot retrieve provider secrets.

## Keep keys safe

Create one key per agent or environment. Revoke and rotate a key if you suspect exposure. Never commit a key: a committed `spm_live` key remains usable until revoked. SPM does not log keys, and receipts contain no key material.

## Local Proxy

Local Proxy keeps the SPM key and provider key in protected local configuration. It gives the downstream harness a separate random local token. The provider key goes only to the configured upstream; the SPM key goes only to hosted memory endpoints.

Treat all three values as secrets. `spm config` masks them; `spm config token` intentionally prints the local harness token.

## End-user partitions

One application key can serve multiple users. Add `memory:partition` and send a stable opaque `user_partition` with MCP `remember`, `recall`, and `read` calls. MCP `delete` and `status` do not accept it. Use an internal user UUID when possible. See [MCP server](mcp.html#one-key-many-end-users).

A non-empty partition needs `memory:partition` plus the normal read or write scope. No partition uses the tenant's default space. Keep the same partition for saving, recalling, and reading evidence; omitting it never searches across all users.

## Provenance

Memory evidence includes a signed `provenance` label such as `user`, `assistant_proposal`, `system_constraint`, `external_observed`, `expert_advisor`, `admin`, or `derived`. A credential issued before the claim reports `unknown` rather than guessing.

Next: [MCP server](mcp.html#one-key-many-end-users).
