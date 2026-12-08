"""Shared synthetic fixtures; every numbered lesson remains directly runnable."""

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from langsmith.schemas import Example


DOCUMENTS = {
    "alpha-guide": {"product": "alpha", "text": "Choose Export, then CSV."},
    "beta-guide": {"product": "beta", "text": "Choose Reports, then Download."},
}
ABSTAIN = "I do not have supported documentation."


def load_dataset(path=None):
    path = Path(path) if path else Path(__file__).parent / "data/support-v1.json"
    data = json.loads(path.read_text())
    ids = [row["id"] for row in data["examples"]]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Dataset must be nonempty with unique example IDs")
    return data


def sdk_examples(split="regression") -> list[Example]:
    data = load_dataset()
    return [Example(id=uuid5(NAMESPACE_URL, f"{data['version']}/{row['id']}"),
                    dataset_id=uuid5(NAMESPACE_URL, data["version"]),
                    inputs=row["inputs"], outputs=row["outputs"],
                    metadata={"case_id": row["id"], "split": row["split"], "version": data["version"]})
            for row in data["examples"] if row["split"] == split]


def target(inputs: dict, broken=False) -> dict:
    question = inputs["question"].casefold()
    source_id = f"{inputs['product']}-guide"
    if "export" not in question or source_id not in DOCUMENTS:
        return {"answer": ABSTAIN, "source_ids": [], "tool": "none", "citations": [],
                "retrieved_ids": []}
    # Deliberately broken candidate gives Alpha instructions for Beta too.
    selected = "alpha-guide" if broken else source_id
    document = DOCUMENTS[selected]
    return {"answer": document["text"], "source_ids": [selected], "tool": "lookup",
            "citations": [{"source_id": selected, "quote": document["text"]}],
            "retrieved_ids": [selected]}
