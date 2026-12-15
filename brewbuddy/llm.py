"""Thin Gemini wrapper with thinking-token accounting, bounded timeouts, retries, and JSONL logging."""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from brewbuddy.config import (
    MAX_RETRIES,
    MODEL_ID,
    REQUEST_TIMEOUT_SECONDS,
    TEMPERATURE,
    THINKING_LEVEL,
    USAGE_LOG_PATH,
)

_CLIENT = None
_LAST_CALL_META: dict | None = None
_RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}


def get_last_call_meta() -> dict | None:
    """Return metadata (including attempt_latency_s without backoff) from the last call_llm."""
    return _LAST_CALL_META


def _get_client() -> genai.Client:
    """Create and reuse one Gemini client with explicit timeout and SDK retries disabled."""
    global _CLIENT
    if _CLIENT is not None:
        return _CLIENT

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to .env before running.")

    # Disable hidden SDK retries (attempts=1) so our retry loop controls backoff
    # and measures only the final attempt's latency. HttpOptions timeout is in ms.
    http_options = types.HttpOptions(
        timeout=REQUEST_TIMEOUT_SECONDS * 1000,
        retry_options=types.HttpRetryOptions(attempts=1),
    )
    _CLIENT = genai.Client(api_key=api_key, http_options=http_options)
    return _CLIENT


def _append_usage_log(record: dict) -> None:
    """Append one call's token and latency breakdown to USAGE_LOG_PATH."""
    path = Path(USAGE_LOG_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def _log_failure(
    label: str,
    model_id: str,
    retries: int,
    http_status: int | None,
    error: str,
    attempt_latency_s: float,
) -> None:
    """Record a failed API call in USAGE_LOG_PATH."""
    _append_usage_log({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "label": label,
        "model": model_id,
        "thinking_level": THINKING_LEVEL,
        "retries": retries,
        "http_status": http_status,
        "error": error,
        "attempt_latency_s": attempt_latency_s,
        "input_tokens": 0,
        "visible_output_tokens": 0,
        "thinking_tokens": 0,
        "output_tokens": 0,
        "total_token_count": 0,
    })


def _generate_with_retry(
    client: genai.Client,
    model_id: str,
    user: str,
    config: types.GenerateContentConfig,
    label: str,
) -> tuple[types.GenerateContentResponse, int, float, int, str | None]:
    """Run generate_content with bounded retries; return (response, retries, attempt_latency_s, status, last_error)."""
    backoff_seconds = 2
    last_error: str | None = None

    for attempt in range(MAX_RETRIES + 1):
        # Reset timer per attempt so retry backoff and failed attempts are excluded.
        attempt_start = time.perf_counter()
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=user,
                config=config,
            )
            attempt_latency_s = round(time.perf_counter() - attempt_start, 3)
            http_status = getattr(getattr(response, "sdk_http_response", None), "status_code", None) or 200
            return response, attempt, attempt_latency_s, http_status, last_error
        except errors.APIError as exc:
            attempt_latency_s = round(time.perf_counter() - attempt_start, 3)
            status = getattr(exc, "code", None)
            last_error = f"APIError({status}): {str(exc)[:200]}"
            is_retryable = status in _RETRYABLE_STATUS_CODES
            if not is_retryable or attempt == MAX_RETRIES:
                _log_failure(label, model_id, attempt, status, last_error, attempt_latency_s)
                raise
        except Exception as exc:
            attempt_latency_s = round(time.perf_counter() - attempt_start, 3)
            err_name = type(exc).__name__
            is_transient = isinstance(exc, (TimeoutError, OSError)) or any(
                k in err_name for k in ("Timeout", "Transport", "Connect", "Network", "ReadError")
            )
            if not is_transient:
                raise
            last_error = f"{err_name}: {str(exc)[:200]}"
            if attempt == MAX_RETRIES:
                _log_failure(label, model_id, attempt, None, last_error, attempt_latency_s)
                raise

        time.sleep(backoff_seconds)
        backoff_seconds *= 2

    raise RuntimeError("Unreachable retry loop exit")


def call_llm_detailed(
    system: str,
    user: str,
    label: str = "baseline",
    model_id: str | None = None,
) -> dict:
    """Call Gemini and return answer text, token counts, retries, status, and final attempt latency."""
    active_model = model_id or MODEL_ID
    client = _get_client()
    thinking_enum = getattr(types.ThinkingLevel, THINKING_LEVEL)
    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=TEMPERATURE,
        thinking_config=types.ThinkingConfig(thinking_level=thinking_enum),
    )

    response, retries, attempt_latency_s, http_status, last_error = _generate_with_retry(
        client, active_model, user, config, label
    )
    usage = response.usage_metadata

    # Thoughts token count can be None when the model uses zero thinking tokens.
    input_tokens = (usage.prompt_token_count if usage else 0) or 0
    visible_output_tokens = (usage.candidates_token_count if usage else 0) or 0
    thinking_tokens = (usage.thoughts_token_count if usage else 0) or 0
    output_tokens = visible_output_tokens + thinking_tokens
    total_tokens = (usage.total_token_count if usage else 0) or (input_tokens + output_tokens)

    _append_usage_log({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "label": label,
        "model": active_model,
        "thinking_level": THINKING_LEVEL,
        "retries": retries,
        "http_status": http_status,
        "error": last_error,
        "attempt_latency_s": attempt_latency_s,
        "input_tokens": input_tokens,
        "visible_output_tokens": visible_output_tokens,
        "thinking_tokens": thinking_tokens,
        "output_tokens": output_tokens,
        "total_token_count": total_tokens,
    })

    global _LAST_CALL_META
    _LAST_CALL_META = {
        "answer": (response.text or "").strip(),
        "input_tokens": input_tokens,
        "visible_output_tokens": visible_output_tokens,
        "thinking_tokens": thinking_tokens,
        "output_tokens": output_tokens,
        "retries": retries,
        "http_status": http_status,
        "error": last_error,
        "attempt_latency_s": attempt_latency_s,
    }
    return _LAST_CALL_META


def call_llm(system: str, user: str, label: str = "baseline") -> tuple[str, int, int]:
    """Compatibility wrapper returning (answer_text, input_tokens, output_tokens)."""
    result = call_llm_detailed(system, user, label=label)
    return result["answer"], result["input_tokens"], result["output_tokens"]
