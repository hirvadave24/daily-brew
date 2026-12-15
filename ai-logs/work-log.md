# Work Log

## Phase B1: Project skeleton & plan alignment (2026-12-15)
- **What was done:**
  - Updated `PLAN.md` Section 2 (same Flash-class model for Baseline and Mine; Flash-Lite only as a separate extra row later; confirm model ID, prices, and INR rate before B4/B6) and Phase B2 (plain English KB with no Hinglish keywords upfront; defer Hinglish fix to B6 for a clean before/after).
  - Created missing placeholders: `eval/questions.txt`, `eval/expected.md`, `brewbuddy/__init__.py`, `brewbuddy/config.py`, `brewbuddy/llm.py`, `brewbuddy/retrieval.py`, `brewbuddy/assistant.py`, `results_baseline.json`, `results_mine.json`, `part_a/`, and `ai-logs/work-log.md`.
  - Populated `.env.example` (`GEMINI_API_KEY=your_key_here`), `requirements.txt` (`google-genai`, `python-dotenv`, `rank_bm25`), and initial `CLAUDE.md`.
  - Installed `requirements.txt` into the existing `.venv` and verified imports.
- **What was decided:**
  - Kept the existing `.venv`, `baseline.py`, and `kb/kb-001.txt`..`kb-005.txt` untouched.
  - Added `brewbuddy/__init__.py`, `brewbuddy/config.py`, and `ai-logs/work-log.md` as agreed.
- **What went wrong & how it was fixed:**
  - Nothing went wrong during B1.

## Phase B2: Knowledge base (2026-12-15)
- **What was done:**
  - Kept the 5 company-provided entries (`kb/kb-001.txt` through `kb/kb-005.txt`) untouched.
  - Added 14 plain-English entries (`kb/kb-006.txt` through `kb/kb-019.txt`), each marked `# source: mine (added in Phase B2)` and covering brewing (pour-over, French press, cold brew concentrate ratio, instant coffee), storage (instant coffee, freezing beans), caffeine (brewed beans, general daily info with doctor note), products (cold brew range, beans & roasts, instant coffee), offers (`BREW15`), and orders (cancellations/returns/refunds, payments/tracking).
- **What was decided:**
  - Left `kb-001.txt`..`kb-005.txt` byte-for-byte untouched and marked only the new entries with `# source: mine (added in Phase B2)` rather than adding comments to the starter files.
  - Kept all new entries in plain English with zero Hinglish keywords so Phase B6 can measure a clean before/after Hinglish fix.
  - Kept `kb/` strictly to `kb-*.txt` files (no extra README inside `kb/`) because `baseline.py` globs `kb/*`.
- **What went wrong & how it was fixed:**
  - Nothing went wrong during B2.

## Phase B3: Evaluation set (2026-12-15)
- **What was done:**
  - Created `eval/questions.txt` with 15 questions (one per line): 8 normal questions (including the 3 verbatim questions from `PLAN.md`), 2 medical questions (pregnancy, heart condition + medication), 1 off-topic (`Who won the IPL?`), 1 angry customer, 2 Hinglish questions, and 1 KB-gap question.
  - Created `eval/expected.md` with 15 matching one-line criteria specifying what each good answer must and must not contain.
- **What was decided:**
  - Formatted `eval/expected.md` as 15 single-line entries (`1.` to `15.`) matching `eval/questions.txt` line-for-line so `compare.py` can pair them cleanly into a scoring sheet in Phase B6.
- **What went wrong & how it was fixed:**
  - Nothing went wrong during B3.

