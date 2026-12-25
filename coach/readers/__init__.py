"""Product readers. Each one turns a product's own log into a list of events.

To support a new product, add a file here with:
    DEFAULT = where that product keeps its log
    def read(path, sessions): give back one dictionary per event
An event can hold anything. These names, if used, help us match it to an API call:
    time, kind, session, link, summary, event_id
`sessions` are the ones seen by the recorder, so unrelated work can be skipped.

Products without a reader can still be collected from any file with one JSON
event per line.
"""
import json
from importlib import import_module
from pathlib import Path


def names():
    return sorted(f.stem for f in Path(__file__).parent.glob("[a-z]*.py"))


def read(source, path=None, sessions=()):
    if source in names():
        reader = import_module(f".{source}", __package__)
        path = Path(path or reader.DEFAULT).expanduser()
        if not path.is_file():
            raise FileNotFoundError(path)
        return [{**event, "read_by": source} for event in reader.read(path, set(sessions))]
    return list(read_lines(Path(source).expanduser()))


def read_lines(path):
    """Any log file. A line that isn't JSON is kept as plain text."""
    for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        if line.strip():
            try:
                event = json.loads(line)
            except ValueError:
                event = line
            event = event if isinstance(event, dict) else {"message": event}
            yield {"event_id": f"{path.name}:{number}", **event}
