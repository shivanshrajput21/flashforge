def get_custom_css() -> str:
    """Return the complete FlashForge stylesheet for light and dark themes."""
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --ff-primary: #6C5CE7;
        --ff-primary-dark: #5849D6;
        --ff-teal: #00B8A9;
        --ff-coral: #FF6B6B;
        --ff-amber: #FDCB6E;
        --ff-bg-tint: #F6F5FF;
        --ff-surface: #FFFFFF;
        --ff-surface-alt: #F0EEFF;
        --ff-border: rgba(108, 92, 231, 0.20);
        --ff-text: #1E1B4B;
        --ff-text-muted: #4C4975;
        --ff-shadow: 0 8px 24px rgba(108, 92, 231, 0.10);
    }

    @media (prefers-color-scheme: dark) {
        :root {
            --ff-bg-tint: #131126;
            --ff-surface: #1E1B38;
            --ff-surface-alt: #272347;
            --ff-border: rgba(162, 155, 254, 0.26);
            --ff-text: #F4F3FF;
            --ff-text-muted: #C7C4E8;
            --ff-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
        }
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        overflow-x: hidden;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1120px;
    }

    /* Sidebar gradient & typography */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #EFECEB 0%, #F6F5FF 40%, #E8F8F6 100%);
        border-right: 1px solid var(--ff-border);
    }

    @media (prefers-color-scheme: dark) {
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #191632 0%, #131126 60%, #10252A 100%);
        }
    }

    [data-testid="stSidebar"] h1 {
        color: var(--ff-primary);
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        font-size: 0.92rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--ff-primary);
        font-weight: 700;
        margin-top: 0.4rem;
    }

    /* Hero banner */
    .ff-hero {
        background: linear-gradient(135deg, #6C5CE7 0%, #7B6CF6 52%, #00B8A9 100%);
        color: #FFFFFF;
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 12px 28px rgba(108, 92, 231, 0.24);
    }

    .ff-hero h1 {
        margin: 0 0 0.35rem 0;
        font-size: 2.05rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
    }

    .ff-hero p {
        margin: 0;
        font-size: 1rem;
        color: rgba(255, 255, 255, 0.94);
        font-weight: 500;
    }

    /* Colorful Run Summary stat cards */
    .ff-stats-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 0.85rem;
        margin: 0.6rem 0 1.2rem 0;
    }

    .ff-stat-card {
        background: var(--ff-surface);
        border: 1px solid var(--ff-border);
        border-top: 4px solid var(--ff-primary);
        border-radius: 14px;
        padding: 0.85rem 1rem;
        box-shadow: var(--ff-shadow);
    }

    .ff-stat-0 { border-top-color: #6C5CE7; }
    .ff-stat-1 { border-top-color: #FF6B6B; }
    .ff-stat-2 { border-top-color: #FDCB6E; }
    .ff-stat-3 { border-top-color: #00B8A9; }
    .ff-stat-4 { border-top-color: #A29BFE; }

    .ff-stat-label {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--ff-text-muted);
        margin-bottom: 0.25rem;
    }

    .ff-stat-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: var(--ff-text);
        line-height: 1.15;
    }

    /* Flashcard component */
    @keyframes ffReveal {
        from {
            opacity: 0;
            transform: translateY(6px) scale(0.99);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    .ff-card {
        border-radius: 16px;
        padding: 1.25rem 1.35rem;
        margin-bottom: 0.65rem;
        border: 1px solid var(--ff-border);
        box-shadow: var(--ff-shadow);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }

    .ff-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 28px rgba(108, 92, 231, 0.16);
    }

    .ff-card-front {
        background: var(--ff-surface);
        border-left: 6px solid #6C5CE7;
    }

    .ff-card-back {
        background: linear-gradient(135deg, rgba(0, 184, 169, 0.12) 0%, rgba(108, 92, 231, 0.07) 100%);
        background-color: var(--ff-surface);
        border-left: 6px solid #00B8A9;
        animation: ffReveal 0.26s ease-out;
    }

    .ff-revision-stage {
        max-width: 720px;
        margin: 0.75rem auto 1rem auto;
    }

    .ff-revision-stage .ff-card {
        padding: 1.75rem 1.85rem;
        min-height: 185px;
    }

    .ff-revision-stage .ff-question,
    .ff-revision-stage .ff-answer {
        font-size: 1.22rem;
    }

    .ff-card-meta {
        margin-bottom: 0.75rem;
    }

    .ff-badges {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.45rem;
    }

    .ff-card-num {
        font-size: 0.8rem;
        font-weight: 800;
        color: var(--ff-text-muted);
        margin-right: 0.15rem;
    }

    .ff-badge {
        display: inline-block;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
        line-height: 1.4;
    }

    /* Deterministic topic badge palette (WCAG AA contrast) */
    .ff-topic-0 { background: #EDE9FE; color: #4C1D95; border: 1px solid #C4B5FD; }
    .ff-topic-1 { background: #CCFBF1; color: #115E59; border: 1px solid #5EEAD4; }
    .ff-topic-2 { background: #E0F2FE; color: #075985; border: 1px solid #7DD3FC; }
    .ff-topic-3 { background: #FCE7F3; color: #9D174D; border: 1px solid #F9A8D4; }
    .ff-topic-4 { background: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }
    .ff-topic-5 { background: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }

    /* Difficulty badges */
    .ff-diff-easy {
        background: #D1FAE5;
        color: #065F46;
        border: 1px solid #6EE7B7;
    }

    .ff-diff-medium {
        background: #FEF3C7;
        color: #92400E;
        border: 1px solid #FDCB6E;
    }

    .ff-diff-hard {
        background: #FFE4E6;
        color: #9F1239;
        border: 1px solid #FF6B6B;
    }

    /* Revision status badges */
    .ff-status-known {
        background: #00B8A9;
        color: #FFFFFF;
    }

    .ff-status-review {
        background: #FF6B6B;
        color: #FFFFFF;
    }

    .ff-label {
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        font-weight: 800;
        color: #6C5CE7;
        margin-bottom: 0.3rem;
    }

    .ff-label-answer {
        color: #00897B;
    }

    @media (prefers-color-scheme: dark) {
        .ff-label { color: #A29BFE; }
        .ff-label-answer { color: #4FD1C5; }
    }

    .ff-question {
        font-size: 1.08rem;
        font-weight: 700;
        line-height: 1.5;
        color: var(--ff-text);
    }

    .ff-question-muted {
        font-size: 0.95rem;
        color: var(--ff-text-muted);
        line-height: 1.45;
    }

    .ff-answer {
        font-size: 1.05rem;
        font-weight: 500;
        line-height: 1.55;
        color: var(--ff-text);
    }

    .ff-divider {
        border: none;
        border-top: 1px dashed var(--ff-border);
        margin: 0.85rem 0;
    }

    /* Styled buttons & hover transitions */
    .stButton > button,
    .stDownloadButton > button {
        border-radius: 12px !important;
        font-weight: 700 !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease, filter 0.15s ease !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(108, 92, 231, 0.22);
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6C5CE7 0%, #5849D6 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
    }

    /* Revision Known (green) and Needs Review (coral) button containers */
    div[data-testid="stVerticalBlock"]:has(> .element-container .ff-btn-known) .stButton > button {
        background: linear-gradient(135deg, #00B894 0%, #00A383 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
    }

    div[data-testid="stVerticalBlock"]:has(> .element-container .ff-btn-review) .stButton > button {
        background: linear-gradient(135deg, #FF6B6B 0%, #EE5253 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
    }

    /* Colorful progress bar */
    [data-testid="stProgress"] > div > div > div > div {
        background: linear-gradient(90deg, #6C5CE7 0%, #00B8A9 100%) !important;
        border-radius: 999px;
    }

    /* Mobile responsiveness (no horizontal scrolling) */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.85rem;
            padding-right: 0.85rem;
            padding-top: 1rem;
        }
        .ff-hero {
            padding: 1.15rem 1.15rem;
            border-radius: 14px;
        }
        .ff-hero h1 {
            font-size: 1.55rem;
        }
        .ff-stats-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.65rem;
        }
        .ff-revision-stage .ff-card {
            padding: 1.2rem 1.1rem;
            min-height: 150px;
        }
        .ff-revision-stage .ff-question,
        .ff-revision-stage .ff-answer {
            font-size: 1.05rem;
        }
    }
    </style>
    """
