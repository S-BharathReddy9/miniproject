import os

ROOT = ".miniproject"


def path(*parts):
    return os.path.join(ROOT, *parts)


def exists():
    return os.path.isdir(ROOT)


def head_ref():
    with open(path("HEAD")) as f:
        return f.read().strip()


def current_commit():
    ref_path = path(head_ref())
    if not os.path.exists(ref_path):
        return None
    with open(ref_path) as f:
        return f.read().strip()


def update_ref(commit_hash):
    ref_path = path(head_ref())
    os.makedirs(os.path.dirname(ref_path), exist_ok=True)
    with open(ref_path, "w") as f:
        f.write(commit_hash)