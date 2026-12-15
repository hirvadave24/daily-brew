"""Central configuration for Brew Buddy (models, pricing, timeouts, and exchange rate)."""

# Same model and thinking settings for Baseline and Mine so retrieval is isolated.
MODEL_ID = "gemini-3.5-flash-lite"
TEMPERATURE = 0
THINKING_LEVEL = "LOW"

# Request timeout and retry policy for free-tier rate limits / transient errors.
REQUEST_TIMEOUT_SECONDS = 120
MAX_RETRIES = 3

# Standard paid pricing in USD per 1M tokens (checked 2026-12-15 on official page).
INPUT_PRICE_PER_M_USD = 0.30
OUTPUT_PRICE_PER_M_USD = 2.50
PRICES_CHECKED_DATE = "2026-12-15"

# Approximate USD to INR exchange rate (checked 2026-12-15).
USD_TO_INR = 92.6

# Per-call token and attempt-latency breakdown shared by baseline and mine.
USAGE_LOG_PATH = "results/usage_log.jsonl"
