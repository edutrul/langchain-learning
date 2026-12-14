"""Rank page excerpts. Only the fixed catalogue can supply answer evidence."""
import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path

os.environ["LANGSMITH_TRACING"] = os.environ["LANGCHAIN_TRACING_V2"] = "false"

import numpy as np
from langchain_core.runnables import RunnableLambda, RunnableParallel
from rank_bm25 import BM25Okapi

ROOT = Path(__file__).resolve().parent
ROWS = json.loads((ROOT / "sources.json").read_text())
CASES = [row for row in ROWS if row["kind"] == "jurisprudence"]
BY_TOPIC = {row["topic"]: row for row in ROWS}
MODEL = "nomic-embed-text:v1.5"
LOCAL = "http://127.0.0.1:11434"
# Search hints are authored metadata. They are never quoted as evidence.
HINTS = {
    "reparador": "arbitrary detention privación arbitraria",
    "restringido": "movement obstacles locomoción obstáculos",
    "preventivo": "imminent threat amenaza inminente",
    "correctivo": "prison conditions condiciones penas",
    "traslativo": "judicial delay mora proceso",
    "instructivo": "missing detainee paradero desaparecida",
    "innovativo": "recurrence repitan futuro",
    "connected rights": "derechos conexos",
    "sentencing": "determinación pena graduación",
    "suspended sentence": "suspensión ejecución pena",
    "pension amount": "suma específica pensión",
    "direct connection": "conexión directa",
    "disability pension": "pensión invalidez",
    "occupational diseases": "enfermedades profesionales",
}


def normalize(text):
    plain = unicodedata.normalize("NFD", text.lower())
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in plain if not unicodedata.combining(c))))


def embeddings():
    from langchain_ollama import OllamaEmbeddings
    return OllamaEmbeddings(model=MODEL, base_url=LOCAL, client_kwargs={"timeout": 90})


def queries():
    return [topic + " " + hint for topic, hint in HINTS.items()]


def documents():
    return [row["passage"] for row in CASES]


def fingerprint():
    return hashlib.sha256(json.dumps([MODEL, documents(), queries()]).encode()).hexdigest()


def build_index():
    # Freeze real model vectors so the demo can run with no inference server.
    model = embeddings()
    vectors = model.embed_documents(["search_document: " + text for text in documents()])
    searches = model.embed_documents(["search_query: " + text for text in queries()])
    np.savez_compressed(ROOT / "vectors.npz", fingerprint=fingerprint(),
                        documents=np.array(vectors, dtype="float32"),
                        searches=np.array(searches, dtype="float32"))


def lexical(query):
    corpus = [normalize(text).split() for text in documents()]
    scores = BM25Okapi(corpus).get_scores(normalize(query).split())
    return {row["id"]: float(score) for row, score in zip(CASES, scores) if score > 0}


def semantic(query, live=False):
    with np.load(ROOT / "vectors.npz", allow_pickle=False) as cache:
        if cache["fingerprint"].item() != fingerprint():
            raise ValueError("Rebuild the index after editing sources")
        matrix = cache["documents"]
        if live:
            vector = np.array(embeddings().embed_query("search_query: " + query))
        else:
            vector = cache["searches"][queries().index(query)]
    norms = np.linalg.norm(matrix, axis=1) * np.linalg.norm(vector)
    scores = (matrix @ vector) / norms
    return {row["id"]: float(score) for row, score in zip(CASES, scores)}


def fuse(branches):
    results = {}
    for branch, scores in branches.items():
        ordered = sorted(scores, key=lambda key: (-scores[key], key))
        for rank, key in enumerate(ordered[:5], 1):
            metadata = results.setdefault(key, {"rrf": 0.0})
            metadata[branch] = {"rank": rank, "score": scores[key]}
            metadata["rrf"] += 1 / (60 + rank)
    return sorted(results.items(), key=lambda pair: (-pair[1]["rrf"], pair[0]))


def search(topic, live=False):
    query = topic + " " + HINTS[topic]
    return rank(query, live)


def rank(query, live):
    # Free-form searches can explore candidates without authorizing a draft.
    branches = RunnableParallel(bm25=lexical, cosine=lambda text: semantic(text, live))
    pipeline = branches | RunnableLambda(fuse)
    ranked = pipeline.invoke(query)
    sources = {row["id"]: row for row in CASES}
    return [{**sources[key], "retrieval": {**scores, "query": query, "model": MODEL,
             "query_mode": "live" if live else "cached"}} for key, scores in ranked]


if __name__ == "__main__":
    build_index()
