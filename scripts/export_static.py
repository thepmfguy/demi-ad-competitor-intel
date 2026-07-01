#!/usr/bin/env python3
"""Write the static data.json the GitHub-Pages / STATIC-mode dashboard reads.
Just dumps intel.gather() to ROOT/data.json. Re-run after any scan."""
import os, json
from intel import gather, ROOT

def main():
    out = os.path.join(ROOT, "data.json")
    json.dump(gather(), open(out, "w"))
    print(f"Wrote {out}")

if __name__ == "__main__":
    main()
