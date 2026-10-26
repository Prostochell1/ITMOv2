#!/usr/bin/env python3
import json
import subprocess
import sys
import os


def send(proc, obj):
    proc.stdin.write((json.dumps(obj) + "\n").encode())
    proc.stdin.flush()


def recv(proc):
    line = proc.stdout.readline()
    if not line:
        return None
    try:
        return json.loads(line.decode())
    except Exception:
        return None


def call_tool(proc, name, arguments, id_):
    send(proc, {"jsonrpc": "2.0", "id": id_, "method": "tools.call", "params": {"name": name, "arguments": arguments}})
    while True:
        msg = recv(proc)
        if msg and msg.get("id") == id_:
            return msg


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    proc = subprocess.Popen(
        [sys.executable, "tools/itmo_tools/server.py"],
        cwd=root,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )

    # initialize
    send(proc, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    _ = recv(proc)

    # tools.list (optional)
    send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools.list", "params": {}})
    _ = recv(proc)

    # Call demo
    demo = call_tool(proc, "make_test", {"target": "demo"}, 3)
    demo_payload = (demo or {}).get("result", {}).get("content", [{}])[0].get("json", {})
    print("DEMO:")
    print(json.dumps(demo_payload, ensure_ascii=False, indent=2))

    # Call unknown
    bad = call_tool(proc, "make_test", {"target": "unknown"}, 4)
    bad_payload = (bad or {}).get("result", {}).get("content", [{}])[0].get("json", {})
    print("UNKNOWN:")
    print(json.dumps(bad_payload, ensure_ascii=False, indent=2))

    try:
        proc.stdin.close()
    except Exception:
        pass
    proc.terminate()


if __name__ == "__main__":
    main()
