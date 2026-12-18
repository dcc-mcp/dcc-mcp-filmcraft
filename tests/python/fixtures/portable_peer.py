"""Explicit Python-only offline MCP peer; never counts as vendor qualification."""

import json
import os
import signal
import sys
import time

commands = [
    "file.open",
    "file.saveCopy",
    "project.inspect",
    "sequence.inspect",
    "media.findMissing",
    "media.status",
    "file.exportMedia",
    "jobs.list",
]
for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    method = request["method"]
    if method == "initialize":
        value = {
            "protocolVersion": "2025-03-26",
            "serverInfo": {"name": "filmcraft", "version": "0.12.0"},
            "capabilities": {"tools": {}},
        }
    elif method == "tools/list":
        value = {
            "tools": [{"name": name, "inputSchema": {"type": "object"}} for name in ("command_list", "command_run")]
        }
    elif method == "tools/call":
        params = request["params"]
        if params["name"] == "command_list":
            result = [{"id": name} for name in commands]
        else:
            if params["arguments"]["id"] == "jobs.list" and "--flood" in sys.argv:
                if os.name != "nt":
                    signal.signal(signal.SIGTERM, signal.SIG_IGN)
                sys.stdout.buffer.write(b"x" * 8192 + b"\n" + b"x" * 1000000)
                sys.stdout.buffer.flush()
                while True:
                    time.sleep(1)
            if params["arguments"]["id"] == "jobs.list" and "--early-eof" in sys.argv:
                break
            result = [] if params["arguments"]["id"] == "jobs.list" else {"fixture": True}
        value = {"content": [{"type": "text", "text": json.dumps(result)}], "isError": False}
    else:
        value = {}
    print(json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": value}), flush=True)
