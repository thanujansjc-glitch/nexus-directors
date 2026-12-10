#!/usr/bin/env python3
"""Assemble the Site Wages directors' snapshot from exported documents.

Usage: python3 make_snapshot.py <export_dir> <out.json>

<export_dir> holds one folder per collection (workers/, att/, ups/, sites/, settings/),
each with one <document id>.json file holding that document's fields. The output is the
plain snapshot that build.py encrypts. Never commit the output.
"""
import datetime, glob, json, os, sys

COLS = ["workers", "att", "ups", "sites", "settings"]

def main(src, out):
    snap = {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "cols": {}, "docs": {}}
    for c in COLS:
        rows = []
        for f in sorted(glob.glob(os.path.join(src, c, "*.json"))):
            d = json.load(open(f, encoding="utf-8"))
            if isinstance(d, dict) and "data" in d and isinstance(d["data"], dict) and set(d) <= {"id", "data", "version", "updatedAt"}:
                d = d["data"]
            d["id"] = os.path.basename(f)[:-5]
            rows.append(d)
        snap["cols"][c] = rows
    json.dump(snap, open(out, "w", encoding="utf-8"))
    print("snapshot:", ", ".join(f"{c} {len(v)}" for c, v in snap["cols"].items()))

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
