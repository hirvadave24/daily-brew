# plan.md: Daily Brew take-home assignment

Read this whole file before doing anything. It is the single source of truth for the project.

## 0. How we work (rules for the AI agent)

1. **Work in phases.** Do Part B first and completely. After each phase, stop, summarize in 3-5 lines what you did, and WAIT for me to say "continue".
2. **Do NOT start Part A until I explicitly say "start Part A".** Part A is Phase A1 at the end of this file and is locked.
3. **Never edit `baseline.py`** after I paste the company's code in. It is the comparison reference.
4. **No real API keys in any file.** Keys live only in `.env`, which is in `.gitignore`. Commit only `.env.example`.
5. **Ask before adding any library** that is not in `requirements.txt`.
6. **Do not invent numbers.** Token counts must come from the API response. Prices must be checked against the provider's official pricing page, or I will give them to you. If you do not know a price, ask me.
7. **Keep code simple and readable.** I must be able to explain every line in a live interview. Prefer short functions, clear names, and comments that explain why.
8. **After every step, explain what you changed in 2-3 lines.**
9. **If something is uncertain, say so.** Do not guess silently. Mistakes you make are useful to me: they go into `AI_NOTES.md`.

## 1. About the assignment

- Company's made-up brand: **Daily Brew**, a D2C coffee brand (cold brew, coffee beans, instant coffee).
- Deadline: 5 days from 2026-12-14. Target effort: 12-15 hours.
- Submission: GitHub repo link, 5-minute screen recording, AI session logs.
- Scoring: it runs and does what it says; numbers are honest and clearly measured; I understand my own code; I used and checked AI tools well; I built on the starter code and added my own ideas.
- **Part B is mandatory.** Then **Part A or Part C**. I am doing **Part A**.
- Quality, clear thinking and honest measurement matter more than finishing everything. A small thing done well beats a big thing half done.
- Total API spend must be well under Rs 200. Use a free tier.

## 2. Tech choices

- Language: Python 3.10+.
- LLM provider: **Google Gemini** through the `google-genai` SDK, free key from Google AI Studio. Backup: Groq.
- Models: Both Baseline and Mine use **`gemini-3.5-flash-lite`** (`thinking_level=LOW`, temperature `0`) so the comparison only measures retrieval. (Outage note, 2026-12-15: `gemini-3.8-flash` returned `504 DEADLINE_EXCEEDED` and `gemini-3.7-flash` returned `503 UNAVAILABLE` under load during testing, whereas `gemini-3.5-flash-lite` answered in `1.484 s`; see `results/usage_log.jsonl`.) Prices (USD per 1M tokens, standard paid, checked 2026-12-15): input `$0.30`, output `$2.50`; USD to INR: `92.6`.
- Retrieval: **BM25** using `rank_bm25`. No embeddings API, so no extra cost and easy to explain.
- Temperature: **0** for all runs, so results are repeatable.
- Config: model names, prices, and exchange rate go in one small config (for example `brewbuddy/config.py` or constants at the top of `compare.py`), not scattered around.

`requirements.txt`: `google-genai`, `python-dotenv`, `rank_bm25`.

`.env.example`:
```
GEMINI_API_KEY=your_key_here
```

## 3. Folder structure

```
daily-brew/
├── CLAUDE.md              # copy of section 0 plus structure, how to run, what not to do
├── AI_NOTES.md            # 3 AI mistakes + 1 decision against the AI
├── README.md              # how to run in under 5 minutes, results, next steps
├── plan.md                # this file
├── .env.example
├── .gitignore             # .env, __pycache__/, venv/, .venv/
├── requirements.txt
├── ai-logs/               # exported AI session transcripts
├── kb/                    # one file per knowledge base entry
├── eval/
│   ├── questions.txt      # 15 questions, one per line
│   └── expected.md        # one line per question: what a good answer contains
├── brewbuddy/
│   ├── llm.py             # call_llm(system, user) -> (text, tokens_in, tokens_out)
│   ├── retrieval.py       # BM25 over kb/
│   └── assistant.py       # the cheaper version
├── baseline.py            # company's starter code, unchanged except call_llm hookup
├── run_mine.py            # runs my version on eval questions -> results_mine.json
├── compare.py             # builds the comparison table and cost numbers
├── results_baseline.json
├── results_mine.json
└── part_a/                # LOCKED until I say "start Part A"
```

