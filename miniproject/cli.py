import sys
from minigit import commands

def main():
    if len(sys.argv) < 2:
        print("usage: minigit <command>")
        return 1
    cmd = sys.argv[1]
    args = sys.argv[2:]
    handlers = {
        "init": commands.init,
        "add": commands.add,
        "commit": commands.commit,
        "log": commands.log,
        "status": commands.status,
        "checkout": commands.checkout,
    }
    if cmd not in handlers:
        print(f"unknown command: {cmd}")
        return 1
    return handlers[cmd](args)

if __name__ == "__main__":
    sys.exit(main())