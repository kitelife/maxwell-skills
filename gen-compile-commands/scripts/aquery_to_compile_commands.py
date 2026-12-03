#!/usr/bin/env python3
"""Convert `bazel aquery --output=jsonproto` output into compile_commands.json.

Usage:
  bazel aquery 'mnemonic("CppCompile", //...)' --output=jsonproto > /tmp/aquery.json
  python3 aquery_to_compile_commands.py /tmp/aquery.json compile_commands.json \
      --directory "$(bazel info execution_root)"

Notes:
  * Bazel compile actions run from the execution root; paths in `arguments`
    are relative to it, which is why --directory is required for clangd.
  * The same source may be compiled by several targets; the first action wins
    unless --keep-all is passed.
"""

import argparse
import json
import os
import sys

SOURCE_EXTS = (".c", ".cc", ".cpp", ".cxx", ".c++", ".C", ".m", ".mm")


def source_of(argv):
    for i, arg in enumerate(argv):
        if arg == "-c" and i + 1 < len(argv):
            return argv[i + 1]
    for arg in reversed(argv):
        if arg.endswith(SOURCE_EXTS):
            return arg
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("aquery", help="jsonproto produced by bazel aquery")
    ap.add_argument("out", nargs="?", default="compile_commands.json")
    ap.add_argument("--directory", required=True, help="bazel info execution_root")
    ap.add_argument("--mnemonic", default="CppCompile")
    ap.add_argument("--keep-all", action="store_true")
    args = ap.parse_args()

    with open(args.aquery) as fh:
        data = json.load(fh)

    execution_root = os.path.abspath(args.directory)
    entries = {}
    for action in data.get("actions", []):
        if action.get("mnemonic") != args.mnemonic:
            continue
        argv = action.get("arguments") or []
        src = source_of(argv)
        if not src:
            continue
        src_abs = src if os.path.isabs(src) else os.path.join(execution_root, src)
        key = (action.get("actionKey") or src_abs) if args.keep_all else src_abs
        if key in entries:
            continue
        entries[key] = {
            "directory": execution_root,
            "file": src,
            "arguments": argv,
        }

    out = sorted(entries.values(), key=lambda e: e["file"])
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print(f"wrote {len(out)} entries to {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
