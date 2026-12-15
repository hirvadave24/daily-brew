"""BM25 retrieval over kb/ entries with a medical-safety fallback rule."""

import glob
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

SAFETY_KB_ID = "kb-003"
MEDICAL_KEYWORDS = {
    "pregnant",
    "pregnancy",
    "heart",
    "cardiac",
    "medicine",
    "medicines",
    "medication",
    "medications",
    "doctor",
    "physician",
    "bp",
    "diabetes",
    "diabetic",
    "allergy",
    "allergic",
    "medical",
    # Hinglish medical terms
    "garbh",
    "garbhavati",
    "dil",
    "dawai",
    "dava",
    "dawa",
    "bimari",
    "bimar",
    "tabiyat",
}
MEDICAL_PHRASES = ("blood pressure",)

_RETRIEVER_CACHE: dict | None = None


def tokenize(text: str) -> list[str]:
    """Lowercase and split on non-letters for simple, explainable BM25 matching."""
    return re.findall(r"[a-z]+", text.lower())


def _parse_kb_file(path: str) -> dict:
    """Read one KB file, ignoring comment lines so source notes do not waste tokens."""
    lines = [
        line
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if not line.strip().startswith("#")
    ]
    clean_text = "\n".join(lines).strip()
    entry_id = Path(path).stem
    for line in lines:
        match = re.match(r"^-?\s*id:\s*(\S+)", line.strip())
        if match:
            entry_id = match.group(1)
            break
    return {"id": entry_id, "text": clean_text}


def _get_index() -> dict:
    """Load KB files and build the BM25 index once."""
    global _RETRIEVER_CACHE
    if _RETRIEVER_CACHE is not None:
        return _RETRIEVER_CACHE

    entries = [_parse_kb_file(p) for p in sorted(glob.glob("kb/*"))]
    corpus = [tokenize(entry["text"]) for entry in entries]
    bm25 = BM25Okapi(corpus)
    by_id = {entry["id"]: entry for entry in entries}
    _RETRIEVER_CACHE = {"entries": entries, "bm25": bm25, "by_id": by_id}
    return _RETRIEVER_CACHE


def reset_index() -> None:
    """Clear the cached BM25 index (used after KB updates in Phase B6)."""
    global _RETRIEVER_CACHE
    _RETRIEVER_CACHE = None


def looks_medical(question: str) -> bool:
    """Return True if the question mentions medical or pregnancy keywords."""
    lowered = question.lower()
    if any(phrase in lowered for phrase in MEDICAL_PHRASES):
        return True
    return any(tok in MEDICAL_KEYWORDS for tok in tokenize(lowered))


def retrieve(question: str, top_k: int = 3) -> list[dict]:
    """Return the top_k KB entries for a question, enforcing medical safety kb-003."""
    index = _get_index()
    entries = index["entries"]
    scores = index["bm25"].get_scores(tokenize(question))

    ranked = sorted(range(len(entries)), key=lambda i: scores[i], reverse=True)
    selected = [entries[i] for i in ranked[:top_k]]

    # Safety rule: always include kb-003 when a question looks medical.
    if looks_medical(question):
        selected_ids = {entry["id"] for entry in selected}
        if SAFETY_KB_ID not in selected_ids and SAFETY_KB_ID in index["by_id"]:
            selected = selected[: max(0, top_k - 1)] + [index["by_id"][SAFETY_KB_ID]]

    return selected
