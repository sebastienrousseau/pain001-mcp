# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Example corpus tools (pain001 >= 0.0.67).

Two parameterised read-only tools over :mod:`pain001.corpus`:
``list_corpus_files`` lists market scenarios and coverage sets (and
optionally includes an edition's schema coverage report), and
``get_corpus_file`` retrieves one scenario's XML, its provenance sidecar,
or both. An older core without the corpus gets a clear error payload,
never an import failure.
"""

import importlib
from typing import Annotated, Any, Literal, cast

from pydantic import Field

from pain001_mcp._shapes import (
    CorpusCoverageResult,
    CorpusFileEntry,
    CorpusFileResult,
    CorpusListResult,
    CorpusProvenanceResult,
)

_CORPUS_MISSING = (
    "the example corpus needs pain001 >= 0.0.67; the installed pain001 "
    "has no pain001.corpus module"
)


def _corpus_api() -> Any | None:
    """Return :mod:`pain001.corpus`, or ``None`` when the library predates it."""
    try:
        return importlib.import_module("pain001.corpus")
    except ImportError:
        return None


_CorpusKind = Annotated[
    str | None,
    Field(
        description=(
            "'market' for the realistic per-country scenarios, "
            "'coverage' for the schema coverage sets, or omit for both."
        )
    ),
]
_CorpusCountry = Annotated[
    str | None,
    Field(
        description=(
            "Two-letter country code to keep one market pack only, "
            "e.g. 'GB' or 'CH'. Ignored for coverage files."
        )
    ),
]
_CorpusVersion = Annotated[
    str | None,
    Field(
        description=(
            "Keep only files of this message type, e.g. 'pain.001.001.09'."
        )
    ),
]
_IncludeCoverage = Annotated[
    bool,
    Field(
        description=(
            "When true, attach the XSD path and choice-branch coverage "
            "report for 'version' (e.g. version='pain.001.001.13', "
            "include_coverage=True). Requires 'version' to be provided."
        )
    ),
]
_ScenarioId = Annotated[
    str,
    Field(
        description=(
            "The market scenario, e.g. 'gb.chaps.property-purchase' "
            "(from list_corpus_files)."
        )
    ),
]
_ScenarioVersion = Annotated[
    str,
    Field(description="The message type, e.g. 'pain.001.001.09'."),
]
_ScenarioVariant = Annotated[
    str | None,
    Field(
        description=(
            "An overlay id for the bank variant, e.g. "
            "'gb.example.priority'; omit for the generic file."
        )
    ),
]
_CorpusDetail = Annotated[
    Literal["xml", "provenance", "both"],
    Field(
        description=(
            "What to return for the scenario: 'xml' (default) for the "
            "validated ISO 20022 XML document, 'provenance' for its "
            "provenance sidecar (sources, confidence, ladder verdict, "
            "SHA-256), or 'both' for XML and provenance together."
        )
    ),
]


def _entry(entry: Any) -> CorpusFileEntry:
    """Return the index row the tool reports for one corpus file."""
    return {
        "kind": entry.kind,
        "scenario_id": entry.scenario_id,
        "version": entry.version,
        "country": entry.country,
        "family": entry.family,
        "variant": entry.variant,
        "file": entry.path.name,
    }


def _matching_files(
    corpus: Any,
    kind: str | None,
    country: str | None,
    version: str | None,
) -> list[CorpusFileEntry]:
    """Filter ``corpus.list_files(kind)`` by country and message edition."""
    wanted_country = country.upper() if country else None
    return [
        _entry(entry)
        for entry in corpus.list_files(kind)
        if (not wanted_country or entry.country == wanted_country)
        and (not version or entry.version == version)
    ]


def list_corpus_files(
    kind: _CorpusKind = None,
    country: _CorpusCountry = None,
    version: _CorpusVersion = None,
    include_coverage: _IncludeCoverage = False,
) -> CorpusListResult:
    """List example corpus files, and optionally an edition's XSD coverage report.

    Use this to discover ``scenario_id``, ``version`` and ``variant``
    identifiers of the validated ISO 20022 files ``pain001`` ships
    (e.g. ``kind='market'``, ``country='GB'``), or set
    ``include_coverage=True`` with ``version='pain.001.001.13'`` to also
    inspect element-path and choice-branch coverage. To fetch one market
    scenario's XML or provenance sidecar, call ``get_corpus_file``.

    Args:
        kind: ``'market'``, ``'coverage'`` or ``None`` for both.
        country: Optional two-letter country filter for market files.
        version: Optional message-type filter (required for coverage).
        include_coverage: Attach the XSD coverage report for ``version``.

    Returns:
        ``{"count", "files": [...]}`` (plus ``"coverage"`` when requested),
        or ``{"error": ...}`` when ``include_coverage`` lacks a valid
        coverage edition or the installed pain001 has no corpus.
    """
    corpus = _corpus_api()
    if corpus is None:
        return {"error": _CORPUS_MISSING}
    if include_coverage and not version:
        return {
            "error": (
                "version is required when include_coverage is true "
                "(e.g. 'pain.001.001.13')"
            )
        }
    files = _matching_files(corpus, kind, country, version)
    result: CorpusListResult = {"count": len(files), "files": files}
    if include_coverage:
        try:
            report: dict = corpus.coverage_report(version)
        except FileNotFoundError as exc:
            return {"error": str(exc)}
        result["coverage"] = cast(CorpusCoverageResult, report)
    return result


def get_corpus_file(
    scenario_id: _ScenarioId,
    version: _ScenarioVersion,
    variant: _ScenarioVariant = None,
    detail: _CorpusDetail = "xml",
) -> CorpusFileResult:
    """Return a validated corpus example file's XML, provenance sidecar, or both.

    Use this to retrieve a ready-made market payment scenario discovered via
    ``list_corpus_files`` (e.g. ``scenario_id='gb.chaps.property-purchase'``,
    ``version='pain.001.001.09'``) with ``detail='xml'`` (default),
    ``detail='provenance'`` or ``detail='both'``. To check a caller-supplied
    payment XML document rather than reading a bundled example, use
    ``check_payment_file``.

    Args:
        scenario_id: The market scenario identifier.
        version: The message type edition.
        variant: Optional bank overlay variant id, else ``None``.
        detail: ``'xml'`` (default), ``'provenance'`` or ``'both'``.

    Returns:
        ``{"scenario_id", "version", "variant", "xml"?, "provenance"?}``,
        or ``{"error": ...}`` when the scenario, edition, detail mode or
        corpus module is unavailable.
    """
    corpus = _corpus_api()
    if corpus is None:
        return {"error": _CORPUS_MISSING}
    if detail not in ("xml", "provenance", "both"):
        return {
            "error": (
                f"Unsupported corpus detail: {detail!r} "
                "(expected 'xml', 'provenance' or 'both')"
            )
        }
    out: CorpusFileResult = {
        "scenario_id": scenario_id,
        "version": version,
        "variant": variant,
    }
    try:
        if detail in ("xml", "both"):
            out["xml"] = corpus.get_file(scenario_id, version, variant)
        if detail in ("provenance", "both"):
            record: dict = corpus.provenance(scenario_id, version, variant)
            out["provenance"] = cast(CorpusProvenanceResult, record)
    except FileNotFoundError as exc:
        return {"error": str(exc)}
    return out