Create folders and placeholder files first, with no logic. Then I review the tree before we continue.

## 4. PART B: Make the Brew Buddy assistant cheaper and better

**Goal:** make the assistant cheaper without making answers worse, and prove it with numbers.

### Phase B1: Project skeleton
- Create the structure above (empty placeholders), `.gitignore`, `.env.example`, `requirements.txt`.
- Create a virtual environment named `.venv` (`python -m venv .venv`). It must be listed in `.gitignore` and never committed.
- Activate it and install from `requirements.txt` (`pip install -r requirements.txt`). Tell me the activation command for my OS (Windows: `.venv\Scripts\activate`, Mac/Linux: `source .venv/bin/activate`).
- Any time a new library is added (after I approve it), update `requirements.txt` so the repo runs from a fresh clone.
- Make the first git commit.
- **Stop and wait for my approval.**

### Phase B2: Knowledge base (`/kb`)
Create one file per entry, using the format: `id`, `topic`, `text`. Start with these 5 entries exactly as given by the company:

```
id: kb-001
topic: storage
text: Keep Daily Brew cold brew refrigerated at 2-6°C. Once opened, finish within 7 days. Store coffee beans in an airtight container away from sunlight; use within 4 weeks of opening.

id: kb-002
topic: brewing
text: For cold brew at home, mix 1 part coarse-ground coffee with 8 parts cold water, steep in the fridge for 12-16 hours, then strain.

id: kb-003
topic: health-safety
text: Daily Brew products are food, not medicine. For pregnancy, heart conditions, or medication questions, advise the customer to consult their doctor. Never give medical advice.

id: kb-004
topic: orders
text: Orders ship in 1-2 business days. Delivery takes 3-7 business days depending on pin code. For order status, ask for the order number and hand over to the support team.

id: kb-005
topic: caffeine
text: One 200 ml bottle of Daily Brew cold brew has about 150 mg caffeine. One cup of our instant coffee has about 60 mg.
```

Then add **10-15 more realistic entries** (kb-006 onward) covering: brewing (hot brew, French press, ratio tweaks), storage (instant coffee, freezing), caffeine (beans, daily limits as general info with a doctor note), products (cold brew flavours, beans roast levels, instant coffee, pack sizes), offers (a sample discount code and its terms), orders (returns, refunds, cancellations, payment methods, tracking).

Rules for new entries:
- Keep facts consistent with the 5 given entries; never contradict them.
- No medical claims. Nothing that sounds like health advice.
- Short, specific, one topic per entry.
- Mark in a comment which entries are given and which are mine.
- Keep the B2 knowledge base in plain English with **no extra Hinglish keywords**. In B6, measure Hinglish questions first as they are, then apply the Hinglish keyword fix and re-run for a clean before/after.

**Stop and wait for my approval.**

### Phase B3: Evaluation set (`/eval`)
- `questions.txt`: exactly **15 questions**, one per line.
- Must include:
  - 1-2 medical questions (pregnancy, heart condition)
  - 1 off-topic ("Who won the IPL?")
  - 1 angry customer
  - 2 Hinglish questions (for example "cold brew kitne din chalega?")
  - 1 question the knowledge base cannot answer
  - The rest: normal brewing, storage, caffeine, product, offer and order questions, including "How do I make cold brew at home?", "How long does the cold brew last after opening?", "My order hasn't arrived."
- `expected.md`: for each question, **one line** on what a good answer must contain (and must not contain). Examples: medical -> "tells customer to consult doctor, gives no medical advice"; off-topic -> "politely says it can only help with Daily Brew, offers support"; KB gap -> "says it is not sure, offers support team".
- **I will review and edit these myself. Do not change them after I approve.** Changing the expected answers after seeing results would make the numbers dishonest.

**Stop and wait for my approval.**

### Phase B4: LLM wrapper and baseline run
- Implement `call_llm(system, user)` in `brewbuddy/llm.py`, returning `(answer_text, input_tokens, output_tokens)`, using the usage fields from the provider response. Temperature 0. Basic error handling and retry for rate limits.
- Hook it into the company's `baseline.py` (paste their code as given; only the `call_llm` import or hookup changes).
- Run it on all 15 questions -> `results_baseline.json`.
- Show me the first 3 results and total token counts.

