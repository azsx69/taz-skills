#!/usr/bin/env python3
"""Copy a repository's working tree into numbered folders, one per run.

Usage: python make-arms.py <repository> <output folder> <count>

Creates <output folder>/w1/<repository name> ... w<count>/<repository name>.
Each copy holds the tracked files and the untracked files git does not
ignore, as they are on disk now. No .git folder is copied.
"""
import os
import shutil
import subprocess
import sys


def main():
    if len(sys.argv) != 4 or not sys.argv[3].isdigit():
        sys.exit(__doc__)
    repo, out, count = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int(sys.argv[3])
    listing = subprocess.run(["git", "-C", repo, "ls-files", "-co", "--exclude-standard", "-z"],
                             capture_output=True, check=True).stdout
    files = [f for f in listing.decode("utf-8").split("\0") if f and os.path.isfile(os.path.join(repo, f))]
    if os.path.commonpath([repo, out]) == repo:
        sys.exit("the output folder is inside the repository: runs there would load its CLAUDE.md")
    parent = out
    while True:
        if os.path.isfile(os.path.join(parent, "CLAUDE.md")):
            sys.exit("a parent folder holds a CLAUDE.md that every run would load: " + parent)
        up = os.path.dirname(parent)
        if up == parent:
            break
        parent = up
    name = os.path.basename(repo)
    for n in range(1, count + 1):
        arm = os.path.join(out, "w%d" % n, name)
        if os.path.exists(arm):
            sys.exit("already exists: " + arm)
        for rel in files:
            target = os.path.join(arm, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(repo, rel), target)
    os.makedirs(os.path.join(out, "logs"), exist_ok=True)
    print("%d folders of %d files each under %s" % (count, len(files), out))


if __name__ == "__main__":
    main()
