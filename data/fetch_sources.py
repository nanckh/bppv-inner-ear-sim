#!/usr/bin/env python3
"""Fetch / locate the upstream inner-ear geometry sources.

The upstream meshes are intentionally NOT vendored in this repository. They are
publicly available under CC BY 4.0 from their authoritative homes, and this
script points you there (and downloads the openly-resolvable ones).

See data/PROVENANCE.md for the licensing basis and the modification pipeline
that turned these sources into the web/ viewer geometry.

Sources
-------
1. David et al. 2016 (Sci. Rep. 6:32772) Supplementary Data 1-3 — CC BY 4.0.
   The canonical full-labyrinth specimen surfaces.
2. IE-Map (Ahmadi et al.) — Zenodo record 10625570 — CC BY 4.0.
   The overlay partial-labyrinth atlas geometry.

Usage
-----
    python data/fetch_sources.py --list        # show sources + URLs
    python data/fetch_sources.py --fetch iemap  # download IE-Map from Zenodo
    python data/fetch_sources.py --fetch david  # show David retrieval steps
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent
RAW_DIR = DATA_DIR / "raw"


@dataclass(frozen=True)
class Source:
    key: str
    title: str
    license: str
    landing_url: str
    note: str
    auto: bool  # True if openly resolvable via a stable download endpoint


SOURCES: dict[str, Source] = {
    "david": Source(
        key="david",
        title="David et al. 2016, Sci. Rep. 6:32772 — Supplementary Data 1-3",
        license="CC BY 4.0",
        landing_url="https://www.nature.com/articles/srep32772",
        note=(
            "Download Supplementary Data 1, 2 and 3 from the article's "
            "Supplementary Information section. These are the membranous-"
            "labyrinth surfaces of the canonical specimen. (Same specimen as "
            "the EarBank Ariadne TestData; we anchor provenance to this "
            "CC BY 4.0 supplement — see data/PROVENANCE.md.)"
        ),
        auto=False,
    ),
    "iemap": Source(
        key="iemap",
        title="IE-Map inner-ear atlas/template (Ahmadi et al.)",
        license="CC BY 4.0",
        landing_url="https://zenodo.org/records/10625570",
        note="Zenodo record 10625570. Use the Zenodo API or the download "
        "button on the record page.",
        auto=True,
    ),
}


def list_sources() -> None:
    for s in SOURCES.values():
        print(f"[{s.key}] {s.title}")
        print(f"    license : {s.license}")
        print(f"    url     : {s.landing_url}")
        print(f"    note    : {s.note}")
        print(f"    auto    : {'yes' if s.auto else 'manual'}")
        print()


def fetch(key: str) -> int:
    s = SOURCES.get(key)
    if s is None:
        print(f"unknown source: {key!r} (choose from {list(SOURCES)})",
              file=sys.stderr)
        return 2
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Source : {s.title}")
    print(f"License: {s.license}")
    print(f"URL    : {s.landing_url}")
    print()
    if not s.auto:
        print("This source requires a manual download (publisher supplement):")
        print(f"  {s.note}")
        print(f"  Save the files under: {RAW_DIR}/{key}/")
        return 0
    # Auto sources: we deliberately avoid hardcoding fragile binary URLs.
    # Resolve the Zenodo record's files via its public API at run time.
    try:
        import json
        import urllib.request

        api = "https://zenodo.org/api/records/10625570"
        with urllib.request.urlopen(api, timeout=30) as resp:  # noqa: S310
            record = json.load(resp)
        files = record.get("files", [])
        print(f"Zenodo record exposes {len(files)} file(s):")
        for f in files:
            name = f.get("key", "?")
            link = f.get("links", {}).get("self", "")
            print(f"  - {name}: {link}")
        print()
        print(f"To download, fetch each link into: {RAW_DIR}/{key}/")
        return 0
    except Exception as exc:  # pragma: no cover - network dependent
        print(f"Could not query Zenodo automatically ({exc}).")
        print(f"Open {s.landing_url} and download manually into "
              f"{RAW_DIR}/{key}/")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true",
                        help="list sources and their URLs")
    parser.add_argument("--fetch", metavar="KEY",
                        help="fetch/locate a source (david|iemap)")
    args = parser.parse_args(argv)

    if args.fetch:
        return fetch(args.fetch)
    # default action: list
    list_sources()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