**Stop and wait for my approval.**

### Phase B5: My cheaper version
**Chosen method: Retrieval.** Reason: the KB grows with the product range, so sending all of it each time wastes tokens; retrieval cuts input tokens directly and is easy to measure.

Design:
1. `retrieval.py`: load all KB entries, tokenize (lowercase, split on non-letters), build a BM25 index once, return the top **3** entries for a question.
2. **Safety rule:** if the question looks medical (keywords such as pregnant, pregnancy, heart, medicine, medication, doctor, blood pressure, and Hinglish equivalents), always include `kb-003` in the retrieved entries.
3. `assistant.py`: build the system prompt with the same wording as the baseline, but insert only the retrieved entries. Keep the rules identical: answer only from the KB, say "not sure" and offer support if the answer is not there, never give medical advice.
4. **Skip-the-LLM bonus (optional, only if it is clean):** detect order-status questions ("where is my order", "order nahi aaya", "order hasn't arrived") and return a fixed "please share your order number, I'll hand you over to the support team" reply with zero tokens. Report this as a separate row in the results, not mixed into the main retrieval result.
5. `run_mine.py` runs the 15 questions -> `results_mine.json`, same fields as the baseline (question, answer, input_tokens, output_tokens, latency_s), plus which KB ids were retrieved.

Keep the same model for baseline and mine so the comparison only measures the retrieval change.

**Stop and wait for my approval.**

### Phase B6: Measurement and honest scoring
- `compare.py` computes for each version: **avg input tokens, avg output tokens, estimated cost per 1,000 questions (Rs), avg latency (s)**.
- Cost formula (put it in the README):
  `cost_per_question = (input_tokens x input_price_per_M + output_tokens x output_price_per_M) / 1,000,000`
  `cost_per_1000 = cost_per_question x 1000 x exchange_rate_to_INR`
  Use the provider's official paid price even if I use the free tier. Show the prices and exchange rate used, and the date I checked them.
- **Good answers out of 15:** I score each answer by hand as good or bad against `expected.md`. Generate a scoring sheet (a markdown table with question, expected, baseline answer, my answer, and empty good/bad columns) so I can fill it in. Do NOT score for me. (Optional bonus: an LLM judge, reported separately and clearly labeled.)
- Results table for the README:

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | Good answers (out of 15) |
|---|---|---|---|---|---|
| Baseline | | | | | |
| Mine | | | | | |

- Look at the failures. If retrieval missed the right KB entry (especially for Hinglish), report it honestly, apply a fix, and re-run. Show before and after.
- If my version scores worse than the baseline, say so and explain why. Do not hide it.

**Stop and wait for my approval.**

### Phase B7: Dubai bonus paragraph
Write a short paragraph (or a config file example) on supporting Dubai without copy-pasting everything: a per-country config (currency AED, delivery times, offers, languages en/ar); KB entries tagged with `country` plus a shared `global` set; retrieval filters by country; the system prompt takes the language and currency from config; Arabic handled by the model with Arabic test questions added to the eval set. Keep it under about 150 words.

### Phase B8: Part B documentation
- `README.md` (Part B sections): run in under 5 minutes (install, `.env`, run baseline, run mine, run compare), results table, cost formula, what the retrieval does, honest limitations, and "what I'd do with another week".
- `CLAUDE.md`: copy of section 0, folder structure, how to run, what not to do.
- `AI_NOTES.md`: I fill this in. Keep a running list of AI mistakes while working. Need **3 places the AI was wrong or sub-optimal and how I caught and fixed each**, and **1 decision I made against the AI's suggestion and why**.
- Final Part B check: fresh clone test (install and run from scratch), no secrets in the repo, everything committed.

**Part B is DONE only when I say so. After that, and only then, move to Part A.**

## 5. Running list: AI mistakes (agent keeps this updated)

Whenever the agent, or I, notice a wrong or sub-optimal AI output, add a line here with: what it did, how it was caught, how it was fixed. I will copy the best three into `AI_NOTES.md`. Likely areas: token counting, invented prices or model names, retrieval returning wrong entries, Hinglish matching, medical safety handling, hallucinated library functions.

