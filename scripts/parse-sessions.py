#!/usr/bin/env python3
"""Parse Claude Code JSONL sessions into markdown files for indexing.

Creates searchable markdown documents from Claude Code conversation history.
Each session becomes a file with YAML frontmatter (date, project, topics,
files touched) that can be indexed by Graphify or any other tool.

Usage:
  python parse-sessions.py              # parse new sessions
  python parse-sessions.py --force      # re-parse all sessions
"""

import json
import sys
import re
from pathlib import Path
from datetime import datetime
from collections import Counter

# Configure these paths for your setup
SESSIONS_ROOT = Path.home() / ".claude" / "projects"
OUTPUT_DIR = Path.home() / "conversations" / "claude-code"  # Change to your preferred location

MAX_MSG_LEN = 1500
MAX_TOTAL_LEN = 12000


def get_text(msg):
    """Extract text from Claude Code JSONL message format."""
    message = msg.get("message", {})
    if isinstance(message, dict):
        content = message.get("content", "")
    else:
        content = msg.get("content", msg.get("data", ""))

    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
                elif block.get("type") == "tool_result":
                    inner = block.get("content", "")
                    if isinstance(inner, str):
                        parts.append(f"[Tool result: {inner[:300]}]")
                    elif isinstance(inner, list):
                        for ib in inner:
                            if isinstance(ib, dict) and ib.get("type") == "text":
                                parts.append(f"[Tool result: {ib.get('text', '')[:300]}]")
        return " ".join(parts)
    return ""


def get_role(msg):
    t = msg.get("type", msg.get("role", ""))
    if t in ("human", "user"):
        return "user"
    if t in ("assistant",):
        return "assistant"
    return t


def extract_topic(messages):
    for msg in messages[:10]:
        if get_role(msg) != "user":
            continue
        text = get_text(msg)
        if text and len(text.strip()) > 10:
            clean = re.sub(r'[^\w\s-]', '', text[:100]).strip()
            clean = re.sub(r'\s+', '-', clean)[:60]
            return clean or "untitled"
    return "untitled"


def extract_tool_operations(messages):
    files_created = set()
    files_edited = set()
    files_read = set()
    commands = []
    tools_used = Counter()

    for msg in messages:
        message = msg.get("message", {})
        if not isinstance(message, dict):
            continue
        content = message.get("content", [])
        if not isinstance(content, list):
            continue

        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            tool_name = block.get("name", "")
            if not tool_name:
                continue
            tools_used[tool_name] += 1
            inp = block.get("input", {})
            if not isinstance(inp, dict):
                continue
            fp = inp.get("file_path", inp.get("path", ""))

            if tool_name in ("Write", "write") and fp:
                files_created.add(fp)
            elif tool_name in ("Edit", "edit") and fp:
                files_edited.add(fp)
            elif tool_name in ("Read", "read") and fp:
                files_read.add(fp)
            elif tool_name in ("Bash", "bash"):
                cmd = inp.get("command", "")
                if cmd and len(cmd) < 200:
                    commands.append(cmd)

    return {
        "files_created": sorted(files_created)[:15],
        "files_edited": sorted(files_edited)[:15],
        "files_read": sorted(files_read)[:20],
        "commands": commands[:10],
        "tools_used": dict(tools_used.most_common(10)),
    }


def build_digest(messages):
    digest = []
    total_len = 0
    for msg in messages:
        role = get_role(msg)
        if role not in ("user", "assistant"):
            continue
        text = get_text(msg).strip()
        if not text or len(text) < 10:
            continue
        if len(text) > MAX_MSG_LEN:
            text = text[:MAX_MSG_LEN] + "..."
        prefix = "User" if role == "user" else "Claude"
        line = f"**{prefix}:** {text}"
        if total_len + len(line) > MAX_TOTAL_LEN:
            digest.append("*[...conversation truncated...]*")
            break
        digest.append(line)
        total_len += len(line)
    return "\n\n".join(digest) if digest else "No extractable content."


