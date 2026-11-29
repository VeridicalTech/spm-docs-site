---
title: Security
description: Security boundaries for SPM as implemented by SPM-Polaris, including tenant isolation, credential custody, memory admission, provider forwarding, deletion evidence, and shared responsibilities.
published: 2026-08-22
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Security

SPM protects tenant access, provider credentials, memory, provider traffic, and deletion. Review these boundaries before use.

## What SPM protects

- **Your account:** SPM checks API keys, scopes, tenant, namespace, and the current memory generation. Protect and rotate your keys.
- **Your memory:** Recall checks tenant, namespace, generation, access, source state, and provenance before using evidence. If nothing is admissible, SPM returns an empty, `UNKNOWN`, or refused result instead of using another tenant's data.
- **Your provider credential:** Hosted Provider Proxy keeps the upstream credential in SPM's hosted request path. Local Proxy keeps it in a permissions-restricted local file and sends it directly to your provider. With MCP, your application owns inference and SPM does not need the provider credential.
- **Provider traffic:** Hosted forwarding preserves the provider's JSON and streaming events. Memory capture uses a separate copy and stores only visible response text. It excludes reasoning, thinking, tool arguments, signatures, and partial JSON.

See [Choose an integration](integrations.html) and [Bring your own provider](providers.html) before choosing a boundary.

## Memory and deletion

SPM stores sources, extracted records, jobs, fences, and receipts in its authoritative store. Retrieval indexes are derived and rebuildable. Recall combines lexical and vector candidates, checks source trust, and applies a final bound before admitting evidence.

Targeted deletion and clear-memory operations purge eligible authoritative and derived state and return verifiable evidence. A purge tombstone prevents the same source from being re-enqueued in the same memory generation.

Deletion cannot remove pre-existing backups, write-ahead logs, replicas, provider records, or customer copies before their retention or rotation periods. See the [Privacy Policy](privacy.html), [Terms of Service](terms.html), and [Memory, evidence & deletion](memory.html).

## Audit review

Use the console audit view for activity available to your account. For a scoped export, contact [contact@spmos.ai](mailto:contact@spmos.ai) with the time window and event types. Do not send passwords, API keys, provider credentials, or personal data.

Audit reads support timestamp bounds and an event-ID cursor. A checksum can show that an exported file matches its manifest, but it does not prove server signature, completeness, or backup status. Confirm availability, retention, and delivery for the account and period you need.

## Report a security issue

Do not report secrets or exploit details publicly. Email [contact@spmos.ai](mailto:contact@spmos.ai) with the affected surface, reproducible impact, and a safe way to coordinate evidence.

Next: [Memory, evidence & deletion](memory.html)
