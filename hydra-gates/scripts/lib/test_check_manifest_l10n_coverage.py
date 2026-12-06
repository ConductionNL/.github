#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for check_manifest_l10n_coverage.py (gate-102).

Pins that a field path inside a data-binding block (`source`, `bind`) is not
read as copy, while a real label next to it, and a `label` that is plain copy,
are still reported. The toggle-table shape is taken from shillinq's
required-fields admin tab, where `source.label: "title"` names the row field.
A string made only of `{field}` tokens is a row template, not copy.

The second half pins ADR-137 Decision 10 as Ruben settled it on 2026-12-01: a
key the change adds to l10n/en.json fails when en.json or nl.json leaves it
missing or empty; missing in another shipped locale it is reported, as are
older gaps. English variants and dotfiles are not locales.

Run: python3 scripts/lib/test_check_manifest_l10n_coverage.py   (exit 0 = green)
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from check_manifest_l10n_coverage import main  # noqa: E402

_FAILED: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"PASS - {name}")
    else:
        print(f"FAIL - {name}{(': ' + detail) if detail else ''}")
        _FAILED.append(name)


def run(manifest: dict, keys: list[str], fragments: dict | None = None) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "src", "manifest.d"))
        os.makedirs(os.path.join(root, "l10n"))
        with open(os.path.join(root, "src", "manifest.json"), "w") as fh:
            json.dump(manifest, fh)
        for name, body in (fragments or {}).items():
            with open(os.path.join(root, "src", "manifest.d", name), "w") as fh:
                json.dump(body, fh)
        with open(os.path.join(root, "l10n", "nl.json"), "w") as fh:
            json.dump({"translations": {k: k for k in keys}}, fh)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = main(["check", root])
        return rc, out.getvalue()


TOGGLE_TABLE = {
    "adminTab": {
        "id": "required-fields",
        "widget": {
            "type": "toggle-table",
            "content": {
                "source": {
                    "url": "/apps/shillinq/api/field-requirements",
                    "path": "rows",
                    "key": "id",
                    "label": "title",
                },
                "bind": {
                    "mode": "each",
                    "field": "enabled",
                    "label": "enabled",
                },
                "emptyText": "No required fields yet.",
            },
        },
    },
}

# --- the false positive -----------------------------------------------------
rc, out = run({"menu": []}, ["No required fields yet."], {"required.json": TOGGLE_TABLE})
check("source.label field path is not reported", "FAIL no nl.json key: title" not in out, out)
check("bind.label field path is not reported", "FAIL no nl.json key: enabled" not in out, out)
check("toggle-table with covered copy passes", rc == 0, f"rc={rc}\n{out}")
check("only the real copy is counted", "checked 1 manifest string(s)" in out, out)

# --- real copy next to the field path is still checked ----------------------
rc, out = run({"menu": []}, [], {"required.json": TOGGLE_TABLE})
check("emptyText beside a source block is still reported", "FAIL no nl.json key: No required fields yet." in out, out)
check("uncovered copy fails the gate", rc == 1, f"rc={rc}")

# --- an ordinary label is still copy ----------------------------------------
manifest = {
    "menu": [{"id": "Flows", "label": "Flow", "route": "Flows"}],
    "pages": [
        {
            "id": "Invoices",
            "type": "index",
            "title": "Invoices",
            "config": {"columns": [{"key": "state", "label": "Status"}]},
        },
    ],
}
rc, out = run(manifest, ["Invoices"])
check("menu label is reported", "FAIL no nl.json key: Flow" in out, out)
check("column label is reported", "FAIL no nl.json key: Status" in out, out)
check("covered title is not reported", "FAIL no nl.json key: Invoices" not in out, out)
check("uncovered labels fail the gate", rc == 1, f"rc={rc}")

# --- a scalar `source` (a URL prop) does not hide its siblings --------------
manifest = {
    "pages": [
        {
            "id": "Audit",
            "title": "Audit trail",
            "props": {"source": "/index.php/apps/openregister/api/audit-trails"},
        },
    ],
}
rc, out = run(manifest, [])
check("title beside a scalar source is reported", "FAIL no nl.json key: Audit trail" in out, out)

# --- pure field templates are filled from the row, not translated -----------
RECORD_LIST = {
    "pages": [
        {
            "id": "Customer",
            "type": "detail",
            "widgets": [
                {
                    "type": "record-list",
                    "title": "Open invoices",
                    "content": {
                        "title": "{invoiceNumber}",
                        "subtitle": "{amount|currency:EUR} · {dueDate|date}",
                        "description": "Factuur {invoiceNumber}",
                        "label": "{total}",
                    },
                },
            ],
        },
    ],
}
rc, out = run(RECORD_LIST, ["Open invoices"])
check("a pure {field} title is not reported", "FAIL no nl.json key: {invoiceNumber}" not in out, out)
check("tokens with formats and punctuation are not reported", "{amount|currency:EUR}" not in out, out)
check("a lone {total} label is not reported", "FAIL no nl.json key: {total}" not in out, out)
check("a template with words is still reported", "FAIL no nl.json key: Factuur {invoiceNumber}" in out, out)
check("only the worded strings are counted", "checked 2 manifest string(s)" in out, out)
check("the worded template fails the gate", rc == 1, f"rc={rc}")

