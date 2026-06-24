from __future__ import annotations

import json
from pathlib import Path
from typing import Any


CONTROL = "00-control"


class ProjectError(RuntimeError):
    pass


def project_path(root: str | Path) -> Path:
    return Path(root).expanduser().resolve()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ProjectError(f"Missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ProjectError(f"Invalid JSON: {path}: {exc}") from exc


def write_json(path: Path, data: Any) -> None:
    from atomic_io import atomic_write_text
    atomic_write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def control_path(root: Path, filename: str) -> Path:
    return root / CONTROL / filename
