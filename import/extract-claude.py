#!/usr/bin/env python3
"""Extract selected local user text into private, reviewable JSONL batches."""
import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import re
import sys

SKIP_PREFIX = re.compile(
    r"^\s*(?:/|<|Caveat:|\[Request interrupted|This session is being continued)",
    re.I,
)
INJECTED = re.compile(
    r"<(system-reminder|ide_selection|ide_opened_file|user-prompt-submit-hook|"
    r"pasted_content|task-notification|local-command-stdout|command-message)\b[^>]*>"
    r".*?</\1\s*>", re.I | re.S,
)
UNSAFE = re.compile(
    r"<(?:system-reminder|ide_|user-prompt|pasted_content|task-notification|"
    r"local-command|command-|bash-|tool_result)|-----BEGIN [^-\n]*PRIVATE KEY"
    r"|-----END [^-\n]*PRIVATE KEY", re.I,
)
MASKS = [
    r"""(?:password|passwd|secret|token|api[_ -]?key|authorization|cookie|密码|密钥|口令)["']?\s*[:=：][^\n]*""",
    r"Bearer\s+[^\s]+|(?:sk-|gh[pousr]_|github_pat_|AKIA|xox[baprs]-)[\w-]{8,}",
    r"https?://[^\s]+|(?<![\w.+-])[\w.+-]+@[\w.-]+\.\w+",
    r"(?<!\d)(?:\d{17}[\dx]|1[3-9]\d{9}|(?:\d{1,3}\.){3}\d{1,3})(?!\d)",
    r"(?:/(?:Users|home)/|[A-Z]:[\\/]Users[\\/])[^\\/\s]+",
    r"[a-z0-9_+=/-]{36,}",
]
REDACT = [re.compile(pattern, re.I) for pattern in MASKS]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Projects root")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--project", action="append", help="Exact child directory, repeatable")
    group.add_argument("--all-projects", action="store_true")
    parser.add_argument("--output", type=Path, required=True, help="New private directory")
    parser.add_argument("--since", type=date.fromisoformat, help="First UTC day, inclusive")
    parser.add_argument("--until", type=date.fromisoformat, help="Last UTC day, inclusive")
    parser.add_argument("--batch-chars", type=int, default=24000)
    parser.add_argument("--include-uncertain", action="store_true",
                        help="Separate records with absent origin for manual review")
    args = parser.parse_args()
    if args.batch_chars < 128:
        parser.error("--batch-chars must be at least 128")
    if args.since and args.until and args.since > args.until:
        parser.error("--since must be earlier than or equal to --until")
    return args


def select(row, args):
    if not isinstance(row, dict) or row.get("type") != "user":
        return "excluded", None
    if any(row.get(key) for key in ("isMeta", "isSidechain", "isCompactSummary",
                                    "isSynthetic", "toolUseResult")):
        return "excluded", None
    origin = row.get("origin")
    source = row.get("promptSource")
    if source and source not in ("user", "human"):
        return "excluded", None
    if isinstance(origin, dict) and origin.get("kind") == "human":
        kind = "human"
    elif origin is None:
        kind = "uncertain"
    else:
        return "excluded", None
    stamp = row.get("timestamp")
    if not isinstance(stamp, str):
        return "invalid_time", None
    parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return "invalid_time", None
    day = parsed.astimezone(timezone.utc).date()
    if (args.since and day < args.since) or (args.until and day > args.until):
        return "outside_dates", None
    message = row.get("message")
    if not isinstance(message, dict) or message.get("role", "user") != "user":
        return "excluded", None
    content = message.get("content")
    if isinstance(content, list):
        if any(not isinstance(item, dict) or item.get("type") not in ("text", "image")
               for item in content):
            return "excluded", None
        content = "\n".join(item["text"] for item in content if item["type"] == "text")
    if not isinstance(content, str):
        return "excluded", None
    text = INJECTED.sub(" ", content).strip()
    if not text or SKIP_PREFIX.match(text) or UNSAFE.search(text):
        return "excluded", None
    if kind == "uncertain" and not args.include_uncertain:
        return "uncertain_skipped", None
    for pattern in REDACT:
        text = pattern.sub("[redacted]", text)
    return kind, {"date": day.isoformat(), "origin": kind, "text": text}


class Batches:
    def __init__(self, path, limit):
        self.path = path
        self.limit = limit
        self.used = Counter()
        self.number = Counter()
        self.sizes = Counter()

    def add(self, record):
        kind = record["origin"]
        text = record["text"]
        for start in range(0, len(text), self.limit):
            part = text[start:start + self.limit]
            if not self.number[kind] or self.used[kind] + len(part) > self.limit:
                self.number[kind] += 1
                self.used[kind] = 0
            name = f"{kind}-{self.number[kind]:04d}.jsonl"
            entry = dict(record, text=part, part=1 + start // self.limit,
                         parts=(len(text) + self.limit - 1) // self.limit)
            with (self.path / name).open("a", encoding="utf-8") as out:
                out.write(json.dumps(entry, ensure_ascii=False) + "\n")
            self.used[kind] += len(part)
            self.sizes[name] += len(part)


def run(args):
    root = args.source.expanduser().resolve(strict=True)
    output = args.output.expanduser()
    if not root.is_dir() or output.is_symlink() or output.exists():
        raise ValueError("Invalid source or existing output")
    output = output.resolve()
    if output == root or root in output.parents or not output.parent.is_dir():
        raise ValueError("Use an existing parent outside source")
    names = sorted(set(args.project)) if args.project else sorted(
        p.name for p in root.iterdir() if not p.is_symlink() and p.is_dir())
    files = []
    for i, name in enumerate(names, 1):
        if not name or name in (".", "..") or "/" in name or "\\" in name:
            raise ValueError("Expected a single folder name")
        project = root / name
        if project.is_symlink() or not project.is_dir() or project.resolve().parent != root:
            raise ValueError("Invalid project")
        for path in sorted(project.glob("*.jsonl")):
            if not path.is_symlink() and path.is_file() and path.resolve().parent == project.resolve():
                files.append((i, path))
    if not files:
        raise ValueError("No session files")
    output.mkdir(mode=0o700)
    counts = Counter()
    batches = Batches(output, args.batch_chars)
    seen = set()
    for project, path in files:
        with path.open("rb") as stream:
            for line in stream:
                try:
                    row = json.loads(line)
                    kind, record = select(row, args)
                    if record:
                        record["text"].encode("utf-8")
                except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
                    counts["malformed"] += 1
                    continue
                if record:
                    uid = row.get("uuid")
                    if isinstance(uid, str) and uid:
                        key = (project, kind, uid)
                        if key in seen:
                            counts["duplicates"] += 1
                            continue
                        seen.add(key)
                    record.update(project=project, id=counts[kind] + 1)
                    batches.add(record)
                counts[kind] += 1
    report = dict(files=len(files), projects=len(names), counts=counts, batch_chars=batches.sizes)
    with (output / "manifest.json").open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2)
    print(json.dumps(report))


if __name__ == "__main__":
    os.umask(0o077)
    args = parse_args()
    try:
        run(args)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Extraction stopped ({type(exc).__name__}). Check paths, permissions and "
              "scope. Use a fresh output folder. Discard incomplete batches.", file=sys.stderr)
        sys.exit(1)
