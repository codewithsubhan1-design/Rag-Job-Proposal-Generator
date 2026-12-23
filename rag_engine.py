from pathlib import Path
import json

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
KB_PATH = BASE_DIR / "knowledge_base" / "knowledge.json"


def load_knowledge():
    """Load the local JSON knowledge base and validate its basic structure."""
    if not KB_PATH.exists():
        raise FileNotFoundError(f"Knowledge base not found: {KB_PATH}")
    with KB_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("knowledge.json must contain a JSON list of records.")
    return data


def _document_text(item):
    skills = item.get("skills", [])
    tags = item.get("tags", [])
    return " ".join([
        str(item.get("title", "")),
        str(item.get("content", "")),
        " ".join(str(value) for value in skills),
        " ".join(str(value) for value in tags),
    ])


def retrieve(job_text, top_k=3):
    """Return the top matching knowledge records using TF-IDF + cosine similarity."""
    docs = load_knowledge()
    if not docs:
        return []
    corpus = [_document_text(item) for item in docs]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(corpus + [job_text])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    ranked = scores.argsort()[::-1][:max(1, int(top_k))]

    results = []
    for index in ranked:
        record = dict(docs[int(index)])
        record["score"] = round(float(scores[int(index)]), 4)
        results.append(record)
    return results
