"""Sealed-prediction ledger: append-only JSONL with a hash chain.

Each line is one entry::

    {"seq": 12, "prev": "<sha256 of entry 11>", "sealed_at": "...", "payload": {...},
     "hash": "<sha256 of the canonical JSON of everything above>"}

Editing or deleting any earlier line breaks every later ``prev``/``hash``, which ``verify`` detects.
Publishing the head hash (a git commit in a public repo, or an OpenTimestamps proof) fixes the
whole history in time. Resolutions are appended as new entries that point at the predicted
entry's hash; nothing is ever rewritten.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def entry_hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(canonical(body).encode()).hexdigest()


class Ledger:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def entries(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def head(self) -> str:
        e = self.entries()
        return e[-1]["hash"] if e else GENESIS

    def append(self, payloads: list[dict], sealed_at: str | None = None) -> list[dict]:
        """Seal ``payloads`` in order; returns the written entries."""
        self.verify()
        entries = self.entries()
        seq = len(entries)
        prev = entries[-1]["hash"] if entries else GENESIS
        when = sealed_at or dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        out = []
        for p in payloads:
            e = {"seq": seq, "prev": prev, "sealed_at": when, "payload": p}
            e["hash"] = entry_hash(e)
            out.append(e)
            prev, seq = e["hash"], seq + 1
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a") as f:
            for e in out:
                f.write(canonical(e) + "\n")
        return out

    def resolve(self, predicted_hash: str, outcome: str, evidence: dict) -> dict:
        """Append a resolution (``hit``, ``miss`` or ``void``) for an earlier prediction."""
        if outcome not in {"hit", "miss", "void"}:
            raise ValueError(outcome)
        if predicted_hash not in {e["hash"] for e in self.entries()}:
            raise KeyError(predicted_hash)
        return self.append([{"kind": "resolution", "resolves": predicted_hash, "outcome": outcome,
                             "evidence": evidence}])[0]

    def verify(self) -> int:
        """Check the chain; returns the number of entries or raises ValueError."""
        prev = GENESIS
        entries = self.entries()
        for i, e in enumerate(entries):
            if e.get("seq") != i or e.get("prev") != prev or e.get("hash") != entry_hash(e):
                raise ValueError(f"ledger chain broken at entry {i}")
            prev = e["hash"]
        return len(entries)
