import hashlib
import json
import os
from minigit import repo

def hash_bytes(data):
    return hashlib.sha1(data).hexdigest()

def write_object(data):
    h = hash_bytes(data)
    p = repo.path("objects", h)
    if not os.path.exists(p):
        with open(p, "wb") as f:
            f.write(data)
    return h

def read_object(h):
    with open(repo.path("objects", h), "rb") as f:
        return f.read()

def write_commit(commit_dict):
    data = json.dumps(commit_dict, sort_keys=True).encode()
    return write_object(data)

def read_commit(h):
    return json.loads(read_object(h).decode())