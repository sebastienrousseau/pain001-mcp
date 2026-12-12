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
            "Full pain.001 XML text (<= 10 MiB, not a path). "
            "Omit with 'face' to list faces and bindings."
        )
    ),
]
_OptionalFaceName = Annotated[
    str | None,
    Field(
        description=(
            f"Target face ({_FACE_LIST}); omit with 'xml_content' to list."
        ),
        json_schema_extra=_face_schema,
    ),
]
_Version = Annotated[
    str | None,
    Field(
        description=(
            "Edition override, e.g. 'pain.001.001.09'; omit to detect from XML."
        )
    ),
]
_Bindings = Annotated[
    dict[str, Any] | None,
    Field(
        description=(
            "Extra face bindings, e.g. {'ConsentId': 'c-1'} for "
            "'uk_open_banking'."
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
    """List supported payment API projection faces when called with no
    arguments, or project an in-memory pain.001 XML string into a target
    standard ('berlin_group', 'uk_open_banking', or 'iso_2018') with optional
    bindings. Closed-world read-only transform that refuses XML entities, never
    invents missing mandatory fields, and returns {"face", "version",
    "payload", "loss_report"} listing unmapped paths, or {"error": ...} on
    incomplete inputs. For XML validity checks, see check_payment_file or
    validate_xml_against_schema.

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
