# Setup — Cursor

## Files

Cursor reads two layers of rules: project-level `.cursorrules` and global rules under Cursor settings.

| Level | File | Purpose |
|---|---|---|
| 0 + 1 | `<project-root>/.cursorrules` | Combined project map + per-project context — Cursor injects this into every chat |
| 1.5 | `<project-root>/graphify-out/GRAPH_REPORT.md` | Optional — Graphify graph |

> Note: Cursor does not have a separate global Level 0 file the way Claude Code does (`~/.claude/CLAUDE.md`). The closest equivalent is the **User Rules** field in Cursor settings (Cursor → Settings → Features → Rules for AI). Put your Level 0 project map there.

## Step-by-step

### Level 0 — User Rules (global)

1. Open Cursor → Settings → Features → "Rules for AI".
2. Paste the contents of `templates/level-0.md.template`, customised with your real projects and servers.
3. Save. Cursor injects this into every chat session across all your projects.

### Level 1 — `.cursorrules` (per project)

```bash
cd ~/projects/your-project-a
cp /path/to/ai-context-hierarchy/templates/level-1.md.template .cursorrules
# edit .cursorrules — Cursor will read this whenever it operates inside this directory
```

Cursor uses `alwaysApply: true` semantics for `.cursorrules` — it is in context for every prompt while you are inside the project.

### Level 1.5 — Graphify (optional)

```bash
pip install graphifyy
cd ~/projects/your-project-a
graphify .
graphify cursor install        # writes a Cursor rule that points at GRAPH_REPORT.md
```

## Verify

In Cursor chat, ask: *"What's the architecture of this project?"* — the answer should come from `.cursorrules` content without Cursor opening additional files.

## Caveat

Cursor's User Rules surface has a token budget. If your Level 0 grows past ~3 KB, Cursor may truncate it silently. Keep it tight; move per-project detail into `.cursorrules`.

## Removing

```bash
graphify cursor uninstall
rm <project>/.cursorrules
# clear "Rules for AI" field in Cursor settings
```
