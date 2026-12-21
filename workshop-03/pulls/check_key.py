"""Check that the Census API key has not leaked into the repo.

Loads CENSUS_API_KEY from the repo-root .env, the same way
census_counties.py does, then searches for that exact value in:

  1. every file Git would commit: tracked files plus untracked files
     that .gitignore does not exclude (read from the working tree), and
  2. the full Git history: every blob, commit and tag object in the
     repository's object store, including ones no branch points to.

It prints only file names and commit IDs, never the key. The key is
never passed to a git command; all matching happens in Python.

Run from the repo root:
  .venv/bin/python workshop-03/pulls/check_key.py
Exit code: 0 if nothing found, 1 if the key was found, 2 on setup error.
"""

import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, check=True, capture_output=True
    ).stdout


def committable_files() -> list[str]:
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return sorted({p for p in out.decode().split("\0") if p})


def objects_containing(key: bytes) -> dict[str, str]:
    """Return {object_id: type} for every blob/commit/tag holding key."""
    listing = git(
        "cat-file", "--batch-all-objects", "--batch-check=%(objectname) %(objecttype)"
    ).decode().split()
    ids = [(listing[i], listing[i + 1]) for i in range(0, len(listing), 2)]
    wanted = [(oid, t) for oid, t in ids if t in ("blob", "commit", "tag")]

    proc = subprocess.Popen(
        ["git", "cat-file", "--batch"], cwd=REPO_ROOT,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    )
    proc.stdin.write("".join(f"{oid}\n" for oid, _ in wanted).encode())
    proc.stdin.close()

    found = {}
    for oid, otype in wanted:
        header = proc.stdout.readline().split()
        size = int(header[2])
        body = proc.stdout.read(size)
        proc.stdout.read(1)  # trailing newline
        if key in body:
            found[oid] = otype
    proc.wait()
    return found


def commits_for(found: dict[str, str]) -> dict[str, list[str]]:
    """Map each commit (on any ref) to the paths whose content matched,
    or to '(commit message)' / '(tag)' when the object itself matched."""
    hits: dict[str, list[str]] = {}
    blobs = {o for o, t in found.items() if t == "blob"}
    for oid, t in found.items():
        if t == "commit":
            hits.setdefault(oid, []).append("(commit message)")
        elif t == "tag":
            hits.setdefault(oid, []).append("(tag)")
    if blobs:
        for commit in git("rev-list", "--all").decode().split():
            for line in git("ls-tree", "-r", "-z", commit).decode().split("\0"):
                if not line:
                    continue
                meta, path = line.split("\t", 1)
                if meta.split()[2] in blobs:
                    hits.setdefault(commit, []).append(path)
    return hits


def main() -> int:
    load_dotenv(REPO_ROOT / ".env")
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    if not key:
        print("CENSUS_API_KEY is not set in .env. Nothing to check.")
        return 2
    key_b = key.encode()

    files = committable_files()
    file_hits = []
    for rel in files:
        p = REPO_ROOT / rel
        if p.is_file() and key_b in p.read_bytes():
            file_hits.append(rel)

    found = objects_containing(key_b)
    commit_hits = commits_for(found)

    print(f"Files Git would commit: {len(files)} checked, "
          f"{len(file_hits)} contain the key.")
    for f in file_hits:
        print(f"  {f}")

    print(f"Git history: {len(found)} matching object(s), "
          f"{len(commit_hits)} commit(s) affected.")
    for c, paths in sorted(commit_hits.items()):
        print(f"  {c}: {', '.join(sorted(set(paths)))}")
    if found and not commit_hits:
        print("  Matching objects exist but no commit on any ref uses them.")

    return 1 if file_hits or found else 0


if __name__ == "__main__":
    sys.exit(main())
