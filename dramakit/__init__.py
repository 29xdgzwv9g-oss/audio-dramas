"""dramakit — production tooling for an AI-written, long-running audio drama.

The design in one paragraph: canon is structured data, scripts are artifacts, and every
index is generated. An episode moves through a pipeline of narrow stages, each of which
reads a deterministically assembled context pack rather than browsing the repository, and
each of which is checked before the next one runs. See AGENTS.md for the writing protocol
and framework/ for the method.
"""

from __future__ import annotations

__version__ = "0.1.0"

from .errors import DataError, DramaKitError, ParseError, RepoError, StageError
from .loader import SeriesRepo, find_repo_root, list_series_ids, resolve_series_dir

__all__ = [
    "DataError",
    "DramaKitError",
    "ParseError",
    "RepoError",
    "SeriesRepo",
    "StageError",
    "find_repo_root",
    "list_series_ids",
    "resolve_series_dir",
    "__version__",
]
