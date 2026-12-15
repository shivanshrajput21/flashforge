from datetime import date
from types import SimpleNamespace

from app_helpers import (
    build_flashcard_html,
    build_metrics_html,
    build_revision_order,
    compute_revision_stats,
    compute_session_accuracy,
    filter_cards_with_indices,
    filter_needs_review_indices,
    format_exam_countdown,
    format_generation_error,
    get_available_prompt_versions,
    get_unique_topics,
    group_by_topic,
    group_filtered_by_topic,
    pick_input_source,
)
from models import Difficulty, Flashcard, RevisionStatus, RunMetrics


def _card(
    q: str,
    a: str = "Sample answer.",
    topic: str = "Math",
    difficulty: Difficulty = Difficulty.easy,
    status: RevisionStatus = RevisionStatus.unreviewed,
) -> Flashcard:
    return Flashcard(
        question=q,
        answer=a,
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


def test_get_unique_topics_and_filtering():
    cards = [
        _card("Q1", topic="OS", difficulty=Difficulty.easy),
        _card("Q2", topic="Networks", difficulty=Difficulty.medium),
        _card("Q3", topic="OS", difficulty=Difficulty.hard),
    ]

    assert get_unique_topics(cards) == ["OS", "Networks"]

    os_only = filter_cards_with_indices(cards, topics=["OS"])
    assert [(idx, c.question) for idx, c in os_only] == [(0, "Q1"), (2, "Q3")]

    hard_os = filter_cards_with_indices(cards, topics=["OS"], difficulties=["hard"])
    assert [(idx, c.question) for idx, c in hard_os] == [(2, "Q3")]

    grouped_filtered = group_filtered_by_topic(os_only)
    assert list(grouped_filtered.keys()) == ["OS"]
    assert len(grouped_filtered["OS"]) == 2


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


def test_compute_session_accuracy():
    assert compute_session_accuracy(0, 0) == 0.0
    assert compute_session_accuracy(3, 1) == 0.75
    assert compute_session_accuracy(4, 0) == 1.0


def test_format_exam_countdown():
    today = date(2026, 12, 10)
    assert format_exam_countdown(None, today=today) == ""
    assert format_exam_countdown(date(2026, 12, 9), today=today) == "Exam was 1 day ago"
    assert format_exam_countdown(date(2026, 12, 7), today=today) == "Exam was 3 days ago"
    assert format_exam_countdown(date(2026, 12, 10), today=today) == "Exam today"
    assert format_exam_countdown(date(2026, 12, 11), today=today) == "Exam tomorrow"
    assert format_exam_countdown(date(2026, 12, 12), today=today) == "Exam in 2 days"


def test_build_metrics_html_renders_summary_row():
    metrics = RunMetrics(
        prompt_version="v3",
        chunks=3,
        first_try_failures=1,
        retries=1,
        failed_parses=1,
        api_failures=0,
        cards_kept=12,
        cards_dropped=2,
    )
    html_out = build_metrics_html(metrics)
    assert "md-summary-row" in html_out
    assert "Chunks" in html_out
    assert ">3<" in html_out
    assert ">12<" in html_out


def test_build_flashcard_html_escapes_markup_and_toggles_faces():
    card = _card(
        q="What does <script>alert(1)</script> mean?",
        a="An escaped tag.",
        topic="Security <101>",
        difficulty=Difficulty.hard,
        status=RevisionStatus.needs_review,
    )
    front_html = build_flashcard_html(card, flipped=False, card_number=1)
    assert "&lt;script&gt;" in front_html
    assert "<script>" not in front_html
    assert "Security &lt;101&gt;" in front_html
    assert "md-topic-pill" in front_html
    assert "md-diff-hard" in front_html
    assert "md-status-review" in front_html
    assert "An escaped tag." not in front_html

    back_html = build_flashcard_html(card, flipped=True, card_number=1)
    assert "An escaped tag." in back_html
    assert "md-card-divider" in back_html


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
