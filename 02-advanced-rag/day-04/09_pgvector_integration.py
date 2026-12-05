"""Purpose: connect Chonkie, real local embeddings and pgvector to BaseRetriever.

Run the isolated compose lab first (see README). This script only inserts
synthetic data into a session-local TEMP table, never an existing corpus.
Its temporary table disappears on commit/connection close. No chat generation.
"""

import os
from pathlib import Path

import numpy as np
import psycopg
from chonkie import TokenChunker
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.retrievers import BaseRetriever
from langchain_ollama import OllamaEmbeddings
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb
from pydantic import Field


class PgvectorRetriever(BaseRetriever):
    """Adapt this session's native SQL rows to LangChain Document results."""

    # exclude/repr=False avoid serializing or displaying connection details.
    connection: psycopg.Connection = Field(exclude=True, repr=False)
    embeddings: Embeddings = Field(exclude=True, repr=False)
    k: int = Field(default=2, ge=1)

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        vector = np.array(self.embeddings.embed_query(query))
        # Values are BOUND parameters. The table name is fixed, not user input.
        rows = self.connection.execute(
            "SELECT id, content, metadata, embedding <=> %s AS distance "
            "FROM day04_chunks ORDER BY distance, id LIMIT %s",
            (vector, self.k),
        ).fetchall()
        return [
            Document(id=row[0], page_content=row[1], metadata={**row[2], "distance": float(row[3])})
            for row in rows
        ]


def main() -> None:
    """Create temporary synthetic chunks, then query through the retriever."""
    path = Path(__file__).parent / "data" / "sample_notes.txt"
    chunker = TokenChunker(tokenizer="character", chunk_size=120, chunk_overlap=0)
    documents = [
        Document(id=f"chunk-{index}", page_content=chunk.text, metadata={"source": path.name})
        for index, chunk in enumerate(chunker.chunk(path.read_text(encoding="utf-8")), start=1)
    ]
    embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")
    print("Input file:", path.name)
    vectors = embeddings.embed_documents([item.page_content for item in documents])
    dimensions = len(vectors[0])
    # Dedicated lab default, not a real secret. Use DAY04_DATABASE_URL only to
    # select another lab with pgvector enabled; do not point at production.
    database_url = os.environ.get(
        "DAY04_DATABASE_URL", "postgresql://learner:local_learning_only@127.0.0.1:55434/day04"
    )
    with psycopg.connect(database_url, connect_timeout=5) as connection:
        register_vector(connection)  # pgvector extension must already exist.
        # dimensions is a trusted integer from len(vector), not SQL user input.
        connection.execute(
            f"CREATE TEMP TABLE day04_chunks (id text, content text, metadata jsonb, "
            f"embedding vector({dimensions})) ON COMMIT DROP"
        )
        for document, vector in zip(documents, vectors):
            connection.execute(
                "INSERT INTO day04_chunks VALUES (%s, %s, %s, %s)",
                (document.id, document.page_content, Jsonb(document.metadata), np.array(vector)),
            )
        print("Temporary indexed chunks:", len(documents))
        print("Vector dimensions:", dimensions)
        retriever = PgvectorRetriever(connection=connection, embeddings=embeddings, k=2)
        query = "How can users download CSV reports?"
        print("Query:", query)
        results = retriever.invoke(query)
        print("Returned Documents:", len(results))
        for document in results:
            print("ID:", document.id)
            print("Distance (lower is closer):", round(document.metadata["distance"], 4))
            print("Source:", document.metadata["source"])
            print("Text:", document.page_content)
    print("Connection closed; temporary chunks removed.")


if __name__ == "__main__":
    main()

# The retriever must be invoked inside the open connection/session here.
# Production connections/pools and persistent ingestion are separate concerns.
# Keep the same embedding model for ingestion and query. Do not mix these
# vectors into an older table merely because it also uses pgvector.
# Exercise: change k to 1, then query about password reset and inspect sources.

# Observed output from a verified local run (scores/float values may vary):
# Temporary indexed chunks: 3
# Vector dimensions: 768
# Returned Documents: 2
# ID: chunk-1
# Distance (lower is closer): 0.2842
# Source: sample_notes.txt
# Text: Exports: The sample app exports reports as CSV files. Users can download a report from the exports screen.
#
# Retention: T
# ID: chunk-2
# Distance (lower is closer): 0.4246
# Source: sample_notes.txt
# Text: he sample app retains exported reports for seven days. After seven days, the sample report expires.
#
# Passwords: Users ca
# Connection closed; temporary chunks removed.
