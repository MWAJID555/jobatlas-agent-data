#!/usr/bin/env python3
"""End-to-end test: spawn the MCP server and speak JSON-RPC to it."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def rpc(proc, msg):
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if "id" not in msg:
        return None
    return json.loads(proc.stdout.readline())


def tool_text(resp):
    return json.loads(resp["result"]["content"][0]["text"])


def main():
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "server.py")],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, cwd=ROOT)
    try:
        init = rpc(proc, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                          "params": {"protocolVersion": "2024-11-05",
                                     "capabilities": {},
                                     "clientInfo": {"name": "test", "version": "0"}}})
        print("initialize:", init["result"]["serverInfo"])
        rpc(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        tools = rpc(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools["result"]["tools"]]
        print("tools/list:", names)
        assert names == ["search_jobs", "get_job", "dataset_stats"]

        stats = tool_text(rpc(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                     "params": {"name": "dataset_stats", "arguments": {}}}))
        print("dataset_stats total_jobs:", stats["total_jobs"])
        print("visa values:", stats["visa_sponsorship_values"])
        assert stats["total_jobs"] == 3

        found = tool_text(rpc(proc, {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                                     "params": {"name": "search_jobs", "arguments": {
                                         "country": "USA", "category": "Software",
                                         "limit": 3}}}))
        print("search USA+Software total_matching:", found["total_matching"],
              "returned:", found["returned"])
        for j in found["jobs"]:
            print(" -", j["title"], "|", j["company"], "| visa:", j["visa_sponsorship"])
        assert found["returned"] == 1

        first_id = found["jobs"][0]["id"]
        one = tool_text(rpc(proc, {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                                   "params": {"name": "get_job",
                                              "arguments": {"job_id": first_id}}}))
        print("get_job found:", one["found"], "| eligibility:", one["job"]["eligibility"])
        assert one["found"] and one["job"]["id"] == first_id

        missing = tool_text(rpc(proc, {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                                       "params": {"name": "get_job",
                                                  "arguments": {"job_id": "no-such-job"}}}))
        print("get_job missing handled:", missing["found"] is False)
        assert missing["found"] is False

        print("ALL TESTS PASSED")
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()
