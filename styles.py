def get_custom_css() -> str:
    """Return the Midnight Desk stylesheet aligned with .streamlit/config.toml."""
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:wght@400;600;700&display=swap');

    :root {
        --md-bg: #14130F;
        --md-surface: #1D1B16;
        --md-raised: #26231C;
        --md-border: #3A362C;
        --md-text: #EDE6D6;
        --md-muted: #A39B88;
        --md-accent: #F2B84B;
        --md-on-accent: #1A1405;
        --md-easy: #86C79A;
        --md-easy-bg: #17231B;
        --md-medium: #E8C26A;
        --md-medium-bg: #262014;
        --md-hard: #E58B7B;
        --md-hard-bg: #291A18;
    }

    html, body, .stApp, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        font-size: 15px;
        line-height: 1.55;
        color: var(--md-text);
        background-color: var(--md-bg);
        overflow-x: hidden;
    }

    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 3rem;
        max-width: 980px;
    }

    /* Header */
    .md-header {
        text-align: left;
        padding-bottom: 1rem;
        margin-bottom: 1.5rem;
        border-bottom: 1px solid var(--md-border);
    }

    .md-header h1 {
        margin: 0 0 0.25rem 0;
        font-family: 'Inter', sans-serif;
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: var(--md-text);
    }

    .md-header p {
        margin: 0;
        font-size: 0.95rem;
        color: var(--md-muted);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: var(--md-surface);
        border-right: 1px solid var(--md-border);
    }

    [data-testid="stSidebar"] h1 {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--md-text);
        letter-spacing: -0.01em;
    }

    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        font-size: 12px;
        font-variant: small-caps;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--md-muted);
        font-weight: 600;
        margin-top: 0.5rem;
        margin-bottom: 0.35rem;
    }

    .md-exam-note {
        font-size: 0.85rem;
        color: var(--md-muted);
        margin-top: -0.25rem;
        margin-bottom: 0.5rem;
    }

    /* Run summary: compact single row with thin dividers */
    .md-summary-row {
        display: flex;
        flex-wrap: wrap;
        align-items: stretch;
        background-color: var(--md-surface);
        border: 1px solid var(--md-border);
        border-radius: 8px;
        margin: 0.5rem 0 1.25rem 0;
    }

    .md-summary-item {
        flex: 1 1 120px;
        padding: 0.75rem 1rem;
        border-right: 1px solid var(--md-border);
    }

    .md-summary-item:last-child {
        border-right: none;
    }

    .md-summary-label {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--md-muted);
        font-weight: 600;
        margin-bottom: 0.2rem;
    }

    .md-summary-value {
        font-size: 1.35rem;
        font-weight: 600;
        color: var(--md-text);
        line-height: 1.3;
    }

    /* Index-card flashcard */
    .md-card {
        background-color: var(--md-surface);
        border: 1px solid var(--md-border);
        border-radius: 8px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 0.65rem;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }

    .md-card-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.85rem;
    }

    .md-card-num {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--md-muted);
        font-weight: 600;
    }

    .md-card-meta {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.45rem;
    }

    .md-topic-pill {
        display: inline-block;
        padding: 0.14rem 0.55rem;
        background-color: var(--md-raised);
        color: var(--md-muted);
        border: 1px solid var(--md-border);
        border-radius: 8px;
        font-size: 12px;
        font-weight: 500;
    }

    .md-diff {
        display: inline-block;
        padding: 0.14rem 0.55rem;
        border-radius: 8px;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-weight: 600;
    }

    .md-diff-easy {
        color: var(--md-easy);
        background-color: var(--md-easy-bg);
        border: 1px solid rgba(134, 199, 154, 0.30);
    }

    .md-diff-medium {
        color: var(--md-medium);
        background-color: var(--md-medium-bg);
        border: 1px solid rgba(232, 194, 106, 0.30);
    }

    .md-diff-hard {
        color: var(--md-hard);
        background-color: var(--md-hard-bg);
        border: 1px solid rgba(229, 139, 123, 0.30);
    }

    .md-status-known {
        display: inline-block;
        padding: 0.14rem 0.55rem;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 600;
        color: var(--md-easy);
        border: 1px solid var(--md-easy);
        background: transparent;
    }

    .md-status-review {
        display: inline-block;
        padding: 0.14rem 0.55rem;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 600;
        color: var(--md-hard);
        border: 1px solid var(--md-hard);
        background: transparent;
    }

    .md-label {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--md-muted);
        font-weight: 600;
        margin-bottom: 0.35rem;
    }

    .md-question,
    .md-answer {
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 20px;
        line-height: 1.55;
        color: var(--md-text);
        font-weight: 400;
    }

    .md-card-divider {
        border: none;
        border-top: 1px solid var(--md-border);
        margin: 1rem 0;
    }

    /* Revision stage */
    .md-revision-stage {
        max-width: 640px;
        margin: 0.75rem auto 1rem auto;
    }

    .md-revision-stage .md-card {
        padding: 1.75rem 1.85rem;
        min-height: 190px;
    }

    .md-remaining {
        font-size: 13px;
        color: var(--md-muted);
        margin-bottom: 0.35rem;
    }

    /* Completion card */
    .md-complete-box {
        max-width: 640px;
        margin: 1rem auto;
        background-color: var(--md-surface);
        border: 1px solid var(--md-border);
        border-radius: 8px;
        padding: 1.5rem 1.6rem;
    }

    .md-complete-box h3 {
        margin: 0 0 0.4rem 0;
        font-size: 1.25rem;
        color: var(--md-text);
    }

    .md-complete-box p {
        margin: 0 0 0.75rem 0;
        color: var(--md-muted);
    }

    /* Thin amber progress bar */
    [data-testid="stProgress"] > div > div {
        background-color: var(--md-raised) !important;
        height: 6px !important;
        border-radius: 8px !important;
    }

    [data-testid="stProgress"] > div > div > div > div {
        background-color: var(--md-accent) !important;
        border-radius: 8px !important;
    }

    /* Inputs and text areas */
    .stTextInput input,
    .stTextArea textarea,
    .stDateInput input,
    [data-baseweb="select"] > div {
        background-color: var(--md-surface) !important;
        color: var(--md-text) !important;
        border: 1px solid var(--md-border) !important;
        border-radius: 8px !important;
    }

    .stTextInput input:focus,
    .stTextArea textarea:focus,
    .stDateInput input:focus,
    [data-baseweb="select"] > div:focus-within {
        border-color: var(--md-accent) !important;
        box-shadow: 0 0 0 1px var(--md-accent) !important;
        outline: none !important;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stPopover"] > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        box-shadow: none !important;
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }

    /* Primary = solid amber with dark text */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background-color: var(--md-accent) !important;
        color: var(--md-on-accent) !important;
        border: 1px solid var(--md-accent) !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        background-color: #E5AA3E !important;
        border-color: #E5AA3E !important;
    }

    /* Secondary = transparent with 1px border */
    .stButton > button[kind="secondary"],
    .stDownloadButton > button,
    [data-testid="stPopover"] > button {
        background-color: transparent !important;
        color: var(--md-text) !important;
        border: 1px solid var(--md-border) !important;
    }

    .stButton > button[kind="secondary"]:hover,
    .stDownloadButton > button:hover,
    [data-testid="stPopover"] > button:hover {
        background-color: var(--md-raised) !important;
        border-color: var(--md-muted) !important;
    }

    /* Focus rings on buttons */
    .stButton > button:focus-visible,
    .stDownloadButton > button:focus-visible,
    [data-testid="stPopover"] > button:focus-visible {
        outline: 2px solid var(--md-accent) !important;
        outline-offset: 2px !important;
    }

    /* Delete button = text-only coral */
    div[data-testid="stVerticalBlock"]:has(> .element-container .md-btn-delete) .stButton > button {
        background-color: transparent !important;
        border: 1px solid transparent !important;
        color: var(--md-hard) !important;
    }

    div[data-testid="stVerticalBlock"]:has(> .element-container .md-btn-delete) .stButton > button:hover {
        background-color: var(--md-hard-bg) !important;
        border-color: rgba(229, 139, 123, 0.35) !important;
    }

    /* Known = outlined green; Needs Review = outlined coral */
    div[data-testid="stVerticalBlock"]:has(> .element-container .md-btn-known) .stButton > button {
        background-color: transparent !important;
        border: 1px solid var(--md-easy) !important;
        color: var(--md-easy) !important;
        padding-top: 0.6rem !important;
        padding-bottom: 0.6rem !important;
    }

    div[data-testid="stVerticalBlock"]:has(> .element-container .md-btn-known) .stButton > button:hover {
        background-color: var(--md-easy-bg) !important;
    }

    div[data-testid="stVerticalBlock"]:has(> .element-container .md-btn-review) .stButton > button {
        background-color: transparent !important;
        border: 1px solid var(--md-hard) !important;
        color: var(--md-hard) !important;
        padding-top: 0.6rem !important;
        padding-bottom: 0.6rem !important;
    }

    div[data-testid="stVerticalBlock"]:has(> .element-container .md-btn-review) .stButton > button:hover {
        background-color: var(--md-hard-bg) !important;
    }

    /* Mobile responsiveness (no horizontal scrolling at 375px) */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.75rem;
            padding-right: 0.75rem;
            padding-top: 1rem;
        }
        .md-summary-item {
            flex: 1 1 50%;
            border-bottom: 1px solid var(--md-border);
        }
        .md-revision-stage .md-card {
            padding: 1.2rem 1.1rem;
            min-height: 150px;
        }
        .md-question,
        .md-answer {
            font-size: 18px;
        }
    }
    </style>
    """
