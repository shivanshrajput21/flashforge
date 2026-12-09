from types import SimpleNamespace

from app_helpers import (
    build_revision_order,
    compute_revision_stats,
    filter_needs_review_indices,
    format_generation_error,
    get_available_prompt_versions,
    group_by_topic,
    pick_input_source,
)
from models import Difficulty, Flashcard, RevisionStatus


def _card(
    q: str,
    topic: str = "Math",
    difficulty: Difficulty = Difficulty.easy,
    status: RevisionStatus = RevisionStatus.unreviewed,
) -> Flashcard:
    return Flashcard(
        question=q,
        answer="Sample answer.",
        topic=topic,
        difficulty=difficulty,
        status=status,
    )


def test_group_by_topic_preserves_indices():
    cards = [
        _card("Q1", topic="Math", difficulty=Difficulty.easy),
        _card("Q2", topic="History", difficulty=Difficulty.medium),
        _card("Q3", topic="Math", difficulty=Difficulty.hard),
    ]

    grouped = group_by_topic(cards)
    assert list(grouped.keys()) == ["Math", "History"]

    assert [(idx, c.question) for idx, c in grouped["Math"]] == [(0, "Q1"), (2, "Q3")]
    assert [(idx, c.question) for idx, c in grouped["History"]] == [(1, "Q2")]


def test_get_available_prompt_versions_detects_prompts(tmp_path):
    test_prompts_dir = tmp_path / "prompts"
    test_prompts_dir.mkdir()
    (test_prompts_dir / "v1.txt").write_text("prompt 1", encoding="utf-8")
    (test_prompts_dir / "v2.txt").write_text("prompt 2", encoding="utf-8")
    (test_prompts_dir / "CHANGELOG.md").write_text("notes", encoding="utf-8")

    versions = get_available_prompt_versions(test_prompts_dir)
    assert versions == ["v1", "v2"]


def test_filter_needs_review_indices_and_stats():
    cards = [
        _card("Q1", status=RevisionStatus.known),
        _card("Q2", status=RevisionStatus.needs_review),
        _card("Q3", status=RevisionStatus.unreviewed),
        _card("Q4", status=RevisionStatus.needs_review),
    ]
    assert filter_needs_review_indices(cards) == [1, 3]
    assert compute_revision_stats(cards) == {
        "total": 4,
        "known": 1,
        "needs_review": 2,
        "unreviewed": 1,
    }


def test_build_revision_order_filters_invalid_and_shuffles():
    order = build_revision_order(num_cards=4, indices=[0, 2, 99, -1], seed=42)
    assert sorted(order) == [0, 2]
    assert build_revision_order(num_cards=0) == []


def test_pick_input_source():
    assert pick_input_source("   ", None, None) == (None, None)
    assert pick_input_source("Study text", None, None) == ("Study text", None)

    fake_txt = SimpleNamespace(name="lecture.txt")
    assert pick_input_source("ignored", fake_txt, None) == (fake_txt, "lecture.txt")

    fake_pdf = SimpleNamespace(name="chapter.pdf")
    assert pick_input_source("", None, fake_pdf) == (fake_pdf, "chapter.pdf")


def test_format_generation_error_redacts_keys_and_handles_rate_limits():
    msg_429 = format_generation_error(RuntimeError("Gemini API Error (429): quota exceeded"))
    assert "Rate limit" in msg_429

    msg_503 = format_generation_error(RuntimeError("Gemini API Error (503): High demand"))
    assert "busy" in msg_503.lower()

    msg_secret = format_generation_error(RuntimeError("Failed with AIzaSyDummySecretKey12345"))
    assert "AIzaSyDummySecretKey12345" not in msg_secret
    assert "[REDACTED]" in msg_secret
