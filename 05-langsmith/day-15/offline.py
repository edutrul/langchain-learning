"""Compare baseline and regressed configurations using the same offline dataset."""
import argparse
import json
from support_app.config import ROOT, configured
from support_app.evaluation.offline import run_evaluation, compare

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--judge", action="store_true", help="Optional real local Ollama judge")
    args = parser.parse_args()
    settings = configured()
    reports = [run_evaluation(regressed=broken, judge=args.judge, model=settings.model)
               for broken in [False, True]]
    directory = ROOT / ".local/langgraph/day15-reports"
    directory.mkdir(parents=True, exist_ok=True)
    for report in reports:
        path = directory / f"{report['candidate']}.json"
        path.write_text(json.dumps(report, indent=2, default=str))
        print(report["candidate"], json.dumps(report["means"], sort_keys=True))
        print("Report:", path)
    print("Candidate minus baseline:", compare(*reports))


print(__name__)
if __name__ == "__main__":
    main()
