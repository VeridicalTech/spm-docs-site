---
title: Proxy behavior & safety
description: When SPM recall, compression, reversible fold, and protected-state bypass apply.
published: 2026-10-30
updated: 2026-11-29
applies_to: SPM-Polaris
schema: TechArticle
---

# Proxy behavior & safety

This page shows when SPM recalls memory, shortens chat, or protects provider state.

## What happens

- **Long chat:** SPM may recall older exchanges and shorten removable history.
- **Short or unavailable memory:** Recall may be empty or degraded. SPM does not shorten history when nothing is safe to remove.
- **`previous_response_id`:** SPM keeps provider history and may add recalled memory at the end. It does not shorten that history.
- **Protected state:** SPM does not rewrite unsafe reasoning or tool state. In `shadow` mode, it measures shortening without applying it.

## One oversized message

SPM keeps an oversized message instead of deleting it. Its deterministic recovery packet keeps the opening lines, then preserves instructions, open items, verification commands, and conclusions with original line numbers. It counts omitted lines and reports pinned commits, asking for re-verification if `HEAD` moved. SPM does not call a model to create the packet.

## Check paths

For eligible compression, use a multi-turn chat whose older exchanges are searchable memory. Verify lower forwarded tokens and a committed continuity state. If history was folded, check the receipt.

For provider-managed Responses state, send `previous_response_id`. A large request with a small memory addition is expected. SPM token counters are estimates, and `recalled_tokens > 0` means memory was added, not that history was removed. When coverage or evidence is insufficient, SPM forwards the complete request.

Next: [Provider Proxy API](proxy-api.html) explains the request interface.
