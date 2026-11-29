---
title: Plans & quotas
description: SPM memory-plan allowances, request and storage limits, billing boundaries, provider charges, and no-automatic-overage behavior.
published: 2026-08-19
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Plans & quotas

Your plan covers memory use. Your model provider bills model use separately; SPM does not resell inference.

## Plans

Confirm price and availability in **Billing** before buying.

| | Free | Starter | Growth | Enterprise |
|---|---|---|---|---|
| Monthly / yearly | $0 / — | $29 / $290 | $99 / $990 | Custom |
| API rate limit | 10 requests/min | 30 requests/min | 100 requests/min | Reviewed before activation |
| Memory writes / month | 500 | 3,000 | 8,000 | Reviewed before activation |
| Included recalls / month | 1,000 | 5,000 | 50,000 | Reviewed before activation |
| Stored memories | 1,000 | 10,000 | 50,000 | Reviewed before activation |
| Provider channels | 1 | 3 | 10 | Reviewed before activation |
| Support | Community | Email | Priority | Dedicated |

## Limits

- Requests above the rate limit return `429`. If SPM cannot verify the limit, it blocks the request and returns `503 RATE_LIMITER_UNAVAILABLE`.
- Writes above the monthly allowance return `429` until the period resets or you upgrade.
- New sources are rejected at the stored-memory ceiling. Purging sources frees capacity immediately.
- Creating a provider channel above the allowance is rejected in the console. Revoking one frees its slot and removes the channel and keys from console lists.

The **Dashboard** shows usage. Writes, stored memories, and rate limits are hard caps.

## Recalls beyond the allowance

Starter and Growth include 5,000 and 50,000 recalls per month. Extra recalls cost **$2 per 1,000**, billed at period end. Counts are per tenant per calendar day and appear in **Billing**. Free has a hard cap and is never metered.

## Upgrading and renewal

1. Open **Billing**.
2. Choose monthly or yearly billing.
3. If self-service checkout is enabled, pay through Stripe.

A paid plan remains active through its period end. If renewal fails, Stripe retries for 3 days; then the account returns to Free. Manually provisioned Enterprise accounts have no period end and do not expire automatically. Manual Starter or Growth grants require an expiry date; without one, the account is treated as Free.

If checkout or plan changes are disabled, no billing mutation is attempted. Contact [contact@spmos.ai](mailto:contact@spmos.ai). Enterprise terms are reviewed individually.

## What counts as a memory write?

One stored memory source counts as a write, whether it comes from the MCP `remember` tool, the console, or automatic capture from proxied conversations. Recalls, reads, receipts, and status checks are requests, not writes.

Next: [Authentication & API keys](authentication.html).