rc, out = run(RECORD_LIST, ["Open invoices", "Factuur {invoiceNumber}"])
check("covering the worded template passes", rc == 0, f"rc={rc}\n{out}")

# --- layout values, value maps, field paths and bindings are not copy --------
NOT_COPY = {
    "pages": [
        {
            "id": "Pipelines",
            "type": "index",
            "title": "Pipelines",
            "config": {
                "columnWidths": {"title": "275px", "label": "40%", "description": "auto"},
                "cardLayout": {"title": "title", "description": "owner.name"},
                "expandableRows": {
                    "title": "title",
                    "description": "description",
                    "badge": {"label": "Default"},
                },
                "board": {"card": {"title": "title"}},
                "pill": {"colorMap": {"task": "purple"}, "variantMap": {"task": "info"}},
                "icons": {"typeMap": {"task": "CheckCircleOutline"}, "iconMap": {"task": "Check"}},
                "groups": [{"field": "phones", "row": {"label": "Phone", "title": "value", "titleFallback": "number"}}],
                "fields": [{"as": "lead", "initialsPath": "ownerId", "title": "ownerId", "subtitle": "role"}],
                "props": {"title": "@object.title"},
            },
        },
    ],
}
rc, out = run(NOT_COPY, ["Pipelines", "Default", "Phone"])
for token in ("275px", "40%", "auto", "title", "owner.name", "description", "purple", "info",
              "CheckCircleOutline", "Check", "value", "number", "ownerId", "role", "@object.title"):
    check(f"{token} is not reported", f"FAIL no nl.json key: {token}\n" not in out + "\n", out)
check("layout values, maps, paths and bindings pass", rc == 0, f"rc={rc}\n{out}")
check("only the copy beside them is counted", "checked 3 manifest string(s)" in out, out)

rc, out = run(NOT_COPY, ["Pipelines"])
check("a badge label inside expandableRows is still copy", "FAIL no nl.json key: Default" in out, out)
check("a row label beside a row title is still copy", "FAIL no nl.json key: Phone" in out, out)

# The same keys holding real copy are still reported.
STILL_COPY = {
    "nav": {"card": {"title": "help"}},
    "pages": [
        {
            "id": "Cases",
            "type": "index",
            "title": "275px",
            "config": {
                "columnWidths": {"title": "Open cases"},
                "cardLayout": {"title": "Case title"},
                "board": {"card": {"title": "Next step"}},
                "groups": [{"row": {"title": "Phone number"}}],
                "fields": [{"initialsPath": "ownerId", "title": "Owner"}],
                "props": {"title": "@ mention someone"},
                "header": {"label": "12 px wide"},
            },
        },
    ],
}
rc, out = run(STILL_COPY, [])
for text in ("275px", "Open cases", "Case title", "Next step", "Phone number", "Owner",
             "@ mention someone", "12 px wide", "help"):
    check(f"'{text}' is still reported", f"FAIL no nl.json key: {text}\n" in out + "\n", out)
check("real copy under those keys fails the gate", rc == 1, f"rc={rc}")

# ---------------------------------------------------------------------------
# Every key in every shipped locale (ADR-137 Decision 10). A key the change
# adds to l10n/en.json and leaves missing or empty in a locale fails; older
# gaps are reported and do not fail; without a base nothing fails.
# ---------------------------------------------------------------------------
import subprocess  # noqa: E402


def _bundle(path: str, values: dict) -> None:
    with open(path, "w") as fh:
        json.dump({"translations": values, "pluralForm": "nplurals=2; plural=(n != 1);"}, fh)


def locale_run(base_en: dict, head: dict, base: str | None = "base") -> tuple[int, str]:
    """Commit l10n/en.json as base_en, then write `head` ({file: values}) on top."""
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "l10n"))
        git = ["git", "-C", root]
        subprocess.run(git + ["init", "-q"], check=True)
        subprocess.run(git + ["config", "user.email", "t@example.invalid"], check=True)
        subprocess.run(git + ["config", "user.name", "T"], check=True)
        _bundle(os.path.join(root, "l10n", "en.json"), base_en)
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "base"], check=True)
        subprocess.run(git + ["branch", "base"], check=True)
        for name, values in head.items():
            _bundle(os.path.join(root, "l10n", name), values)
        out = io.StringIO()
        argv = ["check", root] + (["--base", base] if base else [])
        with contextlib.redirect_stdout(out):
            rc = main(argv)
        return rc, out.getvalue()


