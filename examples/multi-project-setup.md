# Real-world example — 15 projects, 4 VPS, anonymised

This is a redacted version of the actual Level 0 file used in production by the author of this repository. Names, IPs, and bot handles are replaced with placeholders. The structure and ratios (15 projects, 4 servers, 5 categories) are real.

## Projects

### Telegram bots

| Project | Local path | VPS path | Status |
|---|---|---|---|
| **Bot A** (commercial VPN) | `~/projects/bot-a/` | server-1:/root/bot-a/ | Live |
| **Bot B** (security scanner) | `~/projects/bot-b/` | server-2:/root/bot-b/ | Live |
| **Bot C** (nutrition tracker) | `~/projects/bot-c/` | server-1:/opt/bot-c/ | Live |
| **Bot D** (behavioural analytics) | `~/projects/bot-d/` | — (paused) | Paused |
| **Bot E** (Android client) | `~/android/bot-e/` | — | Beta |

### Web

| Project | Local path | VPS path | Status |
|---|---|---|---|
| **Site A** (portfolio) | `~/projects/site-a/` | server-3 (Docker via Coolify) | Live |
| **Site B** (life hub) | `~/projects/site-b/` | server-1:/var/www/hub/ | Live |
| **Site C** (landing) | `~/projects/site-c/` | Cloudflare Pages | Live |

### Education

| Project | Local path | VPS path | Status |
|---|---|---|---|
| **App A** (language learning) | `~/projects/app-a/` | server-3 (Docker) | Live |

### Mobile / Desktop

| Project | Local path | Notes |
|---|---|---|
| **App B** (AI overlay, paused) | `~/desktop/app-b/` | Paused |
| **App C** (Flutter wallet) | `~/mobile/app-c/` | Active |

### Creative / R&D

| Project | Local path |
|---|---|
| **R&D A** (curated OSS) | `~/projects/rd-a/` |
| **R&D B** (game) | `~/projects/rd-b/` |

## Servers

| Name | IP | SSH key | Role |
|---|---|---|---|
| server-1 | x.x.x.x | `~/.ssh/key1` | Bot A, Bot C, Site B, Site C |
| server-2 | y.y.y.y | `~/.ssh/key1` | Bot B, IDS / Suricata |
| server-3 | z.z.z.z | `~/.ssh/key2` | Bot A (commercial), Site A, App A, Coolify |
| server-4 | w.w.w.w | hop from server-3 | Relay only (dokodemo-door) |

## Hierarchical Navigation Rules

1. **This file** = project list (Level 0, always loaded)
2. **Project CLAUDE.md** = architecture + key files (Level 1, read when entering project)
3. **`graphify-out/GRAPH_REPORT.md`** = code structure graph (Level 1.5, if Graphify was run)
4. **Source files** = only when needed (Level 2)

**Rule:** Level 0 → 1 → 2. Don't read source files without first reading project CLAUDE.md.

## Commands

- `/vps-sync` — pull fresh code from all VPS servers (template in `scripts/vps-sync.md`)
- `/brain-sync` — full sync (VPS + conversations + Graphify regeneration)
- `/graphify query "..."` — navigate the knowledge graph

## What this looks like at runtime

In a fresh session, asking *"What's the architecture of Bot A?"* triggers:

1. Agent reads this file (already loaded — Level 0)
2. Resolves "Bot A" → `~/projects/bot-a/CLAUDE.md`
3. Reads that file (Level 1)
4. Answers — total tool calls: 1, total tokens consumed: ~7 KB

Without this file, the same question takes 9–12 tool calls and ~50 KB across grep, glob, and file reads while the agent figures out which project "Bot A" refers to.

## Why anonymisation

Real project names and handles in Level 0 are not secret per se — but they are useful intel for anyone planning to interact with the author's infrastructure (subscribers of bots, customers of services). This anonymised version preserves the **structure** that the agent benefits from while removing operational details. Use the same anonymisation discipline if you publish your own Level 0 publicly.
