# Daily Brew: Brew Buddy (Part B) and Product Page (Part A)

Part B is a cheaper customer-support assistant for the fictional coffee brand Daily Brew. Part A is its scroll-animated product page.

## Part B: Brew Buddy, made cheaper

**Problem:** the baseline sends the whole knowledge base (20 entries) with every question, so every answer pays for about 1,100 input tokens.

**What I did (three changes, all in `improved_v2.py`):**
1. **Retrieval (chosen option):** BM25 keyword search sends only the top 3 KB entries instead of all 20. I picked it because the KB is small and made of short facts, so keyword search is cheap, needs no extra API, and is easy to explain.
2. **Synonym expansion:** a small word list (e.g. `kitne din` to `how long`, `leaked` to `damaged replacement refund`) so Hinglish and complaint words still find the right entry.
3. **Skip the LLM for order status (bonus):** "My order hasn't arrived" gets a fixed reply that asks for the order number and hands over to support. No API call, so it costs zero. The phrases are specific, so "Can I cancel my order?" still goes to the KB.

**Safety rule:** the medical entry (kb-003: "food, not medicine, ask your doctor") is added only when the question contains a medical word (pregnancy, heart, doctor, allergy...). This was my decision, to save tokens on the other questions.

### Results (15 test questions, hand-scored against `eval/expected.md`)

| | Avg input tokens | Avg output tokens | Cost per 1000 questions | Good answers |
|---|---|---|---|---|
| Baseline (whole KB) | 1139 | 56 | ₹101.13 | 14/15 |
| Mine v1 (BM25 only) | 232 | 47 | ₹33.33 | 13/15 |
| **Mine v2 (final)** | **217** | **48** | **₹32.53** | **14/15** |

About **68% cheaper** than the baseline with the same quality score.

**Cost formula:** `(avg_input × 0.75 + avg_output × 3.75) / 1,000,000 × 95 × 1000`, with $0.75 per 1M input tokens, $3.75 per 1M output tokens and ₹95 per $. Prices double from 1 Jan 2027; the saving percentage stays about the same because both sides pay the higher price.

### Honest caveats
- **Question #6 ("Who won the IPL?") is bad in v2.** The baseline also got it wrong, but v1 got it right because the safety entry was always included, so for v2 it is a regression. The "only answer Daily Brew questions" line is inside that safety entry, which is now added only for medical questions. The assistant says "I'm not sure" and offers support instead of clearly saying it only helps with Daily Brew. Fix: move that rule into the system prompt. I left it as it is and documented it.
- **15 questions is a small test.** The scores show a trend, not proof.
- **Latency is not a reliable comparison.** The runs included 503 retries from the free tier, so v2's average latency (about 72s) is inflated. The order-status question takes 0s because it makes no call.
- Free tier: 20 requests/day per model, so I used a free `check` command (shows what is retrieved, no API call) before every full run.

### Bonus: shipping to Dubai (design, not built)
Keep one config per country (currency, shipping rules, payment methods, delivery time, support hours) and add a `country` tag to every KB entry. Retrieval then filters entries by the customer's country before BM25 ranks them, so a Dubai customer never sees India-only answers (like COD up to Rs 2000), and a new country is a new config file plus tagged entries, not a code change.

### How to run
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# copy .env.example to .env and put your key in it (never commit .env)
python improved_v2.py check      # free, no API calls
python baseline.py
python improved.py
python improved_v2.py
python compare_v2.py
```
`review.md` has every answer side by side with my GOOD/BAD mark.

## Part A: Product page

A scroll-animated Daily Brew site. Opening `part_a/index.html` shows a 3D bottle (Three.js) that changes from Classic to Hazelnut as you scroll, followed by a **Product details** section, **FAQs** and **Reviews**.

**Run it:**
```
cd part_a
python -m http.server 8000
```
Open `http://localhost:8000`. It needs internet, because Three.js and the Google Fonts load from a CDN. Run it from inside `part_a`, never from the project root, because the root contains `.env`.

**All content comes from JSON, not from the HTML:**
- `data/classic.json`, `data/hazelnut.json`: name, price, MRP, bottles per pack, single-bottle price, benefits, ingredients, how to serve, FAQs, reviews. Discount % and per-bottle price are calculated from `price`, `mrp`, `bottles`.
- `config/offer.json`: banner text, `start` and `end` dates, and an `enabled` switch. The banner shows only between the two dates and hides itself otherwise.

**Change a product:** edit its JSON file and refresh. FAQs and reviews are plain arrays in the file. **Add a third product:** copy a JSON file and add it to the loading line (`Promise.all`) and the tabs in `index.html`. The 3D scroll scenes are separate, so a new product would also need its own scene.

**Release safely:** content and offers can change without touching code (edit JSON, refresh). The offer ends by itself on its end date, and `enabled: false` turns it off immediately. If a JSON file fails to load, the page shows "product details could not be loaded" instead of a blank section.

**Mobile:** checked at 375px width (Chrome DevTools, iPhone SE). No sideways scroll; the nav collapses into a menu button, with the cart always visible.

**Note:** the offer banner is set for 1 Dec 2026 to 31 Jan 2027. After that it is hidden by design. Change the dates in `config/offer.json` to show it again.

## AI use
See `CLAUDE.md`, `AI_NOTES.md` and the `/ai-logs` folder.