def detect_topics(messages):
    words = Counter()
    stop = {
        "the", "and", "for", "that", "this", "with", "from", "have", "are", "was",
        "will", "can", "not", "but", "what", "all", "were", "when", "your", "use",
        "true", "false", "null", "none", "self", "return", "import", "from",
    }
    for msg in messages:
        text = get_text(msg)
        for word in re.findall(r'\b[a-zA-Z]{4,}\b', text.lower()):
            if word not in stop:
                words[word] += 1
    return [w for w, _ in words.most_common(12)]


def parse_session(jsonl_path):
    messages = []
    session_id = jsonl_path.stem
    earliest = None
    latest = None

    try:
        with open(jsonl_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                    messages.append(msg)
                    ts = msg.get("timestamp")
                    if ts:
                        if earliest is None or ts < earliest:
                            earliest = ts
                        if latest is None or ts > latest:
                            latest = ts
                except json.JSONDecodeError:
                    continue
    except Exception:
        return None

    if len(messages) < 3:
        return None

    date_str = "unknown"
    duration = ""
    if earliest:
        try:
            dt_start = datetime.fromisoformat(earliest.replace("Z", "+00:00"))
            date_str = dt_start.strftime("%Y-%m-%d")
            if latest:
                dt_end = datetime.fromisoformat(latest.replace("Z", "+00:00"))
                mins = int((dt_end - dt_start).total_seconds() / 60)
                duration = f"{mins} min" if mins > 0 else "<1 min"
        except Exception:
            pass

    tool_ops = extract_tool_operations(messages)

    return {
        "session_id": session_id[:8],
        "date": date_str,
        "duration": duration,
        "topic": extract_topic(messages),
        "project": jsonl_path.parent.name,
        "topics": detect_topics(messages),
        "tool_ops": tool_ops,
        "digest": build_digest(messages),
        "message_count": len(messages),
    }


def session_to_markdown(data):
    topics_yaml = json.dumps(data["topics"], ensure_ascii=False)
    all_files = sorted(set(
        data["tool_ops"]["files_created"] + data["tool_ops"]["files_edited"]
    ))
    files_yaml = json.dumps(all_files, ensure_ascii=False)

    md = f"""---
title: "{data['topic']}"
date: {data['date']}
duration: "{data['duration']}"
type: claude-code
session_id: {data['session_id']}
project: {data['project']}
topics: {topics_yaml}
files_touched: {files_yaml}
messages: {data['message_count']}
tools_used: {json.dumps(data['tool_ops']['tools_used'])}
---

## Conversation

{data['digest']}
"""

    if data["tool_ops"]["files_created"]:
        md += "\n## Files Created\n\n"
        for f in data["tool_ops"]["files_created"]:
            md += f"- `{f}`\n"

    if data["tool_ops"]["files_edited"]:
        md += "\n## Files Edited\n\n"
        for f in data["tool_ops"]["files_edited"]:
            md += f"- `{f}`\n"

    return md


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    force_reparse = "--force" in sys.argv

    existing = set()
    if not force_reparse:
        for p in OUTPUT_DIR.glob("*.md"):
            parts = p.stem.rsplit("_", 1)
            if len(parts) == 2:
                existing.add(parts[-1])

    new_count = 0
    skip_count = 0

    for jsonl_path in SESSIONS_ROOT.rglob("*.jsonl"):
        if "subagents" in str(jsonl_path):
            continue
        session_id_short = jsonl_path.stem[:8]
        if session_id_short in existing:
            skip_count += 1
            continue

        data = parse_session(jsonl_path)
        if data is None:
            continue

        filename = f"{data['date']}_{data['topic'][:30]}_{data['session_id']}.md"
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        (OUTPUT_DIR / filename).write_text(session_to_markdown(data), encoding="utf-8")
        new_count += 1

    print(f"Parsed: {new_count} new, {skip_count} already indexed")


if __name__ == "__main__":
    main()
