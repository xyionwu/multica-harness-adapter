"""Refresh one Multica runtime's model picker using an existing CLI profile."""

import argparse
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def discover(send, runtime_id):
    path = f"/api/runtimes/{runtime_id}/models"
    deadline = time.monotonic() + 45
    result = send("POST", f"{path}?force=true")
    if result.get("runtime_id") != runtime_id:
        raise ValueError("Discovery response belongs to another runtime")
    while result.get("status") in ("pending", "running"):
        request_id = result.get("id")
        if not isinstance(request_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", request_id):
            raise ValueError("Discovery response has no usable request ID")
        if time.monotonic() >= deadline:
            raise ValueError("Model discovery timed out")
        time.sleep(1)
        result = send("GET", f"{path}/{quote(request_id, safe='')}")
        if result.get("runtime_id") != runtime_id or result.get("id") != request_id:
            raise ValueError("Unexpected model discovery response")
    if result.get("status") != "completed":
        raise ValueError("Runtime did not complete model discovery")
    if result.get("supported") is False:
        raise ValueError("Runtime does not support explicit model selection")
    models = result.get("models")
    if not models:
        raise ValueError("Runtime returned an empty model catalog")
    return [
        {"id": model["id"], "label": model.get("label") or model["id"], "default": bool(model.get("default"))}
        for model in models
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime_id", type=UUID)
    parser.add_argument("--workspace-id", type=UUID, required=True)
    parser.add_argument("--profile")
    args = parser.parse_args()
    root = Path.home() / ".multica"
    if args.profile:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.profile):
            parser.error("Invalid Multica profile name")
        root = root / "profiles" / args.profile

    try:
        config = json.loads((root / "config.json").read_text(encoding="utf-8"))
        base = urlsplit(config["server_url"])
        if base.scheme not in ("https", "http") or not base.hostname or base.username or base.query or base.fragment:
            raise ValueError
        token = config["token"]
        if not isinstance(token, str) or not token.strip() or "\r" in token or "\n" in token:
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError):
        parser.exit(1, "Use a signed-in Multica CLI profile with a valid API address\n")

    headers = {"Authorization": f"Bearer {token}", "X-Workspace-ID": str(args.workspace_id)}
    opener = build_opener(NoRedirect())

    def send(method, path):
        request = Request(base.geturl().rstrip("/") + path, headers=headers, method=method)
        with opener.open(request, timeout=8) as response:
            return json.load(response)

    try:
        models = discover(send, str(args.runtime_id))
    except HTTPError as error:
        parser.exit(1, f"Multica model discovery returned HTTP {error.code}\n")
    except (URLError, TimeoutError):
        parser.exit(1, "Could not reach the Multica model discovery endpoint\n")
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError):
        parser.exit(1, "Invalid Multica model discovery response\n")
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(models, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
