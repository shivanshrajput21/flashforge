import streamlit as st

from app_helpers import (
    build_revision_order,
    compute_revision_stats,
    filter_needs_review_indices,
    format_generation_error,
    get_available_prompt_versions,
    group_by_topic,
    group_cards_by_topic,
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
from utils import extract_text

DEFAULT_PROMPT_VERSION = "v2"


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


def reset_card_ui_state() -> None:
    """Clear per-card flip state and reset revision tracking when the deck changes."""
    for key in list(st.session_state.keys()):
        if isinstance(key, str) and key.startswith("flip_"):
            del st.session_state[key]
    st.session_state.revision_order = []
    st.session_state.revision_index = 0
    st.session_state.revision_flipped = False


def start_revision_session(indices: list[int] | None = None) -> None:
    """Start or restart a shuffled revision practice session."""
    order = build_revision_order(len(st.session_state.cards), indices=indices)
    st.session_state.revision_order = order
    st.session_state.revision_index = 0
    st.session_state.revision_flipped = False


def render_sidebar() -> str:
    """Render sidebar controls for prompt version, deck save/load, and export."""
    st.sidebar.title("⚡ FlashForge")

    st.sidebar.subheader("Configuration")
    versions = get_available_prompt_versions()
    default_idx = (
        versions.index(DEFAULT_PROMPT_VERSION)
        if DEFAULT_PROMPT_VERSION in versions
        else 0
    )
    prompt_version = st.sidebar.selectbox(
        "Prompt Version",
        options=versions,
        index=default_idx,
        help="Select which prompt template in prompts/ to use for generation.",
    )

    st.sidebar.divider()

    st.sidebar.subheader("Deck Management")
    deck_name_input = st.sidebar.text_input(
        "Deck Name",
        value=st.session_state.deck_name,
    )
    if st.sidebar.button("💾 Save Current Deck", disabled=len(st.session_state.cards) == 0):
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
            "Load Saved Deck",
            options=["-- Select --"] + saved_decks,
        )
        if st.sidebar.button("📂 Load Deck") and selected_deck != "-- Select --":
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
            label="📥 Download CSV",
            data=csv_data,
            file_name=f"{safe_name}.csv",
            mime="text/csv",
        )
        st.sidebar.download_button(
            label="📥 Download for Anki (.txt)",
            data=anki_data,
            file_name=f"{safe_name}_anki.txt",
            mime="text/plain",
        )
    else:
        st.sidebar.info("Generate or load cards to enable export.")

    return prompt_version


def render_input_panel(prompt_version: str) -> None:
    """Render study notes input tabs and handle flashcard generation."""
    st.header("1. Input Study Notes")

    tab_text, tab_txt, tab_pdf = st.tabs(["📝 Pasted Text", "📄 .txt Upload", "📕 .pdf Upload"])

    with tab_text:
        pasted = st.text_area(
            "Paste your notes or lecture summary here:",
            height=180,
            placeholder="Type or paste study text...",
        )

    with tab_txt:
        uploaded_txt = st.file_uploader("Upload a text file", type=["txt"])

    with tab_pdf:
        uploaded_pdf = st.file_uploader("Upload a PDF document", type=["pdf"])

    generate_clicked = st.button("✨ Generate Flashcards", type="primary")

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

                st.success(f"Generated {len(cards)} flashcards!")
                st.rerun()
            except Exception as e:
                st.error(format_generation_error(e))


def render_metrics_summary() -> None:
    """Display metrics for the most recent generation run."""
    m: RunMetrics | None = st.session_state.last_metrics
    if not m:
        return

    st.subheader("Run Summary")
    cols = st.columns(5)
    cols[0].metric("Chunks", m.chunks)
    cols[1].metric("First-try Failures", m.first_try_failures)
    cols[2].metric("Retries", m.retries)
    cols[3].metric("Cards Kept", m.cards_kept)
    cols[4].metric("Cards Dropped", m.cards_dropped)


