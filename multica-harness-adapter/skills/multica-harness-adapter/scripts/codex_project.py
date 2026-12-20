#!/usr/bin/env python3
"""Return one local Desktop project's ordered directories through Codex app-server."""

import argparse
import asyncio
import json
import sys


async def discover(args):
    proc = await asyncio.create_subprocess_exec(
        args.codex, "app-server", "--stdio",
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        limit=16 * 1024 * 1024,
    )
    request_id = 0

    async def send(message):
        proc.stdin.write((json.dumps(message) + "\n").encode())
        await proc.stdin.drain()

    async def call(method, params):
        nonlocal request_id
        request_id += 1
        await send({"id": request_id, "method": method, "params": params})
        while line := await proc.stdout.readline():
            response = json.loads(line)
            if response.get("id") != request_id:
                continue
            if "error" in response:
                raise ValueError(f"{method}: {response['error']}")
            return response["result"]
        raise ValueError(f"Codex closed stdout during {method}")

    try:
        await call("initialize", {
            "clientInfo": {"name": "multica-harness-adapter", "version": "1"},
            "capabilities": {"experimentalApi": True},
        })
        await send({"method": "initialized"})
        project_id = args.id
        if args.name is not None:
            cursor = None
            matches = []
            while True:
                page = await call("project/list", {"limit": 100, "cursor": cursor})
                matches.extend(p for p in page["data"] if p["name"] == args.name)
                cursor = page.get("nextCursor")
                if not cursor:
                    break
            if len(matches) != 1:
                candidates = [{"id": p["id"], "roots": p["roots"]} for p in matches]
                raise ValueError(f"{args.name!r}: {len(matches)} matches. "
                                 f"Candidates: {json.dumps(candidates, ensure_ascii=False)}")
            project_id = matches[0]["id"]
        project = (await call("project/read", {"projectId": project_id}))["project"]
        roots = [r["path"] for r in project["roots"]]
        return {"id": project["id"], "name": project["name"],
                "primary": roots[0] if roots else None, "additional": roots[1:]}
    finally:
        if proc.returncode is None:
            try:
                proc.terminate()
            except ProcessLookupError:
                pass
        await proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--name", help="Exact Desktop project name")
    target.add_argument("--id", help="Local app-server project ID")
    parser.add_argument("--codex", default="codex", help="Path to the Codex executable")
    args = parser.parse_args()
    try:
        result = asyncio.run(asyncio.wait_for(discover(args), timeout=30))
    except asyncio.TimeoutError:
        parser.exit(1, "Timed out querying local Codex app-server.\n")
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Project lookup failed: {exc}\n")
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
