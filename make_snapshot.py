#!/usr/bin/env python3
"""Assemble the directors' snapshot from documents saved by ArtifactData (out_dir).

Usage: python3 make_snapshot.py <export_dir> <out.json>

<export_dir> holds one folder per collection (banks/, recv/, ...) and the single
documents sync/latest.json, feasibility/p65.json and feasibility/ffs2627.json,
exactly as ArtifactData "list"/"get" with out_dir writes them. The output is the
plain snapshot that build.py encrypts. Never commit the output.
"""
import datetime
import glob
import json
import os
import sys

COLS = ["banks", "recv", "pay", "cash", "tax", "pl", "bs", "projects", "units", "loans",
        "book65", "leads65", "costs", "banktx", "periods", "vat"]
DOCS = ["sync/latest", "feasibility/p65", "feasibility/ffs2627"]


def main(src, out):
    snap = {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "cols": {}, "docs": {}}
    for c in COLS:
        rows = []
        for f in sorted(glob.glob(os.path.join(src, c, "*.json"))):
            d = json.load(open(f, encoding="utf-8"))
            d["id"] = os.path.basename(f)[:-5]
            rows.append(d)
        snap["cols"][c] = rows
    for k in DOCS:
        f = os.path.join(src, k + ".json")
        if os.path.exists(f):
            d = json.load(open(f, encoding="utf-8"))
            d["id"] = k.split("/")[1]
            snap["docs"][k] = d
    json.dump(snap, open(out, "w", encoding="utf-8"))
    print("snapshot:", ", ".join(f"{c} {len(v)}" for c, v in snap["cols"].items()))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
