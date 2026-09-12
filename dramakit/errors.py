"""Error types. Messages are written for whoever has to fix the file."""

from __future__ import annotations

from pathlib import Path


class DramaKitError(Exception):
    """Base for every error this package raises deliberately."""


class RepoError(DramaKitError):
    """The repository or series layout is not what the tooling expects."""


class DataError(DramaKitError):
    """A file on disk does not match its schema."""

    def __init__(self, path: Path | str, detail: str) -> None:
        self.path = Path(path)
        self.detail = detail
        super().__init__(f"{self.path}: {detail}")


class ParseError(DramaKitError):
    """A script could not be parsed."""

    def __init__(self, path: Path | str, line_number: int, detail: str) -> None:
        self.path = Path(path)
        self.line_number = line_number
        self.detail = detail
        super().__init__(f"{self.path}:{line_number}: {detail}")


class StageError(DramaKitError):
    """An episode was asked to do something its stage does not allow."""
