import json
import os

from miniproject import repo


def load():
    p = repo.path("index")
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return json.load(f)


def save(entries):
    with open(repo.path("index"), "w") as f:
        json.dump(entries, f, indent=2, sort_keys=True)