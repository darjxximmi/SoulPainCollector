"""Send one command to the Blender MCP addon socket (TCP 127.0.0.1:9876).

Usage:
    python blender_mcp_client.py <script.py>      # run a .py file as execute_code
    python blender_mcp_client.py --scene          # print scene info
    python blender_mcp_client.py --ping
"""

import json
import socket
import sys

HOST = "127.0.0.1"
PORT = 9876


def send(command, timeout=1800):
    sock = socket.create_connection((HOST, PORT), timeout=15)
    sock.sendall(json.dumps(command).encode("utf-8"))
    sock.settimeout(timeout)
    buf = b""
    while True:
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
        try:
            return json.loads(buf.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
    try:
        return json.loads(buf.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {"status": "error", "message": "unparsed reply", "raw": buf.decode("utf-8", "replace")}
    finally:
        sock.close()


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    if args[0] == "--scene":
        reply = send({"type": "get_scene_info", "params": {}})
    elif args[0] == "--ping":
        reply = send({"type": "ping", "params": {}})
    else:
        files = []
        call = None
        i = 0
        while i < len(args):
            if args[i] == "--call":
                call = args[i + 1]
                i += 2
                continue
            files.append(args[i])
            i += 1
        parts = []
        for path in files:
            with open(path, "r", encoding="utf-8") as handle:
                parts.append(handle.read())
        code = "\n\n".join(parts)
        if call:
            code += "\n\n" + call + "()\n"
        reply = send({"type": "execute_code", "params": {"code": code}})
    print(json.dumps(reply, indent=2))
    return 0 if reply.get("status") != "error" else 1


if __name__ == "__main__":
    sys.exit(main())
