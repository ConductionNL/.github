#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Mint an app password for every account on a CI Nextcloud (.github#1314).

A test that signs in with the login password makes Nextcloud hash that
password on every request, and the Newman and Playwright speed budgets
(ADR-124) then measure the hash instead of the app. An app password (a token)
is checked against the token table and skips the hash. This helper runs after
the app and its seed are installed, mints one token per account, masks each in
the GitHub log and exports it.

For ``admin`` the token is minted with the login password (``NC_PASS``, default
``admin``), so it can do everything the login password can. A seeded user's
password is not known to CI, so its token is minted without one: it signs in
for every API call, and only an operation that asks Nextcloud for the login
password again fails, which is the allow-list in
``real_password_endpoints.json``.

Exported names, for an account ``<uid>``:

* GitHub env (Playwright and every later step): ``ADMIN_APP_PASSWORD`` for
  admin, ``<UID>_APP_PASSWORD`` for the rest, upper case, every character that
  is not a letter or digit turned into ``_``.
* Newman: ``--env-var`` arguments ``admin_app_password=...`` and
  ``<uid>_app_password=...`` (lower case, same character rule), written one per
  line to the file given with ``--newman-args``.

Usage
-----
mint_app_passwords.py --server <nextcloud root> [--github-env <file>]
                      [--newman-args <file>] [--users a,b,...]

Without ``--users`` every account ``occ user:list`` reports is minted. A
failure to mint one account is reported and the others still get theirs; the
exit code is 1 when any account failed, 0 otherwise.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Callable, Iterable

Runner = Callable[[list, dict], "subprocess.CompletedProcess[str]"]


def env_name(uid: str) -> str:
    """The GitHub env variable that carries ``uid``'s app password."""
    return re.sub(r"[^A-Za-z0-9]", "_", uid).upper() + "_APP_PASSWORD"


def newman_name(uid: str) -> str:
    """The Newman variable that carries ``uid``'s app password."""
    return re.sub(r"[^A-Za-z0-9]", "_", uid).lower() + "_app_password"


def parse_token(stdout: str) -> str | None:
    """Read the token from ``occ user:auth-tokens:add`` output.

    Nextcloud prints ``app password:`` on one line and the token on the next;
    an informational line about a token without the login password may come
    before them.
    """
    lines = [line.strip() for line in stdout.splitlines()]
    for index, line in enumerate(lines):
        if line == "app password:" and index + 1 < len(lines) and lines[index + 1]:
            return lines[index + 1]
    return None


def _run(cmd: list, env: dict) -> "subprocess.CompletedProcess[str]":
    return subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)


def list_users(server: str, run: Runner = _run) -> list:
    """Every account id on the server, admin first."""
    result = run(["php", os.path.join(server, "occ"), "user:list", "--output=json"], dict(os.environ))
    if result.returncode != 0:
        raise RuntimeError("occ user:list failed: " + (result.stderr or result.stdout).strip())
    users = sorted(json.loads(result.stdout or "{}").keys())
    if "admin" in users:
        users.remove("admin")
        users.insert(0, "admin")
    return users


def mint(server: str, uid: str, run: Runner = _run) -> str:
    """Mint one app password for ``uid`` and return it."""
    cmd = ["php", os.path.join(server, "occ"), "user:auth-tokens:add", "--no-interaction", "--name=ci-tests"]
    env = dict(os.environ)
    if uid == "admin":
        env["NC_PASS"] = env.get("NC_PASS") or "admin"
        cmd.append("--password-from-env")
    cmd.append(uid)
    result = run(cmd, env)
    token = parse_token(result.stdout) if result.returncode == 0 else None
    if not token:
        raise RuntimeError(f"occ user:auth-tokens:add {uid} gave no token: " + (result.stderr or result.stdout).strip())
    return token


def write_outputs(tokens: dict, github_env: str | None, newman_args: str | None, out=None) -> None:
    """Mask every token, then export it to the GitHub env and the Newman args."""
    out = out or sys.stdout
    for token in tokens.values():
        out.write(f"::add-mask::{token}\n")
    if github_env:
        with open(github_env, "a", encoding="utf-8") as handle:
            for uid, token in tokens.items():
                handle.write(f"{env_name(uid)}={token}\n")
    if newman_args:
        with open(newman_args, "w", encoding="utf-8") as handle:
            for uid, token in tokens.items():
                handle.write(f"{newman_name(uid)}={token}\n")


def main(argv: Iterable[str] | None = None, run: Runner = _run) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--server", required=True, help="Nextcloud server root (holds occ)")
    parser.add_argument("--github-env", default=os.environ.get("GITHUB_ENV"))
    parser.add_argument("--newman-args", default=None)
    parser.add_argument("--users", default="", help="comma-separated account ids; default every account")
    args = parser.parse_args(list(argv) if argv is not None else None)

    users = [u for u in args.users.split(",") if u] or list_users(args.server, run)
    tokens: dict = {}
    failed = []
    for uid in users:
        try:
            tokens[uid] = mint(args.server, uid, run)
        except RuntimeError as error:
            failed.append(uid)
            print(f"::warning::{error}", file=sys.stderr)
    write_outputs(tokens, args.github_env, args.newman_args)
    print(f"Minted app passwords for {len(tokens)} account(s): {', '.join(tokens) or 'none'}.")
    if failed:
        print(f"::error::No app password for: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
