#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate-126 login-password-use: a test that signs in with the login password.

WHY THIS EXISTS (.github#1314)
==============================

Nextcloud hashes the login password on every request that sends it. A Newman or
Playwright test that signs every request with the account's login password
therefore measures the hash, not the app, and the speed budgets (ADR-124) fail
for a reason no app change can fix. quality.yml mints an app password (a token)
for every test account (``mint_app_passwords.py``); a test uses it everywhere
except the few core endpoints that insist on the real password, listed in
``real_password_endpoints.json``.

WHAT IT REPORTS
===============

**N1 - a Newman request signed with a login password.** A request, or the
folder or collection it inherits from, uses basic auth whose password is a
login-password variable (``{{admin_password}}``, ``{{<user>_password}}``) or
the literal ``admin``, and the request's path is not under an allow-listed
endpoint. A variable ending in ``_app_password`` is the token and is fine.

**P1 - a Playwright call signed with a login password.** In a spec or helper
under a Playwright test directory: ``httpCredentials`` or ``extraHTTPHeaders``
built from a password that is not an ``*_APP_PASSWORD`` variable.

**P2 - the browser signs in per test.** A spec (not a global setup or a file
named ``*.setup.*``) fills the login form's password field. The browser signs in
once in global setup and every test reuses it through ``storageState``.

EXCLUSION
=========

``@login-password exclude <reason>`` in a collection's ``info.description``, or
on the line above (or the same line) in a Playwright file. A marker without a
reason is itself a finding (X1).

Exit codes: 0 clean, 1 findings, 4 nothing in scope (no collection and no
Playwright test directory).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

GATE = "gate-126"
NAME = "login-password-use"
SKIP_DIRS = {"node_modules", "vendor", ".git", "dist", "build"}
ALLOW_LIST = Path(__file__).resolve().parent / "real_password_endpoints.json"

MARKER = re.compile(r"@login-password\s+exclude\b(.*)", re.IGNORECASE)
POSTMAN_VAR = re.compile(r"^\{\{\s*([A-Za-z0-9_.\-]+)\s*\}\}$")
ENV_APP_PASSWORD = re.compile(r"app_?password", re.IGNORECASE)
LOGIN_FILL = re.compile(
    r"""(?:locator|getByLabel|getByPlaceholder|getByRole)\(\s*[^)]*password[^)]*\)\s*\.fill\(|"""
    r"""\.fill\(\s*['"][^'"]*password[^'"]*['"]\s*,""",
    re.IGNORECASE,
)
HTTP_CREDS = re.compile(r"\b(httpCredentials|extraHTTPHeaders)\b")
PASSWORD_VALUE = re.compile(r"password\s*:\s*([^,}\n]+)", re.IGNORECASE)
BASIC_HEADER = re.compile(r"Basic\s*['\"`]?\s*\+|Basic\s+\$\{|toString\(\s*['\"]base64['\"]\s*\)")


def load_allow_list(path: Path = ALLOW_LIST) -> list[str]:
    """Path prefixes of the core endpoints that need the real password."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [e["path"] for e in data.get("endpoints", []) if isinstance(e, dict) and e.get("path")]


def is_allowed(url_path: str, allow: list[str]) -> bool:
    return any(url_path.startswith(prefix) for prefix in allow)


def request_path(url) -> str:
    """The path of a Postman url (string or object), without host or query."""
    if isinstance(url, dict):
        raw = url.get("raw")
        if not raw and isinstance(url.get("path"), list):
            return "/" + "/".join(str(p) for p in url["path"])
        url = raw or ""
    if not isinstance(url, str):
        return ""
    url = re.sub(r"^[a-z]+://", "", url)
    url = re.sub(r"^\{\{[^}]*\}\}", "", url)  # a leading {{base_url}} variable
    if not url.startswith("/"):
        slash = url.find("/")
        url = url[slash:] if slash >= 0 else "/"
    return re.split(r"[?#]", url, maxsplit=1)[0]


def basic_password(auth) -> str | None:
    """The password value of a Postman basic-auth block, or None."""
    if not isinstance(auth, dict) or auth.get("type") != "basic":
        return None
    for entry in auth.get("basic") or []:
        if isinstance(entry, dict) and entry.get("key") == "password":
            return str(entry.get("value", ""))
    return None


def is_login_password(value: str) -> bool:
    """True when a basic-auth password value is a login password, not a token."""
    value = value.strip()
    if not value:
        return False
    match = POSTMAN_VAR.match(value)
    if match:
        name = match.group(1)
        return not ENV_APP_PASSWORD.search(name) and "password" in name.lower()
    return value == "admin"


def walk_items(items, inherited, out):
    """Yield (name, request, effective auth) for every request in a collection."""
    for item in items or []:
        if not isinstance(item, dict):
            continue
        auth = item.get("auth", inherited)
        if "item" in item:
            walk_items(item["item"], auth, out)
        elif isinstance(item.get("request"), dict):
            req = item["request"]
            out.append((item.get("name", "?"), req, req.get("auth", auth)))


def check_collection(path: Path, allow: list[str], rel: str):
    """Return (request count, findings) for one Postman collection."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0, []
    description = (data.get("info") or {}).get("description") or ""
    if isinstance(description, dict):
        description = description.get("content", "")
    findings = []
    marker = MARKER.search(description)
    if marker:
        if not marker.group(1).strip():
            findings.append(f"  X1 {rel}: '@login-password exclude' has no reason")
        return 0, findings
    requests = []
    walk_items(data.get("item"), data.get("auth"), requests)
    for name, req, auth in requests:
        password = basic_password(auth)
        if password is None or not is_login_password(password):
            continue
        url_path = request_path(req.get("url"))
        if is_allowed(url_path, allow):
            continue
        findings.append(
            f"  N1 {rel}: request '{name}' ({url_path or '?'}) signs in with the login "
            f"password {password}; use the app password"
        )
    return len(requests), findings


def is_setup_file(rel: str) -> bool:
    base = os.path.basename(rel).lower()
    return "global-setup" in base or "global_setup" in base or ".setup." in base or "auth.setup" in base


def check_playwright(path: Path, rel: str):
    """Findings for one Playwright file."""
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    setup = is_setup_file(rel)
    findings = []
    for i, line in enumerate(lines):
        context = " ".join(lines[max(0, i - 1): i + 1])
        marker = MARKER.search(context)
        if marker:
            if not marker.group(1).strip():
                findings.append(f"  X1 {rel}:{i + 1}: '@login-password exclude' has no reason")
            continue
        if HTTP_CREDS.search(line):
            block = " ".join(lines[i: i + 6])
            m = PASSWORD_VALUE.search(block)
            if m and not ENV_APP_PASSWORD.search(m.group(1)):
                findings.append(
                    f"  P1 {rel}:{i + 1}: {m.group(1).strip()} is a login password; "
                    f"use the *_APP_PASSWORD variable"
                )
        elif BASIC_HEADER.search(line) and "password" in line.lower() and not ENV_APP_PASSWORD.search(line):
            findings.append(f"  P1 {rel}:{i + 1}: a Basic header built from a login password")
        if not setup and LOGIN_FILL.search(line):
            findings.append(
                f"  P2 {rel}:{i + 1}: fills the login form; sign in once in global setup "
                f"and reuse storageState"
            )
    return findings


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            yield Path(dirpath) / fn


def is_playwright_file(rel: str) -> bool:
    parts = rel.replace("\\", "/").split("/")
    return (
        rel.endswith((".ts", ".js", ".mjs"))
        and any(p in ("e2e", "playwright") for p in parts[:-1])
    )


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    allow = load_allow_list()
    n_requests = n_collections = n_specs = 0
    findings: list[str] = []
    for path in sorted(walk(root)):
        rel = str(path.relative_to(root))
        if rel.endswith(".postman_collection.json"):
            n_collections += 1
            count, found = check_collection(path, allow, rel)
            n_requests += count
            findings += found
        elif is_playwright_file(rel):
            n_specs += 1
            findings += check_playwright(path, rel)
    if n_collections == 0 and n_specs == 0:
        print(f"[{GATE}] {NAME}: nothing in scope (no Postman collection, no Playwright file)")
        return 4
    for f in findings:
        print(f)
    if findings:
        print(f"[{GATE}] {NAME}: FAIL: {len(findings)} finding(s)")
        return 1
    print(
        f"[{GATE}] {NAME}: checked {n_requests} request(s) in {n_collections} collection(s) "
        f"and {n_specs} Playwright file(s), none signs in with a login password"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
