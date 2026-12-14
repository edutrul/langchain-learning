"""Inspect branch ranks before reading the graph."""
import argparse
from retrieval import rank, search

parser = argparse.ArgumentParser()
parser.add_argument("--query", help="Free text uses live local Ollama embeddings")
args = parser.parse_args()
hits = rank(args.query, live=True) if args.query else search("disability pension")
for hit in hits[:3]:
    scores = hit["retrieval"]
    print(hit["id"], "BM25", scores.get("bm25", {}).get("rank"),
          "cosine", scores.get("cosine", {}).get("rank"), "RRF", round(scores["rrf"], 6))
    print(hit["location"], "«" + hit["passage"] + "»")
