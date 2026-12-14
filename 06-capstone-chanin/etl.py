"""Stage public TC pages locally. Only reviewed excerpts enter sources.json."""
import argparse
import hashlib
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parent / ".local/langgraph/tc"
INDEX = "https://www.tc.gob.pe/resolucion/publicadas-en-el-dia/"
PDF = re.compile(r"https://www\.tc\.gob\.pe/jurisprudencia/\d{4}/(\d{5}-\d{4})-(AA|HC)\.pdf")


def download(url):
    return subprocess.check_output([
        "curl", "-fsS", "--max-time", "480", "--max-filesize", "16000000", url
    ])


def extract(url, data):
    number, family = PDF.fullmatch(url).groups()
    if not data.startswith(b"%PDF-"):
        raise ValueError("Not a PDF")
    output = subprocess.check_output(
        ["pdftotext", "-enc", "UTF-8", "-", "-"], input=data, timeout=30
    )
    pages = [" ".join(page.split()) for page in output.decode().split("\f")]
    header = re.sub(r"\s", "", pages[0]).upper()
    case_type = "P?HC" if family == "HC" else "PA|AA"
    if not re.search(r"(?<!\d)0*" + number.lstrip("0") + rf"-(?:{case_type})/TC", header):
        raise ValueError("Check case identity or OCR manually")
    return {"url": url, "number": number, "family": family,
            "sha256": hashlib.sha256(data).hexdigest(),
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "pages": {str(i): page for i, page in enumerate(pages, 1) if page}}


def discover(query):
    """Find candidate pages before manually reviewing and selecting excerpts."""
    from rank_bm25 import BM25Okapi
    from retrieval import normalize

    locations = []
    tokens = []
    for path in sorted(CACHE.glob("*.json")):
        record = json.loads(path.read_text())
        for page, content in record["pages"].items():
            locations.append((record["url"], page))
            tokens.append(normalize(content).split())
    if not tokens:
        raise SystemExit("Stage PDFs with --catalogue first")
    scores = BM25Okapi(tokens).get_scores(normalize(query).split())
    print("Candidate pages only. Pages searched:", len(tokens))
    for index in scores.argsort()[::-1][:5]:
        if scores[index] > 0:
            url, page = locations[index]
            print(round(float(scores[index]), 3), url, "PDF page", page)


def select_links(html, family=None):
    links = {}
    for match in PDF.finditer(html):
        if family is None or family == match.group(2):
            links[match[0]] = None
    return list(links)


def check_record(entry, record):
    """The PDF digest alone cannot detect edits to an extracted page."""
    pages = record["pages"]
    digest = hashlib.sha256(json.dumps(pages, sort_keys=True).encode()).hexdigest()
    if (record["url"] != entry["url"] or record["sha256"] != entry["sha256"]
            or digest != entry["text_sha256"] or len(pages) != entry["pages"]
            or entry["header_id"] not in pages["1"] or entry["header_date"] not in pages["1"]):
        raise ValueError("TC source differs from the pinned sample")
    return pages


def restore_sample():
    """Rebuild the fixed teaching sample without relying on today's index."""
    manifest = json.loads((ROOT / "tc-sample-v1.json").read_text())
    CACHE.mkdir(parents=True, exist_ok=True)
    for entry in manifest:
        url = entry["url"]
        if not PDF.fullmatch(url):
            raise ValueError("Invalid TC URL")
        path = CACHE / (Path(url).stem + ".json")
        if path.exists():
            record = json.loads(path.read_text())
        else:
            time.sleep(1)
            record = extract(url, download(url))
        check_record(entry, record)
        if not path.exists():
            path.write_text(json.dumps(record, ensure_ascii=False, indent=2))
    print("Verified sample:", len(manifest), "records")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="Restore the pinned public TC sample")
    parser.add_argument("--find", help="BM25 over staged pages only")
    parser.add_argument("--limit", type=int, choices=range(1, 21), default=4)
    parser.add_argument("--family", choices=["AA", "HC"])
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--index", type=Path, help="Use a saved TC index")
    parser.add_argument("--original", type=Path, help="Check the teaching PDF instead")
    parser.add_argument("--catalogue", action="store_true",
                        help="Fetch missing teaching PDFs and verify reviewed passages")
    args = parser.parse_args()
    if args.sample:
        return restore_sample()
    if args.find:
        discover(args.find)
        return
    if args.catalogue:
        CACHE.mkdir(parents=True, exist_ok=True)
        rows = json.loads((ROOT / "sources.json").read_text())
        for row in rows:
            if row["kind"] != "jurisprudence":
                continue
            url = row["url"]
            if not PDF.fullmatch(url):
                raise ValueError("Unexpected TC URL")
            path = CACHE / (Path(url).stem + ".json")
            if not path.exists():
                time.sleep(1)
                record = extract(url, download(url))
                path.write_text(json.dumps(record, ensure_ascii=False, indent=2))
            record = json.loads(path.read_text())
            page = row["location"].split()[-1]
            if (record["url"] != url or record["sha256"] != row["sha256"]
                    or row["passage"] not in record["pages"][page]):
                raise ValueError("Changed source: " + row["id"])
            print("Matched", row["id"], page)
        return
    if args.original:
        rows = json.loads((ROOT / "sources.json").read_text())
        selected = [r for r in rows if r.get("decision_date") == "2004-03-23"]
        record = extract(selected[0]["url"], args.original.read_bytes())
        if record["sha256"] != selected[0]["sha256"]:
            raise ValueError("PDF hash changed")
        print(record["sha256"])
        for row in selected:
            page = row["location"].split()[-1]
            if row["passage"] not in record["pages"][page]:
                raise ValueError("Passage mismatch: " + row["id"])
            print("Matched", row["id"], page)
        CACHE.mkdir(parents=True, exist_ok=True)
        path = CACHE / (Path(record["url"]).stem + ".json")
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2))
        return

    html = args.index.read_text() if args.index else download(INDEX).decode()
    if args.offset < 0:
        parser.error("Offset must be nonnegative")
    links = select_links(html, args.family)
    print("Unique AA/HC links:", len(links), flush=True)
    if not links:
        raise SystemExit("Check TC index format")
    CACHE.mkdir(parents=True, exist_ok=True)
    failed = 0
    for url in links[args.offset:args.offset + args.limit]:
        path = CACHE / (Path(url).stem + ".json")
        if path.exists():
            continue
        time.sleep(1)
        try:
            record = extract(url, download(url))
            path.write_text(json.dumps(record, ensure_ascii=False, indent=2))
            print(path.name, len(record["pages"]), "pages", flush=True)
        except (ValueError, subprocess.SubprocessError) as error:
            print(url, error, flush=True)
            failed += 1
    if failed:
        raise SystemExit("Some documents require review")


if __name__ == "__main__":
    main()
