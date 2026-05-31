"""Path resolution for local MiMo model assets."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODEL_PATH = "models/MiMo-V2.5-ASR"
DEFAULT_TOKENIZER_PATH = "models/MiMo-Audio-Tokenizer"


@dataclass(frozen=True)
class MimoPaths:
    source_root: str
    model_path: str
    tokenizer_path: str


def _clean_path(value: str | None) -> str:
    return (value or "").strip()


def resolve_paths(source_root: str, model_path: str, tokenizer_path: str) -> MimoPaths:
    """Resolve node text fields and environment fallbacks without touching the filesystem."""
    resolved_source_root = _clean_path(source_root) or _clean_path(os.getenv("MIMO_ASR_SOURCE_ROOT"))
    resolved_model_path = (
        _clean_path(model_path) or _clean_path(os.getenv("MIMO_ASR_MODEL_PATH")) or DEFAULT_MODEL_PATH
    )
    resolved_tokenizer_path = (
        _clean_path(tokenizer_path)
        or _clean_path(os.getenv("MIMO_AUDIO_TOKENIZER_PATH"))
        or DEFAULT_TOKENIZER_PATH
    )
    return MimoPaths(resolved_source_root, resolved_model_path, resolved_tokenizer_path)


def require_existing_paths(paths: MimoPaths) -> None:
    """Raise a useful setup error before importing the heavy upstream model."""
    missing = []
    if paths.source_root and not Path(paths.source_root).exists():
        missing.append(f"source_root={paths.source_root}")
    if not Path(paths.model_path).exists():
        missing.append(f"model_path={paths.model_path}")
    if not Path(paths.tokenizer_path).exists():
        missing.append(f"tokenizer_path={paths.tokenizer_path}")
    if missing:
        joined = ", ".join(missing)
        raise FileNotFoundError(
            "MiMo ASR assets were not found: "
            f"{joined}. Download the official model and tokenizer, or set the node paths."
        )
