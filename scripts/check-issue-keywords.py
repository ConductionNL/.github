#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Fail a pull request that would close an issue someone else opened.

A closing keyword (close/fix/resolve, any tense or casing) followed by #N or
owner/repo#N in the PR body or a commit message is allowed only when the issue
was opened by the PR author, by a bot, or, when the PR author is a fleet account,
by another fleet account (a pool story built by a worker of another account).
Otherwise the message says to use Refs #N, because the reporter closes it after
checking. The fleet accounts are read from accounts/fleet-authors.txt on
openregister's state branch; when that list cannot be read nobody is exempt
beyond the author and bots.

Usage: check-issue-keywords.py <pr-author> <default-repo> <texts.json>
  texts.json: a JSON list of strings (PR body, commit messages).
Needs GH_TOKEN for `gh api` lookups. Exit 1 on a violation.
"""
import json, re, subprocess, sys

KEYWORD = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b:?\s+"
    r"((?:[\w.-]+/[\w.-]+)?#\d+)", re.I)


def find_refs(text):
    """Return the issue references (#N or owner/repo#N) a text would close."""
    return [m.group(1) for m in KEYWORD.finditer(text or "")]


FLEET_AUTHORS = ("repos/ConductionNL/openregister/contents/accounts/fleet-authors.txt"
                 "?ref=sig-pipeline/state")


def fleet_authors():
    """The fleet's logins, lowercased; empty when the list cannot be read."""
    out = subprocess.run(["gh", "api", FLEET_AUTHORS, "-H", "Accept: application/vnd.github.raw"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return set()
    return {line.strip().lower() for line in out.stdout.splitlines()
            if line.strip() and not line.strip().startswith("#")}


def is_exempt(login, pr_author, fleet=frozenset()):
    """The PR author's own issues, bot accounts, and between fleet accounts each other's stories."""
    if login.lower() == pr_author.lower() or login.endswith("[bot]") or login.lower().endswith("-bot"):
        return True
    return pr_author.lower() in fleet and login.lower() in fleet


def issue_author(ref, default_repo):
    repo, num = ref.rsplit("#", 1)
    repo = repo or default_repo
    out = subprocess.run(["gh", "api", f"repos/{repo}/issues/{num}", "--jq", ".user.login"],
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else None


def check(texts, pr_author, default_repo, lookup=issue_author, fleet=None):
    """Return the error messages for every closing keyword aimed at someone else's issue."""
    errors, seen = [], set()
    for text in texts:
        for ref in find_refs(text):
            if ref in seen:
                continue
            seen.add(ref)
            login = lookup(ref, default_repo)
            if login is not None and fleet is None:
                fleet = fleet_authors()
            if login is None or is_exempt(login, pr_author, fleet or frozenset()):
                continue
            errors.append(f"Use Refs {ref}: {ref} was opened by {login}; they close it.")
    return errors


if __name__ == "__main__":
    author, repo, path = sys.argv[1:4]
    errs = check(json.load(open(path)), author, repo)
    for e in errs:
        print(f"::error::{e}")
    sys.exit(1 if errs else 0)
