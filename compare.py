"""Compute cost, token, and latency comparison and generate a blank hand-scoring sheet."""

import json
from pathlib import Path

from brewbuddy.config import (
    INPUT_PRICE_PER_M_USD,
    MODEL_ID,
    OUTPUT_PRICE_PER_M_USD,
    PRICES_CHECKED_DATE,
    USAGE_LOG_PATH,
    USD_TO_INR,
)


def compute_metrics(rows: list[dict]) -> dict:
    """Return average input/output tokens, INR cost per 1,000 questions, and avg latency."""
    count = len(rows)
    if count == 0:
        raise ValueError("Cannot compute metrics on an empty results list.")

    avg_in = sum(r["input_tokens"] for r in rows) / count
    avg_out = sum(r["output_tokens"] for r in rows) / count
    avg_lat = sum(r["latency_s"] for r in rows) / count

    cost_per_q_usd = (
        avg_in * INPUT_PRICE_PER_M_USD + avg_out * OUTPUT_PRICE_PER_M_USD
    ) / 1_000_000
    cost_per_1000_inr = cost_per_q_usd * 1000 * USD_TO_INR

    return {
        "count": count,
        "avg_input_tokens": round(avg_in, 1),
        "avg_output_tokens": round(avg_out, 1),
        "cost_per_1000_inr": round(cost_per_1000_inr, 2),
        "avg_latency_s": round(avg_lat, 2),
    }


def load_final_usage_rows(label: str, expected_count: int) -> list[dict]:
    """Load the latest expected_count successful MODEL_ID log rows for a given label.

    Excludes test calls (e.g. test_say_hi) and old-model outage rows.
    """
    path = Path(USAGE_LOG_PATH)
    if not path.exists():
        return []

    matching = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if (
            row.get("model") == MODEL_ID
            and row.get("label") == label
            and row.get("http_status") == 200
        ):
            matching.append(row)

    return matching[-expected_count:] if expected_count else matching


def _escape_md_cell(text: str) -> str:
    """Collapse newlines and escape pipes so markdown table rows stay single-line."""
    return text.replace("\r\n", " ").replace("\n", " ").replace("|", "\\|").strip()


def write_scoring_sheet(
    questions: list[str],
    expected: list[str],
    baseline_rows: list[dict],
    mine_rows: list[dict],
    out_path: str = "results/scoring_sheet.md",
) -> None:
    """Write a markdown scoring table with empty Good/Bad columns for manual review."""
    lines = [
        "# Manual Scoring Sheet",
        "",
        "Fill in `Good` or `Bad` against the `Expected` column. Do not edit `eval/expected.md`.",
        "",
        "| # | Question | Expected | Baseline Answer | Mine Answer | Baseline (Good/Bad) | Mine (Good/Bad) |",
        "|---|---|---|---|---|---|---|",
    ]
    for idx, (q, exp, b, m) in enumerate(zip(questions, expected, baseline_rows, mine_rows), start=1):
        lines.append(
            f"| {idx} | {_escape_md_cell(q)} | {_escape_md_cell(exp)} | "
            f"{_escape_md_cell(b['answer'])} | {_escape_md_cell(m['answer'])} | | |"
        )

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Print metrics comparison, check filtered usage logs, and emit scoring_sheet.md."""
    questions = [l.strip() for l in Path("eval/questions.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    expected = [l.strip() for l in Path("eval/expected.md").read_text(encoding="utf-8").splitlines() if l.strip()]
    baseline_rows = json.loads(Path("results_baseline.json").read_text(encoding="utf-8"))
    mine_rows = json.loads(Path("results_mine.json").read_text(encoding="utf-8"))

    versions = [("Baseline", baseline_rows, "baseline")]
    before_path = Path("results/results_mine_before_fix.json")
    if before_path.exists():
        versions.append(("Mine (before fix)", json.loads(before_path.read_text(encoding="utf-8")), None))
    versions.append(("Mine" if not before_path.exists() else "Mine (after fix)", mine_rows, "mine"))

    print(
        f"Model: {MODEL_ID} | Prices checked {PRICES_CHECKED_DATE}: "
        f"${INPUT_PRICE_PER_M_USD}/1M in, ${OUTPUT_PRICE_PER_M_USD}/1M out | "
        f"USD->INR: {USD_TO_INR}"
    )
    print()
    print("| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | Good answers (out of 15) |")
    print("|---|---|---|---|---|---|")
    for name, rows, log_label in versions:
        m = compute_metrics(rows)
        print(
            f"| {name} | {m['avg_input_tokens']} | {m['avg_output_tokens']} | "
            f"{m['cost_per_1000_inr']} | {m['avg_latency_s']} | (score by hand) |"
        )
        if log_label:
            logs = load_final_usage_rows(log_label, len(rows))
            if logs:
                vis = sum(r["visible_output_tokens"] for r in logs)
                thk = sum(r["thinking_tokens"] for r in logs)
                ret = sum(r["retries"] for r in logs)
                print(
                    f"  -> usage_log ({len(logs)} {MODEL_ID} '{log_label}' rows): "
                    f"visible_out={vis}, thinking_out={thk}, total_retries={ret}"
                )

    write_scoring_sheet(questions, expected, baseline_rows, mine_rows)
    print("\nWrote results/scoring_sheet.md")


if __name__ == "__main__":
    main()

