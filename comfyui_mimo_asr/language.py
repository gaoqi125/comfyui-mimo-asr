"""Language option handling for the ComfyUI node."""

from __future__ import annotations

LANGUAGE_TAGS = {
    "Auto": "",
    "Chinese": "<chinese>",
    "English": "<english>",
}


def resolve_language_tag(language: str) -> str:
    """Return the upstream MiMo language tag for a node language option."""
    try:
        return LANGUAGE_TAGS[language]
    except KeyError as exc:
        valid = ", ".join(LANGUAGE_TAGS)
        raise ValueError(f"Unsupported language '{language}'. Expected one of: {valid}") from exc


def clean_transcript(text: str) -> str:
    """Remove language control tags that may be echoed by the upstream model."""
    cleaned = text
    for tag in ("<chinese>", "<english>"):
        cleaned = cleaned.replace(tag, "")
    return cleaned.strip()
