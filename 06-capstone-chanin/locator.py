"""Find a literal phrase in pinned public TC text, without interpreting it."""
import json
import re
from pathlib import Path

from etl import CACHE, PDF, ROOT, check_record

MANIFEST = json.loads((ROOT / "tc-sample-v1.json").read_text())
MAX_QUOTES = 2


def checked_pages(entry):
    url = entry["url"]
    if not PDF.fullmatch(url):
        raise ValueError("Invalid TC URL")
    path = CACHE / (Path(url).stem + ".json")
    record = json.loads(path.read_text())
    return check_record(entry, record)


def find(phrase, family):
    if family not in ("AA", "HC", "all"):
        raise ValueError("Invalid family")
    # The expected answer is only a literal occurrence. No fuzzy expansion.
    if not (3 <= len(phrase) <= 120 and phrase.isprintable()
            and phrase == phrase.strip() and any(c.isalpha() for c in phrase)):
        raise ValueError("Use 3 to 120 printable characters, including letters")
    pattern = re.compile(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)")
    matches = []
    evidence = []
    for entry in MANIFEST:
        url = entry["url"]
        identity = PDF.fullmatch(url)
        if not identity:
            raise ValueError("Invalid TC URL")
        if family != "all" and identity[2] != family:
            continue
        pages = checked_pages(entry)
        selected = False
        for number in sorted(pages, key=int):
            page = pages[number]
            match = pattern.search(page)
            if not match:
                continue
            start, end = match.span()
            key = Path(url).stem + "#" + number
            metadata = {"id": key, "start": start, "end": end, "method": "literal"}
            matches.append(metadata)
            # Show one match per decision so repeated headers cannot fill the draft.
            if selected or len(evidence) == MAX_QUOTES:
                continue
            selected = True
            evidence.append({
                "id": key, "topic": phrase, "kind": "jurisprudence",
                "location": f"TC {entry['header_id']}, PDF p. {number}",
                "url": url, "passage": page[start:end], "quote": match.group(),
                "retrieval": metadata, "collector": "TC PDF / pdftotext",
                "retrieved_at": entry["retrieved_at"], "header_date": entry["header_date"],
                "sha256": entry["sha256"], "text_sha256": entry["text_sha256"],
            })
    return matches, evidence


def unchanged(state):
    """Run on validation and again when releasing a paused draft."""
    try:
        matches, evidence = find(state["question"], state["lookup"])
    except (OSError, ValueError, TypeError, KeyError):
        return False
    return bool(evidence) and evidence == state["evidence"] and matches == state["ranking"]
