#!/usr/bin/env python3
"""Put the published site together: the landing page at / and Sphinx at /docs/.

The documentation used to be served from the root, so every old page address
gets a small page that forwards to its new home under /docs/.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"_static", "_sources", "_images", "_downloads"}

STUB = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<link rel="canonical" href="https://optics.engineering{target}">
<script>location.replace("{target}" + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body><p>This page has moved to <a href="{target}">{target}</a>.</p></body>
</html>
"""


def assemble(docs: Path, out: Path) -> int:
    if not (docs / "index.html").is_file():
        raise SystemExit(f"No built documentation in {docs}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "site", out)
    static = ROOT / "docs" / "source" / "_static"
    (out / "assets").mkdir()
    shutil.copy(static / "logo-photonics.svg", out / "assets" / "logo.svg")
    shutil.copy(static / "fonts" / "dm-sans-latin.woff2", out / "assets")
    shutil.copytree(docs, out / "docs", ignore=shutil.ignore_patterns(".doctrees", ".buildinfo"))

    moved = 0
    for page in sorted(docs.rglob("*.html")):
        relative = page.relative_to(docs)
        stub = out / relative
        if relative.parts[0] in SKIP or stub.exists():
            continue
        address = "/docs/" + relative.as_posix()
        if relative.name == "index.html":
            address = address[: -len("index.html")]
        stub.parent.mkdir(parents=True, exist_ok=True)
        stub.write_text(STUB.format(target=address))
        moved += 1
    return moved


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docs", type=Path, help="the Sphinx HTML output")
    parser.add_argument("out", type=Path, help="the site folder to (re)create")
    args = parser.parse_args()
    moved = assemble(args.docs, args.out)
    print(f"{args.out}: landing page, docs/ and {moved} forwarding pages")


if __name__ == "__main__":
    main()
