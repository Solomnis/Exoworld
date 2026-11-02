"""Kleine client voor de Unreal-MCP-server van de editor (http://127.0.0.1:8000/mcp).

    python Tools/Scripts/ue_mcp.py list                      # toolsets
    python Tools/Scripts/ue_mcp.py tools <toolset>           # tools in een toolset
    python Tools/Scripts/ue_mcp.py call <toolset> <tool> '<json-argumenten>'
    python Tools/Scripts/ue_mcp.py py "<python-code>"        # Python in de editor (via de python-toolset)
"""
import json
import sys
import urllib.request

URL = "http://127.0.0.1:8000/mcp"
_session = None
_id = 0


def _post(payload):
    global _session
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if _session:
        headers["Mcp-Session-Id"] = _session
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=600) as resp:
        _session = resp.headers.get("Mcp-Session-Id") or _session
        body = resp.read().decode("utf-8", "replace")
    if not body.strip():
        return None
    if body.lstrip().startswith("data:") or "\ndata:" in body:
        lines = [l[5:].strip() for l in body.splitlines() if l.startswith("data:")]
        body = lines[-1]
    return json.loads(body)


def rpc(method, params=None):
    global _id
    _id += 1
    return _post({"jsonrpc": "2.0", "id": _id, "method": method, "params": params or {}})


def init():
    rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "ew-cli", "version": "1"}})
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"})


def tool(name, arguments):
    r = rpc("tools/call", {"name": name, "arguments": arguments})
    if "error" in r:
        return r["error"]
    return "\n".join(c.get("text", "") for c in r["result"].get("content", []))


def main():
    init()
    cmd = sys.argv[1]
    if cmd == "raw":
        print(json.dumps(rpc("tools/list"), indent=1)[:6000])
    elif cmd == "list":
        print(tool("list_toolsets", {}))
    elif cmd == "tools":
        print(tool("describe_toolset", {"toolset_name": sys.argv[2]}))
    elif cmd == "call":
        args = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
        print(tool("call_tool", {"toolset_name": sys.argv[2], "tool_name": sys.argv[3], "arguments": args}))


if __name__ == "__main__":
    main()
