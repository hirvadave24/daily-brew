# CLAUDE.md

Project guide and guardrails for AI agents working on the Daily Brew take-home assignment. `PLAN.md` is the single source of truth.

## 1. How we work (rules from PLAN.md Section 0)

1. **Work in phases.** Do Part B first and completely (B1 through B8). After each phase, stop, summarize in 3-5 lines what you did, and WAIT for the user to say `"continue"`.
2. **Do NOT start Part A until explicitly told `"start Part A"`.** `part_a/` is locked during Part B.
3. **Never edit `baseline.py`** beyond connecting `call_llm` from `brewbuddy/llm.py`. It is the comparison reference.
4. **No real API keys in any file.** Keys live only in `.env` (gitignored). Commit only `.env.example`.
5. **Ask before adding any library** that is not in `requirements.txt`.
6. **Do not invent numbers.** Token counts must come from the API response. Model IDs, official paid prices, and INR exchange rates must be confirmed with the user or checked against official docs before hardcoding.
7. **Keep code simple and readable.** Short functions, clear names, and comments explaining *why*, not *what*.
8. **After every step, explain what changed in 2-3 lines.**
9. **If something is uncertain, say so.** Log AI mistakes in `PLAN.md` Section 5 (and later copy the best three to `AI_NOTES.md`), and keep a phase log in `ai-logs/work-log.md`.

## 2. Folder structure

```
daily-brew/
├── CLAUDE.md              # rules, structure, how to run, what not to do
├── AI_NOTES.md            # 3 AI mistakes + 1 decision against the AI
├── README.md              # how to run in under 5 minutes, results, next steps
├── PLAN.md                # single source of truth
├── .env.example           # template for GEMINI_API_KEY
├── .gitignore             # .env, __pycache__/, venv/, .venv/, *.pyc, .DS_Store
├── requirements.txt       # google-genai, python-dotenv, rank_bm25
├── ai-logs/
│   └── work-log.md        # per-phase log of work, decisions, mistakes, fixes
├── kb/                    # one .txt file per knowledge base entry
├── eval/
│   ├── questions.txt      # 15 evaluation questions, one per line
│   └── expected.md        # one-line expectations per question (frozen once approved)
├── brewbuddy/
│   ├── __init__.py
│   ├── config.py          # central model ID, thinking level, timeout, prices, INR rate
│   ├── llm.py             # Gemini wrapper, retry/backoff, and results/usage_log.jsonl logger
│   ├── retrieval.py       # BM25 over kb/ with kb-003 medical safety rule
│   ├── assistant.py       # cheaper retrieval-based assistant
│   └── runner.py          # atomic resumable JSON helpers
├── baseline.py            # company starter code (call_llm hookup + resumable loop)
├── run_mine.py            # runs assistant.py on eval/questions.txt -> results_mine.json
├── compare.py             # computes metrics, cost table, and results/scoring_sheet.md
├── results/
│   ├── usage_log.jsonl    # per-call token, retry, status, and attempt_latency_s log
│   └── scoring_sheet.md   # blank Good/Bad table for manual scoring
├── results_baseline.json
├── results_mine.json
└── part_a/                # LOCKED until user says "start Part A"
```

## 3. How to run

1. Create and activate the virtual environment:
   - Windows (PowerShell/CMD): `.venv\Scripts\activate`
   - Mac/Linux: `source .venv/bin/activate`
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Configure environment variables:
   - Copy `.env.example` to `.env` and add your `GEMINI_API_KEY`.
4. Run Part B scripts (available starting in Phases B4-B6):
   - `python baseline.py` -> `results_baseline.json`
   - `python run_mine.py` -> `results_mine.json`
   - `python compare.py` -> comparison summary and scoring sheet

## 4. What NOT to do

- Do not modify `baseline.py` logic or prompts.
- Do not put API keys, tokens, or `.env` into git.
- Do not start, scaffold logic for, or read ahead into `part_a/` during Part B.
- Do not score `eval/expected.md` automatically on behalf of the user or alter `expected.md` after approval.
- Do not use a different model for `baseline.py` and `assistant.py` in the main comparison (both must use `gemini-3.5-flash-lite` with `thinking_level=LOW` and `temperature=0` so only retrieval is measured).

