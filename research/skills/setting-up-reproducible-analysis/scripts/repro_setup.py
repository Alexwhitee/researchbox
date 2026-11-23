#!/usr/bin/env python3
"""Reproducibility helpers for setting-up-reproducible-analysis (standard library only).

  python repro_setup.py checksum DIR [--verify] [--out FILE]
      write DIR/CHECKSUMS.sha256 (sha256 of every file under DIR, relative paths, sorted),
      or with --verify compare the files with an existing checksum file and report changes
  python repro_setup.py env [--out FILE]
      print the Python version, platform and installed package versions (a record to commit)
  python repro_setup.py seed-snippet [--seed N]
      print a Python snippet that fixes the common random number generators

Exit codes: 0 ok, 1 verify found differences, 2 usage or file error.
"""

from __future__ import annotations

import argparse
import hashlib
import platform
import sys
from pathlib import Path

CHECKSUM_NAME = "CHECKSUMS.sha256"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(root: Path) -> dict[str, str]:
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name != CHECKSUM_NAME:
            out[p.relative_to(root).as_posix()] = sha256(p)
    return out


def cmd_checksum(args) -> int:
    root = Path(args.dir)
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    sums = root / CHECKSUM_NAME
    current = collect(root)
    if args.verify:
        if not sums.is_file():
            print(f"error: no {CHECKSUM_NAME} in {root}; run without --verify first", file=sys.stderr)
            return 2
        recorded = {}
        for line in sums.read_text(encoding="utf-8").splitlines():
            if line.strip():
                digest, _, rel = line.partition("  ")
                recorded[rel.strip()] = digest.strip()
        changed = sorted(k for k in current if k in recorded and current[k] != recorded[k])
        added = sorted(k for k in current if k not in recorded)
        removed = sorted(k for k in recorded if k not in current)
        for k in changed:
            print(f"CHANGED  {k}")
        for k in added:
            print(f"ADDED    {k}")
        for k in removed:
            print(f"REMOVED  {k}")
        if changed or added or removed:
            print(f"verify: {len(changed)} changed, {len(added)} added, {len(removed)} removed")
            return 1
        print(f"verify: ok ({len(current)} file(s) unchanged)")
        return 0
    if not current:
        print(f"error: no files under {root}", file=sys.stderr)
        return 2
    target = Path(args.out) if args.out else sums
    target.write_text("".join(f"{d}  {k}\n" for k, d in current.items()), encoding="utf-8", newline="\n")
    print(f"wrote {target} ({len(current)} file(s))")
    return 0


def cmd_env(args) -> int:
    try:
        from importlib import metadata
    except ImportError:  # pragma: no cover
        print("error: importlib.metadata unavailable", file=sys.stderr)
        return 2
    lines = [
        f"python: {sys.version.split()[0]}",
        f"implementation: {platform.python_implementation()}",
        f"platform: {platform.platform()}",
        f"executable: {sys.executable}",
        "packages:",
    ]
    pkgs = sorted({(d.metadata["Name"] or "").lower(): d.version for d in metadata.distributions() if d.metadata["Name"]}.items())
    lines += [f"  {n}=={v}" for n, v in pkgs]
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {args.out} ({len(pkgs)} package(s))")
    else:
        print(text, end="")
    return 0


SNIPPET = '''SEED = {seed}
import os, random
os.environ["PYTHONHASHSEED"] = str(SEED)
random.seed(SEED)
try:
    import numpy as np
    np.random.seed(SEED)
except ImportError:
    pass
try:
    import torch
    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
except ImportError:
    pass
try:
    import tensorflow as tf
    tf.random.set_seed(SEED)
except ImportError:
    pass
# Data loaders: pass a seeded generator and a worker_init_fn that derives per-worker seeds from SEED.
# PYTHONHASHSEED only takes effect if set before the interpreter starts (export it in the shell for full effect).
'''


def cmd_seed(args) -> int:
    print(SNIPPET.format(seed=args.seed), end="")
    return 0


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Reproducibility helpers.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("checksum")
    c.add_argument("dir")
    c.add_argument("--verify", action="store_true")
    c.add_argument("--out")
    c.set_defaults(fn=cmd_checksum)
    e = sub.add_parser("env")
    e.add_argument("--out")
    e.set_defaults(fn=cmd_env)
    s = sub.add_parser("seed-snippet")
    s.add_argument("--seed", type=int, default=20260528)
    s.set_defaults(fn=cmd_seed)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
