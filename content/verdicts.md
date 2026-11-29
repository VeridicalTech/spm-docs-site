---
title: Recall verdicts
description: Machine-readable evidence and sufficiency decisions returned by SPM recall.
published: 2026-10-30
updated: 2026-11-29
applies_to: SPM-Polaris
schema: TechArticle
---

# Recall verdicts

Use `evidence_decision.status` to tell whether SPM can answer.

```json
{
  "evidence_decision": {
    "schema": "evidence-decision-v1",
    "status": "supported",
    "sufficiency_judged": false,
    "sufficiency_source": "gate_only",
    "support_failure_kinds": [],
    "why_no_answer": null
  }
}
```

`supported` means the evidence answers the question. Other statuses are `insufficient`, `contradicted`, and `unknown`. Empty results are not successful decisions.

For other results, use `why_no_answer` (`code`, `message`, and `action_hint`) to choose the next action. `gate_only` means deterministic acceptance.

Unattributed proxy evidence cannot stand alone as a supported answer. Save important facts with MCP `remember` when provenance matters.

Next: [MCP](mcp.html), [Memory](memory.html), or the [Provider Proxy API](proxy-api.html).
