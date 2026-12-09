# FlashForge

FlashForge is a Streamlit application that converts study notes (pasted text, `.txt`, or `.pdf`) into concise, active-recall Q&A flashcards using the Gemini API. It includes topic-grouped review & inline editing, a shuffled revision practice mode, local JSON deck persistence, and CSV / Anki export.

## Architecture Flow

```text
Input (Pasted text / .txt / .pdf)
  │
  ▼  extract_text() + clean_text()       [utils.py]
Clean Study Text (stripped headers, page numbers, extra whitespace)
  │
  ▼  chunk_text()                        [utils.py]
Heading-Aware Chunks (~150–700 words, 50-word overlap for long sections)
  │
  ▼  generate_cards() + retry/backoff    [generator.py]
Gemini API Calls (per chunk, exponential backoff on 429/503, up to 2 JSON retries)
  │
  ▼  parse_and_validate() + Flashcard    [models.py]
Schema-Validated Cards (non-blank, <= 40-word answers, normalized topic/difficulty)
  │
  ▼  deduplicate()                       [utils.py]
Unique Deck ──► Streamlit UI (Review / Edit / Revision Mode)  [app.py]
             ├── Save / Load JSON Decks & CSV / Anki Export   [exporter.py]
             └── Run Telemetry (metrics.csv)                  [exporter.py]
```

## Local Setup

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Configure your API key and model:
   - Copy `.env.example` to `.env`
   - Set `GEMINI_API_KEY` and (optionally) `GEMINI_MODEL`

### Streamlit Cloud Deployment

When deploying to Streamlit Community Cloud, add `GEMINI_API_KEY` and `GEMINI_MODEL` in **App Settings → Secrets** using the format in `.streamlit/secrets.toml.example`. `generator.py` reads from `st.secrets` first and automatically falls back to environment variables / `.env` locally.

## How to Run

Start the Streamlit web app:
```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

Run the unit test suite:
```powershell
.venv\Scripts\python.exe -m pytest -v
```

## Prompt Versions & Comparison Results

FlashForge supports selectable prompt versions located in `prompts/`:
- **v1**: Deliberately simple baseline prompt without structural constraints.
- **v2**: Enforces strict JSON array output, exact schema keys, and difficulty enums.
- **v3**: Focuses on conceptual depth, mechanisms, causal reasoning, standalone clarity, anti-trivia rules, and source fidelity.

Run benchmark comparisons across prompt versions:
```powershell
.venv\Scripts\python.exe compare_prompts.py --versions v1 v2 v3
```

### Benchmark Results

Evaluated across all 5 sample documents (`11` total chunks per version):

| Version | Total Chunks | First-Try Failure Rate | API Failures | Cards Kept | Cards Dropped | Drop Rate | Avg Answer Words |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **v1** | 11 | 100.0% | 0 | 104 | 6 | 5.5% | 14.7 |
| **v2** | 11 | 0.0% | 0 | 89 | 1 | 1.1% | 14.7 |
| **v3** | 11 | 0.0% | 0 | 68 | 0 | 0.0% | 19.0 |
