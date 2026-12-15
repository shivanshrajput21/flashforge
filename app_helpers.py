from collections import defaultdict
from datetime import date
import html
from pathlib import Path
import random
import re

from models import Flashcard, RevisionStatus, RunMetrics


def get_available_prompt_versions(prompts_dir: Path | str = Path("prompts")) -> list[str]:
    """Return sorted prompt version names found in the prompts directory."""
    directory = Path(prompts_dir)
    if not directory.is_dir():
        return ["v1"]
    versions = sorted(p.stem for p in directory.glob("v*.txt") if p.is_file())
    return versions if versions else ["v1"]


def get_unique_topics(cards: list[Flashcard]) -> list[str]:
    """Return unique card topics preserving first-seen order."""
    return list(dict.fromkeys(card.topic for card in cards))


def filter_cards_with_indices(
    cards: list[Flashcard],
    topics: list[str] | None = None,
    difficulties: list[str] | None = None,
) -> list[tuple[int, Flashcard]]:
    """Return (original_index, card) pairs matching optional topic and difficulty filters."""
    topic_set = set(topics) if topics else None
    diff_set = set(difficulties) if difficulties else None

    matched: list[tuple[int, Flashcard]] = []
    for idx, card in enumerate(cards):
        if topic_set is not None and card.topic not in topic_set:
            continue
        if diff_set is not None and card.difficulty.value not in diff_set:
            continue
        matched.append((idx, card))
    return matched


def group_filtered_by_topic(
    indexed_cards: list[tuple[int, Flashcard]],
) -> dict[str, list[tuple[int, Flashcard]]]:
    """Group pre-indexed (orig_idx, card) pairs by topic."""
    grouped: dict[str, list[tuple[int, Flashcard]]] = defaultdict(list)
    for idx, card in indexed_cards:
        grouped[card.topic].append((idx, card))
    return dict(grouped)


def group_by_topic(cards: list[Flashcard]) -> dict[str, list[tuple[int, Flashcard]]]:
    """Group flashcards by topic while preserving each card's original list index."""
    return group_filtered_by_topic(list(enumerate(cards)))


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


def compute_session_accuracy(known_count: int, needs_review_count: int) -> float:
    """Return accuracy ratio (0.0 to 1.0) over reviewed cards."""
    reviewed = known_count + needs_review_count
    if reviewed <= 0:
        return 0.0
    return known_count / reviewed


def format_exam_countdown(exam_date: date | None, today: date | None = None) -> str:
    """Return a calm countdown label for an optional exam date."""
    if exam_date is None:
        return ""
    ref = today or date.today()
    days = (exam_date - ref).days
    if days < 0:
        ago = abs(days)
        unit = "day" if ago == 1 else "days"
        return f"Exam was {ago} {unit} ago"
    if days == 0:
        return "Exam today"
    if days == 1:
        return "Exam tomorrow"
    return f"Exam in {days} days"


def build_metrics_html(metrics: RunMetrics) -> str:
    """Build escaped HTML for a single-row compact run summary separated by dividers."""
    items = [
        ("Chunks", metrics.chunks),
        ("First-try failures", metrics.first_try_failures),
        ("Retries", metrics.retries),
        ("Cards kept", metrics.cards_kept),
        ("Cards dropped", metrics.cards_dropped),
    ]
    cells = [
        f'<div class="md-summary-item">'
        f'  <div class="md-summary-label">{html.escape(label)}</div>'
        f'  <div class="md-summary-value">{value}</div>'
        f'</div>'
        for label, value in items
    ]
    return '<div class="md-summary-row">' + "".join(cells) + "</div>"


def build_flashcard_html(
    card: Flashcard,
    flipped: bool,
    card_number: int | None = None,
) -> str:
    """Build escaped HTML markup for a Midnight Desk index-card flashcard."""
    q_html = html.escape(card.question).replace("\n", "<br>")
    a_html = html.escape(card.answer).replace("\n", "<br>")
    topic_html = html.escape(card.topic)
    diff = card.difficulty.value

    status_badge = ""
    if card.status == RevisionStatus.known:
        status_badge = '<span class="md-status-known">Known</span>'
    elif card.status == RevisionStatus.needs_review:
        status_badge = '<span class="md-status-review">Needs review</span>'

    num_html = f'<span class="md-card-num">Card {card_number}</span>' if card_number else "<span></span>"

    answer_block = ""
    if flipped:
        answer_block = (
            f'<hr class="md-card-divider" />'
            f'<div class="md-label">Answer</div>'
            f'<div class="md-answer">{a_html}</div>'
        )

    return (
        f'<div class="md-card">'
        f'  <div class="md-card-top">'
        f'    {num_html}'
        f'    <div class="md-card-meta">'
        f'      <span class="md-topic-pill">{topic_html}</span>'
        f'      <span class="md-diff md-diff-{diff}">{diff}</span>'
        f'      {status_badge}'
        f'    </div>'
        f'  </div>'
        f'  <div class="md-label">Question</div>'
        f'  <div class="md-question">{q_html}</div>'
        f'  {answer_block}'
        f'</div>'
    )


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
