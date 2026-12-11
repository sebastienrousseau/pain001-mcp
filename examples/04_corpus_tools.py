# Copyright (C) 2023-2026 Pain001. All rights reserved.
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The example-corpus tools, called directly.

pain001 ships a corpus of validated example files from 0.0.67: realistic
payments per country and rail, schema coverage sets, and a provenance
record beside every payment file. The MCP server exposes it through
``list_corpus_files`` (with ``include_coverage``) and ``get_corpus_file``
(with ``detail='xml'``, ``'provenance'`` or ``'both'``).

With a pain001 that predates the corpus the tools answer with an
``error`` payload instead of failing, and this script shows that path
too, so it runs against either library.

Run::

    python examples/04_corpus_tools.py
"""

from __future__ import annotations

import pain001_mcp.server as server


def _show_absent(error: str) -> None:
    """Verify every corpus mode returns an error dict when absent."""
    print("corpus unavailable:", error)
    calls = (
        server.get_corpus_file(
            "gb.chaps.property-purchase", "pain.001.001.09"
        ),
        server.get_corpus_file(
            "gb.chaps.property-purchase",
            "pain.001.001.09",
            detail="provenance",
        ),
        server.list_corpus_files(
            version="pain.001.001.13", include_coverage=True
        ),
    )
    for out in calls:
        assert "error" in out
    print("every corpus tool returns the same error payload; nothing raised")


def main() -> None:
    """Call each corpus tool mode and print what came back."""
    listed = server.list_corpus_files(kind="market")
    if "error" in listed:
        _show_absent(listed["error"])
        return

    print(f"list_corpus_files(kind='market') -> {listed['count']} files")
    first = listed["files"][0]
    print("  first:", first["scenario_id"], first["version"], first["country"])

    by_country = server.list_corpus_files(kind="market", country="gb")
    assert all(f["country"] == "GB" for f in by_country["files"])
    print(f"list_corpus_files(country='gb') -> {by_country['count']} files")

    got = server.get_corpus_file(first["scenario_id"], first["version"])
    assert got["xml"].startswith("<?xml")
    print(
        f"get_corpus_file -> {len(got['xml'])} characters of {first['version']}"
    )

    prov = server.get_corpus_file(
        first["scenario_id"], first["version"], detail="provenance"
    )["provenance"]
    assert prov["validation"]["xsd"]["errors"] == 0
    print(
        "get_corpus_file(detail='provenance') -> confidence",
        prov["provenance"]["confidence"],
        "sha256",
        prov["sha256"][:12] + "...",
    )

    missing = server.get_corpus_file(first["scenario_id"], "pain.001.001.02")
    assert "error" in missing
    print("get_corpus_file (unknown edition) ->", missing["error"])

    report = server.list_corpus_files(
        version="pain.001.001.13", include_coverage=True
    )["coverage"]
    assert report["complete"]
    print(
        "list_corpus_files(include_coverage=True) -> "
        f"{len(report['files'])} files, first {report['files'][0]['name']}"
    )
    print("Corpus tools example completed.")


if __name__ == "__main__":
    main()
