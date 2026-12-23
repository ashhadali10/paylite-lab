#!/usr/bin/env python3
"""Read-only, local dashboard for the PayLite exercises."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from urllib.parse import urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import novaops
from scripts.academy import overview, update_ticket, add_evidence, evidence, save_research


ROOT = Path(__file__).resolve().parents[1]
PAGE = Path(__file__).resolve().with_name("lab_dashboard.html")
GUIDE = Path(__file__).resolve().with_name("lab_operations.html")
ACADEMY_PAGE = Path(__file__).resolve().with_name("academy.html")
TRACKED = (
    "app/app.py",
    "app/Dockerfile",
    "app/requirements.txt",
    "terraform/main.tf",
    "iam/ci-trust-policy.json",
    "iam/ci-permissions-policy.json",
    ".github/workflows/build.yml",
    ".github/workflows/pr-review.yml",
    "policy/paylite.rego",
    "docs/secure-sdlc-policy.md",
)


def read(relative):
    path = ROOT / relative
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def git_status():
    result = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--short", "--untracked-files=normal"],
        capture_output=True, text=True, timeout=5, check=False,
    )
    return result.stdout.splitlines() if result.returncode == 0 else []


def localstack_status():
    try:
        with urlopen(os.environ.get("PAYLITE_LOCALSTACK_URL", "http://127.0.0.1:4566") + "/_localstack/health", timeout=0.4) as response:
            return response.status == 200
    except (OSError, URLError):
        return False


def expression_in_run(workflow):
    run_indent = None
    for line in workflow.splitlines():
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(stripped)
        if run_indent is not None and indent <= run_indent:
            run_indent = None
        if re.match(r"(?:-\s*)?run\s*:", stripped):
            run_indent = indent
        if run_indent is not None and "${{ github.event.pull_request.title }}" in line:
            return True
    return False


def collect():
    contents = {path: read(path) for path in TRACKED}
    build = contents[".github/workflows/build.yml"]
    review = contents[".github/workflows/pr-review.yml"]
    terraform = contents["terraform/main.tf"]
    app = contents["app/app.py"]
    checks = {
        "pr_trigger": "pull_request_target:" if "pull_request_target:" in review else "pull_request:" if "pull_request:" in review else "unknown",
        "pr_head_checkout": "github.event.pull_request.head.sha" in review,
        "pr_title_in_run": expression_in_run(review),
        "ci_static_key": "AKIA" in build or "AWS_SECRET_ACCESS_KEY:" in build + review,
        "ci_role": "role-to-assume:" in build,
        "ci_gate_count": sum(1 for name in ("gitleaks", "semgrep", "pip-audit", "trivy", "checkov", "conftest") if name in build),
        "ci_publish_depends": "needs:" in build,
        "app_predictable_token": "hashlib.md5" in app,
        "app_debug": "debug=True" in app,
        "terraform_public_principal": 'Principal = "*"' in terraform,
        "terraform_wildcard_iam": 'Action   = "*"' in terraform or 'Resource = "*"' in terraform,
        "terraform_access_key": 'resource "aws_iam_access_key"' in terraform,
        "terraform_public_block": 'resource "aws_s3_bucket_public_access_block"' in terraform,
        "policy_present": bool(contents["policy/paylite.rego"]),
        "signature_gate": "cosign verify" in build,
    }
    hashes = {path: hashlib.sha256(contents[path].encode()).hexdigest()[:10] if contents[path] else None for path in TRACKED}
    return {
        "checks": checks,
        "files": hashes,
        "git": git_status(),
        "localstack": localstack_status(),
        "basis": "Local files and one LocalStack health request. Signals are text checks, not proof that a control works.",
    }


def export_dashboard():
    output = ROOT / "audit" / "dashboard.html"
    previous_path = ROOT / "audit" / "dashboard-state.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        previous = json.loads(previous_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previous = None
    current = collect()
    data = json.dumps(current).replace("<", "\\u003c")
    before = json.dumps(previous).replace("<", "\\u003c")
    page = PAGE.read_text(encoding="utf-8")
    page = page.replace("<script>", f'<meta http-equiv="refresh" content="5"><script>window.PAYLITE_SNAPSHOT={data};window.PAYLITE_PREVIOUS={before};</script><script>', 1)
    page = page.replace('href="/guide"', 'href="../scripts/lab_operations.html"')
    output.write_text(page, encoding="utf-8")
    previous_path.write_text(json.dumps(current), encoding="utf-8")
    return output


NOVAOPS_ASSETS = {
    "/novaops.js": "text/javascript; charset=utf-8",
    "/novaops-console.js": "text/javascript; charset=utf-8",
    "/novaops-career.js": "text/javascript; charset=utf-8",
    "/novaops-handoff.js": "text/javascript; charset=utf-8",
    "/novaops.css": "text/css; charset=utf-8",
    "/novaops-operations.webp": "image/webp",
}

class Handler(BaseHTTPRequestHandler):
    def respond(self, code, data, mime="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def novaops_host(self):
        try:
            host = urlparse("//" + self.headers.get("Host", "")).hostname
        except ValueError:
            return False
        local_address = self.connection.getsockname()[0]
        return host in {"localhost", "127.0.0.1", "::1", local_address}

    def novaops_get(self, path):
        if not self.novaops_host():
            return self.respond(403, {"error": "Localhost ya server ka interface IP use karein"})
        if path in {"/", "/novaops"}:
            return self.respond(200, Path(__file__).with_name("novaops.html").read_bytes(), "text/html; charset=utf-8")
        if path in NOVAOPS_ASSETS:
            return self.respond(200, Path(__file__).with_name(path[1:]).read_bytes(), NOVAOPS_ASSETS[path])
        if path == "/api/novaops":
            return self.respond(200, novaops.overview())
        if path.startswith("/api/novaops/handoff/"):
            try:
                return self.respond(200, novaops.review_workspace(path.rsplit("/", 1)[-1]))
            except KeyError:
                return self.respond(404, {"error": "Review ticket nahi mila"})
            except (OSError, ValueError):
                return self.respond(422, {"error": "Review fixture parhi nahi ja saki"})
        if path == "/api/novaops/export":
            return self.respond(200, {"format": 1, "records": novaops.overview()["records"]})
        return self.respond(404, {"error": "Yeh route nahi mila"})

    def do_GET(self):
        path = urlparse(self.path).path
        if path in {"/", "/novaops"} or path in NOVAOPS_ASSETS or path.startswith("/api/novaops"):
            return self.novaops_get(path)
        if path == "/archive/northstar":
            data, mime = PAGE.read_bytes(), "text/html; charset=utf-8"
        elif path == "/academy":
            data, mime = ACADEMY_PAGE.read_bytes(), "text/html; charset=utf-8"
        elif path == "/guide":
            data, mime = GUIDE.read_bytes(), "text/html; charset=utf-8"
        elif path == "/api/state":
            data = json.dumps(collect()).encode()
            mime = "application/json"
        elif path == "/api/academy":
            return self.respond(200, overview())
        elif path.startswith("/api/academy/evidence/"):
            try:
                return self.respond(200, evidence(path.rsplit("/", 1)[-1]))
            except ValueError as exc:
                return self.respond(404, {"error": str(exc)})
        else:
            self.send_error(404)
            return
        self.respond(200, data, mime)

    def do_POST(self):
        path = urlparse(self.path).path
        origin = self.headers.get("Origin")
        if path.startswith("/api/novaops/") and (
            not self.novaops_host() or self.headers.get_content_type() != "application/json"
        ):
            return self.respond(403, {"error": "Server interface ka host aur JSON darkaar hain"})
        if origin and origin != "http://" + self.headers.get("Host", ""):
            return self.respond(403, {"error": "Doosri origin se save karna block hai"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > 25000:
                raise ValueError("Request size 1–25000 bytes honi chahiye")
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise ValueError("JSON object darkaar hai")
            parts = path.strip("/").split("/")
            if parts[:2] == ["api", "novaops"] and len(parts) == 3:
                return self.respond(200, novaops.save(parts[2], body))
            if parts[:3] == ["api", "academy", "ticket"] and len(parts) == 4:
                update_ticket(parts[3], body)
            elif parts[:3] == ["api", "academy", "evidence"] and len(parts) == 4:
                add_evidence(parts[3], body)
            elif parts[:3] == ["api", "academy", "research"] and len(parts) == 4:
                save_research(int(parts[3]), body)
            else:
                return self.respond(404, {"error": "Yeh route nahi mila"})
            return self.respond(200, {"ok": True})
        except (ValueError, json.JSONDecodeError) as exc:
            return self.respond(400, {"error": str(exc)})


def main():
    parser = argparse.ArgumentParser(description="PayLite local learning dashboard")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--export", action="store_true", help="Write an offline dashboard to audit/dashboard.html")
    parser.add_argument("--watch-export", action="store_true", help="Refresh the offline dashboard every five seconds")
    args = parser.parse_args()
    if args.export or args.watch_export:
        print(f"Open {export_dashboard()} in your browser", flush=True)
        while args.watch_export:
            try:
                time.sleep(5)
                export_dashboard()
            except KeyboardInterrupt:
                break
        return
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Listening on {args.host}:{server.server_port}", flush=True)
    print(f"Open http://127.0.0.1:{server.server_port}/novaops in your browser", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
