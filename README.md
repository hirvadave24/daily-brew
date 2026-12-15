# Daily Brew — Brew Buddy Assistant (Part B)

Cost-optimized customer support assistant for **Daily Brew** using BM25 knowledge-base retrieval (`rank_bm25`) and Google Gemini (`google-genai`).

## Run in Under 5 Minutes

1. **Clone and enter the repo:**
   ```bash
   git clone <repo-url>
   cd daily-brew
   ```
2. **Create and activate a virtual environment:**
   - Windows:
     ```powershell
     python -m venv .venv
     .venv\Scripts\activate
     ```
   - Mac/Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Add your API key:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set `GEMINI_API_KEY=<your_google_ai_studio_key>`.
5. **Run the baseline, retrieval version, and comparison:**
   ```bash
   python baseline.py
   python run_mine.py
   python compare.py
   ```
   Both `baseline.py` and `run_mine.py` save after every question and skip completed questions if re-run. `compare.py` prints the comparison table and writes a blank [results/scoring_sheet.md](results/scoring_sheet.md) for manual grading.

## Results

Both **Baseline** and **Mine** ran on the same model (`gemini-3.5-flash-lite`, `temperature=0`, `thinking_level=LOW`) so the comparison isolates retrieval only. Latency reflects the final successful HTTP attempt per question (retry backoff excluded).

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | Good answers (out of 15) |
|---|---|---|---|---|---|
| Baseline | 1470.6 | 104.3 | 65.01 | 3.72 | 13/15 |
| Mine | 291.1 | 47.0 | 18.97 | 4.72 | 13/15 |

- **Cost reduction:** `Mine (after fix)` cuts input tokens by **80.2%** (`1470.6` -> `291.1`) and estimated cost by **70.8%** (`Rs 65.01` -> `Rs 18.97` per 1,000 questions).
- **Token breakdown (`results/usage_log.jsonl`, 15 `gemini-3.5-flash-lite` rows each):**
  - Baseline: `22,059` input; `721` visible + `844` thinking = `1,565` output (`1` retry on Q12).
  - Mine (after fix): `4,367` input; `705` visible + `0` thinking = `705` output (`1` retry on Q14).
- **Model outage note:** `gemini-3.8-flash` (`504 DEADLINE_EXCEEDED`) and `gemini-3.7-flash` (`503 UNAVAILABLE`) were experiencing outages during testing on `2026-12-15` (logged in `results/usage_log.jsonl`), so `gemini-3.5-flash-lite` was used for both versions.

## Cost Formula & Pricing

```text
cost_per_question = (input_tokens * input_price_per_M + output_tokens * output_price_per_M) / 1,000,000
cost_per_1000     = cost_per_question * 1000 * exchange_rate_to_INR
```

- **Model:** `gemini-3.5-flash-lite` (free tier used for testing; official standard paid pricing used for estimates)
- **Prices (USD per 1M tokens, checked 2026-12-15):** `$0.30` input, `$2.50` output (note: output tokens include both visible answer tokens and thinking tokens)
- **Exchange rate (checked 2026-12-15):** `1 USD = 92.6 INR` (approximate)

## What Retrieval Does

1. [brewbuddy/retrieval.py](brewbuddy/retrieval.py) loads all `kb/*.txt` entries (ignoring `#` comment lines), tokenizes text by lowercasing and splitting on non-letters, and builds a `BM25Okapi` index once.
2. For each question, it returns the top 3 KB entries.
3. **Medical safety rule:** If the question contains medical or pregnancy keywords (English or Hinglish, e.g., `pregnancy`, `heart`, `medication`, `doctor`, `blood pressure`, `dawai`), `kb-003` is always included in the retrieved set.
4. **Before/After fix in Phase B6:** Initially, Q13 (Hinglish storage: *"Cold brew kholne ke baad fridge mein kitne din chalega?"*) missed `kb-001` and Q5 (*"Can I freeze Daily Brew coffee beans..."*) missed `kb-011` (`frozen` vs `freeze`). Adding Hinglish keywords to `kb-001`–`kb-005` and `"freeze"` to `kb-011` pushed both target entries to rank #1 in BM25 for only `+18.9` avg input tokens.

## Honest Limitations

