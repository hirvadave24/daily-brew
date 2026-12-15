"""Resumable runner for the retrieval-based Brew Buddy assistant."""

from brewbuddy.assistant import answer_question
from brewbuddy.runner import load_results, save_results


def main() -> None:
    """Run all evaluation questions with retrieval, saving after each question."""
    with open("eval/questions.txt", encoding="utf-8") as f:
        questions = [line.strip() for line in f if line.strip()]

    results = load_results("results_mine.json")
    done = {row["question"] for row in results}

    for idx, question in enumerate(questions, start=1):
        if question in done:
            print(f"[{idx}/{len(questions)}] skipping (already done): {question[:50]}")
            continue
        row = answer_question(question)
        results.append(row)
        save_results("results_mine.json", results)
        print(f"[{idx}/{len(questions)}] saved ({row['latency_s']}s, kb={row['retrieved_ids']})")

    print("done:", len(results), "questions")


if __name__ == "__main__":
    main()

