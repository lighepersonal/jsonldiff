"""Zero-dependency structural diff for JSONL/NDJSON files."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class DiffResult:
    added: dict[str, Any]
    removed: dict[str, Any]
    changed: dict[str, tuple[Any, Any]]

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.removed or self.changed)

    def to_dict(self) -> dict[str, object]:
        return {
            "summary": {
                "added": len(self.added),
                "removed": len(self.removed),
                "changed": len(self.changed),
            },
            "added": self.added,
            "removed": self.removed,
            "changed": {
                k: {"before": old, "after": new} for k, (old, new) in self.changed.items()
            },
        }


def load_jsonl(text: str, *, key: str | None = None) -> dict[str, Any]:
    records: dict[str, Any] = {}
    for idx, raw in enumerate(text.splitlines()):
        line = raw.strip()
        if not line:
            continue
        obj = json.loads(line)
        rec_key = str(obj[key]) if (key and isinstance(obj, dict) and key in obj) else str(idx)
        records[rec_key] = obj
    return records


def diff_jsonl(before_text: str, after_text: str, *, key: str | None = None) -> DiffResult:
    before = load_jsonl(before_text, key=key)
    after = load_jsonl(after_text, key=key)
    added = {k: after[k] for k in sorted(after.keys() - before.keys())}
    removed = {k: before[k] for k in sorted(before.keys() - after.keys())}
    changed = {
        k: (before[k], after[k])
        for k in sorted(before.keys() & after.keys())
        if before[k] != after[k]
    }
    return DiffResult(added=added, removed=removed, changed=changed)


def diff_files(before_path: str | Path, after_path: str | Path, *, key: str | None = None) -> DiffResult:
    return diff_jsonl(
        Path(before_path).read_text(encoding="utf-8"),
        Path(after_path).read_text(encoding="utf-8"),
        key=key,
    )


__all__ = ["DiffResult", "diff_files", "diff_jsonl", "load_jsonl"]
