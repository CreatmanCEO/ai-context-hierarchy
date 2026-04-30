# Setup — Claude Desktop

Claude Desktop (the macOS / Windows app) does not have a project-aware filesystem like the CLI tools, so the hierarchy works differently: Levels 0 and 1 live as **Project Instructions**, and Level 1.5 (Graphify graph) is exposed via an **MCP server**.

## Files

| Level | Where | Purpose |
|---|---|---|
| 0 + 1 | Claude Desktop Project → "Instructions" field | Combined project map + per-project context |
| 1.5 | `claude_desktop_config.json` → `mcpServers.graphify` | Graphify graph available as `query_graph`, `get_neighbors`, `shortest_path` tools |

## Step-by-step

### Level 0 + 1 — Project Instructions

1. Create one Claude Desktop **Project** per real project (not one super-project for all your work — Desktop Projects are scoped contexts).
2. In each Project's "Instructions" field, paste the contents of `templates/desktop-prompt.md`, customised with that project's stack, deployment, and gotchas.
3. (Optional) For your top-level navigation, create a separate Project called "Workspace" whose Instructions field contains the Level 0 project map.

### Level 1.5 — Graphify MCP server

Edit `claude_desktop_config.json` (location: `~/Library/Application Support/Claude/` on macOS, `%APPDATA%\Claude\` on Windows):

```json
{
  "mcpServers": {
    "graphify": {
      "command": "python",
      "args": ["-m", "graphify.serve", "/path/to/your-project/graphify-out/graph.json"]
    }
  }
}
```

Restart Claude Desktop. In a chat, run `/mcp` to confirm `graphify` is connected.

After this, Desktop has three new tools: `query_graph`, `get_neighbors`, `shortest_path`. Empirically, Desktop **automatically calls `query_graph` twice on its own** when you ask about a project — no prompt engineering needed.

## Verify

In a Project's chat:

```
> What is the architecture of this project?
```

Desktop should call `query_graph` (you will see a tool-use card) and answer from the graph plus the Project Instructions, without asking you for files.

## Caveats

- Desktop Projects have an Instructions length limit (~10 KB). If your combined Level 0 + Level 1 exceeds that, split: Level 0 lives in a "Workspace" Project, Level 1 in the actual project Project.
- The MCP server runs locally — no network calls, no telemetry. The graph file is the only artefact Desktop sees.
- One MCP server entry can only point to one graph at a time. For multiple projects, either swap the `args` path between sessions or run multiple MCP servers (`graphify-a`, `graphify-b`, ...) on different names.
