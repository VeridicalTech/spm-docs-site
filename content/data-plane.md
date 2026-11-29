---
title: Data plane API
description: Call SPM memory directly from your own service — ingest, gated recall, evidence reads, purge and audit — with an API key.
published: 2026-11-29
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Data plane API

Use this API to save memory, ask questions, read evidence, and delete data from your own service. Recall returns an answer with evidence or `UNKNOWN` when the evidence does not support an answer.

## Authenticate

Send your API key as a bearer token.

```text
Authorization: Bearer spm_live_...
```

Scopes apply per endpoint:

- `memory:write`: `POST /v2/ingest`, `POST /v2/documents`
- `memory:read`: recall, source reads, audit, stats, usage, and limits
- `memory:read` plus `audit`: `GET /v2/purge/{purge_id}/certificate`
- `memory:delete`: `POST /v2/purge`
- `memory:partition`: endpoints that accept `user_partition`

Request receipts are a proxy feature. See [Provider Proxy API](proxy-api.html).

## Endpoints

- Save: `POST /v2/ingest` (up to 12,000 characters) or `POST /v2/documents` (split a long document).
- Recall: `POST /v2/recall`.
- Read evidence: `POST /v2/sources/read`, `GET /v2/sources`, or `POST /v2/sources/text`.
- Delete: `POST /v2/purge`; fetch its certificate with `GET /v2/purge/{purge_id}/certificate`.
- Audit: `GET /v2/audit`, `/v2/audit/export`.
- Account: `GET /v2/stats`, `/v2/usage`, `/v2/limits`, and `GET /v2/placement`.
- Providers: `GET /v2/providers/catalog`, `POST /v2/providers/probe-models`.

## Save and recall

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

A supported recall returns an answer and `evidence_refs`. Otherwise it returns `UNKNOWN` and a `gate_reason`. See [Recall verdicts](verdicts.html).

Each `evidence_refs` entry contains a source ID and a signed read token:

```json
{"source_id": "runbook-1", "read_token": "{\"payload\":{...},\"signature\":\"...\"}"}
```

Send `read_token` values to `POST /v2/sources/read`. Returned spans include a signed `provenance` label: `user`, `assistant_proposal`, `system_constraint`, `external_observed`, `expert_advisor`, `admin`, or `derived`.

## Receipts and readiness

Every recall and deletion certificate includes a `provenance_receipt`. It records the outcome and points to the signed document; it does not replace that document.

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

Ingest accepts the source before extraction and indexing finish. Keep `source_id` and poll `GET /v2/sources` until it is ready. Repeating identical text with the same `source_id` is a no-op; changed text replaces the source and reprocesses changed parts.

## Isolation and limits

`user_partition` separates end-user spaces. A source is invisible from other partitions, including the empty default partition. Another partition cannot overwrite its `source_id`.

One ingest holds at most 12,000 characters. Use `/v2/documents` for longer input. A `429` response includes `retry_after_seconds`; wait that long before retrying. Traditional and simplified Chinese, and accented and unaccented Latin, compare equal.

## Errors

- `401 AUTH_INVALID`: missing or unusable key.
- `403 TENANT_ACCESS_DENIED`: the key lacks access to the endpoint or partition.
- `409 SOURCE_ID_PURGED`: the source was purged and cannot be revived.
- `409 SOURCE_PARTITION_CONFLICT`: another partition owns the source ID.
- `429 BACKPRESSURE`: quota or rate limit; retry after the stated delay.
- `503 EPOCH_AUTHORITY_UNAVAILABLE`: memory is starting for this account; retry shortly.

Next: [Recall verdicts](verdicts.html).
