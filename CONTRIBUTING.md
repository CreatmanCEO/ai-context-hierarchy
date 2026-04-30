# Contributing

Thanks for considering a contribution. This is a pattern repository, not a framework — the bar for new content is "reproducible, anchored in real usage, and useful to someone outside the author's setup."

## Priorities (highest impact first)

1. **Sister `platforms/` setup files** for platforms not yet covered: `aider.md`, `windsurf.md`, `copilot.md`. Follow the structure of `platforms/claude-code.md` (Files table → Step-by-step → Verify → Removing).
2. **Language- or framework-specific Level 1 templates** — e.g. `templates/level-1-django.md.template`, `templates/level-1-nextjs.md.template`, `templates/level-1-go-api.md.template`. Each should be ~50 lines, prefilled with that stack's conventional file layout.
3. **Alternative conversation parsers** — current scripts cover Claude Code JSONL and Claude Desktop export JSON. Sister parsers welcome for: Cursor chat history, Codex session logs, Aider history files. Same YAML frontmatter contract: `date`, `project`, `topics`, `files_touched`.
4. **Hook examples** — `.claude/settings.json` snippet that auto-runs `parse-sessions.py` on `Stop`, Cursor rule that triggers Graphify on file save, Codex hook that warns when a project does not have a `CLAUDE.md`.
5. **Real-world Level 0 examples** for additional `examples/`. Anonymise project names, IPs, and bot handles before committing — see `examples/multi-project-setup.md` for the redaction style.

## What we will not merge

- "Best practices" essays without a corresponding template, script, or `platforms/*.md` file.
- Vendor-specific advice that does not generalise to at least two agents (Claude Code-only tips belong in [claude-code-antiregression-setup](https://github.com/CreatmanCEO/claude-code-antiregression-setup)).
- Proposals that require running a hosted service or sending data anywhere — this repo is local-only by design.
- Auto-generated content where the prompt produced more text than thought.

## Pull request checklist

- [ ] If you added a `platforms/*.md` file, it has Files / Step-by-step / Verify / Removing sections (mirror of `platforms/claude-code.md`)
- [ ] If you added a script, it has a `--help` flag and a docstring with Usage examples
- [ ] If you added a Level 1 template, it covers Status / Architecture / Deployment / Recent Changes minimum
- [ ] `README.md` `Platform Support` and `File Structure` blocks updated if the surface area changed
- [ ] `README.ru.md` mirrored if user-facing content changed
- [ ] `CHANGELOG.md` entry added under Unreleased or a new minor version
- [ ] `validate.yml` workflow still passes (it checks `LICENSE` exists, no broken Markdown internal links land in `README.md` / `README.ru.md`, all `platforms/*.md` files referenced from README actually exist)

## Style

- Concrete commands, real version numbers, real file paths over abstract advice.
- One short sentence per rule. If you need a paragraph, you are explaining the wrong thing.
- Anonymise any production paths, IPs, or handles before committing.

## Author / maintainer

[@CreatmanCEO](https://github.com/CreatmanCEO) — Nick Podolyak. Open an issue first for anything larger than one platform / one template.
