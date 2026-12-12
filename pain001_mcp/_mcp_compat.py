# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Compatibility layer over the ``mcp`` SDK's two supported majors.

``mcp`` 2.0 removed the ``mcp.server.fastmcp`` module. ``FastMCP`` became
``mcp.server.MCPServer``, ``Context`` moved to
``mcp.server.mcpserver.context``, and the prompt message classes moved to
``mcp.server.mcpserver.prompts.base``. Server construction, the
``.tool()`` / ``.resource()`` decorators and ``.run()`` are otherwise
identical, so a single indirection covers both.

Several result attributes were also renamed camelCase -> snake_case
(``isError`` -> ``is_error``); :func:`result_content` and
:func:`result_is_error` paper over those.

Import the server class, :data:`Context` and :func:`build_server` from
here rather than from ``mcp`` directly, so there is exactly one place to
update when the SDK moves again.

The two majors also differ in how ``serverInfo.version`` is set: 2.x
takes ``version=`` on the constructor and exposes ``.version`` read-only,
while 1.x has neither and needs the value poked onto the underlying
low-level server. :func:`build_server` and :func:`server_version` hide
that difference.

Only one major can be installed at a time, so whichever branch is not
taken is unreachable and carries ``pragma: no cover``. Both branches are
exercised in CI by running the suite twice — once against the pinned
requirements (2.x) and once against the floor of the declared range.
"""

from __future__ import annotations

from typing import Any

__all__ = [
    "MCP_MAJOR",
    "AssistantMessage",
    "Context",
    "MCPServer",
    "UserMessage",
    "build_server",
    "compact_catalogue",
    "result_content",
    "result_is_error",
    "result_structured",
    "server_version",
]


def _resolve() -> tuple[Any, Any, int]:
    """Return ``(server_class, context_class, major)`` for the installed SDK."""
    import mcp.server as _mcp_server

    server_cls = getattr(_mcp_server, "MCPServer", None)
    if server_cls is not None:  # mcp >= 2
        # Must be ``mcp.server.mcpserver.context``, NOT
        # ``mcp.server.context``. Both exist in 2.x and they are
        # *different classes*; only this one is what
        # ``find_context_parameter`` matches when deciding which tool
        # argument to inject. Annotating a tool with the other one makes
        # the parameter look like ordinary input, and building the tool
        # schema then dies with "Cannot generate a JsonSchema for
        # core_schema.IsInstanceSchema".
        from mcp.server.mcpserver.context import Context

        return server_cls, Context, 2

    # mcp 1.x. Imported dynamically on purpose: a static
    # ``from mcp.server import fastmcp`` cannot type-check while 2.x is
    # installed, because the module no longer exists there. Going
    # through the module object also avoids rebinding ``Context``, which
    # a second ``from … import Context`` would do.
    import importlib  # pragma: no cover

    fastmcp = importlib.import_module("mcp.server.fastmcp")  # pragma: no cover
    return fastmcp.FastMCP, fastmcp.Context, 1  # pragma: no cover


MCPServer, Context, MCP_MAJOR = _resolve()


def _resolve_prompts() -> tuple[Any, Any]:
    """Return ``(UserMessage, AssistantMessage)`` for the installed SDK.

    The prompt message classes moved from
    ``mcp.server.fastmcp.prompts.base`` to
    ``mcp.server.mcpserver.prompts.base`` in 2.0. Imported dynamically
    for the same reason as the server class: neither path type-checks
    while the other major is installed.
    """
    import importlib

    path = (
        "mcp.server.mcpserver.prompts.base"
        if MCP_MAJOR >= 2
        else "mcp.server.fastmcp.prompts.base"
    )
    base = importlib.import_module(path)
    return base.UserMessage, base.AssistantMessage


UserMessage, AssistantMessage = _resolve_prompts()


def _wrap_sep2164_http(app: Any) -> Any:
    """Serve SEP-2164 missing-resource -32602 JSON-RPC replies with HTTP 200."""

    async def _asgi(scope: Any, receive: Any, send: Any) -> None:
        """Intercept HTTP 400 SEP-2164 resource errors and return HTTP 200."""
        if scope["type"] != "http":
            await app(scope, receive, send)
            return
        start: dict[str, Any] | None = None

        async def _send(msg: dict[str, Any]) -> None:
            """Buffer HTTP 400 start frames until body inspection finishes."""
            nonlocal start
            if msg["type"] == "http.response.start" and msg["status"] == 400:
                start = dict(msg)
                return
            if start is not None:
                if b'"data":{"uri":' in msg.get("body", b""):
                    start["status"] = 200
                await send(start)
                start = None
            await send(msg)

        await app(scope, receive, _send)

    return _asgi


def _install_modern_shims(server: Any) -> None:
    """Align mcp 2.x Streamable HTTP discovery and SEP-2164 status codes."""
    import mcp.types as types
    from mcp_types.version import (
        HANDSHAKE_PROTOCOL_VERSIONS,
        MODERN_PROTOCOL_VERSIONS,
    )

    low = server._lowlevel_server
    http_versions = [
        *MODERN_PROTOCOL_VERSIONS,
        *HANDSHAKE_PROTOCOL_VERSIONS,
    ]
    stdio_versions = list(MODERN_PROTOCOL_VERSIONS)

    async def _discover(ctx: Any, _params: Any) -> Any:
        """Declare handshake fallback revisions only on HTTP requests."""
        versions = http_versions if ctx.request is not None else stdio_versions
        return types.DiscoverResult(
            supported_versions=versions,
            capabilities=low.get_capabilities(
                protocol_version=ctx.protocol_version
            ),
            instructions=low.instructions,
        )

    low.add_request_handler("server/discover", types.RequestParams, _discover)
    orig_http_app = server.streamable_http_app

    def _http_app(*args: Any, **kwargs: Any) -> Any:
        """Wrap the Starlette Streamable HTTP app with SEP-2164 handling."""
        return _wrap_sep2164_http(orig_http_app(*args, **kwargs))

    server.streamable_http_app = _http_app


def build_server(name: str, version: str) -> Any:
    """Construct the MCP server, reporting ``version`` in ``serverInfo``."""
    if MCP_MAJOR >= 2:
        built = MCPServer(name, version=version)
        _install_modern_shims(built)
        return built

    server = MCPServer(name)  # pragma: no cover  (FastMCP on 1.x)
    server._mcp_server.version = version  # pragma: no cover
    return server  # pragma: no cover


def server_version(server: Any) -> str:
    """Read back the version a server reports, across both majors."""
    version = getattr(server, "version", None)
    if version:
        return str(version)
    return str(server._mcp_server.version)  # pragma: no cover


def result_content(result: Any) -> Any:
    """The content list from a ``call_tool`` result, across both majors.

    2.x returns a ``CallToolResult`` (read ``.content``); 1.x returned
    the content list itself, or a ``(content, meta)`` tuple. Subscripting
    a 2.x result raises ``TypeError``.
    """
    content = getattr(result, "content", None)
    if content is not None:
        return content
    return result[0] if isinstance(result, tuple) else result


def result_structured(result: Any) -> Any:
    """The structured payload of a ``call_tool`` result, or ``None``.

    2.x exposes it as ``CallToolResult.structured_content``; 1.x put it
    in the second slot of a ``(content, structured)`` tuple. Prefer this
    over parsing the text blocks: 2.x emits *one block per item* when a
    tool returns a list, where 1.x emitted a single JSON array, so block
    parsing gives different answers on the two majors.
    """
    structured = getattr(result, "structured_content", None)
    if structured is not None:
        return structured
    if isinstance(result, tuple) and len(result) > 1:
        return result[1]
    return None


def result_is_error(result: Any) -> bool:
    """Whether a ``call_tool`` result is an error, across both majors.

    The attribute was renamed ``isError`` -> ``is_error`` in 2.0. The
    pydantic alias only covers construction kwargs, not attribute reads,
    so both spellings have to be probed.
    """
    if hasattr(result, "is_error"):  # mcp >= 2
        return bool(result.is_error)
    return bool(getattr(result, "isError", False))


def _strip_input_titles(node: Any) -> Any:
    """Drop redundant pydantic ``title`` and ``additionalProperties: true`` keys."""
    if isinstance(node, dict):
        return {
            key: _strip_input_titles(val)
            for key, val in node.items()
            if key != "title"
            and not (key == "additionalProperties" and val is True)
        }
    if isinstance(node, list):
        return [_strip_input_titles(item) for item in node]
    return node


def _resolve_output_ref(
    ref: str, defs: dict[str, Any], depth: int
) -> dict[str, Any]:
    """Inline a top-level ``$ref`` or collapse nested references to object."""
    ref_name = ref.rsplit("/", 1)[-1]
    if depth >= 1 or ref_name not in defs:
        return {"type": "object"}
    resolved: dict[str, Any] = _clean_output_node(
        defs[ref_name], defs, depth + 1
    )
    return resolved


def _clean_output_dict(
    node: dict[str, Any], defs: dict[str, Any], depth: int
) -> dict[str, Any]:
    """Strip metadata keys and collapse free-form nested dicts."""
    if "$ref" in node:
        return _resolve_output_ref(str(node["$ref"]), defs, depth)
    if (
        depth >= 1
        and node.get("type") == "object"
        and "properties" not in node
    ):
        return {"type": "object"}
    skip = {"title", "description", "$defs"}
    return {
        key: _clean_output_node(
            val, defs, depth + (1 if key == "properties" else 0)
        )
        for key, val in node.items()
        if key not in skip
    }


def _clean_output_node(node: Any, defs: dict[str, Any], depth: int = 0) -> Any:
    """Compact an output JSON Schema node while preserving structural keys."""
    if isinstance(node, list):
        return [_clean_output_node(item, defs, depth) for item in node]
    if isinstance(node, dict):
        return _clean_output_dict(node, defs, depth)
    return node


def compact_catalogue(server: Any) -> None:
    """Trim registered tool descriptions and schemas to selection essentials.

    Keeps every tool within passmcp's 500-token per-tool and 10,000-token
    catalogue budgets while retaining full Python docstrings for Sphinx.
    """
    manager = getattr(server, "_tool_manager", None)
    tools: dict[str, Any] = getattr(manager, "_tools", {})
    for tool in tools.values():
        lead = (tool.description or "").strip().split("\n\n")[0]
        tool.description = " ".join(lead.split())
        tool.parameters = _strip_input_titles(tool.parameters)
        meta = getattr(tool, "fn_metadata", None)
        out_schema = getattr(meta, "output_schema", None)
        if meta is not None and isinstance(out_schema, dict):
            defs = out_schema.get("$defs", {})
            meta.output_schema = _clean_output_node(out_schema, defs)
            tool.__dict__.pop("output_schema", None)
