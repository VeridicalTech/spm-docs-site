---
title: Capture local transcripts
description: Save the Claude Code and Codex sessions already on disk into SPM memory with spm-ingest, incrementally and without a proxy.
published: 2026-11-29
updated: 2026-11-29
applies_to: SPM-Polaris
---

# Capture local transcripts

Claude Code and Codex already write every session to disk. `spm-ingest` reads
those files and saves them as memory, so a session run without the proxy still
lands in SPM afterwards.

Use it when you want memory from work you did before installing anything, or
when you would rather not put a proxy in the request path at all.

## Install and run

The command ships with the package:

```bash
pip install spm-maverick
export SPM_API_KEY=spm_live_...
spm-ingest --dry-run            # show what would be sent
spm-ingest                      # send it
```

Defaults are `~/.claude/projects` and `~/.codex/sessions`. Point it elsewhere
with `--root claude-code=DIR` or `--root codex=DIR`.

## What it sends

Only conversational turns: user messages and assistant text. Tool calls, tool
results, thinking blocks, hooks and session metadata are skipped, because they
are protocol rather than memory.

Each turn keeps its role and its timestamp. A window is closed at a turn
boundary once it would exceed the 12,000-character ingest limit, so one long
session becomes several sources rather than one oversized one.

## Re-running is safe

The command remembers a byte offset per file. A second run sends only what was
appended since the first, and a window that was already sent is recognised by
the data plane as a duplicate rather than stored twice.

A file that shrank, or was replaced, restarts from the beginning. A file that is
still being written keeps its last turn held back until it has been quiet for a
minute, so the newest window cannot change underneath a later run; `--flush`
sends it anyway.

## Options

| Flag | Default | Does |
|------|---------|------|
| `--source` | `all` | `claude-code`, `codex`, or `all` |
| `--root KIND=DIR` | — | Override a transcript root (repeatable) |
| `--since-days N` | `0` | Skip files not modified in N days |
| `--max-windows N` | `0` | Stop after N windows |
| `--dry-run` | off | Print windows, send nothing |
| `--flush` | off | Also send the tail of a file still being written |
| `--settle-seconds N` | `60` | How long a file must be quiet before its tail is sent |
| `--state PATH` | `~/.local/state/spm/ingest-cursors.json` | Cursor file |
| `--base-url URL` | `https://api.spmos.ai` | Data plane origin |
| `--token` | `$SPM_API_KEY` | API key |

A first backfill of a long history processes each window separately, so
`--since-days` and `--max-windows` are the two knobs that bound how much you do
in one go.

## Schedule it

The command is a single pass and exits. Run it from cron, a launch agent or a
systemd timer — for example every fifteen minutes with a short settle window:

```cron
*/15 * * * * SPM_API_KEY=... spm-ingest --since-days 7 --settle-seconds 300
```

It exits non-zero if any file failed, and the cursor for a failed file is left
where it was, so the next run retries it.

## What it does not do

- It does not watch files; it runs and exits.
- It does not parse other agents. Claude Code and Codex are the two supported
  formats; each needs its own parser, and the two are kept small on purpose.
- It does not send anything the agent did not already write to disk.

Next: [Best practices](best-practices.html).
