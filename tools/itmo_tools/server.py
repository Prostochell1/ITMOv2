#!/usr/bin/env python3
"""
Minimal MCP server: itmo-tools
- Tool: make_test
  Input: {"target": "demo"|"lab"}
  Behavior:
    demo -> make -C practices/practice03/lab/demo test
    lab  -> make -C practices/practice03/lab test
  Output (in tool result content json): { ok: bool, exitCode: int, stdout_tail: str, error?: str }

No external dependencies.
"""

import json
import os
import sys
import subprocess
import shutil
from typing import Dict, Any, Tuple


PROTOCOL_VERSION = "2025-05-01"
SERVER_INFO = {"name": "itmo-tools", "version": "0.1.0"}


def _write_response(obj: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _error(id_value, code: int, message: str) -> None:
    _write_response({
        "jsonrpc": "2.0",
        "id": id_value,
        "error": {"code": code, "message": message},
    })


def _list_tools(id_value):
    tool = {
        "name": "make_test",
        "description": "Run project tests via make for demo or lab targets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "enum": ["demo", "lab"],
                    "description": "Which test suite to run: demo or lab",
                }
            },
            "required": ["target"],
            "additionalProperties": False,
        },
    }
    _write_response({
        "jsonrpc": "2.0",
        "id": id_value,
        "result": {"tools": [tool]},
    })


def _run_make_for_target(target: str) -> Tuple[bool, int, str, str]:
    """Return (ok, exit_code, stdout_tail, error)"""
    root = os.getcwd()

    if target == "demo":
        demo_candidates = [
            os.path.join(root, "practices/practice03/lab/demo"),
            os.path.join(root, "practices/practice_03/lab/demo"),
        ]
        path = next((p for p in demo_candidates if os.path.exists(p)), "")
        if path.endswith("practice_03/lab/demo"):
            cmd = ["make", "-C", "practices/practice_03/lab/demo", "test"]
        elif path.endswith("practice03/lab/demo"):
            cmd = ["make", "-C", "practices/practice03/lab/demo", "test"]
        else:
            cmd = None
        fallback = ([sys.executable, "-m", "unittest", "-v"], path) if path else (None, None)
    elif target == "lab":
        lab_candidates = [
            os.path.join(root, "practices/practice03/lab"),
            os.path.join(root, "practices/practice_03/lab"),
        ]
        path = next((p for p in lab_candidates if os.path.exists(p)), "")
        if path.endswith("practice_03/lab"):
            cmd = ["make", "-C", "practices/practice_03/lab", "test"]
        elif path.endswith("practice03/lab"):
            cmd = ["make", "-C", "practices/practice03/lab", "test"]
        else:
            cmd = None
        # Fallback to running demo tests directly if make is unavailable
        demo_candidates = [
            os.path.join(root, "practices/practice03/lab/demo"),
            os.path.join(root, "practices/practice_03/lab/demo"),
        ]
        demo_path = next((p for p in demo_candidates if os.path.exists(p)), "")
        fallback = ([sys.executable, "-m", "unittest", "-v"], demo_path) if demo_path else (None, None)
    else:
        return False, 0, "", f"invalid target: {target}"

    if not cmd:
        return False, 0, "", "could not resolve project path for target"

    try:
        # If make is absent, use fallback
        if shutil.which("make") is None and fallback[0] is not None:
            proc = subprocess.run(
                fallback[0],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=fallback[1],
            )
        else:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=root,
            )
        out = proc.stdout or ""
        # last 80 lines as tail
        lines = out.splitlines()
        tail = "\n".join(lines[-80:])
        ok = proc.returncode == 0
        return ok, proc.returncode, tail, ""
    except FileNotFoundError as e:
        # If command missing and no fallback possible
        return False, 127, "", f"command not found: {e}"
    except Exception as e:  # noqa: BLE001
        return False, 1, "", f"unexpected error: {e}"


def _call_tool(id_value, params: Dict[str, Any]):
    name = params.get("name")
    arguments = params.get("arguments") or {}

    if name != "make_test":
        _error(id_value, -32601, f"unknown tool: {name}")
        return

    target = arguments.get("target")
    if target not in {"demo", "lab"}:
        payload = {"ok": False, "exitCode": 0, "stdout_tail": "", "error": "invalid target"}
        _write_response({
            "jsonrpc": "2.0",
            "id": id_value,
            "result": {"content": [{"type": "json", "json": payload}]},
        })
        return

    ok, code, tail, error = _run_make_for_target(target)
    payload = {"ok": ok, "exitCode": code, "stdout_tail": tail}
    if error:
        payload["error"] = error

    _write_response({
        "jsonrpc": "2.0",
        "id": id_value,
        "result": {"content": [{"type": "json", "json": payload}]},
    })


def main() -> None:
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue

        method = msg.get("method")
        id_value = msg.get("id")
        params = msg.get("params") or {}

        if method == "initialize":
            _write_response({
                "jsonrpc": "2.0",
                "id": id_value,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "serverInfo": SERVER_INFO,
                    "capabilities": {"tools": {}},
                },
            })
        elif method in ("tools/list", "tools.list"):
            _list_tools(id_value)
        elif method in ("tools/call", "tools.call"):
            _call_tool(id_value, params)
        elif method == "ping":
            _write_response({"jsonrpc": "2.0", "id": id_value, "result": {}})
        else:
            _error(id_value, -32601, f"unknown method: {method}")


if __name__ == "__main__":
    main()