- **No stemming or fuzzy matching:** Exact lowercase-letter BM25 misses inflections (`freeze` vs `frozen`) and unseen Hinglish spellings unless keywords are in the KB.
- **Detail omission even when retrieved:** On Q7 (*cold brew flavours and pack sizes*), Mine retrieved `kb-014` but still omitted `"Classic Black has no added sugar or dairy"` in its shorter answer.
- **Latency variance:** Free-tier API latency varied widely per call (up to `18.82s` on one Mine call), making Mine's avg latency (`4.72s`) slightly higher than Baseline (`3.72s`) despite sending 80% fewer tokens.
- **Single-turn & small eval set:** 15 questions give a fast sanity check, not statistical significance, and there is no multi-turn order follow-up state yet.

## Supporting Dubai Without Copy-Pasting

To support Dubai without duplicating the codebase, move market settings into a per-country config (`IN`, `AE`) storing currency (`AED`), delivery timelines, active offers, and supported languages (`en`, `ar`). Tag each KB entry with `country: global` (shared brewing, storage, caffeine, and `kb-003` safety rules) or a specific market (`IN`, `AE` for shipping, payments, and offers). At query time, `retrieval.py` filters the BM25 index to `country in {"global", active_country}` before ranking the top 3 entries. `assistant.py` injects the active country's currency and reply language from config into `SYSTEM_PROMPT`, keeping one shared prompt template. Because Gemini handles Arabic natively, Arabic replies work without changing the model—though we would add Arabic test questions (plus country-specific KB keywords) to `eval/` and hand-score them before launch.

## What I'd Do With Another Week

1. Add light stemming/lemmatization or a small synonym map (plus curated Hinglish/transliteration variants) to `retrieval.py` and track retrieval recall@3 automatically.
2. Enable and benchmark the optional zero-token order-status shortcut (`skip_order_llm=True` in `brewbuddy/assistant.py`) as a separate row in `compare.py`.
3. Expand the eval set to 50+ questions (multi-turn follow-ups, edge-case typos, Hinglish variants) and add automated unit tests for retrieval and token accounting.

---
## Brew Buddy Chatbot

The Part A product pages include a floating Brew Buddy chat widget.
Users can open the widget and ask questions about Daily Brew products,
brewing, storage, caffeine, and orders.

The frontend sends messages to the `/api/chat` endpoint.
The Python backend passes the message to the Brew Buddy assistant,
which retrieves relevant knowledge-base entries using BM25 and
generates a response using Gemini.

The chatbot uses the same knowledge base and assistant logic
developed in Part B.

## Part A: Product Page & Offer Banner

Plain HTML, CSS, and JS (`part_a/`) with mobile-first styling (designed at `375 px` width first, then `@media (min-width: 720px)`).

### How to Run Part A

Start a simple local HTTP server from the repo root (required so `fetch()` can load JSON files):

```bash
python -m http.server 8000 --directory part_a
```

Then open:
- Classic Cold Brew (default): `http://localhost:8000/?product=cold-brew-classic`
- Hazelnut Cold Brew: `http://localhost:8000/?product=cold-brew-hazelnut`

### Testing the Offer Banner Dates

`part_a/config/offer.json` controls the top offer banner (`start`: `2026-12-01`, `end`: `2026-12-31`). Override the current date with `?today=YYYY-MM-DD`:
- Before start (hidden): `http://localhost:8000/?today=2026-11-30`
- During offer (shown): `http://localhost:8000/?today=2026-12-15`
- After end (hidden): `http://localhost:8000/?today=2027-01-01`

### Releasing Safely on a Live Online Store

1. **Preview / staging first:** Deploy changes to a staging or preview theme and verify both product JSONs and offer dates before touching production.
2. **Test mobile & slow networks:** Check `375 px` viewport in browser DevTools (no horizontal scroll, `>= 44 px` tap targets) and throttle to Slow 3G to confirm JSON loading states look clean.
3. **Gradual / off-peak rollout:** Release to a small share of traffic or during off-peak hours first.
4. **One-step rollback:** Keep the previous theme/build tagged so you can roll back immediately if anything breaks.
5. **Monitor after release:** Watch browser console errors, 404s on JSON/config files, and add-to-bag / checkout conversion rates.

