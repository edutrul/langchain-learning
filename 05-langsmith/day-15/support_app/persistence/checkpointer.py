"""SQLite resource ownership belongs outside the graph definition."""
from contextlib import contextmanager
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver

@contextmanager
def checkpoint_store(path):
    db = Path(path)
    db.parent.mkdir(parents=True, exist_ok=True)
    with SqliteSaver.from_conn_string(str(db)) as saver:
        yield saver
