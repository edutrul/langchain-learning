"""Candidate discovery across staged TC pages. No page is promoted automatically."""
import hashlib
import json
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from etl import CACHE, PDF, ROOT
from retrieval import MODEL, embeddings, fuse, normalize

INDEX = CACHE / "pages.npz"
QUERIES = json.loads((ROOT / "page-queries-v1.json").read_text())
STOP = set("el la los las de del en por al a y un una que su para".split())


def tokens(text):
    return [word for word in normalize(text).split() if word not in STOP]


def read_pages(folder):
    pages = {}
    for path in sorted(folder.glob("*.json")):
        record = json.loads(path.read_text())
        url = record["url"]
        match = PDF.fullmatch(url)
        if not match or Path(url).stem != path.stem or match[2] != record["family"]:
            raise ValueError("Check staged identity: " + path.name)
        for number, body in record["pages"].items():
            key = path.stem + "#" + number
            pages[key] = {"url": url, "page": int(number), "family": record["family"],
                          "sha256": record["sha256"], "retrieved_at": record["retrieved_at"],
                          "text": body}
    if not pages:
        raise ValueError("Run etl.py --catalogue first")
    return pages


def signature(pages):
    data = json.dumps([MODEL, pages, QUERIES], sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()


def build():
    pages = read_pages(CACHE)
    model = embeddings()
    vectors = []
    texts = ["search_document: " + row["text"] for row in pages.values()]
    for offset in range(0, len(texts), 12):
        batch = texts[offset:offset + 12]
        vectors.extend(model.embed_documents(batch))
        print("Embedded", len(vectors), "/", len(texts), flush=True)
    queries = model.embed_documents(["search_query: " + row["query"] for row in QUERIES])
    # Replace the previous index only after every embedding request succeeds.
    temporary = INDEX.with_suffix(".building.npz")
    np.savez_compressed(temporary, signature=signature(pages),
                        vectors=np.array(vectors, dtype="float32"),
                        queries=np.array(queries, dtype="float32"))
    temporary.replace(INDEX)


def load():
    pages = read_pages(CACHE)
    with np.load(INDEX, allow_pickle=False) as data:
        if data["signature"].item() != signature(pages):
            raise ValueError("Staged pages or evaluation queries changed. Run cli.py index-pages")
        return pages, data["vectors"], data["queries"]


def select(pages, query, family):
    # Filter before ranking so the other remedy cannot consume any top-five slots.
    positions = [i for i, page in enumerate(pages.values())
                 if family is None or page["family"] == family]
    keys = list(pages)
    selected = [keys[i] for i in positions]
    if not selected or not tokens(query):
        raise ValueError("Need candidate pages and meaningful search terms")
    corpus = [tokens(pages[key]["text"]) for key in selected]
    lexical = BM25Okapi(corpus).get_scores(tokens(query))
    scores = {key: float(score) for key, score in zip(selected, lexical) if score > 0}
    return positions, selected, scores


def rankings(pages, matrix, query, vector, family=None):
    positions, selected, scores = select(pages, query, family)
    documents = matrix[positions]
    norms = np.linalg.norm(documents, axis=1) * np.linalg.norm(vector)
    if not np.all(np.isfinite(norms) & (norms > 0)):
        raise ValueError("Invalid embedding")
    cosine = (documents @ vector) / norms
    branches = {
        "bm25": scores,
        "cosine": {key: float(score) for key, score in zip(selected, cosine)},
    }
    results = {}
    for name, scores in branches.items():
        results[name] = sorted(scores, key=lambda key: (-scores[key], key))[:5]
    fused = fuse(branches)
    results["rrf"] = [key for key, metadata in fused[:5]]
    return results, dict(fused)


def search_pages(query, family, method):
    if method == "bm25":
        pages = read_pages(CACHE)
        _, _, lexical = select(pages, query, family)
        keys = sorted(lexical, key=lambda key: (-lexical[key], key))[:5]
        print("Discovery only | offline BM25 |", query)
        for key in keys:
            row = pages[key]
            print(key, row["url"] + "#page=" + str(row["page"]), lexical[key])
        return
    pages, matrix, cached = load()
    known = [row["query"] for row in QUERIES]
    if query in known:
        vector = cached[known.index(query)]
        mode = "cached"
    else:
        vector = np.array(embeddings().embed_query("search_query: " + query))
        mode = "local Ollama"
    results, scores = rankings(pages, matrix, query, vector, family)
    print("Discovery only |", mode, "|", method, "|", query)
    for key in results[method]:
        # Keep public party names out of the terminal. Inspect the actual PDF.
        row = pages[key]
        print(key, row["url"] + "#page=" + str(row["page"]), json.dumps(scores[key]))


def benchmark():
    pages, matrix, queries = load()
    ranks = {"bm25": [], "cosine": [], "rrf": []}
    print(len(pages), "pages,", len({p["url"] for p in pages.values()}), "decisions")
    print("Target | BM25 | cosine | RRF (0 means outside top five)")
    for example, vector in zip(QUERIES, queries, strict=True):
        target = example["target"]
        if target not in pages:
            raise ValueError("Missing target: " + target)
        results, scores = rankings(pages, matrix, example["query"], vector)
        for name, keys in results.items():
            rank = keys.index(target) + 1 if target in keys else 0
            ranks[name].append(rank)
        print(target, *(values[-1] for values in ranks.values()))
    for name, values in ranks.items():
        hits = sum(rank > 0 for rank in values)
        reciprocal = sum(1 / rank for rank in values if rank) / len(values)
        print(name, "top1", values.count(1), "top5", hits, "/", len(values),
              "MRR@5", round(reciprocal, 3))