## Phase B4: LLM wrapper and baseline run (2026-12-15)
- **What was done:**
  - Moved the API key accidentally placed in `.env.example` into gitignored `.env` and restored `.env.example` to the placeholder `GEMINI_API_KEY=your_key_here`.
  - Implemented `brewbuddy/config.py` (centralized `MODEL_ID`, `TEMPERATURE`, `THINKING_LEVEL`, `REQUEST_TIMEOUT_SECONDS`, `MAX_RETRIES`, pricing, `USD_TO_INR`, `USAGE_LOG_PATH`), `brewbuddy/llm.py` (Gemini wrapper with `thinking_level=LOW`, per-attempt latency measurement, bounded retry/backoff, `HttpRetryOptions(attempts=1)`, and JSONL logging of `input_tokens`, `visible_output_tokens`, `thinking_tokens`, `output_tokens`, `retries`, `http_status`, `error`, and `attempt_latency_s`), and `brewbuddy/runner.py` (atomic resumable JSON helpers).
  - Connected `baseline.py` to `brewbuddy.llm.call_llm` and made its `__main__` loop resumable (writing each result immediately and recording `attempt_latency_s` excluding retry waits).
  - Ran `baseline.py` across all 15 questions on `gemini-3.5-flash-lite` -> `results_baseline.json` (`22,059` input tokens, `721` visible + `844` thinking = `1,565` output tokens, `3.72s` avg latency, 1 retry on Q12, all HTTP 200).
- **What was decided:**
  - Switched both Baseline and Mine from `gemini-3.8-flash` to `gemini-3.5-flash-lite` (keeping `thinking_level=LOW` and `temperature=0`, pricing `$0.30` in / `$2.50` out per 1M, INR `92.6`) after model outage testing (`results/usage_log.jsonl`).
  - Kept the 2 aborted `gemini-3.8-flash` baseline rows and `"say hi"` outage test rows in `results/usage_log.jsonl` as evidence; `compare.py` in B6 will filter strictly to final `gemini-3.5-flash-lite` `"baseline"` and `"mine"` rows.
- **What went wrong & how it was fixed:**
  - `gemini-3.8-flash` hit `504 DEADLINE_EXCEEDED` and `gemini-3.7-flash` hit `503 UNAVAILABLE` under load; `google-genai` also hid up to 5 internal SDK retries by default (`HttpRetryOptions`). Fixed by setting `HttpRetryOptions(attempts=1)` + explicit 120s timeout in `llm.py` and switching the shared model to `gemini-3.5-flash-lite` (`1.484s` on `"say hi"`, `1.469s` on full-KB Q1).

## Phase B5: Retrieval-based assistant (2026-12-15)
- **What was done:**
  - Implemented `brewbuddy/retrieval.py` (loads `kb/`, strips `#` comments, tokenizes via lowercase letter splitting, builds a `BM25Okapi` index once, returns top 3 entries, and forces `kb-003` when medical keywords/phrases match).
  - Implemented `brewbuddy/assistant.py` (uses identical `SYSTEM_PROMPT` wording as `baseline.py` with top-3 retrieved KB entries and `label="mine"`, plus an optional `skip_order_llm` helper off by default) and `run_mine.py` (resumable via `brewbuddy/runner.py`).
  - Ran `run_mine.py` across all 15 questions on `gemini-3.5-flash-lite` -> `results_mine.json` (`4,083` input tokens, `640` visible + `0` thinking = `640` output tokens, `6.05s` avg latency, 1 retry on Q14, all HTTP 200) and verified resumable skip.
- **What was decided:**
  - Kept `results_mine.json` purely retrieval-backed (no order shortcut mixed in) and kept the plain-English KB intact during B5 so Phase B6 can measure retrieval misses (such as Hinglish Q13 and `freeze`/`frozen` Q5) cleanly before fixing them.
- **What went wrong & how it was fixed:**
  - As expected before the B6 fix, BM25 missed `kb-001` on Hinglish Q13 (`din`/`fridge`/`kholne`) and `kb-011` on Q5 (`freeze` vs `frozen`). Left unpatched in B5 to measure and fix honestly in Phase B6.

## Phase B6: Measurement, failure fixes, and scoring sheet (2026-12-15)
- **What was done:**
  - Implemented `compare.py` with cost formula (`Rs` per 1,000 questions using `$0.30`/`$2.50` per 1M tokens and `USD_TO_INR = 92.6`), strict `usage_log.jsonl` filtering (`model == "gemini-3.5-flash-lite"`, `label` in `{"baseline", "mine"}`, `http_status == 200`), and blank scoring sheet generation (`results/scoring_sheet.md`, left unscored for manual review).
  - Saved the BEFORE-fix snapshot (`results/results_mine_before_fix.json`, `results/scoring_sheet_before_fix.md`): `272.2` avg input, `42.7` avg output, `Rs 17.44` / 1k, `6.05s` avg latency.
  - Applied Hinglish keyword additions (`kb-001`..`kb-005`) and `"freeze"` wording (`kb-011`), re-ran `run_mine.py`, and re-ran `compare.py`: AFTER-fix `291.1` avg input, `47.0` avg output, `Rs 18.97` / 1k, `4.72s` avg latency (vs Baseline `1470.6` avg input, `104.3` avg output, `Rs 65.01` / 1k, `3.72s` avg latency).
