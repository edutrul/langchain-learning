"""Run start, inspect and resume in three separate processes."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from support_app.config import Settings
from support_app.workflow.runner import run_graph, inspect_thread, resume_graph

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", nargs="?", choices=["start", "inspect", "resume"])
    parser.add_argument("--db")
    parser.add_argument("--journal")
    parser.add_argument("--thread", default="day15-recovery")
    args = parser.parse_args()
    if args.phase is None:
        with TemporaryDirectory(prefix="day15-recovery-") as directory:
            for phase in ["start", "inspect", "resume"]:
                subprocess.run([sys.executable, str(Path(__file__).resolve()), phase,
                                "--db", str(Path(directory) / "checkpoints.sqlite"),
                                "--journal", str(Path(directory) / "generations.txt"),
                                "--thread", args.thread], check=True)
        return
    settings = Settings(db_path=args.db, generation_journal=args.journal,
                        fail_after_generation=args.phase == "start")
    if args.phase == "start":
        try:
            run_graph({"question": "Export Alpha", "product": "alpha",
                       "thread_id": args.thread}, settings=settings)
        except RuntimeError as error:
            if str(error) != "Controlled failure after generation":
                raise
            print("Expected failure:", error)
    elif args.phase == "inspect":
        snapshot = inspect_thread(args.db, args.thread)
        print("Pending nodes:", snapshot["next"])
        print("Checkpoint count:", snapshot["checkpoint_count"])
    else:
        response = resume_graph(args.db, args.thread, settings)
        count = len(Path(args.journal).read_text().splitlines())
        print("Recovered answer:", response["answer"])
        print("Generation executions:", count)
        assert count == 1, "Generation was recomputed"

if __name__ == "__main__":
    main()