def render_review_mode() -> None:
    """Render cards grouped by topic with click-to-flip, inline editing, and delete."""
    cards: list[Flashcard] = st.session_state.cards
    if not cards:
        st.info("No flashcards available. Paste notes above or load a saved deck.")
        return

    st.header(f"Cards ({len(cards)})")
    grouped = group_by_topic(cards)
    index_to_delete: int | None = None

    for topic, topic_cards in grouped.items():
        with st.expander(f"📚 {topic} ({len(topic_cards)} cards)", expanded=True):
            for orig_idx, card in topic_cards:
                st.markdown(f"**Card #{orig_idx + 1}** — *Difficulty: `{card.difficulty.value}`*")
                col_card, col_actions = st.columns([4, 1])

                with col_card:
                    flip_key = f"flip_{orig_idx}"
                    if flip_key not in st.session_state:
                        st.session_state[flip_key] = False

                    st.info(f"**Q:** {card.question}")
                    if st.session_state[flip_key]:
                        st.success(f"**A:** {card.answer}")
                        if st.button("Hide Answer", key=f"hide_{orig_idx}"):
                            st.session_state[flip_key] = False
                            st.rerun()
                    else:
                        if st.button("Show Answer", key=f"show_{orig_idx}"):
                            st.session_state[flip_key] = True
                            st.rerun()

                with col_actions:
                    with st.popover("✏️ Edit"):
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

                        if st.button("Save Changes", key=f"save_edit_{orig_idx}"):
                            try:
                                updated_card = Flashcard(
                                    question=new_q,
                                    answer=new_a,
                                    topic=new_t,
                                    difficulty=Difficulty(new_d),
                                    status=card.status,
                                )
                                st.session_state.cards[orig_idx] = updated_card
                                st.success("Updated!")
                                st.rerun()
                            except Exception as err:
                                st.error(f"Invalid card: {err}")

                    if st.button("🗑️ Delete", key=f"del_{orig_idx}"):
                        index_to_delete = orig_idx

                st.divider()

    if index_to_delete is not None:
        del st.session_state.cards[index_to_delete]
        reset_card_ui_state()
        st.rerun()


def render_revision_mode() -> None:
    """Render shuffled one-card-at-a-time revision mode with progress and end summary."""
    cards: list[Flashcard] = st.session_state.cards
    if not cards:
        st.info("No flashcards available to study.")
        return

    order = st.session_state.revision_order
    if not order or max(order) >= len(cards):
        start_revision_session()
        st.rerun()

    curr_idx = st.session_state.revision_index
    total = len(order)
    stats = compute_revision_stats(cards)

    st.header("🎯 Revision Mode")
    progress_val = min(1.0, curr_idx / total) if total > 0 else 1.0
    st.progress(progress_val)

    if curr_idx >= total:
        st.caption(
            f"Completed {total} of {total} | "
            f"Known: {stats['known']} | Needs Review: {stats['needs_review']}"
        )
        st.success("🎉 You have completed this revision session!")
        st.write(f"- **Total Cards in Deck:** {stats['total']}")
        st.write(f"- **Known:** {stats['known']}")
        st.write(f"- **Needs Review:** {stats['needs_review']}")
        if stats["unreviewed"] > 0:
            st.write(f"- **Unreviewed:** {stats['unreviewed']}")

        col_restart_all, col_restart_needs = st.columns(2)
        with col_restart_all:
            if st.button("🔄 Restart All Cards"):
                start_revision_session()
                st.rerun()
        with col_restart_needs:
            needs_indices = filter_needs_review_indices(cards)
            if st.button(
                f"⚠️ Revise 'Needs Review' Cards Only ({len(needs_indices)})",
                disabled=len(needs_indices) == 0,
            ):
                start_revision_session(needs_indices)
                st.rerun()
        return

    st.caption(
        f"Card {curr_idx + 1} of {total} | "
        f"Known: {stats['known']} | Needs Review: {stats['needs_review']}"
    )

    card = cards[order[curr_idx]]
    st.markdown(f"### Topic: *{card.topic}* (`{card.difficulty.value}`)")

    with st.container(border=True):
        st.markdown(f"## {card.question}")
        if st.session_state.revision_flipped:
            st.markdown("---")
            st.markdown(f"#### {card.answer}")
        else:
            if st.button("🔄 Flip to Reveal Answer", type="secondary"):
                st.session_state.revision_flipped = True
                st.rerun()

    col_known, col_needs = st.columns(2)
    with col_known:
        if st.button("✅ Known", type="primary", use_container_width=True):
            card.status = RevisionStatus.known
            st.session_state.revision_index += 1
            st.session_state.revision_flipped = False
            st.rerun()

    with col_needs:
        if st.button("⚠️ Needs Review", type="secondary", use_container_width=True):
            card.status = RevisionStatus.needs_review
            st.session_state.revision_index += 1
            st.session_state.revision_flipped = False
            st.rerun()


def main() -> None:
    st.set_page_config(page_title="FlashForge", page_icon="⚡", layout="wide")
    init_session_state()

    prompt_version = render_sidebar()

    st.title("⚡ FlashForge: AI Study Notes to Flashcards")
    st.write(
        "Convert study notes into concise, active-recall flashcards using Gemini."
    )

    render_input_panel(prompt_version)

    if st.session_state.last_metrics:
        render_metrics_summary()

    if st.session_state.cards:
        st.divider()
        mode = st.radio(
            "Study View",
            options=["Review & Edit", "Revision Practice"],
            horizontal=True,
        )
        if mode == "Review & Edit":
            render_review_mode()
        else:
            render_revision_mode()


if __name__ == "__main__":
    main()
