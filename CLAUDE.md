# CLAUDE.md

Project: Gutbasket assignment. Part B is "Brew Buddy" (a cheap support assistant for the fictional brand Daily Brew). Part A is the Daily Brew product page.

## Layout
- `kb/` : 20 knowledge-base files (`kb-001` to `kb-020`). The first line of each file is `id: kb-xxx`.
- `eval/questions.txt` : the 15 test questions. `eval/expected.md` : the expected answer for each.
- `llm.py` : the only file that calls Gemini (`call_llm`). Model name lives here.
- `baseline.py` : naive version, sends the whole KB every time.
- `improved.py` : v1, BM25 retrieval (top 3 chunks).
- `improved_v2.py` : v2, v1 + synonyms + safety rule only for medical questions + skip the LLM for order-status questions.
- `compare_v2.py` : prints the cost table and the v2 answers.
- `review.md` : answer-by-answer review (baseline vs v1 vs v2).
- `part_a/` : scroll-animated product page (one `index.html` with Three.js; content from JSON). Old unused files may still be there: `product.html`, `app.js`, `style.css`, `showcase_15.html`.
- `ai-logs/`, `AI_NOTES.md` : AI usage record.

## How to run
- Setup: `python -m venv venv`, activate it, `pip install -r requirements.txt`. Copy `.env.example` to `.env` and put your `GEMINI_API_KEY` in it.
- Free checks (no API calls): `python improved_v2.py check`
- Full run: `python baseline.py`, `python improved.py`, `python improved_v2.py`, then `python compare_v2.py`
- Part A: `cd part_a`, then `python -m http.server 8000`, open `http://localhost:8000`.

## Rules
- NEVER commit `.env` or the API key. `.gitignore` covers `.env`, `venv/`, `__pycache__/`.
- Run `http.server` from inside `part_a/`, never from the project root (the root contains `.env`).
- Free tier is 20 requests/day per model. Use `check` and `patch` (no API calls) before a full run.
- Cost formula: `(avg_in*0.75 + avg_out*3.75) / 1e6 * 95 * 1000` = rupees per 1000 questions.
- Keep answers grounded in the KB only. Medical questions: no advice, say to consult a doctor (kb-003).
- Product content, offers and FAQs live in `part_a/data/*.json` and `part_a/config/offer.json`, not in the HTML.
