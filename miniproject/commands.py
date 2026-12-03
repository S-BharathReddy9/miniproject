import os
import time

from miniproject import index, objects, repo

IGNORED_DIRS = {".miniproject", ".git", "__pycache__", ".pytest_cache", ".venv", "venv"}


def init(args):
    if repo.exists():
        print("repository already exists")
        return 1
    os.makedirs(repo.path("objects"))
    os.makedirs(repo.path("refs", "heads"))
    with open(repo.path("HEAD"), "w") as f:
        f.write("refs/heads/master\n")
    print("initialized empty miniproject repository")
    return 0


def add(args):
    if not repo.exists():
        print("not a miniproject repository")
        return 1
    if not args:
        print("usage: miniproject add <file>...")
        return 1
    entries = index.load()
    for p in args:
        p = os.path.normpath(p)
        if not os.path.isfile(p):
            print(f"not a file: {p}")
            return 1
        with open(p, "rb") as f:
            entries[p] = objects.write_object(f.read())
    index.save(entries)
    return 0


def commit(args):
    if not repo.exists():
        print("not a miniproject repository")
        return 1
    if len(args) != 2 or args[0] != "-m":
        print('usage: miniproject commit -m "message"')
        return 1
    message = args[1]
    entries = index.load()
    if not entries:
        print("nothing to commit")
        return 1
    parent = repo.current_commit()
    if parent is not None:
        if objects.read_commit(parent)["files"] == entries:
            print("nothing to commit, no changes since last commit")
            return 1
    c = {
        "files": entries,
        "parent": parent,
        "message": message,
        "timestamp": int(time.time()),
    }
    h = objects.write_commit(c)
    repo.update_ref(h)
    print(f"[{h[:7]}] {message}")
    return 0


def log(args):
    if not repo.exists():
        print("not a miniproject repository")
        return 1
    h = repo.current_commit()
    if h is None:
        print("no commits yet")
        return 0
    while h is not None:
        c = objects.read_commit(h)
        print(f"commit {h}")
        print(f"date:   {time.ctime(c['timestamp'])}")
        print()
        print(f"    {c['message']}")
        print()
        h = c["parent"]
    return 0


def working_files():
    found = {}
    for folder, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        for name in files:
            p = os.path.normpath(os.path.join(folder, name))
            with open(p, "rb") as f:
                found[p] = objects.hash_bytes(f.read())
    return found


def status(args):
    if not repo.exists():
        print("not a miniproject repository")
        return 1
    entries = index.load()
    head = repo.current_commit()
    committed = objects.read_commit(head)["files"] if head else {}
    work = working_files()

    staged = sorted(p for p in entries if committed.get(p) != entries[p])
    modified = sorted(p for p in entries if p in work and work[p] != entries[p])
    deleted = sorted(p for p in entries if p not in work)
    untracked = sorted(p for p in work if p not in entries)

    print("staged for commit:")
    for p in staged:
        print(f"    {p}")
    print("modified, not staged:")
    for p in modified:
        print(f"    {p}")
    print("deleted:")
    for p in deleted:
        print(f"    {p}")
    print("untracked:")
    for p in untracked:
        print(f"    {p}")
    return 0


def checkout(args):
    if not repo.exists():
        print("not a miniproject repository")
        return 1
    if len(args) != 1:
        print("usage: miniproject checkout <commit-hash>")
        return 1
    h = objects.resolve_commit(args[0])
    if h is None:
        print("unknown or ambiguous commit")
        return 1
    files = objects.read_commit(h)["files"]
    for p, blob in files.items():
        folder = os.path.dirname(p)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(p, "wb") as f:
            f.write(objects.read_object(blob))
    index.save(files)
    repo.update_ref(h)
    print(f"checked out {h[:7]}")
    return 0