#!/usr/bin/env python3
"""Generate manifest.json for the live Markdown GitHub Pages portal of teamai-vault."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    block = text[4:end]
    meta: dict = {"tags": [], "x_kc": {}}
    current_list_key = None
    for raw_line in block.splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - ") or line.startswith("- "):
            val = line.split("- ", 1)[1].strip().strip('"').strip("'")
            if current_list_key == "tags":
                meta["tags"].append(val)
            elif current_list_key and current_list_key.startswith("x-kc-"):
                meta["x_kc"].setdefault(current_list_key, []).append(val)
            continue
        current_list_key = None
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if v == "":
            current_list_key = k
        elif k in ("title", "type", "description", "status", "updated"):
            meta[k] = v.strip('"').strip("'")
        elif k == "tags" and v.startswith("["):
            meta["tags"] = [x.strip().strip('"').strip("'") for x in v.strip("[]").split(",") if x.strip()]
        elif k == "verified":
            meta["has_verified"] = True
    return meta


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", default=".")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    vault = Path(args.vault).resolve()
    items = []

    pinned = [
        ("README.md", "🏠 首页与学习路线图 (README)", "portal", "l0"),
        ("purpose.md", "🎯 战略锚点 (purpose.md)", "meta", "l0"),
        ("index.md", "🗂️ 主索引 (index.md)", "meta", "l0"),
        ("GEMINI.md", "📜 写作契约 (GEMINI.md)", "meta", "l0"),
        ("log.md", "🧾 审计日志 (log.md)", "meta", "l0"),
    ]
    for rel, title, ntype, depth in pinned:
        if (vault / rel).exists():
            items.append({
                "path": rel,
                "title": title,
                "type": ntype,
                "depth": depth,
                "diataxis": "",
                "tags": [],
                "description": "",
            })

    wiki_dir = vault / "wiki"
    if wiki_dir.exists():
        for md in sorted(wiki_dir.rglob("*.md")):
            if md.name == "index.md":
                continue
            rel = md.relative_to(vault).as_posix()
            text = md.read_text(encoding="utf-8", errors="ignore")
            meta = parse_frontmatter(text)
            tags = meta.get("tags", [])
            depth = "l2"
            for t in tags:
                if t.startswith("depth/l1"):
                    depth = "l1"
                elif t.startswith("depth/l2"):
                    depth = "l2"
                elif t.startswith("depth/l3"):
                    depth = "l3"
            diataxis = next((t.split("/", 1)[1] for t in tags if t.startswith("diataxis/")), "")
            items.append({
                "path": rel,
                "title": meta.get("title") or md.stem,
                "type": meta.get("type") or "note",
                "depth": depth,
                "diataxis": diataxis,
                "tags": tags,
                "description": meta.get("description", ""),
            })

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"notes": items}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated manifest with {len(items)} entries -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
