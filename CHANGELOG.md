# Changelog

All notable changes to this project will be documented in this file.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · [SemVer](https://semver.org/spec/v2.0.0.html).

## [0.2.0] — 2026-04-30

### Added

- `LICENSE` (MIT) — previously the README claimed MIT but no LICENSE file existed in the tree
- `CLAUDE.md` for this repository — a working Level 1 example, demonstrating the pattern on the repo itself ("eats its own dog food")
- `CHANGELOG.md` (this file)
- `docs/diagram.svg` — hand-rendered four-level hierarchy diagram (Agent → Level 0 → Level 1 → Level 1.5 → Level 2). Renders inline in GitHub README and survives Habr/dev.to cross-posts
- `platforms/claude-code.md`, `platforms/claude-desktop.md`, `platforms/cursor.md`, `platforms/codex.md`, `platforms/gemini-cli.md` — per-platform setup guides. The `Platform Support` table previously linked to these files but they did not exist in the tree
- `examples/multi-project-setup.md` — anonymised real-world Level 0 (15 projects, 4 VPS). The README previously linked to this path with no file behind it
- `CONTRIBUTING.md` with priority list for community submissions
- `.github/workflows/validate.yml` — CI checking that `LICENSE` exists, all internal Markdown links resolve, every template has expected sections, and no broken `platforms/*.md` / `examples/*.md` links can land in `README.md` again
- `README.ru.md` — full Russian translation, mirrored structure, links to the Habr article
- "Featured in Graphify v5.0 roadmap" badge linking to [issue #425](https://github.com/safishamsi/graphify/issues/425)
- "Featured on Habr" + "Featured on dev.to" badges linking to the published companion articles

### Changed

- README hero rewritten: leads with three social-proof signals (Graphify v5.0 roadmap inclusion, Habr article, dev.to article) instead of generic problem framing
- Test results re-numbered as **T1 / T2 / T3 / T4** — previous `T1 / T2 / T3 / T5` had a visible gap that read like a missing test
- `Limitations` section added — pattern is convention not enforcement, Level 0 token budget, parse-sessions assumptions, no protection against prompt injection
- `Related` section explicitly cross-links to [Claude Code Anti-Regression Setup](https://github.com/CreatmanCEO/claude-code-antiregression-setup) (sister repo from the same author) and to Graphify
- "External validation" callout added directly under "The solution" block — the Graphify maintainer's roadmap inclusion is now visible above the fold
- File structure section now matches the actual tree exactly (previously it described directories that did not exist)

### Notes

- Companion articles previously listed only as `article/draft.md` (unpublished). They have since been published — README and CHANGELOG link to the published versions, the draft remains in the repo as the source manuscript

## [0.1.0] — 2026-04-17

### Added

- Initial release
- Three-level context hierarchy concept: Level 0 (global project map) → Level 1 (per-project context) → Level 1.5 (Graphify graph) → Level 2 (source files)
- `templates/level-0.md.template`, `templates/level-1.md.template`, `templates/desktop-prompt.md`
- `scripts/parse-sessions.py` — Claude Code JSONL → markdown with YAML frontmatter (date / project / topics / files_touched). Handles Claude Code's `msg.message.content` nesting and mixed string / list-of-blocks content
- `scripts/parse-desktop-export.py` — Claude Desktop export → markdown
- `scripts/vps-sync.md` — slash-command template for syncing remote production code to a local mirror
- Test results section with three baseline-vs-hierarchy comparisons (T1, T2, T3) plus a Claude Desktop / Graphify MCP scenario
- Multi-platform support table covering Claude Code, Cursor, Codex, Gemini CLI, Copilot, Claude Desktop, Aider, Windsurf
- `article/draft.md` — manuscript of the companion article
