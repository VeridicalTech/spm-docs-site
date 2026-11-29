---
title: Python SDK
description: Install and use the pre-release official SPM Python client and its OpenAI and Anthropic drop-in integrations.
published: 2026-10-30
updated: 2026-11-29
applies_to: spm-client 0.2.1 pre-release
schema: TechArticle
---

# Python SDK

Use the client for SPM gateway, memory, OpenAI, and Anthropic calls. Get it from [VeridicalTech/spm-client](https://github.com/VeridicalTech/spm-client); PyPI is pending.

## Install

```bash
git clone https://github.com/VeridicalTech/spm-client.git
cd spm-client
pip install ".[integrations]"
```

There is no public `pip install spm-client` path yet.

## OpenAI and Anthropic

Patch a client with an SPM key and gateway URL.

```python
from openai import OpenAI
from spm_client import patch_openai

client = patch_openai(
    OpenAI(api_key="sk-upstream"),
    api_key="spm_live_...",
    base_url="https://api.spmos.ai",
)

reply = client.chat.completions.create(
    model="your-configured-model",
    messages=[{"role": "user", "content": "Hello"}],
)
```

```python
from anthropic import Anthropic
from spm_client import patch_anthropic

client = patch_anthropic(
    Anthropic(api_key="sk-ant-upstream"),
    api_key="spm_live_...",
    base_url="https://api.spmos.ai",
)

reply = client.messages.create(
    model="your-configured-model",
    max_tokens=256,
    messages=[{"role": "user", "content": "Hello"}],
)
```

Both `https://api.spmos.ai` and `https://api.spmos.ai/v1` work. Provider keys are not forwarded.

## One-line OpenAI setup

```bash
export SPM_API_KEY=spm_live_...
export SPM_GATEWAY_URL=https://api.spmos.ai
```

```python
from spm_client import auto

client = auto()
```

`auto()` checks the environment before importing the optional dependency.

## Streaming

`stream=True` works through the OpenAI client:

```python
stream = client.chat.completions.create(
    model="your-configured-model",
    messages=[{"role": "user", "content": "Stream a two-line summary."}],
    stream=True,
    )
for chunk in stream:
    print(chunk.choices[0].delta.content or "", end="")
```

## Memory

Gateway and memory are separate. Gateway uses `SpmClient` and `ChatSession` on `/v1` and raises `SpmError`. Memory uses `AsyncSPMMemoryClient` on `/mcp` and raises `SPMError`.

Use memory as an async context manager.

```python
import asyncio
from spm_client import AsyncSPMMemoryClient, SPMConfig

async def main() -> None:
    config = SPMConfig(api_key="spm_live_...", mcp_url="https://api.spmos.ai/mcp")
    async with AsyncSPMMemoryClient(config) as memory:
        await memory.remember(
            text="The docs-smoke project deploys on Fridays at 16:00 UTC.",
            idempotency_key="docs-smoke-20261117-01",
            source_id="docs-smoke-20261117-01",
            topic="docs-smoke",
        )
        await memory.status(source_ids=["docs-smoke-20261117-01"])

        result = await memory.recall("When does the docs-smoke project deploy?")
        if result.supported:
            await memory.read([ref.read_token for ref in result.evidence])

        await memory.delete(
            source_id="docs-smoke-20261117-01",
            idempotency_key="docs-smoke-20261117-01-delete",
        )

asyncio.run(main())
```

Branch on `result.status` (or `result.supported`), not prose. Evidence has `source_id` and `read_token`; see [Recall verdicts](verdicts.html). `user_partition` needs `memory:partition`. Use source IDs for MCP `status` and `delete`.

## Verify evidence offline

```python
from spm_client import verify_evidence_token

verified = verify_evidence_token(read_token, public_keys=published_keys)
print(verified.kid, verified.expiry, verified.payload)
```

`EvidenceVerificationError.reason` distinguishes signature, expiry, and encoding failures.

## Test

```bash
pip install ".[dev]"
python -m pytest client_tests -q
```

Do not commit SPM/provider keys. The SDK is not a self-hosted SPM deployment; see [integration boundaries](integrations.html).
