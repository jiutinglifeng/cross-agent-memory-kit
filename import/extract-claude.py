#!/usr/bin/env python3
"""Extract selected local user text into private, reviewable JSONL batches."""
import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import re
import stat
import sys

SKIP_PREFIX = re.compile(
    r"^\s*(?:/[\w:-]+(?:\s|$)|<(?:command-|local-command|bash-|task-notification|side-sessions-event|ci-monitor-event)|Caveat:|\[Request interrupted|This session is being continued)",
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
# Drop the entire message before joining batches, even for a label without a value.
SENSITIVE = re.compile(
    r"password|passwd|passphrase|secret|token|api[ _-]?key|authorization|cookie|"
    r"private[ _-]?key|bearer\s+|密码|口令|密钥|令牌|验证码|私钥|"
    r"(?:sk-|gh[pousr]_|github_pat_|AKIA|xox[baprs]-)[\w-]{8,}", re.I,
)
MASKS = [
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
    flags = ("isMeta", "isSidechain", "isCompactSummary", "isSynthetic")
    if row.get("toolUseResult") is not None or any(row.get(key) for key in flags):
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
    if SENSITIVE.search(content) or SENSITIVE.search("".join(content.split())):
        return "sensitive_skipped", None
    text = INJECTED.sub(" ", content).strip()
    if not text or SKIP_PREFIX.match(text) or UNSAFE.search(text):
        return "excluded", None
    if SENSITIVE.search(text) or SENSITIVE.search("".join(text.split())):
        return "sensitive_skipped", None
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
        self.projects = {}

    def add(self, record):
        kind = record["origin"]
        project = record["project"]
        key = (project, kind)
        text = record["text"]
        for start in range(0, len(text), self.limit):
            part = text[start:start + self.limit]
            if not self.number[key] or self.used[key] + len(part) > self.limit:
                self.number[key] += 1
                self.used[key] = 0
            name = f"p{project:04d}-{kind}-{self.number[key]:04d}.jsonl"
            self.projects[name] = project
            entry = dict(record, text=part, part=1 + start // self.limit,
                         parts=(len(text) + self.limit - 1) // self.limit)
            with (self.path / name).open("a", encoding="utf-8") as out:
                out.write(json.dumps(entry, ensure_ascii=False) + "\n")
            self.used[key] += len(part)
            self.sizes[name] += len(part)


def direct_entry(path):
    """Reject links and Windows reparse points before descending."""
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        return None
    return info


def project_files(root, requested):
    if requested:
        names = sorted(set(requested))
    else:
        names = []
        for candidate in root.iterdir():
            info = direct_entry(candidate)
            if info and stat.S_ISDIR(info.st_mode):
                names.append(candidate.name)
        names.sort()
    seen = set()
    for number, name in enumerate(names, 1):
        if not name or name in (".", "..") or "/" in name or chr(92) in name or ":" in name:
            raise ValueError("Expected a single folder name")
        folder = root / name
        info = direct_entry(folder)
        if not info or not stat.S_ISDIR(info.st_mode) or folder.resolve().parent != root:
            raise ValueError("Invalid project")
        identity = (info.st_dev, info.st_ino)
        if identity in seen:
            raise ValueError("Repeated physical directory")
        seen.add(identity)
        files = []
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() != ".jsonl":
                continue
            info = direct_entry(path)
            if info and stat.S_ISREG(info.st_mode) and path.resolve().parent == folder.resolve():
                files.append(path)
        yield number, files


def process_project(number, files, args, batches):
    counts = Counter()
    # Keep only filtered text, one project at a time. A conflicting UUID is never exported.
    pending = {}
    conflicts = set()
    serial = 0
    for path in files:
        with path.open("rb") as stream:
            for line in stream:
                serial += 1
                try:
                    row = json.loads(line)
                    kind, record = select(row, args)
                    if record:
                        record["text"].encode("utf-8")
                except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
                    counts["malformed"] += 1
                    continue
                if not record:
                    counts[kind] += 1
                    continue
                uid = row.get("uuid")
                key = uid if isinstance(uid, str) and uid.strip() else serial
                if key in conflicts:
                    counts["conflicting_rows"] += 1
                    continue
                old = pending.get(key)
                if old:
                    if old["text"] != record["text"]:
                        del pending[key]
                        conflicts.add(key)
                        counts["conflicting_rows"] += 2
                        continue
                    counts["duplicates"] += 1
                    if old["origin"] == "human" or kind != "human":
                        continue
                pending[key] = record
    for record in pending.values():
        kind = record["origin"]
        counts[kind] += 1
        record.update(project=number, id=str(number) + "-" + str(counts[kind]))
        batches.add(record)
    return dict(files=len(files), counts=counts, conflict_groups=len(conflicts))


def run(args):
    root = args.source.expanduser().resolve(strict=True)
    output = args.output.expanduser()
    if not root.is_dir() or output.is_symlink() or output.exists():
        raise ValueError("Invalid source or existing output")
    output = output.resolve()
    if output == root or root in output.parents or not output.parent.is_dir():
        raise ValueError("Use an existing parent outside source")
    groups = list(project_files(root, args.project))
    if not groups:
        raise ValueError("No projects")
    output.mkdir(mode=0o700)
    batches = Batches(output, args.batch_chars)
    counts = Counter()
    coverage = {}
    for number, files in groups:
        summary = process_project(number, files, args, batches)
        coverage[number] = summary
        counts.update(summary["counts"])
    report = dict(files=sum(len(files) for _, files in groups), projects=len(groups),
                  coverage=coverage, counts=counts, batch_chars=batches.sizes,
                  batch_projects=batches.projects)
    with (output / "manifest.json").open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2)
    print(json.dumps(report))


if __name__ == "__main__":
    os.umask(0o077)
    args = parse_args()
    try:
        run(args)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Extraction stopped ({type(exc).__name__}). Check paths, project aliases, permissions and "
              "scope. Use a fresh output folder. Do not use incomplete batches.", file=sys.stderr)
        sys.exit(1)
