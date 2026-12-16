#!/usr/bin/env python3
"""Pure-stdlib Upstream Diff Detector & Wiki Blast-Radius Calculator for teamai-vault."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git_cmd(repo_dir: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return res.stdout.strip() if res.returncode == 0 else ""


def extract_pkg_version(repo_dir: Path) -> str:
    pkg_path = repo_dir / "package.json"
    if not pkg_path.exists():
        return "unknown"
    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
        v = pkg.get("version", "unknown")
        return f"v{v}" if v != "unknown" and not str(v).startswith("v") else str(v)
    except Exception:
        return "unknown"


def find_impacted_wiki_notes(vault_root: Path, changed_local_paths: list[str]) -> list[str]:
    impacted: set[str] = set()
    wiki_dir = vault_root / "wiki"
    if not wiki_dir.exists():
        return []
    targets = [f"/{p.lstrip('/')}" for p in changed_local_paths] + [p.lstrip("/") for p in changed_local_paths]
    for md in sorted(wiki_dir.rglob("*.md")):
        if md.name == "index.md":
            continue
        content = md.read_text(encoding="utf-8", errors="ignore")
        if any(t in content for t in targets):
            impacted.add(md.relative_to(vault_root).as_posix())
    return sorted(impacted)


def find_unmanaged_additions(manifest: dict, repo_dirs: dict[str, Path]) -> list[dict[str, str]]:
    watch_globs = manifest.get("watch_globs", {})
    ignored_paths = manifest.get("ignored_paths", {})
    tracked_by_upstream: dict[str, set[str]] = {}
    for entry in manifest.get("files", []):
        tracked_by_upstream.setdefault(entry["upstream"], set()).add(entry["upstream_path"])

    additions: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for upstream, patterns in watch_globs.items():
        repo_dir = repo_dirs.get(upstream)
        if not repo_dir or not repo_dir.exists():
            continue
        tracked = tracked_by_upstream.get(upstream, set())
        ignored = set(ignored_paths.get(upstream, []))
        for pattern in patterns:
            for match in sorted(repo_dir.glob(pattern)):
                if not match.is_file():
                    continue
                rel = match.relative_to(repo_dir).as_posix()
                if rel in tracked or rel in ignored or (upstream, rel) in seen:
                    continue
                seen.add((upstream, rel))
                additions.append({"upstream": upstream, "upstream_path": rel})
    return additions


def collect_commit_summary(repo_dir: Path, old_sha: str, new_sha: str, limit: int = 10) -> list[str]:
    if not old_sha or not new_sha or old_sha == new_sha:
        return []
    out = git_cmd(repo_dir, "log", "--oneline", f"-n{limit}", f"{old_sha}..{new_sha}")
    return [line for line in out.splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect upstream changes in Tencent/teamai-cli and compute wiki blast radius.")
    parser.add_argument("--vault", default=".", help="Path to teamai-vault root.")
    parser.add_argument("--teamai-dir", required=True, help="Path to cloned Tencent/teamai-cli repo.")
    parser.add_argument("--update", action="store_true", help="Copy changed files into raw/ and update manifest.")
    parser.add_argument("--report-out", default="", help="Optional path to write Markdown PR report.")
    args = parser.parse_args()

    vault_root = Path(args.vault).resolve()
    manifest_path = vault_root / "upstream-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    teamai_dir = Path(args.teamai_dir).resolve()
    repo_dirs = {"teamai": teamai_dir}

    old_sha = manifest["upstreams"]["teamai"]["commit_sha"]
    old_ver = manifest["upstreams"]["teamai"].get("version", "")
    new_sha = git_cmd(teamai_dir, "rev-parse", "HEAD") or old_sha
    new_ver = extract_pkg_version(teamai_dir) or old_ver

    changed_entries = []
    for entry in manifest["files"]:
        src = repo_dirs[entry["upstream"]] / entry["upstream_path"]
        if not src.exists():
            print(f"[!] Missing upstream file: {src}", file=sys.stderr)
            continue
        new_hash = sha256_file(src)
        if new_hash != entry["sha256"]:
            changed_entries.append({
                "upstream": entry["upstream"],
                "upstream_path": entry["upstream_path"],
                "local_path": entry["local_path"],
                "old_sha256": entry["sha256"],
                "new_sha256": new_hash,
                "src": src,
                "entry_ref": entry,
            })

    unmanaged_additions = find_unmanaged_additions(manifest, repo_dirs)
    has_file_changes = len(changed_entries) > 0
    has_unmanaged = len(unmanaged_additions) > 0
    needs_attention = has_file_changes or has_unmanaged

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if has_file_changes else 'false'}\n")
            f.write(f"unmanaged={'true' if has_unmanaged else 'false'}\n")
            f.write(f"needs_attention={'true' if needs_attention else 'false'}\n")

    if not needs_attention:
        tracked_count = len(manifest["files"])
        print(
            f"OK: All {tracked_count} tracked upstream raw/ files match upstream-manifest.json "
            f"(0 changes, 0 unmanaged additions)."
        )
        if new_sha != old_sha:
            print(
                f"[i] Upstream 'teamai' commit moved {old_ver} ({old_sha[:8]}) -> {new_ver} ({new_sha[:8]}) "
                f"with 0 tracked file changes."
            )
        return 0

    changed_local_paths = [c["local_path"] for c in changed_entries]
    impacted_notes = find_impacted_wiki_notes(vault_root, changed_local_paths) if has_file_changes else []

    if args.update and has_file_changes:
        for c in changed_entries:
            dst = vault_root / c["local_path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(c["src"], dst)
            c["entry_ref"]["sha256"] = c["new_sha256"]
        manifest["synced_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        manifest["upstreams"]["teamai"]["commit_sha"] = new_sha
        manifest["upstreams"]["teamai"]["version"] = new_ver
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "## 🔄 Upstream Sync & Incremental Recompile Checklist (`Tencent/teamai-cli`)",
        "",
        "### 1. Upstream Revision Delta",
        f"- **teamai-cli**: `{old_ver}` (`{old_sha[:8]}`) → `{new_ver}` (`{new_sha[:8]}`)",
        "",
        "### 2. Changed `raw/` Files (Dirty Set)",
    ]
    if changed_entries:
        for c in changed_entries:
            lines.append(
                f"- `{c['local_path']}` (`{c['upstream']}:{c['upstream_path']}`): `{c['old_sha256'][:10]}` → `{c['new_sha256'][:10]}`"
            )
    else:
        lines.append("- *(0 tracked `raw/` files changed; Draft PR opened for unmanaged upstream additions below.)*")

    if unmanaged_additions:
        lines.extend(["", "### 2b. 🆕 Unmanaged Upstream Additions (Review for Inclusion or `ignored_paths`)"])
        for item in unmanaged_additions:
            lines.append(f"- [ ] `{item['upstream']}:{item['upstream_path']}`")

    lines.extend(["", "### 3. Impacted `wiki/` Notes (Blast Radius — Incremental Recompile Scope)"])
    if impacted_notes:
        for note in impacted_notes:
            lines.append(f"- [ ] `{note}`")
    else:
        lines.append("- *(No direct `sources[].resource` matches; check `wiki/synthesis/` manually.)*")

    lines.extend([
        "",
        "### 4. Incremental Compilation Protocol",
        "1. Inspect `git diff -- raw/` on this branch (and triage any items in §2b).",
        "2. Surgically update ONLY the impacted `wiki/` notes above (refresh `source_sha256` & `updated:`).",
        "3. Run `vault-lint . --strict --strict-drift` + upstream `validate.py .` + `sanitize_check . --strict`.",
        "4. After merge, run `vault-lint . --approve-human <note>` on modified notes.",
    ])
    report = "\n".join(lines) + "\n"
    if args.report_out:
        Path(args.report_out).write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
