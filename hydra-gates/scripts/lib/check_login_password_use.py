#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Flag tests that sign in with the login password outside the allow-list (.github#1314).

CI mints an app password for every test account (mint_app_passwords.py), and
every request signs in with it, except the core endpoints listed in
real_password_endpoints.json. This check reports:

* a Postman request whose basic-auth password is ``{{admin_password}}`` or
  another ``{{..._password}}`` variable that is not an ``..._app_password``,
  on a URL outside the allow-list (the request's own auth, or the folder's or
  collection's auth it inherits);
* a Playwright file that passes ``ADMIN_PASSWORD`` (or another
  ``*_PASSWORD`` that is not ``*_APP_PASSWORD``) as ``httpCredentials`` or in
  an ``Authorization`` header.

Usage: check_login_password_use.py <app root>
Exit 0 when nothing is found, 1 with one line per finding.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGIN_VAR = re.compile(r"\{\{\s*([A-Za-z0-9_]*password)\s*\}\}")
PW_ENV = re.compile(r"process\.env\.([A-Z0-9_]*PASSWORD)\b")
PW_CONTEXT = re.compile(r"httpCredentials|Authorization|authorization")


def allow_list() -> list:
    data = json.loads((HERE / "real_password_endpoints.json").read_text(encoding="utf-8"))
    return [entry["path"] for entry in data["endpoints"]]


def _is_login_var(name: str) -> bool:
    return not name.endswith("app_password")


def _url_path(url) -> str:
    raw = url.get("raw", "") if isinstance(url, dict) else str(url or "")
    raw = re.sub(r"^\{\{[^}]+\}\}", "", raw)
    raw = re.sub(r"^https?://[^/]+", "", raw)
    return raw.split("?")[0]


def _basic_password(auth) -> str | None:
    if not isinstance(auth, dict) or auth.get("type") != "basic":
        return None
    for item in auth.get("basic", []) or []:
        if item.get("key") == "password":
            return str(item.get("value", ""))
    return None


def _walk(items, inherited, out, trail):
    for item in items or []:
        auth = item.get("auth") or inherited
        name = trail + [item.get("name", "?")]
        if "item" in item:
            _walk(item["item"], auth, out, name)
            continue
        request = item.get("request") or {}
        req_auth = request.get("auth") or auth
        out.append((" / ".join(name), _url_path(request.get("url")), _basic_password(req_auth)))


def check_collection(path: Path, allowed: list) -> list:
    data = json.loads(path.read_text(encoding="utf-8"))
    requests: list = []
    _walk(data.get("item"), data.get("auth"), requests, [])
    findings = []
    for name, url, password in requests:
        match = LOGIN_VAR.search(password or "")
        if not match or not _is_login_var(match.group(1)):
            continue
        if any(url.startswith(prefix) for prefix in allowed):
            continue
        findings.append(f"{path}: request '{name}' ({url or 'no url'}) signs in with {{{{{match.group(1)}}}}}; use an app password")
    return findings


def check_playwright(path: Path) -> list:
    findings = []
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not PW_CONTEXT.search(line):
            continue
        for name in PW_ENV.findall(line):
            if not name.endswith("APP_PASSWORD"):
                findings.append(f"{path}:{number}: API sign-in with {name}; use the matching _APP_PASSWORD")
    return findings


def check(root: Path) -> list:
    allowed = allow_list()
    findings = []
    for path in sorted(root.rglob("*.postman_collection.json")):
        if "node_modules" not in path.parts:
            findings += check_collection(path, allowed)
    for pattern in ("tests/**/*.ts", "tests/**/*.js", "playwright.config.*"):
        for path in sorted(root.glob(pattern)):
            if "node_modules" not in path.parts:
                findings += check_playwright(path)
    return findings


def main(argv: list) -> int:
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        return 2
    findings = check(Path(argv[0]))
    for line in findings:
        print(line)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
