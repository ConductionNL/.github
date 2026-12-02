#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-23 row `human-task-mechanism` (ADR-135 Decision 7): find human-task
mechanisms a leaf app runs outside OpenRegister's task entity.

OpenRegister owns one native task entity (`OCA\\OpenRegister\\Db\\Task`, its
mapper and `OCA\\OpenRegister\\Service\\Task\\TaskService`). The CalDAV VTODO
in the assignee's calendar is a one-way projection that TaskService writes.
Anything else that stores or delivers a human task is a further mechanism,
which is what ADR-098 Decision 1 and ADR-135 Decision 7 forbid.

Three rows, each a different way to grow one:

  schema   a register JSON file under the search root defines a task-shaped
           schema: its key or slug ends in task / todo / action item. Shape
           alone (an assignee, a status and a due date) is not enough: a case,
           a quote and an intake document all carry those.
  service  a PHP class named for tasks that stores or runs them: a
           `*Task*Service`, `*Task*Mapper`, `*Task*Store` and so on, or a
           `lib/Db/*Task.php` entity.
  vtodo    a PHP file that writes a VTODO itself (`BEGIN:VTODO`, or a VTODO
           passed to CalDAV's create/updateCalendarObject), a second task
           store in the user's calendar.

A service or vtodo file whose CODE (comments stripped) uses OpenRegister's
task classes is a consumer and is reported as compliant, not counted.
A file built on Nextcloud's AI task API (`OCP\\TaskProcessing`,
`OCP\\TextProcessing`) is not a human task and is reported as such.

Output, one tab-separated record per line, read by
lint-or-abstraction-anti-patterns.sh:

    inspected<TAB><register files><TAB><php files>
    finding<TAB><row><TAB><path><TAB><detail>
    compliant<TAB><row><TAB><path><TAB><reason>

Usage::

    python3 scripts/lib/check_human_task_mechanism.py [search-root]

Exit code 0 whenever the scan finished; the verdict belongs to the caller.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Schema key or slug, lowercased with every non-alphanumeric removed.
TASK_NAME_RE = re.compile(r"(task|tasks|todo|todos|actionitem|actionitems)$")

# Path parts that mark demo data, mocks and test fixtures, not the app's
# production register.
NOT_A_REGISTER_RE = re.compile(r"(^|/)(example-sets|fixtures?|tests?)(/|$)|mock|seed", re.I)

TASK_NOUNS = {"Task", "Tasks", "Todo", "Todos"}
# The last CamelCase word of a class that stores, serves or runs something.
SERVICE_ROLES = {
    "Service", "Mapper", "Store", "Repository", "Writer",
    "Manager", "Engine", "Inbox", "Queue",
}

OR_TASK_CONSUMER_RE = re.compile(r"OCA\\+OpenRegister\\+(?:[A-Za-z]+\\+)*Task")
NC_AI_TASK_RE = re.compile(r"OCP\\+(?:TaskProcessing|TextProcessing)")
VTODO_BEGIN_RE = re.compile(r"BEGIN:VTODO")
VTODO_RE = re.compile(r"VTODO")
CALDAV_WRITE_RE = re.compile(r"\b(?:createCalendarObject|updateCalendarObject)\b")
IMPLEMENTS_RE = re.compile(r"\bimplements\s+([\\\w\s,]+?)\s*\{")

CAMEL_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")


def camel_words(stem: str) -> list[str]:
    """Split a class name into its CamelCase words: TaskVtodoBuilder ->
    [Task, Vtodo, Builder]. Case-sensitive on purpose: `Mastodon` and
    `ToDossier` must not read as a todo."""
    return CAMEL_RE.findall(stem)


def code_lines(text: str) -> str:
    """The file without whole-line comments, as the gate's `_code_lines`
    does it: a docblock naming OpenRegister's TaskService buys nothing."""
    out = []
    in_block = False
    for raw in text.splitlines():
        t = raw.lstrip()
        if in_block:
            if "*/" in t:
                in_block = False
            continue
        if t.startswith("/*"):
            if "*/" not in t:
                in_block = True
            continue
        if t.startswith("//") or t.startswith("*"):
            continue
        if t.startswith("#") and not t.startswith("#["):
            continue
        out.append(raw)
    return "\n".join(out)


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def task_shaped(key: str, schema: dict) -> str | None:
    """Why a schema is task-shaped, or None."""
    props = schema.get("properties")
    if not isinstance(props, dict) or not props:
        # A fragment that adds no properties adds no task shape.
        return None
    slug = schema.get("slug") if isinstance(schema.get("slug"), str) else ""
    for name in (key, slug):
        if name and TASK_NAME_RE.search(_norm(name)):
            return f"named '{name}'"
    return None


