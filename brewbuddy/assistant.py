"""Cheaper retrieval-backed Brew Buddy assistant."""

from brewbuddy.llm import call_llm_detailed
from brewbuddy.retrieval import retrieve

# Identical wording to baseline.py so the comparison measures retrieval only.
SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew
coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.
KNOWLEDGE BASE:
{kb}
"""

ORDER_STATUS_PATTERNS = (
    "where is my order",
    "order hasn't arrived",
    "order has not arrived",
    "order nahi aaya",
    "order abhi tak nahi aaya",
    "delivery kab tak",
)
ORDER_HANDOFF_REPLY = (
    "Please share your order number and I'll hand you over to the support team to check on your delivery."
)


def is_order_status_question(question: str) -> bool:
    """Detect simple order-status questions for the optional zero-token shortcut."""
    lowered = question.lower()
    return any(pattern in lowered for pattern in ORDER_STATUS_PATTERNS)


def answer_question(
    question: str,
    top_k: int = 3,
    skip_order_llm: bool = False,
    label: str = "mine",
) -> dict:
    """Retrieve top_k KB entries, call Gemini, and return result + retrieved KB IDs."""
    if skip_order_llm and is_order_status_question(question):
        return {
            "question": question,
            "answer": ORDER_HANDOFF_REPLY,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": 0.0,
            "retrieved_ids": [],
        }

    entries = retrieve(question, top_k=top_k)
    kb_text = "\n".join(entry["text"] for entry in entries)
    res = call_llm_detailed(SYSTEM_PROMPT.format(kb=kb_text), question, label=label)

    return {
        "question": question,
        "answer": res["answer"],
        "input_tokens": res["input_tokens"],
        "output_tokens": res["output_tokens"],
        "latency_s": round(res["attempt_latency_s"], 2),
        "retrieved_ids": [entry["id"] for entry in entries],
    }
