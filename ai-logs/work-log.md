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



