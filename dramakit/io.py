"""YAML and front-matter helpers.

Kept in one place so error messages point at files consistently, and so the tooling never
silently accepts a mistyped key: every model in `dramakit.schemas` forbids extras, and
validation errors are re-raised as `DataError` with the offending path attached.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel, ValidationError

from .errors import DataError

M = TypeVar("M", bound=BaseModel)


def read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise DataError(path, "file not found")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise DataError(path, f"invalid YAML: {exc}") from exc
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise DataError(path, f"expected a mapping at the top level, got {type(data).__name__}")
    return data


def load_model(path: Path, model: type[M]) -> M:
    data = read_yaml(path)
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        raise DataError(path, _format_validation_error(exc)) from exc


def parse_model(path: Path, model: type[M], data: dict[str, Any]) -> M:
    """Validate already-loaded data, attributing failures to `path`."""
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        raise DataError(path, _format_validation_error(exc)) from exc


def write_yaml(path: Path, model: BaseModel) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = model.model_dump(mode="json", exclude_none=True)
    path.write_text(
        yaml.safe_dump(payload, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text, encoding="utf-8")


def split_front_matter(text: str) -> tuple[dict[str, Any], str, int]:
    """Split a `---` delimited YAML header from a markdown body.

    Returns the header, the body, and the source line number the body starts on, so
    downstream parse errors can report positions in the original file.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, 1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            header_text = "\n".join(lines[1:i])
            header = yaml.safe_load(header_text) if header_text.strip() else {}
            if header is None:
                header = {}
            if not isinstance(header, dict):
                raise ValueError("front matter must be a mapping")
            return header, "\n".join(lines[i + 1 :]), i + 2
    raise ValueError("front matter opened with --- but was never closed")


def _format_validation_error(exc: ValidationError) -> str:
    parts: list[str] = []
    for err in exc.errors():
        loc = ".".join(str(p) for p in err["loc"]) or "<root>"
        parts.append(f"{loc}: {err['msg']}")
    return "; ".join(parts)
