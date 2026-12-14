"""Compare page and passage retrieval without changing the answer graph."""
import hashlib
import json
import re

import numpy as np
from rank_bm25 import BM25Okapi

import pages
from retrieval import ROOT, embeddings, fuse, normalize

INDEX = pages.CACHE / "passages.npz"
PROBES = json.loads((ROOT / "passage-queries-v1.json").read_text())
WIDTH = 100
OVERLAP = 25


def windows(key, text, width=WIDTH, overlap=OVERLAP):
    """Half-open character ranges in the whitespace-normalized PDF page."""
    if not 0 <= overlap < width:
        raise ValueError("Overlap must be smaller than the window")
    words = list(re.finditer(r"\S+", text))
    for first in range(0, len(words), width - overlap):
        last = min(first + width, len(words))
        start = words[first].start()
        end = words[last - 1].end()
        yield {"key": key, "start": start, "end": end, "text": text[start:end]}
        if last == len(words):
            break


def split(records):
    parts = []
    for key, record in records.items():
        parts.extend(windows(key, record["text"]))
    return parts


def signature(records, parts):
    offsets = [(p["key"], p["start"], p["end"]) for p in parts]
    payload = [pages.signature(records), offsets, PROBES]
    return hashlib.sha256(json.dumps(payload).encode()).hexdigest()


def build():
    records, _, _ = pages.load()
    parts = split(records)
    model = embeddings()
    vectors = []
    for offset in range(0, len(parts), 24):
        batch = parts[offset:offset + 24]
        texts = ["search_document: " + part["text"] for part in batch]
        vectors.extend(model.embed_documents(texts))
        print("Embedded", len(vectors), "/", len(parts), flush=True)
    queries = model.embed_documents(["search_query: " + row["query"] for row in PROBES])
    temporary = INDEX.with_suffix(".building.npz")
    np.savez_compressed(temporary, signature=signature(records, parts),
                        vectors=np.array(vectors, dtype="float32"),
                        queries=np.array(queries, dtype="float32"))
    temporary.replace(INDEX)


def load():
    records, page_vectors, old_queries = pages.load()
    parts = split(records)
    with np.load(INDEX, allow_pickle=False) as data:
        if data["signature"].item() != signature(records, parts):
            raise ValueError("Run cli.py index-passages to refresh the passage index")
        return records, page_vectors, old_queries, parts, data["vectors"], data["queries"]


def best_per_page(parts, scores, positive=False):
    # Overlapping passages from a long page get only one vote per branch.
    winners = {}
    for part, score in zip(parts, scores, strict=True):
        if positive and score <= 0:
            continue
        key = part["key"]
        if key not in winners or score > winners[key]["score"]:
            winners[key] = {"score": float(score), "start": part["start"], "end": part["end"]}
    return winners


def lexical_candidates(parts, query, family):
    if not pages.tokens(query):
        raise ValueError("Use a query with meaningful terms")
    positions = [i for i, part in enumerate(parts)
                 if family is None or part["key"].split("#")[0].endswith("-" + family)]
    if not positions:
        raise ValueError("No passages for this family")
    selected = [parts[i] for i in positions]
    corpus = [pages.tokens(part["text"]) for part in selected]
    lexical = BM25Okapi(corpus).get_scores(pages.tokens(query))
    return positions, selected, best_per_page(selected, lexical, positive=True)


def rank(parts, matrix, query, vector, family=None):
    positions, selected, lexical = lexical_candidates(parts, query, family)
    documents = matrix[positions]
    norms = np.linalg.norm(documents, axis=1) * np.linalg.norm(vector)
    if not np.all(np.isfinite(norms) & (norms > 0)):
        raise ValueError("Invalid embedding")
    cosine = (documents @ vector) / norms
    winners = {"bm25": lexical,
               "cosine": best_per_page(selected, cosine)}
    branches = {}
    results = {}
    for name, hits in winners.items():
        scores = {key: hit["score"] for key, hit in hits.items()}
        branches[name] = scores
        results[name] = sorted(scores, key=lambda key: (-scores[key], key))[:5]
    fused = fuse(branches)
    results["rrf"] = [key for key, metadata in fused[:5]]
    return results, winners, dict(fused)


def display_text(page, hit):
    # Keep raw offsets for evidence, but never print terminal control characters.
    text = page["text"][hit["start"]:hit["end"]]
    print("".join(char if char.isprintable() else " " for char in text))


def search(query, family, method, show_text=False):
    if method == "bm25":
        records = pages.read_pages(pages.CACHE)
        _, _, hits = lexical_candidates(split(records), query, family)
        print("Candidates only | offline passage BM25")
        for key in sorted(hits, key=lambda k: (-hits[k]["score"], k))[:5]:
            hit = hits[key]
            page = records[key]
            print(key, page["url"] + "#page=" + str(page["page"]), hit)
            if show_text:
                display_text(page, hit)
        return
    records, _, old, parts, matrix, new = load()
    cached = {row["query"]: vector for row, vector in zip(pages.QUERIES, old, strict=True)}
    cached.update({row["query"]: vector for row, vector in zip(PROBES, new, strict=True)})
    vector = cached.get(query)
    if vector is None:
        vector = np.array(embeddings().embed_query("search_query: " + query))
    results, winners, fused = rank(parts, matrix, query, vector, family)
    print("Candidates only |", method, "|", "cached" if query in cached else "Ollama")
    for key in results[method]:
        page = records[key]
        print(key, page["url"] + "#page=" + str(page["page"]))
        printed = set()
        for branch in ("bm25", "cosine"):
            if branch in fused[key]:
                hit = winners[branch][key]
                print(" ", branch, "rank", fused[key][branch]["rank"],
                      "characters", hit["start"], "to", hit["end"], "(exclusive)")
                if show_text and hit["start"] not in printed:
                    display_text(page, hit)
                    printed.add(hit["start"])
        print("  RRF", round(fused[key]["rrf"], 6))


def targets(records, example):
    if "target" in example:
        if example["target"] not in records:
            raise ValueError("Missing target page")
        return {example["target"]}
    phrase = normalize(example["phrase"])
    matches = {key for key, record in records.items()
               if " " + phrase + " " in " " + normalize(record["text"]) + " "}
    if not matches:
        raise ValueError("Missing target phrase: " + phrase)
    return matches


def first_hit(keys, expected):
    for position, key in enumerate(keys[:5], 1):
        if key in expected:
            return position
    return 0


def benchmark():
    records, page_vectors, old, parts, matrix, new = load()
    print(len(records), "pages,", len(parts), "passages")
    for title, dataset, vectors in [("Original", pages.QUERIES, old), ("Phrase", PROBES, new)]:
        print(title, "| page BM25 cosine RRF | passage BM25 cosine RRF")
        ranks = {}
        for example, vector in zip(dataset, vectors, strict=True):
            query = example["query"]
            whole, _ = pages.rankings(records, page_vectors, query, vector)
            short, _, _ = rank(parts, matrix, query, vector)
            # Labels enter only after ranking. Neither retriever sees the targets.
            expected = targets(records, example)
            for size, results in [("page", whole), ("passage", short)]:
                for method, keys in results.items():
                    ranks.setdefault((size, method), []).append(first_hit(keys, expected))
            print(example.get("target") or example["phrase"], *(rows[-1] for rows in ranks.values()))
        for (size, method), rows in ranks.items():
            hits = sum(position > 0 for position in rows)
            mrr = sum(1 / position for position in rows if position) / len(rows)
            print(size, method, "top1", rows.count(1), "top5", hits, "/", len(rows),
                  "MRR@5", round(mrr, 3))
