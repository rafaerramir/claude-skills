#!/usr/bin/env python3
"""Read-only report on the USIPDIP vault's knowledge notes (stdlib only, writes nothing).

Used by the `usipdip-docs` skill so a documents audit costs a few lines of output instead of reading
hundreds of notes. It reports: notes per status, notes without frontmatter or `status:`, old drafts,
notes no tracking note mentions, and recent notes the documents map does not list.

    python doc_status.py [--root PATH] [--days 14] [--since YYYY-MM-DD] [--limit 40]
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from collections import Counter
from pathlib import Path

KNOWLEDGE = ("docs/notes", "wiki", "outputs/planning", "outputs/reviews", "outputs/context-packs")
TRACKERS = (
    "docs/notes/pending.md",
    "outputs/planning/integration-status.md",
    "outputs/handoffs/latest.md",
    "outputs/planning/pending-plan-2026-11-14.md",
)
MAP = "docs/notes/project-documents-map.md"
SKIP_UNREF = re.compile(r"(^|/)(index|pending|pending-history)\.md$|session-log-")


def find_root(arg: str | None) -> Path:
    if arg:
        return Path(arg).resolve()
    for p in [Path.cwd(), *Path.cwd().parents]:
        if (p / "CLAUDE.md").exists() and (p / "docs" / "notes").is_dir():
            return p
    raise SystemExit("vault root not found: run from the project or pass --root")


def frontmatter(text: str) -> dict[str, str] | None:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    out: dict[str, str] = {}
    for line in m.group(1).split("\n"):
        k = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if k:
            out[k.group(1)] = k.group(2).strip()
    return out


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--root")
    ap.add_argument("--days", type=int, default=14, help="a draft older than this is listed")
    ap.add_argument("--since", help="notes created on/after this date missing from the map")
    ap.add_argument("--limit", type=int, default=40)
    a = ap.parse_args()
    root = find_root(a.root)
    today = dt.date.today()
    since = a.since or (today - dt.timedelta(days=a.days)).isoformat()

    notes = []
    for folder in KNOWLEDGE:
        for p in sorted((root / folder).rglob("*.md")):
            rel = p.relative_to(root).as_posix()
            if "/claude-plans/" in rel or "/investment-capabilities/" in rel:
                continue
            notes.append((rel, p))

    track_text = ""
    for t in TRACKERS:
        f = root / t
        if f.exists():
            track_text += read(f)
    map_text = read(root / MAP) if (root / MAP).exists() else ""

    counts: Counter[str] = Counter()
    no_fm, no_status, old_drafts, unref, missing_map = [], [], [], [], []
    for rel, p in notes:
        text = read(p)
        fm = frontmatter(text)
        stem = p.stem
        if fm is None:
            no_fm.append(rel)
            counts["(sin frontmatter)"] += 1
            continue
        st = fm.get("status", "")
        if not st:
            no_status.append(rel)
            counts["(sin status)"] += 1
        else:
            counts[st.split()[0].strip("'\"")] += 1
        upd = fm.get("updated") or fm.get("created") or ""
        if st.startswith("draft") and re.match(r"\d{4}-\d{2}-\d{2}", upd):
            age = (today - dt.date.fromisoformat(upd[:10])).days
            if age > a.days:
                old_drafts.append((age, rel))
        if not SKIP_UNREF.search(rel) and rel.startswith(("outputs/planning", "outputs/reviews", "docs/notes")):
            if stem not in track_text and stem not in map_text:
                unref.append(rel)
        created = fm.get("created", "")
        if created[:10] >= since and stem not in map_text and rel != MAP and not rel.endswith("/index.md") and "session-log-" not in rel:
            missing_map.append(rel)

    print(f"root: {root}  ({len(notes)} notes, today {today})")
    print("status: " + ", ".join(f"{k} {v}" for k, v in counts.most_common()))

    def show(title: str, items: list, fmt=lambda x: x) -> None:
        print(f"\n{title}: {len(items)}")
        for it in items[: a.limit]:
            print("  " + fmt(it))
        if len(items) > a.limit:
            print(f"  ... {len(items) - a.limit} more (--limit)")

    show("sin frontmatter", no_fm)
    show("sin status", no_status)
    show(f"borradores de más de {a.days} días (decidir: active/verified/superseded/archived)", sorted(old_drafts, reverse=True),
         lambda x: f"{x[0]:>4} d  {x[1]}")
    show("sin mención por nombre en pending/integration-status/latest/mapa (puede estar cubierto con otro nombre)", unref)
    show(f"creadas desde {since} y no listadas en el mapa de documentos", missing_map)


if __name__ == "__main__":
    main()
