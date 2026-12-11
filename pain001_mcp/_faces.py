# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Faces: list target standards or project a pain.001 document (pain001 >= 0.0.78).

One parameterised tool over :mod:`pain001.faces` (ADR-0005 in the core
repository): calling ``project_face()`` with no document lists each face,
its target and the bindings it accepts; calling ``project_face(xml_content,
face, ...)`` returns the target payload and a loss report of every source
element the target could not carry. The document arrives as XML text and
goes through :func:`pain001.faces.project_face_text`, which never reads a
server path and refuses entity declarations.
"""

from __future__ import annotations

import importlib
from typing import Annotated, Any

from pydantic import Field
from typing_extensions import TypedDict

FACES_MISSING = (
    "faces need pain001 >= 0.0.78; the installed pain001 has no "
    "pain001.faces.project_face_text"
)


def _faces_api() -> Any | None:
    """Return :mod:`pain001.faces`, or ``None`` when the library predates it."""
    try:
        faces = importlib.import_module("pain001.faces")
    except ImportError:
        return None
    return faces if hasattr(faces, "project_face_text") else None


def _face_names() -> list[str]:
    """The registered face names, or none when the library has no faces."""
    faces = _faces_api()
    return [] if faces is None else list(faces.available_faces())


_FACE_NAMES = _face_names()
_FACE_LIST = (
    ", ".join(f"'{name}'" for name in _FACE_NAMES)
    or "call project_face() with no arguments"
)


def _face_schema(schema: dict[str, Any]) -> None:
    """Attach the registered face names as an enum on the string branch."""
    if not _FACE_NAMES:
        return
    for branch in schema.get("anyOf", []):
        if branch.get("type") == "string":
            branch["enum"] = _FACE_NAMES


_OptionalXmlContent = Annotated[
    str | None,
    Field(
        description=(
            "The full pain.001 document as XML text (not a file path), "
            "at most 10 MiB. Omit together with 'face' to list every "
            "supported face and its accepted bindings."
        )
    ),
]
_OptionalFaceName = Annotated[
    str | None,
    Field(
        description=(
            f"The target face: one of {_FACE_LIST} (e.g. 'berlin_group'). "
            "Omit together with 'xml_content' to list every supported face."
        ),
        json_schema_extra=_face_schema,
    ),
]
_Version = Annotated[
    str | None,
    Field(
        description=(
            "The pain.001 edition, e.g. 'pain.001.001.09'; omit to detect "
            "it from the document's namespace."
        )
    ),
]
_Bindings = Annotated[
    dict[str, Any] | None,
    Field(
        description=(
            "Values the message does not carry, keyed as project_face() "
            "lists them (e.g. {'ConsentId': 'consent-1'} for "
            "'uk_open_banking'); used for this call only."
        )
    ),
]


class FaceEntry(TypedDict):
    """One face: its name, its target and the binding keys it accepts."""

    name: str
    description: str
    bindings: list[str]


class LossReportResult(TypedDict):
    """Source leaves carried and not carried, by indexed path."""

    face: str
    total_source_elements: int
    mapped_count: int
    unmapped_count: int
    is_lossless: bool
    loss_ratio: float
    mapped_paths: list[str]
    unmapped_paths: list[str]


class FaceProjectionResult(TypedDict, total=False):
    """The target payload and its loss report, the face list, or a refusal."""

    error: str
    count: int
    faces: list[FaceEntry]
    face: str
    version: str
    payload: dict[str, Any]
    loss_report: LossReportResult


def project_face(
    xml_content: _OptionalXmlContent = None,
    face: _OptionalFaceName = None,
    version: _Version = None,
    bindings: _Bindings = None,
) -> FaceProjectionResult:
    """List supported target faces, or project a pain.001 XML document into one.

    Call with ``xml_content`` and ``face`` omitted to discover every
    supported target standard (e.g. ``'berlin_group'``,
    ``'uk_open_banking'``, ``'iso_2018'``) and the binding keys it accepts.
    Call with both ``xml_content`` and ``face`` set to project a pain.001
    document into that standard's JSON shape alongside a ``loss_report``
    listing every unmapped source element path. A face never invents a
    missing mandatory value: it returns ``{"error": ...}`` instead. To
    validate the XML document itself against XSD and rulebooks, use
    ``check_payment_file`` or ``validate_xml_against_schema``.

    Delegates to :func:`pain001.faces.list_supported_faces` and
    :func:`pain001.faces.project_face_text`.

    Args:
        xml_content: The pain.001 document as XML text, or ``None`` to list.
        face: The target face name, or ``None`` to list.
        version: Optional edition override (e.g. ``'pain.001.001.09'``).
        bindings: Optional side inputs the face accepts (e.g. ``ConsentId``).

    Returns:
        ``{"count", "faces": [...]}`` when listing,
        ``{"face", "version", "payload", "loss_report"}`` when projecting,
        or ``{"error": ...}`` on incomplete arguments, a face refusal, or
        an older pain001 without faces.
    """
    faces = _faces_api()
    if faces is None:
        return {"error": FACES_MISSING}
    if xml_content is None and face is None:
        entries: list[FaceEntry] = faces.list_supported_faces()
        return {"count": len(entries), "faces": entries}
    if xml_content is None or face is None:
        return {
            "error": (
                "pass both xml_content and face to project a document, "
                "or omit both to list supported faces"
            )
        }
    try:
        result = faces.project_face_text(
            xml_content, face, version=version, bindings=bindings
        )
    except faces.FaceError as exc:
        return {"error": str(exc)}
    projection: FaceProjectionResult = result.to_dict()
    return projection
