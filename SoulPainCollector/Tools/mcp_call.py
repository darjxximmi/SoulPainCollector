import json, sys, urllib.request, uuid

URL = "http://127.0.0.1:8000/mcp"
SESSION = {"id": None}
_nid = [0]

def _post(payload):
    _nid[0] += 1
    payload.setdefault("jsonrpc", "2.0")
    payload.setdefault("id", _nid[0])
    data = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if SESSION["id"]:
        req.add_header("Mcp-Session-Id", SESSION["id"])
    with urllib.request.urlopen(req, timeout=120) as resp:
        sid = resp.headers.get("Mcp-Session-Id")
        if sid:
            SESSION["id"] = sid
        body = resp.read().decode("utf-8", "replace")
    # SSE or plain JSON
    if body.lstrip().startswith("{"):
        return json.loads(body)
    for line in body.splitlines():
        if line.startswith("data: "):
            chunk = line[6:].strip()
            if chunk:
                try:
                    obj = json.loads(chunk)
                except Exception:
                    continue
                if obj.get("id") == payload.get("id"):
                    return obj
    raise RuntimeError("no matching response: " + body[:500])

def init():
    _post({"method": "initialize", "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "codebuff-cli", "version": "1.0"}}})
    # notification: no id
    data = json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}).encode()
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if SESSION["id"]:
        req.add_header("Mcp-Session-Id", SESSION["id"])
    urllib.request.urlopen(req, timeout=30).read()

def call(toolset, tool, args):
    payload = {"method": "tools/call", "params": {
        "name": "call_tool",
        "arguments": {"toolset_name": toolset, "tool_name": tool, "arguments": args}}}
    res = _post(payload)
    if "error" in res:
        return res
    content = res.get("result", {}).get("content", [])
    out = []
    for c in content:
        if c.get("type") == "text":
            out.append(c.get("text", ""))
    return "\n".join(out)

if __name__ == "__main__":
    init()
    if len(sys.argv) < 3:
        print(call(sys.argv[1], "list_tools", {}))
        sys.exit(0)
    toolset, tool = sys.argv[1], sys.argv[2]
    args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    print(call(toolset, tool, args))
