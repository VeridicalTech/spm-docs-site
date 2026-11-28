---
title: Data plane API
description: Call SPM memory directly from your own service — ingest, gated recall, evidence reads, purge and audit — with an API key.
published: 2026-11-29
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Data plane API

Use this API when you want memory inside your own service: no agent framework,
no proxy in the request path, no one else's client.

You get the same answers the MCP tools and the console get — a gated answer with
evidence you can read back, or an honest `UNKNOWN` — and the same signed
credentials and deletion certificates.

## Authentication

Send your API key as a bearer token. Nothing else is required.

```text
Authorization: Bearer spm_live_...
```

Scopes apply per endpoint, not per call:

| Scope | Endpoints |
|-------|-----------|
| `memory:write` | `POST /v2/ingest`, `POST /v2/documents` |
| `memory:read` | Recall, reading sources back, audit, stats, usage, limits |
| `memory:read` + `audit` | `GET /v2/purge/{purge_id}/certificate` |
| `memory:delete` | `POST /v2/purge` |
| `memory:partition` | Any endpoint that takes `user_partition` |

Request receipts are a proxy feature; see [Provider Proxy API](proxy-api.html).

## Endpoints

| Method | Path | Does |
|--------|------|------|
| POST | `/v2/ingest` | Save one source (≤ 12,000 characters) |
| POST | `/v2/documents` | Split a long document into sources and save each |
| POST | `/v2/recall` | Ask a question; returns a gated answer plus evidence |
| POST | `/v2/sources/read` | Resolve recall evidence handles back to source text |
| GET | `/v2/sources` | List sources and their readiness |
| POST | `/v2/sources/text` | Read one source's stored text |
| POST | `/v2/purge` | Delete a source, a partition, or the namespace |
| GET | `/v2/purge/{purge_id}/certificate` | The signed deletion certificate |
| GET | `/v2/audit`, `/v2/audit/export` | Decision log, and the export of it |
| GET | `/v2/stats`, `/v2/usage`, `/v2/limits` | Counts, consumption, plan ceilings |
| GET | `/v2/placement` | Which storage placement serves the namespace |
| GET | `/v2/providers/catalog`, POST `/v2/providers/probe-models` | Provider catalogue and reachability |

## Saving and asking

```bash
curl -sS https://api.spmos.ai/v2/ingest \
  -H "Authorization: Bearer $SPM_API_KEY" \
  -H "content-type: application/json" \
  -d '{"text":"The staging deploy window is Thursday 14:00 UTC.","source_id":"runbook-1"}'
```

```bash
curl -sS https://api.spmos.ai/v2/recall \
  -H "Authorization: Bearer $SPM_API_KEY" \
  -H "content-type: application/json" \
  -d '{"query":"When is the staging deploy window?","top_k":3}'
```

A recall that finds support returns an answer and `evidence_refs`. A recall that
does not returns `UNKNOWN` with a `gate_reason` — see
[Recall verdicts](verdicts.html) for what each reason
means and why an honest refusal is the default.

Each entry in `evidence_refs` is an object, not a bare string:

```json
{"source_id": "runbook-1", "read_token": "{\"payload\":{...},\"signature\":\"...\"}"}
```

Send the `read_token` values to `POST /v2/sources/read` to get the original text
back. Each returned span carries a `provenance` label describing what kind of
statement the text is: `user`, `assistant_proposal`, `system_constraint`,
`external_observed`, `expert_advisor`, `admin`, or `derived`. The label is
inside the signed read credential, so it cannot be changed in flight.

## The provenance receipt

Every recall — answered or refused — and every deletion certificate carries a
`provenance_receipt`. It is one small object with the same shape everywhere, so
a tool that checks a refusal checks a deletion too:

```json
{
  "schema": "spm.provenance.receipt/v1",
  "subject": "recall_evidence",
  "outcome": "refused",
  "request_id": "spm_...",
  "signed": "gated-evidence",
  "provenance": "unknown"
}
```

`signed` names the document that actually carries the signature; the receipt
describes it and never replaces it. A refusal is an outcome, not an absence, so
it is reported like any other.

## Saving is not indexing

`/v2/ingest` returns as soon as SPM has accepted the source. Extraction and
indexing run after it. Keep the returned `source_id` and poll `GET /v2/sources`
until the source appears as ready before you rely on it in recall.

Re-sending identical text for the same `source_id` is a no-op. Sending changed
text under the same `source_id` replaces the source and re-processes only the
changed parts.

## Isolation

`user_partition` splits one namespace into end-user spaces. A source written
under a partition is invisible to reads carrying a different one, including the
default empty partition. A `source_id` already owned by another partition can
never be overwritten by this one.

## Behaviour worth knowing

- **The gate is the product.** A recall can legitimately return `UNKNOWN` for
  content that exists but does not answer the question. Treat `gate_reason` as
  the answer, not as an error.
- **Scripts are folded.** Traditional and simplified Chinese, and accented and
  unaccented Latin, compare equal. `距離` and `距离` find the same memory.
- **Bodies are bounded.** One ingest holds at most 12,000 characters; use
  `/v2/documents` for longer input.
- **Backpressure is explicit.** A `429` carries `retry_after_seconds`; honour it
  rather than retrying immediately.

## Errors

| Status | Code | Meaning |
|--------|------|---------|
| 401 | `AUTH_INVALID` | Missing or unusable key |
| 403 | `TENANT_ACCESS_DENIED` | Key lacks the scope for this endpoint or partition |
| 409 | `SOURCE_ID_PURGED` | The `source_id` was purged and cannot be revived |
| 409 | `SOURCE_PARTITION_CONFLICT` | The `source_id` belongs to another partition |
| 429 | `BACKPRESSURE` | Quota or rate limit; retry after the stated delay |
| 503 | `EPOCH_AUTHORITY_UNAVAILABLE` | Memory is still starting up for this account; retry shortly |
