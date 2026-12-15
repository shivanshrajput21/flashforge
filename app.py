import html
import streamlit as st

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
    group_cards_by_topic,
    group_filtered_by_topic,
    pick_input_source,
)
from exporter import (
    export_anki,
    export_csv,
    list_decks,
    load_deck,
    log_metrics,
    sanitize_deck_name,
    save_deck,
)
from generator import generate_cards
from models import Difficulty, Flashcard, RevisionStatus, RunMetrics
from styles import get_custom_css
from utils import extract_text

DEFAULT_PROMPT_VERSION = "v3"


def inject_custom_css() -> None:
    """Inject the Midnight Desk stylesheet once per page render."""
    st.markdown(get_custom_css(), unsafe_allow_html=True)


def init_session_state() -> None:
    """Initialize necessary Streamlit session state keys."""
    if "cards" not in st.session_state:
        st.session_state.cards = []
    if "last_metrics" not in st.session_state:
        st.session_state.last_metrics = None
    if "deck_name" not in st.session_state:
        st.session_state.deck_name = "My Flashcards"
    if "revision_order" not in st.session_state:
        st.session_state.revision_order = []
    if "revision_index" not in st.session_state:
        st.session_state.revision_index = 0
    if "revision_flipped" not in st.session_state:
        st.session_state.revision_flipped = False
    if "revision_known" not in st.session_state:
        st.session_state.revision_known = 0
    if "revision_needs_review" not in st.session_state:
        st.session_state.revision_needs_review = 0
    if "exam_date" not in st.session_state:
        st.session_state.exam_date = None


def reset_card_ui_state() -> None:
    """Clear per-card flip state and reset revision tracking when the deck changes."""
    for key in list(st.session_state.keys()):
        if isinstance(key, str) and key.startswith("flip_"):
            del st.session_state[key]
    st.session_state.revision_order = []
    st.session_state.revision_index = 0
    st.session_state.revision_flipped = False
    st.session_state.revision_known = 0
    st.session_state.revision_needs_review = 0


def start_revision_session(indices: list[int] | None = None) -> None:
    """Start or restart a shuffled revision practice session."""
    order = build_revision_order(len(st.session_state.cards), indices=indices)
    st.session_state.revision_order = order
    st.session_state.revision_index = 0
    st.session_state.revision_flipped = False
    st.session_state.revision_known = 0
    st.session_state.revision_needs_review = 0


