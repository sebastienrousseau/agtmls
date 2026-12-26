# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib JSON-RPC 2.0 MCP server over stdio serving SEP-2640 skill:// resources (Plan P2.12).

Read-only, offline, zero-dependency server exposing:
  Resources: skill://<name> (with agtmls://skill/<name> compatibility alias)
  Tools:     search_skills, inspect_skill, audit_skill, verify_registry
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TextIO

from . import analyzer, digest

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "agtmls"
SKILL_SCHEMES = ("skill://", "agtmls://skill/")


def _load_index(root: Path) -> dict:
    return json.loads((root / "index.json").read_text(encoding="utf-8"))


def _skill_map(index: dict) -> dict[str, dict]:
    return {str(skill["name"]): skill for skill in index.get("skills", [])}


def _ok(req_id: object, result: dict) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _err(req_id: object, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_definitions() -> list[dict]:
    return [
        {
            "name": "search_skills",
            "description": "Search AgtMLS skills by keyword across name, description, bundle, and tags.",
            "inputSchema": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
        {
            "name": "inspect_skill",
            "description": "Return index metadata and SKILL.md body for one named skill.",
            "inputSchema": {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
            },
        },
        {
            "name": "audit_skill",
            "description": "Run static security analysis over one registry skill.",
            "inputSchema": {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
            },
        },
        {
            "name": "verify_registry",
            "description": "Verify on-disk SHA-256 digests of all registry skills against index.json.",
            "inputSchema": {"type": "object", "properties": {}},
        },
    ]


def _resources_list(index: dict) -> dict:
    return {
        "resources": [
            {
                "uri": f"skill://{skill['name']}",
                "name": skill["name"],
                "description": skill["description"],
                "mimeType": "text/markdown",
            }
            for skill in index.get("skills", [])
        ]
    }


def _strip_scheme(uri: str) -> str | None:
    for prefix in SKILL_SCHEMES:
        if uri.startswith(prefix):
            return uri[len(prefix):]
    return None


def _resources_read(root: Path, index: dict, params: dict, req_id: object) -> dict:
    uri = params.get("uri")
    name = _strip_scheme(uri) if isinstance(uri, str) else None
    skill = _skill_map(index).get(name or "")
    if skill is None:
        return _err(req_id, -32002, f"unknown skill resource: {uri!r}")
    body = (root / skill["path"] / "SKILL.md").read_text(encoding="utf-8")
    return _ok(req_id, {
        "contents": [{"uri": f"skill://{skill['name']}", "mimeType": "text/markdown", "text": body}]
    })


def _tool_result(payload: object, is_error: bool = False) -> dict:
    return {
        "content": [{"type": "text", "text": json.dumps(payload, indent=2, sort_keys=True)}],
        "isError": is_error,
    }


def _call_search(index: dict, arguments: dict) -> dict:
    terms = [t.lower() for t in str(arguments.get("query", "")).split() if t.strip()]
    matches = [
        {"name": s["name"], "bundle": s.get("bundle"), "description": s.get("description", "")}
        for s in index.get("skills", [])
        if all(t in f"{s['name']} {s.get('description', '')} {' '.join(s.get('tags', []))}".lower() for t in terms)
    ]
    return _tool_result({"count": len(matches), "skills": matches})


def _call_inspect(root: Path, index: dict, arguments: dict) -> dict:
    name = str(arguments.get("name", ""))
    skill = _skill_map(index).get(name)
    if skill is None:
        return _tool_result({"error": f"unknown skill: {name!r}"}, is_error=True)
    body = (root / skill["path"] / "SKILL.md").read_text(encoding="utf-8")
    return _tool_result({"metadata": skill, "body": body})


def _call_audit(root: Path, index: dict, arguments: dict) -> dict:
    name = str(arguments.get("name", ""))
    skill = _skill_map(index).get(name)
    if skill is None:
        return _tool_result({"error": f"unknown skill: {name!r}"}, is_error=True)
    findings = analyzer.audit_skill_target(root / skill["path"])
    rows = [{"rule": f.rule, "severity": f.severity, "line": f.line, "message": f.message} for f in findings]
    return _tool_result({"skill": name, "findings_count": len(rows), "findings": rows})


def _call_verify(root: Path, index: dict) -> dict:
    drift = []
    for skill in index.get("skills", []):
        actual = digest.skill_digest(root / skill["path"])
        if actual != skill.get("integrity"):
            drift.append({"skill": skill["name"], "expected": skill.get("integrity"), "actual": actual})
    return _tool_result({"ok": not drift, "skills_checked": len(index.get("skills", [])), "drift": drift})


def _tools_call(root: Path, index: dict, params: dict, req_id: object) -> dict:
    name = params.get("name")
    args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
    if name == "search_skills":
        return _ok(req_id, _call_search(index, args))
    if name == "inspect_skill":
        return _ok(req_id, _call_inspect(root, index, args))
    if name == "audit_skill":
        return _ok(req_id, _call_audit(root, index, args))
    if name == "verify_registry":
        return _ok(req_id, _call_verify(root, index))
    return _err(req_id, -32601, f"unknown tool: {name!r}")


def handle_request(request: dict, root: Path) -> dict | None:
    """Process one JSON-RPC 2.0 request object; return None for notifications."""
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params") if isinstance(request.get("params"), dict) else {}
    if not isinstance(method, str):
        return _err(req_id, -32600, "invalid request: missing method")
    if method.startswith("notifications/"):
        return None
    index = _load_index(root)
    if method == "initialize":
        return _ok(req_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"resources": {}, "tools": {}},
            "serverInfo": {"name": SERVER_NAME, "version": str(index.get("registry_version", "unknown"))},
        })
    if method == "ping":
        return _ok(req_id, {})
    if method == "resources/list":
        return _ok(req_id, _resources_list(index))
    if method == "resources/read":
        return _resources_read(root, index, params, req_id)
    if method == "tools/list":
        return _ok(req_id, {"tools": _tool_definitions()})
    if method == "tools/call":
        return _tools_call(root, index, params, req_id)
    return _err(req_id, -32601, f"method not found: {method}")


def serve_stdio(in_stream: TextIO, out_stream: TextIO, root: Path) -> int:
    """Serve newline-delimited JSON-RPC 2.0 messages until EOF."""
    for raw in in_stream:
        line = raw.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            response: dict | None = _err(None, -32700, "parse error")
        else:
            response = handle_request(msg, root) if isinstance(msg, dict) else _err(None, -32600, "invalid request")
        if response is not None:
            out_stream.write(json.dumps(response, sort_keys=True) + "\n")
            out_stream.flush()
    return 0
