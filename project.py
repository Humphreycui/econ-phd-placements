#!/usr/bin/env python3
"""Reproduce the public edition locally. Requires Python 3.10+ and no downloads."""
import argparse
import json
import sys
from pathlib import Path
from src.data import ROOT,read_tables,export_private,sha256,require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action",required=True)
    for k,t in {"summary":"Print headline findings","build":"Rebuild the dashboard, CSV package, SQLite, brief figures and dictionary",
                "verify":"Validate consistency and aggregate schemas","checksums":"Verify the distributed files against SHA256SUMS"}.items():
        sub.add_parser(k,help=t)
    p=sub.add_parser("aggregate",help="Optional. Requires a separate, lawfully held compatible input.")
    p.add_argument("--source",type=Path,required=True,help="Local English v4 database outside this checkout")
    p.add_argument("--out",type=Path,required=True,help="New review directory outside this checkout")
    p=sub.add_parser("review",help="Generate a private label review outside the repository")
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    if args.action=="summary":
        d=read_tables()
        m=d["methodology"][0]
        print(json.dumps(dict(snapshot="2026-12-17",**m,paired=d["paired"]),indent=2))
    elif args.action=="verify":
        from src.verify import verify
        verify()
    elif args.action=="build":
        from src.build import build
        from src.verify import validate
        validate(read_tables())
        build()
    elif args.action=="aggregate":
        require(not args.source.resolve().is_relative_to(ROOT),"Keep private inputs outside the project")
        tables=export_private(args.source,args.out)
        print(f"Wrote {len(tables)} candidate tables for external review. No files published.")
    elif args.action=="review":
        from src.review import review
        print(json.dumps(review(args.source,args.out),indent=2))
    elif args.action=="checksums":
        lines=(ROOT/"SHA256SUMS").read_text(encoding="utf-8").splitlines()
        for line in lines:
            expect,filename=line.split("  ",1)
            target=(ROOT/filename).resolve()
            require(target.is_relative_to(ROOT) and not target.is_symlink(),"Unsafe path")
            require(sha256(target)==expect,"Changed file: "+filename)
        print(f"Verified {len(lines)} file checksums.")


if __name__=="__main__":
    if sys.version_info<(3,10):
        raise SystemExit("Python 3.10 or newer required")
    main()
