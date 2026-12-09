from collections import defaultdict
from pathlib import Path
import random
import re

from models import Flashcard, RevisionStatus


def get_available_prompt_versions(prompts_dir: Path | str = Path("prompts")) -> list[str]:
    """Return sorted prompt version names found in the prompts directory."""
    directory = Path(prompts_dir)
    if not directory.is_dir():
        return ["v1"]
    versions = sorted(p.stem for p in directory.glob("v*.txt") if p.is_file())
    return versions if versions else ["v1"]


def group_by_topic(cards: list[Flashcard]) -> dict[str, list[tuple[int, Flashcard]]]:
    """Group flashcards by topic while preserving each card's original list index."""
    grouped: dict[str, list[tuple[int, Flashcard]]] = defaultdict(list)
    for idx, card in enumerate(cards):
        grouped[card.topic].append((idx, card))
    return dict(grouped)


# Alias kept for backward compatibility with earlier imports.
group_cards_by_topic = group_by_topic


def filter_needs_review_indices(cards: list[Flashcard]) -> list[int]:
    """Return indices of cards marked as needs_review."""
    return [i for i, card in enumerate(cards) if card.status == RevisionStatus.needs_review]


def build_revision_order(
    num_cards: int,
    indices: list[int] | None = None,
    seed: int | None = None,
) -> list[int]:
    """Return a shuffled list of valid card indices for revision mode."""
    if num_cards <= 0:
        return []
    if indices is None:
        order = list(range(num_cards))
    else:
        order = [i for i in indices if 0 <= i < num_cards]

    rng = random.Random(seed) if seed is not None else random
    rng.shuffle(order)
    return order


def compute_revision_stats(cards: list[Flashcard]) -> dict[str, int]:
    """Count cards by revision status across the deck."""
    known = sum(1 for c in cards if c.status == RevisionStatus.known)
    needs_review = sum(1 for c in cards if c.status == RevisionStatus.needs_review)
    unreviewed = len(cards) - known - needs_review
    return {
        "total": len(cards),
        "known": known,
        "needs_review": needs_review,
        "unreviewed": unreviewed,
    }


def pick_input_source(
    pasted_text: str,
    txt_file: object | None,
    pdf_file: object | None,
) -> tuple[object | None, str | None]:
    """Select the active study-note input source and optional filename.

    Returns (source, filename), or (None, None) when all inputs are empty.
    """
    if txt_file is not None:
        return txt_file, getattr(txt_file, "name", "notes.txt")
    if pdf_file is not None:
        return pdf_file, getattr(pdf_file, "name", "notes.pdf")
    if pasted_text and pasted_text.strip():
        return pasted_text, None
    return None, None


def format_generation_error(error: Exception) -> str:
    """Turn generation exceptions into clear, safe user-facing error messages."""
    raw = str(error)
    # Redact anything that looks like a Google API key just in case.
    safe_msg = re.sub(r"AIza[0-9A-Za-z\-_]{10,}", "[REDACTED]", raw)
    lower = safe_msg.lower()

    if "429" in lower or "rate limit" in lower or "quota" in lower:
        return (
            "Rate limit reached on the Gemini API. Please wait a minute and try again, "
            "or test with shorter notes."
        )
    if "503" in lower or "high demand" in lower or "unavailable" in lower:
        return (
            "Gemini API is temporarily busy due to high demand (503). "
            "Please wait a few seconds and try again."
        )
    if "gemini_api_key" in lower:
        return (
            "Gemini API key is not configured. Please add GEMINI_API_KEY in your .env file "
            "(or Streamlit secrets when deployed)."
        )
    return f"Generation failed: {safe_msg}"
