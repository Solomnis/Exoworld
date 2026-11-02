"""Kleine client voor de Unreal-MCP-server van de editor (http://127.0.0.1:8000/mcp).

    python Tools/Scripts/ue_mcp.py list                      # toolsets
    python Tools/Scripts/ue_mcp.py tools <toolset>           # tools in een toolset
    python Tools/Scripts/ue_mcp.py call <toolset> <tool> '<json-argumenten>'
    python Tools/Scripts/ue_mcp.py img <assetpad> <uit.png>   # thumbnail van een asset
    python Tools/Scripts/ue_mcp.py shot x y z pitch yaw <uit.png> [opwarm=15]   # viewport-opname
    python Tools/Scripts/ue_mcp.py cmd "stat fps" "r.X 1"          # console-commando's in de draaiende editor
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
    cmd = sys.argv[1]
    if cmd != "cmd":
        init()
    if cmd == "raw":
        print(json.dumps(rpc("tools/list"), indent=1)[:6000])
    elif cmd == "list":
        print(tool("list_toolsets", {}))
    elif cmd == "tools":
        print(tool("describe_toolset", {"toolset_name": sys.argv[2]}))
    elif cmd == "img":  # img <assetpad> <uit.png>: thumbnail van een asset
        import base64
        res = tool("call_tool", {"toolset_name": "EditorToolset.EditorAppToolset", "tool_name": "CaptureAssetImage",
                                 "arguments": {"assetPath": sys.argv[2]}})
        data = json.loads(res)["returnValue"]["data"] if res.strip().startswith("{") else None
        if not data:
            print(res[:500])
            return
        open(sys.argv[3], "wb").write(base64.b64decode(data))
        print("opgeslagen:", sys.argv[3])
    elif cmd == "shot":  # shot x y z pitch yaw <uit.png>: viewport-opname vanaf een camerapositie
        import base64
        x, y, z, pitch, yaw = map(float, sys.argv[2:7])
        t = {"location": {"x": x, "y": y, "z": z}, "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0},
             "scale": {"x": 1, "y": 1, "z": 1}}
        # een editor op de achtergrond rendert alleen bij een opname, en Nanite laadt pas detail tijdens het renderen:
        # eerst 15 opwarmbeelden (anders voxelblokjes)
        for _ in range(int(sys.argv[8]) if len(sys.argv) > 8 else 15):
            tool("call_tool", {"toolset_name": "EditorToolset.EditorAppToolset", "tool_name": "CaptureViewport",
                               "arguments": {"captureTransform": t, "bShowUI": False, "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0, "maxLabelDistance": 0, "classFilter": {"refPath": "/Script/Engine.Actor"}, "maxLabels": 0}}})
        res = tool("call_tool", {"toolset_name": "EditorToolset.EditorAppToolset", "tool_name": "CaptureViewport",
                                 "arguments": {"captureTransform": t, "bShowUI": False, "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0, "maxLabelDistance": 0, "classFilter": {"refPath": "/Script/Engine.Actor"}, "maxLabels": 0}}})
        try:
            data = json.loads(res)["returnValue"]["image"]["data"]
        except Exception:
            print(res[:500])
            return
        open(sys.argv[7], "wb").write(base64.b64decode(data))
        print("opgeslagen:", sys.argv[7])
    elif cmd == "cmd":  # cmd "<console-commando>" ...: via Saved/EWCommands.txt (plugin EWVegetationTools)
        from pathlib import Path
        f = Path(__file__).resolve().parents[2] / "Saved/EWCommands.txt"
        f.write_text(chr(10).join(sys.argv[2:]) + chr(10), encoding="utf-8")
        print("verstuurd:", sys.argv[2:])
        return
    elif cmd == "call":
        args = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
        print(tool("call_tool", {"toolset_name": sys.argv[2], "tool_name": sys.argv[3], "arguments": args}))


if __name__ == "__main__":
    main()
