import os
from minigit import repo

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