def render_sidebar() -> str:
    """Render sidebar controls for prompt version, exam date, deck save/load, and export."""
    st.sidebar.title("FlashForge")

    st.sidebar.subheader("Configuration")
    versions = get_available_prompt_versions()
    default_idx = (
        versions.index(DEFAULT_PROMPT_VERSION)
        if DEFAULT_PROMPT_VERSION in versions
        else 0
    )
    prompt_version = st.sidebar.selectbox(
        "Prompt version",
        options=versions,
        index=default_idx,
        help="Select which prompt template in prompts/ to use for generation.",
    )

    exam_date = st.sidebar.date_input(
        "Exam date",
        key="exam_date",
    )
    countdown = format_exam_countdown(exam_date)
    if countdown:
        st.sidebar.markdown(
            f'<p class="md-exam-note">{html.escape(countdown)}</p>',
            unsafe_allow_html=True,
        )

    st.sidebar.divider()

    st.sidebar.subheader("Deck management")
    deck_name_input = st.sidebar.text_input(
        "Deck name",
        value=st.session_state.deck_name,
    )
    if st.sidebar.button(
        "Save current deck",
        disabled=len(st.session_state.cards) == 0,
        use_container_width=True,
    ):
        try:
            path = save_deck(
                deck_name_input,
                st.session_state.cards,
                prompt_version=prompt_version,
            )
            st.session_state.deck_name = deck_name_input
            st.sidebar.success(f"Saved to {path.name}")
        except Exception as e:
            st.sidebar.error(f"Error saving deck: {e}")

    saved_decks = list_decks()
    if saved_decks:
        selected_deck = st.sidebar.selectbox(
            "Load saved deck",
            options=["-- Select --"] + saved_decks,
        )
        if (
            st.sidebar.button("Load deck", use_container_width=True)
            and selected_deck != "-- Select --"
        ):
            try:
                loaded = load_deck(selected_deck)
                st.session_state.cards = loaded.cards
                st.session_state.deck_name = loaded.name
                st.session_state.last_metrics = None
                reset_card_ui_state()
                st.sidebar.success(f"Loaded '{loaded.name}' ({len(loaded.cards)} cards)")
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"Error loading deck: {e}")

    st.sidebar.divider()

    st.sidebar.subheader("Export")
    if st.session_state.cards:
        safe_name = sanitize_deck_name(st.session_state.deck_name)
        csv_data = export_csv(st.session_state.cards)
        anki_data = export_anki(st.session_state.cards)

        st.sidebar.download_button(
            label="Download CSV",
            data=csv_data,
            file_name=f"{safe_name}.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.sidebar.download_button(
            label="Download for Anki (.txt)",
            data=anki_data,
            file_name=f"{safe_name}_anki.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.sidebar.info("Generate or add cards to enable export.")

    return prompt_version


def render_input_panel(prompt_version: str) -> None:
    """Render study notes input tabs and handle flashcard generation."""
    st.subheader("1. Input study notes")

    tab_text, tab_txt, tab_pdf = st.tabs(["Pasted text", ".txt upload", ".pdf upload"])

    with tab_text:
        pasted = st.text_area(
            "Paste your notes or lecture summary:",
            height=170,
            placeholder="Type or paste study text...",
        )

    with tab_txt:
        uploaded_txt = st.file_uploader("Upload a text file", type=["txt"])

    with tab_pdf:
        uploaded_pdf = st.file_uploader("Upload a PDF document", type=["pdf"])

    generate_clicked = st.button("Generate flashcards", type="primary")

    if generate_clicked:
        source_text, source_filename = pick_input_source(pasted, uploaded_txt, uploaded_pdf)
        if source_text is None:
            st.warning("Please paste text or upload a .txt / .pdf file before generating.")
            return

        with st.spinner("Extracting text, chunking, and calling Gemini..."):
            try:
                raw_text = extract_text(source_text, filename=source_filename)
                if not raw_text.strip():
                    st.warning("The input document appears to be empty.")
                    return

                cards, metrics = generate_cards(raw_text, prompt_version=prompt_version)
                st.session_state.cards = cards
                st.session_state.last_metrics = metrics
                reset_card_ui_state()
                log_metrics(metrics)

                if metrics.api_failures > 0:
                    st.warning(
                        f"{metrics.api_failures} chunk(s) could not be processed due to Gemini API errors."
                    )

                st.success(f"Generated {len(cards)} flashcards.")
                st.rerun()
            except Exception as e:
                st.error(format_generation_error(e))


def render_add_card_popover() -> None:
    """Render a popover form allowing users to manually add a validated Flashcard."""
    with st.popover("Add new card"):
        with st.form("add_card_form", clear_on_submit=True):
            new_q = st.text_area("Question", placeholder="What is...")
            new_a = st.text_area("Answer (max 40 words)", placeholder="Concise answer...")
            new_t = st.text_input("Topic", value="General")
            new_d = st.selectbox("Difficulty", options=["easy", "medium", "hard"])
            submitted = st.form_submit_button("Add card", type="primary")

            if submitted:
                try:
                    card = Flashcard(
                        question=new_q,
                        answer=new_a,
                        topic=new_t,
                        difficulty=Difficulty(new_d),
                    )
                    st.session_state.cards.append(card)
                    st.session_state.revision_order = []
                    st.success("Card added.")
                    st.rerun()
                except Exception as err:
                    st.error(f"Invalid card: {err}")


def render_metrics_summary() -> None:
    """Display metrics for the most recent generation run in a compact summary row."""
    m: RunMetrics | None = st.session_state.last_metrics
    if not m:
        return

    st.subheader("Run summary")
    st.markdown(build_metrics_html(m), unsafe_allow_html=True)


def render_filters(cards: list[Flashcard]) -> list[tuple[int, Flashcard]]:
    """Render topic and difficulty filters and return matching (index, card) pairs."""
    all_topics = get_unique_topics(cards)
    col_t, col_d = st.columns([2, 1])

    with col_t:
        selected_topics = st.multiselect(
            "Filter by topic",
            options=all_topics,
            default=[],
            placeholder="All topics",
        )
    with col_d:
        selected_diffs = st.multiselect(
            "Filter by difficulty",
            options=["easy", "medium", "hard"],
            default=[],
            placeholder="All difficulties",
        )

    return filter_cards_with_indices(
        cards,
        topics=selected_topics or None,
        difficulties=selected_diffs or None,
    )


def render_review_mode(filtered_cards: list[tuple[int, Flashcard]]) -> None:
    """Render filtered cards grouped by topic with flip, inline edit, and delete."""
    total_cards = len(st.session_state.cards)
    st.caption(f"Showing {len(filtered_cards)} of {total_cards} cards")

    if not filtered_cards:
        st.info("No cards match the selected filters. Clear filters to see all cards.")
        return

    grouped = group_filtered_by_topic(filtered_cards)
    index_to_delete: int | None = None

    for topic, topic_cards in grouped.items():
        with st.expander(f"{topic} ({len(topic_cards)})", expanded=True):
            for orig_idx, card in topic_cards:
                flip_key = f"flip_{orig_idx}"
                if flip_key not in st.session_state:
                    st.session_state[flip_key] = False

                col_card, col_actions = st.columns([5, 1])

                with col_card:
                    st.markdown(
                        build_flashcard_html(
                            card,
                            flipped=st.session_state[flip_key],
                            card_number=orig_idx + 1,
                        ),
                        unsafe_allow_html=True,
                    )

                with col_actions:
                    flip_label = "Hide answer" if st.session_state[flip_key] else "Reveal answer"
                    if st.button(flip_label, key=f"flip_btn_{orig_idx}", use_container_width=True):
                        st.session_state[flip_key] = not st.session_state[flip_key]
                        st.rerun()

                    with st.popover("Edit", use_container_width=True):
                        new_q = st.text_area("Question", value=card.question, key=f"eq_{orig_idx}")
                        new_a = st.text_area("Answer", value=card.answer, key=f"ea_{orig_idx}")
                        new_t = st.text_input("Topic", value=card.topic, key=f"et_{orig_idx}")
                        diff_options = ["easy", "medium", "hard"]
                        new_d = st.selectbox(
                            "Difficulty",
                            options=diff_options,
                            index=diff_options.index(card.difficulty.value),
                            key=f"ed_{orig_idx}",
                        )

                        if st.button("Save changes", key=f"save_edit_{orig_idx}", type="primary"):
                            try:
                                updated_card = Flashcard(
                                    question=new_q,
                                    answer=new_a,
                                    topic=new_t,
                                    difficulty=Difficulty(new_d),
                                    status=card.status,
                                )
                                st.session_state.cards[orig_idx] = updated_card
                                st.success("Updated.")
                                st.rerun()
                            except Exception as err:
                                st.error(f"Invalid card: {err}")

                    with st.container():
                        st.markdown('<span class="md-btn-delete"></span>', unsafe_allow_html=True)
                        if st.button("Delete", key=f"del_{orig_idx}", use_container_width=True):
                            index_to_delete = orig_idx

    if index_to_delete is not None:
        del st.session_state.cards[index_to_delete]
        reset_card_ui_state()
        st.rerun()


def render_revision_mode(filtered_cards: list[tuple[int, Flashcard]]) -> None:
    """Render centered revision mode with thin amber progress bar and calm summary."""
    cards: list[Flashcard] = st.session_state.cards
    if not cards:
        st.info("No flashcards available to study.")
        return

    filtered_indices = [idx for idx, _ in filtered_cards]
    if not filtered_indices:
        st.info("No cards match the current topic/difficulty filters.")
        return

    order = st.session_state.revision_order
    if not order or max(order) >= len(cards):
        start_revision_session(filtered_indices)
        st.rerun()

    curr_idx = st.session_state.revision_index
    total = len(order)
    remaining = max(0, total - curr_idx)
    deck_stats = compute_revision_stats(cards)
    session_known = st.session_state.revision_known
    session_review = st.session_state.revision_needs_review
    accuracy = compute_session_accuracy(session_known, session_review)

    col_hdr, col_sync = st.columns([3, 1])
    with col_hdr:
        st.subheader("Revision practice")
    with col_sync:
        if st.button("Shuffle cards", use_container_width=True):
            start_revision_session(filtered_indices)
            st.rerun()

    progress_val = min(1.0, curr_idx / total) if total > 0 else 1.0
    st.progress(progress_val)

    if curr_idx >= total:
        st.markdown(
            f'<div class="md-complete-box">'
            f'  <h3>Session complete</h3>'
            f'  <p>Known: {session_known} &nbsp;|&nbsp; Needs review: {session_review} '
            f'     &nbsp;|&nbsp; Accuracy: {accuracy:.0%} '
            f'     &nbsp;|&nbsp; Deck needs review: {deck_stats["needs_review"]}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        _, btn_col, _ = st.columns([1, 4, 1])
        with btn_col:
            col_restart_all, col_restart_needs = st.columns(2)
            with col_restart_all:
                if st.button("Restart cards", use_container_width=True):
                    start_revision_session(filtered_indices)
                    st.rerun()
            with col_restart_needs:
                needs_indices = filter_needs_review_indices(cards)
                if st.button(
                    f"Revise 'Needs review' only ({len(needs_indices)})",
                    disabled=len(needs_indices) == 0,
                    type="primary",
                    use_container_width=True,
                ):
                    start_revision_session(needs_indices)
                    st.rerun()
        return

    card = cards[order[curr_idx]]
    card_html = build_flashcard_html(card, flipped=st.session_state.revision_flipped)

    _, stage_col, _ = st.columns([1, 4, 1])
    with stage_col:
        st.markdown(
            f'<p class="md-remaining">{remaining} left</p>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="md-revision-stage">{card_html}</div>', unsafe_allow_html=True)

        flip_btn_label = (
            "Flip back to question"
            if st.session_state.revision_flipped
            else "Flip to reveal answer"
        )
        if st.button(flip_btn_label, use_container_width=True):
            st.session_state.revision_flipped = not st.session_state.revision_flipped
            st.rerun()

        col_known, col_needs = st.columns(2)
        with col_known:
            with st.container():
                st.markdown('<span class="md-btn-known"></span>', unsafe_allow_html=True)
                if st.button("Known", use_container_width=True):
                    card.status = RevisionStatus.known
                    st.session_state.revision_known += 1
                    st.session_state.revision_index += 1
                    st.session_state.revision_flipped = False
                    st.rerun()

        with col_needs:
            with st.container():
                st.markdown('<span class="md-btn-review"></span>', unsafe_allow_html=True)
                if st.button("Needs review", use_container_width=True):
                    card.status = RevisionStatus.needs_review
                    st.session_state.revision_needs_review += 1
                    st.session_state.revision_index += 1
                    st.session_state.revision_flipped = False
                    st.rerun()


def main() -> None:
    st.set_page_config(page_title="FlashForge", layout="wide")
    inject_custom_css()
    init_session_state()

    prompt_version = render_sidebar()

    st.markdown(
        """
        <div class="md-header">
            <h1>FlashForge</h1>
            <p>Turn your notes into flashcards. Fast.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_input_panel(prompt_version)

    if st.session_state.last_metrics:
        render_metrics_summary()

    st.divider()

    col_title, col_add = st.columns([4, 1])
    with col_title:
        st.subheader(f"2. Study deck ({len(st.session_state.cards)} cards)")
    with col_add:
        render_add_card_popover()

    if not st.session_state.cards:
        st.info(
            "No flashcards yet. Generate cards from your notes above, load a saved deck from the sidebar, "
            "or select Add new card to create one manually."
        )
        return

    filtered_cards = render_filters(st.session_state.cards)

    mode = st.radio(
        "Study view",
        options=["Review & Edit", "Revision Practice"],
        horizontal=True,
    )
    if mode == "Review & Edit":
        render_review_mode(filtered_cards)
    else:
        render_revision_mode(filtered_cards)


if __name__ == "__main__":
    main()
