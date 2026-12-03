import os
from minigit import repo
from minigit import objects, index


def init(args):
    if repo.exists():
        print("repository already exists")
        return 1
    os.makedirs(repo.path("objects"))
    os.makedirs(repo.path("refs", "heads"))
    with open(repo.path("HEAD"), "w") as f:
        f.write("refs/heads/master\n")
    print("initialized empty minigit repository")
    return 0

def add(args):
    entries = index.load()
    for p in args:
        if not os.path.isfile(p):
            print(f"not a file: {p}")
            return 1
        with open(p, "rb") as f:
            entries[p] = objects.write_object(f.read())
    index.save(entries)
    return 0