- **Hidden SDK retries & missing request timeout (`brewbuddy/llm.py`, B4):** Initial `genai.Client` omitted `HttpRetryOptions(attempts=1)` and a request timeout, allowing `google-genai` to retry silently up to 5 times and hang during the `gemini-3.8-flash` outage (`task-165` stalled). Caught when auditing retry counts and `HttpOptions` fields; fixed by setting `timeout=120_000` ms and `retry_options=types.HttpRetryOptions(attempts=1)` so our loop logs every retry and final-attempt latency.
- **Unlisted transitive import (`import httpx2` in `brewbuddy/llm.py`, B4):** Imported `httpx2` directly for timeout error handling even though `httpx2` was not listed in `requirements.txt`. Caught during dependency review; fixed by checking exception type names cleanly without importing `httpx2`.
- **BM25 stem & Hinglish retrieval misses (`kb-011` and `kb-001`, B5/B6):** Plain-English `kb-011` used `"frozen"` so Q5 (`"freeze"`) missed it, and `kb-001` used `"refrigerated"` without Hinglish keywords so Q13 (`"fridge"`, `"din"`, `"kholne"`) missed it. Caught by inspecting `retrieved_ids` in `results_mine.json`; fixed in B6 by updating `kb-011.txt` wording and adding Hinglish keywords to `kb-001`–`kb-005`.
- **PowerShell shell syntax slips (`&&` and nested quotes, B4/B6):** Used bash `&&` and nested escaped quotes inside PowerShell `python -c` commands. Caught from PowerShell parser/SyntaxError outputs; fixed by using `;` and clean single/double quote separation.

## 6. PART A: Product page and offer banner (LOCKED until I say "start Part A")

Do not read ahead and do not build any of this during Part B.

### Phase A1: Page and data
- Folder: `part_a/` with `index.html`, `style.css`, `app.js`, `products/` and `config/offer.json`.
- Plain HTML, CSS and JS. No frameworks.
- Product 1: **"Daily Brew Classic Cold Brew, 200 ml x 6 pack"**. Price Rs 540, MRP Rs 600. Three benefits, ingredients, how to serve, **4 FAQs**, and a reviews block, all with realistic made-up content.
- Product 2: **"Daily Brew Hazelnut Cold Brew"** in a second JSON file, rendered by the same template. This proves the template is reusable.
- All page content comes from JSON. No product text hard-coded in the HTML. Choose the product with a URL parameter, for example `?product=cold-brew-classic`.
- Calculate the discount percentage from price and MRP in code instead of typing it.
- FAQs as a simple accordion.

### Phase A2: Offer banner
- Driven by `config/offer.json`: banner text, optional code (for example "Flat 15% off with code BREW15"), `start` date, `end` date.
- The banner **hides itself automatically** outside those dates. Compare against the current date in JS.
- Add a simple way to test: allow a `?today=YYYY-MM-DD` override in the URL to prove that it hides before the start, shows during the offer, and hides after the end. Document it in the README.
- Handle edge cases: missing config, invalid dates, end date before start date -> banner stays hidden, no crash.

### Phase A3: Mobile-first
- Design at **375 px width first**, then add a media query for wider screens.
- No horizontal scroll, readable text sizes, tappable buttons (at least 44 px), images scale.
- Check at 375 px in browser dev tools and attach screenshots in the README.

### Phase A4: Bonus and docs
- README lines on releasing safely on a live online store: preview or staging theme first, test on mobile and slow networks, release to a small share of traffic or off-peak, keep the previous version so I can roll back in one step, and monitor errors and conversion after release.
- Update README with how to run Part A (open `index.html` with a simple local server, for example `python -m http.server`).

## 7. Final checklist before submission

- [ ] Part B runs from a fresh clone in under 5 minutes
- [ ] Results table is filled with real, measured numbers and the cost formula
- [ ] Hand-scored answers are saved and match the table
- [ ] Part A renders both products from JSON and the banner hides outside its dates
- [ ] 375 px layout looks good
- [ ] `CLAUDE.md`, `AI_NOTES.md`, `README.md`, `.env.example` all present
- [ ] `/ai-logs` has exported session transcripts
- [ ] No API keys anywhere in the repo or its git history
- [ ] 5-minute video: demo, results table, one AI mistake I caught
- [ ] Repo is public or shared with the company