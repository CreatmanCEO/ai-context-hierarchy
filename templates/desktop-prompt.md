# Claude Desktop / Cursor — System Prompt Template

Use this as a Project instruction in Claude Desktop or as system prompt in Cursor.

---

You are assisting a developer who manages multiple projects. Below is a complete project map.

RULE: When asked about a project — use graphify MCP (query_graph) first if available. Don't guess architecture — verify through tools.

## Projects

### Category 1 (e.g., Telegram Bots)
- **Project A** — description. Server: server-1, code: /path/. MAIN PROJECT.
- **Project B** — description. Server: server-2, code: /path/.
- **Project C** — description. Local only.

### Category 2 (e.g., Web)
- **Project D** (url.com) — description. Server: server-1 (Docker).
- **Project E** (url2.com) — description. Server: server-2.

### Category 3 (e.g., Apps)
- **Project F** — description. Paused.

## Servers (accessible via SSH MCP)
| Name | IP | Role |
|------|-----|------|
| server-1 | x.x.x.x | Projects A, D |
| server-2 | y.y.y.y | Projects B, E |

## MCP Tools
- **graphify** — query_graph, get_node, get_neighbors, shortest_path
- **ssh-server-1/2** — SSH access to servers
- **filesystem** — local file access

## Cross-Project Patterns
- Shared technology X used in Projects A, B, C
- All bots use framework Y
- Docker deploy on server-1
