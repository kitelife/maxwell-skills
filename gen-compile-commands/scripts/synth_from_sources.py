#!/usr/bin/env python3
"""Synthesize compile_commands.json from a source tree when the build system
cannot produce one (offline Bazel, missing bear, vendor-only Makefile, ...).

Usage:
  python3 synth_from_sources.py --root . --out compile_commands.json \
      --include-dir deps/util \
      --cxxflag -std=gnu++17 --cxxflag -DDEBUG \
      --ccflag -std=gnu11

Design notes:
  * `directory` is the project root; quoted includes such as "../foo.hpp"
    already resolve relative to the including file, so only repository-root
    style includes ("deps/util/x.h") need extra -I flags.
  * Only project sources are collected; vendored trees are skipped.
"""

import argparse
import fnmatch
import json
import os

CXX_EXTS = (".cc", ".cpp", ".cxx", ".c++", ".C", ".mm")
C_EXTS = (".c",)

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "build",
    "dist",
    "out",
    "output",
    "target",
    "third_party",
    "third-party",
    "3rdparty",
    "vendor",
    "external",
    "node_modules",
    "__pycache__",
    ".bazel_user_root",
    "bazel-bin",
    "bazel-out",
    "bazel-testlogs",
    "bazel-genfiles",
}


def walk_sources(root, exclude):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if not name.endswith(CXX_EXTS + C_EXTS):
                continue
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            if any(fnmatch.fnmatch(rel, pat) for pat in exclude):
                continue
            yield rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default="compile_commands.json")
    ap.add_argument("--include-dir", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--cxx", default="clang++")
    ap.add_argument("--cc", default="gcc")
    ap.add_argument("--cxxflag", action="append", default=[])
    ap.add_argument("--ccflag", action="append", default=[])
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    includes = ["-I", "."]
    for inc in args.include_dir:
        includes += ["-I", os.path.normpath(inc)]

    entries = []
    for rel in walk_sources(root, args.exclude):
        is_c = rel.endswith(C_EXTS)
        compiler = args.cc if is_c else args.cxx
        flags = args.ccflag if is_c else args.cxxflag
        obj = os.path.join("build", "obj", rel.replace(os.sep, "_") + ".o")
        entries.append(
            {
                "directory": root,
                "file": rel,
                "arguments": [compiler] + flags + includes + ["-c", rel, "-o", obj],
            }
        )

    with open(args.out, "w") as fh:
        json.dump(entries, fh, indent=2)
        fh.write("\n")
    print(f"wrote {len(entries)} entries to {args.out}")


if __name__ == "__main__":
    main()
