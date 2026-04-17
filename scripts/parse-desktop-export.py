#!/usr/bin/env python3
"""Parse Claude Desktop exported conversations into markdown files.

Claude Desktop stores conversations on Anthropic servers, not locally.
Use Settings -> Export Data to download conversations.json, then run this script.

Usage:
  python parse-desktop-export.py                    # auto-find latest export in Downloads
  python parse-desktop-export.py /path/to/export    # specific export directory
"""

import json
import sys
import re
from pathlib import Path
from datetime import datetime
from collections import Counter

OUTPUT_DIR = Path.home() / "conversations" / "claude-desktop"  # Change to your preferred location
DOWNLOADS = Path.home() / "Downloads"

MAX_MSG_LEN = 1500
MAX_TOTAL_LEN = 15000


def find_latest_export(base_dir=None):
    if base_dir:
        p = Path(base_dir)
        if (p / "conversations.json").exists():
            return p
    exports = sorted(DOWNLOADS.glob("data-*-batch-*"), key=lambda x: x.stat().st_mtime, reverse=True)
    for d in exports:
        if (d / "conversations.json").exists():
            return d
    return None


def extract_text(msg):
    text = msg.get("text", "")
    if text:
        return text
    content = msg.get("content", [])
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
                elif block.get("type") == "paragraph":
                    for ib in block.get("content", []):
                        if isinstance(ib, dict) and ib.get("type") == "text":
                            parts.append(ib.get("text", ""))
        return " ".join(parts)
    return ""


def detect_topics(messages):
    words = Counter()
    stop = {"the", "and", "for", "that", "this", "with", "from", "have", "are", "was",
            "will", "can", "not", "but", "what", "all", "like", "more", "some", "than"}
    for msg in messages:
        text = extract_text(msg)
        for word in re.findall(r'\b[a-zA-Z]{4,}\b', text.lower()):
            if word not in stop:
                words[word] += 1
    return [w for w, _ in words.most_common(10)]


def build_digest(messages):
    digest = []
    total_len = 0
    for msg in messages:
        sender = msg.get("sender", "unknown")
        text = extract_text(msg).strip()
        if not text or len(text) < 5:
            continue
        if len(text) > MAX_MSG_LEN:
            text = text[:MAX_MSG_LEN] + "..."
        prefix = "User" if sender == "human" else "Claude"
        line = f"**{prefix}:** {text}"
        if total_len + len(line) > MAX_TOTAL_LEN:
            digest.append("*[...conversation truncated...]*")
            break
        digest.append(line)
        total_len += len(line)
    return "\n\n".join(digest) if digest else "No extractable content."


def conversation_to_markdown(conv):
    name = conv.get("name", "Untitled")
    uuid = conv.get("uuid", "unknown")
    created = conv.get("created_at", "")
    messages = conv.get("chat_messages", [])

    if len(messages) < 2:
        return None

    date_str = "unknown"
    if created:
        try:
            dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
            date_str = dt.strftime("%Y-%m-%d")
        except Exception:
            pass

    topics = detect_topics(messages)
    digest = build_digest(messages)
    name_escaped = name.replace('"', '\\"')
    topics_yaml = json.dumps(topics, ensure_ascii=False)

    return f"""---
title: "{name_escaped}"
date: {date_str}
type: claude-desktop
conversation_id: {uuid[:8]}
messages: {len(messages)}
topics: {topics_yaml}
---

## Conversation

{digest}
"""


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    export_dir = find_latest_export(sys.argv[1] if len(sys.argv) > 1 else None)
    if not export_dir:
        print("ERROR: No Claude Desktop export found.")
        print(f"  Export via: Claude Desktop -> Settings -> Export Data")
        print(f"  Looked in: {DOWNLOADS}/data-*-batch-*")
        sys.exit(1)

    print(f"Export: {export_dir}")
    data = json.loads((export_dir / "conversations.json").read_text(encoding="utf-8"))
    print(f"Total conversations: {len(data)}")

    existing = {p.stem.rsplit("_", 1)[-1] for p in OUTPUT_DIR.glob("*.md")}
    new_count = 0

    for conv in data:
        uuid = conv.get("uuid", "")
        if uuid[:8] in existing:
            continue
        md = conversation_to_markdown(conv)
        if md is None:
            continue
        name = conv.get("name", "chat")
        date = conv.get("created_at", "unknown")[:10]
        title_slug = re.sub(r'[<>:"/\\|?*\s]', '_', name[:40])
        filename = re.sub(r'[<>:"/\\|?*]', '_', f"{date}_{title_slug}_{uuid[:8]}.md")
        (OUTPUT_DIR / filename).write_text(md, encoding="utf-8")
        new_count += 1

    print(f"Parsed: {new_count} new, {len(existing)} already indexed")


if __name__ == "__main__":
    main()
