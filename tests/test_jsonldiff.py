from __future__ import annotations

from jsonldiff import diff_jsonl


def test_diff_jsonl_by_key() -> None:
    before = '{"id": 1, "v": "a"}\n{"id": 2, "v": "b"}\n'
    after = '{"id": 1, "v": "a"}\n{"id": 2, "v": "c"}\n{"id": 3, "v": "d"}\n'
    res = diff_jsonl(before, after, key="id")
    assert list(res.added) == ["3"]
    assert list(res.removed) == []
    assert list(res.changed) == ["2"]
    assert res.has_changes is True
