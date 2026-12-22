#!/usr/bin/env python3
"""Minimal Unreal MCP client for probes: mcp_call.py <tool> [json-args].

Special tools: 'tools/list' lists the meta-tools. Uses the editor's local
server (http://127.0.0.1:8000/mcp by default, UE_MCP_URL to override).
"""
import json, os, sys, urllib.request

URL = os.environ.get("UE_MCP_URL", "http://127.0.0.1:8000/mcp")
HDR = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}

def post(body, sid=None):
    h = dict(HDR)
    if sid:
        h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(URL, json.dumps(body).encode(), h)
    with urllib.request.urlopen(req, timeout=300) as r:
        text = r.read().decode()
        sid = r.headers.get("Mcp-Session-Id", sid)
    if text.startswith("event:") or text.startswith("data:"):
        text = "\n".join(l[5:] for l in text.splitlines() if l.startswith("data:"))
    return (json.loads(text) if text.strip() else None), sid

def main():
    tool = sys.argv[1]
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    _, sid = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {},
        "clientInfo": {"name": "warlords-probe", "version": "0"}}})
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    if tool == "tools/list":
        res, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)
    else:
        res, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                       "params": {"name": tool, "arguments": args}}, sid)
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
