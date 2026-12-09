"""Write new pipeline artifacts only in 202630."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTECTED = (ROOT.parent / "202610").resolve()


def output_path(path: Path) -> Path:
    target = path.resolve()
    if not target.is_relative_to(ROOT) or target == ROOT or target.is_relative_to(PROTECTED):
        raise ValueError(f"Las salidas deben quedar dentro de {ROOT}: {target}")
    return target


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, values: dict) -> None:
    path.write_text(json.dumps(values, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