EN = {"Cases": "Cases", "Save": "Save", "%n file": ["%n file", "%n files"]}
OLD_EN = {"Cases": "Cases", "%n file": ["%n file", "%n files"]}

rc, out = locale_run(OLD_EN, {
    "en.json": EN,
    "nl.json": {"Cases": "Zaken", "%n file": ["%n bestand", "%n bestanden"]},
    "de.json": {"Cases": "Vorgänge", "%n file": ["%n Datei", "%n Dateien"]},
})
check("a key added in the change and missing in nl fails", rc == 1, f"rc={rc}\n{out}")
check("the finding names nl.json and the key",
      "FAIL l10n/nl.json: key added in this change is missing or empty: Save" in out, out)
check("the census counts keys times locales and the other-locale gap",
      "checked 6 locale key(s) in 2 locale(s), 0 older gap(s) reported, 1 new-key gap(s) outside en and nl reported" in out, out)

rc, out = locale_run(OLD_EN, {
    "en.json": EN,
    "nl.json": {"Cases": "Zaken", "Save": "Opslaan", "%n file": ["%n bestand", "%n bestanden"]},
    "de.json": {"Cases": "Vorgänge", "%n file": ["%n Datei", "%n Dateien"]},
})
check("a new key in en and nl but missing in de passes", rc == 0, f"rc={rc}\n{out}")
check("the de gap for the new key is reported, not failed",
      "REPORT l10n/de.json: 1 key(s) added in this change missing or empty (reported, not failed), e.g. 'Save'" in out
      and "FAIL l10n/de.json" not in out, out)

rc, out = locale_run(OLD_EN, {
    "en.json": {**EN, "Save": ""},
    "nl.json": {"Cases": "Zaken", "Save": "Opslaan", "%n file": ["%n bestand", "%n bestanden"]},
})
check("a new key with an empty English value fails",
      rc == 1 and "FAIL l10n/en.json: key added in this change is missing or empty: Save" in out, f"rc={rc}\n{out}")

rc, out = locale_run(OLD_EN, {"en.json": EN, "de.json": {"Cases": "Vorgänge", "Save": "Speichern", "%n file": ["%n Datei", "%n Dateien"]}})
check("a new key fails when the app ships no nl.json at all",
      rc == 1 and "FAIL l10n/nl.json: key added in this change is missing or empty: Save" in out, f"rc={rc}\n{out}")

rc, out = locale_run(OLD_EN, {
    "en.json": EN,
    "nl.json": {"Cases": "Zaken", "Save": "", "%n file": ["", ""]},
    "de.json": {"Cases": "Vorgänge", "Save": "Speichern", "%n file": ["%n Datei", "%n Dateien"]},
})
check("an empty value counts as missing for a new key", "FAIL l10n/nl.json: key added in this change is missing or empty: Save" in out, out)
check("an empty plural counts as missing, reported as an older gap",
      "REPORT l10n/nl.json: 1 older key(s) missing or empty, e.g. '%n file'" in out, out)

rc, out = locale_run(EN, {
    "en.json": EN,
    "nl.json": {"Cases": "Zaken", "Save": "Opslaan", "%n file": ["%n bestand", "%n bestanden"]},
    "de.json": {"Cases": "Vorgänge"},
})
check("older gaps alone do not fail", rc == 0, f"rc={rc}\n{out}")
check("older gaps are reported per locale", "REPORT l10n/de.json: 2 older key(s) missing or empty" in out, out)

rc, out = locale_run(OLD_EN, {"en.json": EN, "de.json": {"Cases": "Vorgänge"}}, base=None)
check("without a base nothing is new, so nothing fails", rc == 0, f"rc={rc}\n{out}")
check("without a base every gap is reported", "REPORT l10n/de.json: 2 older key(s)" in out, out)

rc, out = locale_run(OLD_EN, {
    "en.json": EN,
    "en_US.json": {"Cases": "Cases"},
    ".schema-l10n-baseline.json": {},
    "nl.json": {"Cases": "Zaken", "Save": "Opslaan", "%n file": ["%n bestand", "%n bestanden"]},
})
check("English variants and dotfiles are not judged as locales", rc == 0 and "en_US" not in out and ".schema" not in out, out)

rc, out = locale_run(OLD_EN, {"en.json": EN, "de.json": {}}, base="no-such-ref")
check("an unresolvable base exits 2 without a verdict", rc == 2 and "checked" not in out, f"rc={rc}\n{out}")

rc, out = locale_run(OLD_EN, {"en.json": EN})
check("en.json with no other locale is nothing to check", rc == 4 and "checked 0 manifest string(s)" in out, f"rc={rc}\n{out}")

if _FAILED:
    print(f"\n{len(_FAILED)} assertion(s) failed")
    sys.exit(1)
print("\nall assertions passed")
