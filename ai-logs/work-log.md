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