def scan_schemas(root: Path) -> tuple[int, list[tuple[str, str]]]:
    registers = 0
    hits: list[tuple[str, str]] = []
    for path in sorted(root.rglob("*.json")):
        rel = path.as_posix()
        if NOT_A_REGISTER_RE.search(rel):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        schemas = (data.get("components") or {}).get("schemas") if isinstance(data.get("components"), dict) else None
        if not isinstance(schemas, dict):
            continue
        registers += 1
        for key, schema in schemas.items():
            if not isinstance(schema, dict):
                continue
            why = task_shaped(key, schema)
            if why:
                hits.append((rel, f"schema '{key}' {why}"))
    return registers, hits


def service_shaped(rel: str) -> bool:
    stem = Path(rel).stem
    words = camel_words(stem)
    if not words or words[-1] == "Interface":
        return False
    if not any(w in TASK_NOUNS for w in words) and not _has_action_item(words):
        return False
    if words[-1] in SERVICE_ROLES:
        return True
    # A Nextcloud entity named for the task itself: lib/Db/CrmTask.php.
    return "/Db/" in f"/{rel}" and (words[-1] in TASK_NOUNS or _has_action_item(words[-2:]))


def _has_action_item(words: list[str]) -> bool:
    return any(a == "Action" and b in ("Item", "Items") for a, b in zip(words, words[1:]))


def writes_vtodo(code: str) -> bool:
    if VTODO_BEGIN_RE.search(code):
        return True
    return bool(VTODO_RE.search(code) and CALDAV_WRITE_RE.search(code))


def or_task_seams(codes: dict[str, str]) -> set[str]:
    """Class names that put OpenRegister's task service behind an app seam:
    every class whose own code uses OpenRegister's task classes, and the
    interfaces it implements. A file that goes through such a seam is a
    consumer too (dossiq's EngineTaskGateway resolves TaskService by name,
    because OpenRegister is an optional runtime dependency)."""
    seams: set[str] = set()
    for rel, code in codes.items():
        if not OR_TASK_CONSUMER_RE.search(code):
            continue
        seams.add(Path(rel).stem)
        for m in IMPLEMENTS_RE.finditer(code):
            seams.update(n.strip().split("\\")[-1] for n in m.group(1).split(",") if n.strip())
    return seams


def scan_php(root: Path) -> tuple[int, list[tuple[str, str, str, str]]]:
    codes: dict[str, str] = {}
    for path in sorted(root.rglob("*.php")):
        try:
            codes[path.as_posix()] = code_lines(path.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
    seams = or_task_seams(codes)
    seam_re = re.compile(r"\b(" + "|".join(sorted(map(re.escape, seams))) + r")\b") if seams else None
    records: list[tuple[str, str, str, str]] = []
    for rel, code in codes.items():
        is_service = service_shaped(rel)
        is_vtodo = writes_vtodo(code)
        if not is_service and not is_vtodo:
            continue
        rows = (["service"] if is_service else []) + (["vtodo"] if is_vtodo else [])
        if OR_TASK_CONSUMER_RE.search(code):
            for row in rows:
                records.append(("compliant", row, rel, "uses OpenRegister's task entity or TaskService"))
            continue
        seam = seam_re.search(code) if seam_re else None
        if seam:
            for row in rows:
                records.append(("compliant", row, rel, f"uses OpenRegister's TaskService through {seam.group(1)}"))
            continue
        if NC_AI_TASK_RE.search(code):
            for row in rows:
                records.append(("compliant", row, rel, "a Nextcloud AI task (TaskProcessing), not a human task"))
            continue
        if is_service:
            records.append(("finding", "service", rel, "app-local task service or entity"))
        if is_vtodo:
            records.append(("finding", "vtodo", rel, "writes a VTODO itself"))
    return len(codes), records


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else "lib")
    if not root.is_dir():
        print("inspected\t0\t0")
        return 0
    registers, schema_hits = scan_schemas(root)
    php_files, php_records = scan_php(root)
    print(f"inspected\t{registers}\t{php_files}")
    for rel, detail in schema_hits:
        print(f"finding\tschema\t{rel}\t{detail}")
    for kind, row, rel, detail in php_records:
        print(f"{kind}\t{row}\t{rel}\t{detail}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