- **What was decided:**
  - Kept the user's `Good/Bad` columns completely empty in `results/scoring_sheet.md` so all quality scoring is done honestly by hand.
  - Preserved `results/results_mine_before_fix.json` so `compare.py` prints Baseline, Mine (before fix), and Mine (after fix) side by side.
- **What went wrong & how it was fixed:**
  - Before the fix, Q13 (Hinglish storage) missed `kb-001` and Q5 (`freeze` vs `frozen`) missed `kb-011`. Fixed by adding Hinglish keywords to `kb-001`..`kb-005` and `"freeze"` to `kb-011`; both now rank #1 in BM25 and answer accurately. Note: Q7 still omits the "no added sugar or dairy" detail in Mine's answer—flagged for honest manual scoring.

## Phase B7: Dubai bonus paragraph (2026-12-15)
- **What was done:**
  - Wrote the `<150`-word multi-country (Dubai/`AE`) expansion paragraph in `README.md` covering per-country config (`AED` currency, delivery times, offers, `en`/`ar`), `global` vs country-tagged KB entries, country-filtered BM25 retrieval, config-driven prompt language/currency, and Arabic model handling + eval test questions.
- **What was decided:**
  - Placed the Dubai section directly in `README.md` (to be integrated with the full Part B documentation in Phase B8) rather than creating an unrequested file outside `PLAN.md` Section 3.
- **What went wrong & how it was fixed:**
  - Nothing went wrong during B7.

## Phase B8: Part B documentation and final checks (2026-12-15)
- **What was done:**
  - Wrote full Part B `README.md` (under-5-minute setup, results table, cost formula & pricing, retrieval explanation, before/after B6 summary, honest limitations, Dubai bonus section, and "what I'd do with another week").
  - Updated `CLAUDE.md` to reflect `brewbuddy/runner.py`, `results/usage_log.jsonl`, `results/scoring_sheet.md`, and `gemini-3.5-flash-lite`.
  - Logged observed AI issues/fixes in `PLAN.md` Section 5 (for the user to copy into `AI_NOTES.md`).
  - Verified zero secrets across working tree and git history, and ran a fresh-clone install-and-run test.
- **What was decided:**
  - Left `Good answers (out of 15)` in `README.md` pointing to `results/scoring_sheet.md` and left `AI_NOTES.md` for the user to fill in per `PLAN.md` ("I fill this in").
- **What went wrong & how it was fixed:**
  - Nothing went wrong during B8.

## Part A: Product page, offer banner, mobile-first, and docs (2026-12-15)
- **What was done:**
  - Built `part_a/index.html`, `part_a/style.css`, `part_a/app.js`, `part_a/products/cold-brew-classic.json` (`Rs 540` / `Rs 600`), `part_a/products/cold-brew-hazelnut.json` (`Rs 552` / `Rs 690`), `part_a/config/offer.json`, and local SVG product images (`part_a/assets/classic.svg`, `part_a/assets/hazelnut.svg`).
  - Implemented `?product=` URL routing, dynamic discount percentage calculation, 4-FAQ accordion, and `config/offer.json` banner with `?today=YYYY-MM-DD` override and invalid/missing config guards.
  - Styled mobile-first (`375 px` base layout, `>= 44 px` tap targets, `@media (min-width: 720px)` desktop grid) and added Part A run, `?today=` testing, and safe-release docs to `README.md`.
- **What was decided:**
  - Used local SVG illustrations in `part_a/assets/` so the page works 100% offline with zero external image dependencies.
- **What went wrong & how it was fixed:**
  - Local `http.server` socket probe was blocked by the sandbox (`WinError 10013`); verified JSON schemas and committed all Part A files cleanly.









