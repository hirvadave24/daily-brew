# baseline.py: the naive version. Sends the WHOLE knowledge base every time.
import glob, time, json

def load_kb():
    text = ""
    for path in sorted(glob.glob("kb/*"))    :
        text += open(path, encoding="utf-8").read() + "\n"
    return text


SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew
coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.
KNOWLEDGE BASE:
{kb}
"""


from brewbuddy.llm import call_llm, get_last_call_meta
from brewbuddy.runner import load_results, save_results


def answer(question):
    kb = load_kb()
    start = time.time()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return {"question": question, "answer": text,
    "input_tokens": tok_in, "output_tokens": tok_out,
    "latency_s": round(time.time() - start, 2)} 

if __name__ == "__main__":
    questions = [
        q.strip()
        for q in open("eval/questions.txt", encoding="utf-8")
        if q.strip()
    ]
    results = load_results("results_baseline.json")
    done = {row["question"] for row in results}

    for idx, q in enumerate(questions, start=1):
        if q in done:
            print(f"[{idx}/{len(questions)}] skipping (already done): {q[:50]}")
            continue
        row = answer(q)
        meta = get_last_call_meta()
        if meta is not None:
            # Exclude retry backoff waits from recorded latency.
            row["latency_s"] = round(meta["attempt_latency_s"], 2)
        results.append(row)
        save_results("results_baseline.json", results)
        print(f"[{idx}/{len(questions)}] saved ({row['latency_s']}s)")

    print("done:", len(results), "questions")