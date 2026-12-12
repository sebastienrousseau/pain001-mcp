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
    """Discover bundled, pre-validated ISO 20022 example XML files by filtering
    on kind ('market' for realistic country scenarios, 'coverage' for synthetic
    XSD-branch fixtures, or None for both), two-letter country ('GB', 'CH'),
    and message version ('pain.001.001.09'). Note the difference:
    kind='coverage' lists synthetic XML fixture files, whereas
    include_coverage=True (which requires version, e.g. 'pain.001.001.13')
    attaches that edition's XSD element-path and choice-branch coverage report.
    Pure read-only lookup returning {"count", "files", "coverage"?} or
    {"error": ...}; pass a discovered scenario_id and version to
    get_corpus_file to fetch its XML or provenance.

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
    """Retrieve a bundled ISO 20022 market example discovered via
    list_corpus_files (for example scenario_id='gb.chaps.property-purchase',
    version='pain.001.001.09', optional bank variant). Set detail='xml'
    (default) for the validated XML string, detail='provenance' for its
    SHA-256, rule sources, confidence tier, and validation-ladder record, or
    detail='both' for both payloads together. Closed-world read-only lookup
    over packaged fixtures returning {"error": ...} on unknown scenarios; to
    validate your own XML document, choose check_payment_file.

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
