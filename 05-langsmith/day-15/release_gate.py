"""Exit 0 for approval, 1 for rejection. No deployment occurs."""
import argparse
import json
from pathlib import Path
from support_app.evaluation.offline import run_evaluation
from support_app.evaluation.release_gate import Thresholds, assess

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", choices=["baseline", "regressed"], default="baseline")
    parser.add_argument("--report", type=Path, help="Consume an existing report instead of running")
    parser.add_argument("--thresholds", type=Path, help="JSON with minimum_means/required_exact_cases")
    args = parser.parse_args()
    report = (json.loads(args.report.read_text()) if args.report else
              run_evaluation(regressed=args.candidate == "regressed"))
    thresholds = (Thresholds(**json.loads(args.thresholds.read_text()))
                  if args.thresholds else Thresholds())
    decision = assess(report, thresholds)
    print(json.dumps(decision, indent=2))
    raise SystemExit(0 if decision["approved"] else 1)

if __name__ == "__main__":
    main()
