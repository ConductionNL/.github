#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""
Gate 102 — manifest-l10n-coverage (ADR-137 Decision 10).

Every user-visible string the manifest declares must have a key in the app's
Dutch catalogue, or a Dutch user reads English. Every key in l10n/en.json must
be present and non-empty in every locale the app ships.

WHY THIS IS NOT ALREADY COVERED.

An app's l10n extractor scans .vue/.js/.ts for `t('<app>', '...')` calls. The
manifest is not source it reads; it is DATA THE RENDERER WALKS. CnAppNav
translates `menu[].label`, CnPageHeader a page's `title` and `description`,
CnWalkthrough a step's `title` / `body` / `task` — each through the app's own
translate function, each looking up a key the extractor never saw. A missing
key falls back to the English source, so the page renders English and nothing
reports a problem.

`check:l10n-js` does NOT catch this and cannot. That check compares
l10n/<locale>.json against the generated l10n/<locale>.js, and a string absent
from BOTH is perfectly in sync. Measured on buildiq 2026-08-27: nl.json and
nl.js at 1,045 keys each, both missing `Flow`, check green.

WHAT IT COST, MEASURED.

A fleet sweep translated ~3,900 manifest strings across 17 apps and left every
one at zero missing. Within hours, two apps had regressed the ordinary way —
not old debt, just the next PR that added a manifest string:

    keepiq  #448  "Registered by", "Requested"
    buildiq #485  "Flow"

Both merged green. Only humaniq ran a check that would have failed, and only
because someone had written a bespoke one for that app.

WHAT IS CHECKED.

Every string in src/manifest.json and src/manifest.d/*.json under the fields a
reader actually sees:

    title, body, task, label, description,
    emptyText, placeholder, subtitle, helpText

must appear as a key in l10n/nl.json. The fragments matter: they are merged
into the manifest at runtime via require.context, so reading only
src/manifest.json is blind to them. shillinq has 87.

WHAT IS NOT CHECKED.

Interpolation placeholders (`{{title}}`) are skipped — they are substituted at
render time and translating them breaks the template. Underscore-prefixed
blocks are skipped: `_meta` is per-fragment provenance (spdx, change, adr),
never rendered.

Data-binding blocks are skipped: under `source` and `bind` a widget is told
WHERE its rows come from and WHICH field to read or write, so `label`, `title`
or `description` there name a field path ("label": "title" means "show each
row's title field"), not copy. Reading them as copy made the toggle-table on
shillinq's required-fields admin tab fail on a string "title" that no user
ever sees.

Pure field templates are skipped: a string made only of `{path}` tokens
(`{accountName}`, `{amount|currency} · {dueDate|date}`) is filled from the row
by nextcloud-vue's fillTemplate after translation, and has no word for a
translator to change. A template with words in it ("Invoice date
{invoiceDate|date}") is still copy and still needs its key.

Some keys that collide with a visible field are not copy, and each skip is
narrow: the value must also have the shape of the thing it is.

- Width keys (`columnWidths` and its entries, `width`, `minWidth`,
  `maxWidth`, `paneWidth`) hold CSS lengths. `"columnWidths": {"title":
  "275px"}` sizes the title column. A value under them is skipped only when it
  is a CSS length (`275px`, `40%`, `1.5rem`, `auto`).
- Value maps (`colorMap`, `variantMap`, `iconMap`, `typeMap`) map the app's
  data values to tokens: in `"colorMap": {"task": "purple"}` the key `task` is
  a record type and `purple` a badge variant.
- Field-path blocks name the row field to show: a board `card`, `cardLayout`,
  `expandableRows`, a field-list `row`, and a fields entry with an
  `initialsPath`. A value there is skipped only when it is a field path
  (`title`, `owner.name`); a worded string in the same place is still copy.
- A binding token (`@object.title`, `@me`) is resolved by the renderer. A
  string starting with `@` that has a space in it is still copy.

Only nl is asserted. Dutch is the language this fleet ships to, and demanding
every European locale would make the gate unpassable rather than useful.

FULL-TREE, not diff-scoped: the string is either covered or it is not, and a
diff-scoped version would report clean on every PR that does not happen to
touch the manifest.

EVERY KEY IN EVERY SHIPPED LOCALE (ADR-137 Decision 10).

`l10n/en.json` is the source. Every other locale bundle the app ships
(`l10n/<locale>.json`) must carry each of its keys with a non-empty value; an
empty value counts as missing. English variants (`en_US`, `en_GB`) are not
judged: a key they lack falls back to the same English source. Dotfiles in
l10n/ are tooling, not locales.

A key the change ADDS to en.json (compared with `--base`) must have a
non-empty value in en.json and in nl.json; that fails. The same key missing
in another shipped locale is reported, not failed (Ruben, 2026-12-01: the
fleet writes en and nl with a feature and the other locales later). Older
gaps are reported per locale and never fail. Without a base nothing is new,
and every gap is reported.
"""

import json
import os
import re
import subprocess
import sys

VISIBLE_FIELDS = (
    "title",
    "body",
    "task",
    "label",
    "description",
    "emptyText",
    "placeholder",
    "subtitle",
    "helpText",
)

DATA_BINDING_KEYS = (
    "source",
    "bind",
)

# Keys whose value, or whose entries' values, size a layout box.
WIDTH_KEYS = (
    "columnWidths",
    "width",
    "minWidth",
    "maxWidth",
    "paneWidth",
)

CSS_LENGTH = re.compile(r"(?:\d+(?:\.\d+)?|\.\d+)(?:px|%|rem|em|fr|vw|ch)|auto")

# Blocks whose keys are data values and whose values are tokens, never copy.
VALUE_MAP_KEYS = (
    "colorMap",
    "variantMap",
    "iconMap",
    "typeMap",
)

# Blocks in which these visible-looking keys name a row field.
FIELD_PATH_BLOCKS = {
    "cardLayout": ("title", "description", "subtitle"),
    "expandableRows": ("title", "description"),
    "row": ("title", "titleFallback"),
}

# A board's `card` is a field-path block; `nav.card` carries real copy.
BOARD_CARD_PARENTS = ("board",)

FIELD_PATH = re.compile(r"[a-z_][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*")

# The `@` token grammar: `@me`, `@objectId`, `@object.title`, `@today+7d`, `@resolve:x`.
BINDING_TOKEN = re.compile(r"@[A-Za-z][A-Za-z0-9_.:+-]*\??")

# nextcloud-vue's fillTemplate token: `{path}`, `{path|format}`, `{path|format:arg}`.
FIELD_TOKEN = re.compile(r"\{[^{}\s|]+(?:\|[a-z]+(?::[^{}\s]+)?)?\}")


def _is_pure_field_template(value):
    """
    Whether a string is only field tokens plus punctuation and whitespace.

    :param value: the manifest string.
    :return: True when at least one token is present and no letter remains.
    """
    rest, count = FIELD_TOKEN.subn("", value)
    return count > 0 and not any(ch.isalpha() for ch in rest)


def _field_path_keys(node, parent_key, grand_key):
    """
    The keys of a dict that name a row field rather than carry copy.

    :param node: the dict.
    :param parent_key: the key the dict sits under, or None.
    :param grand_key: the key the parent sits under, or None.
    :return: tuple of key names.
    """
    keys = FIELD_PATH_BLOCKS.get(parent_key, ())
    if parent_key == "card" and grand_key in BOARD_CARD_PARENTS:
        keys = keys + ("title",)
    if "initialsPath" in node:
        keys = keys + ("title", "subtitle")
    return keys


def _is_not_copy(value, in_width, is_path_key):
    """
    Whether a visible-field string is a layout value, field path or binding.

    :param value: the string.
    :param in_width: True when it sits under a width key.
    :param is_path_key: True when its key names a row field in this block.
    :return: True to skip the string.
    """
    if value.startswith("{{") or _is_pure_field_template(value):
        return True
    if in_width and CSS_LENGTH.fullmatch(value.strip()):
        return True
    if is_path_key and FIELD_PATH.fullmatch(value):
        return True
    return BINDING_TOKEN.fullmatch(value) is not None


def _walk(node, hits, counter, keys=(None, None)):
    """
    Collect user-visible manifest strings.

    :param node: current dict / list / scalar.
    :param hits: accumulator of strings.
    :param counter: single-element list used as a mutable count.
    :param keys: the key `node` sits under and the one above it.
    :return: None
    """
    if isinstance(node, list):
        for value in node:
            _walk(value, hits, counter, keys)
        return
    if not isinstance(node, dict):
        return
    parent_key, grand_key = keys
    path_keys = _field_path_keys(node, parent_key, grand_key)
    in_width = parent_key in WIDTH_KEYS
    for key, value in node.items():
        if key.startswith("_"):
            continue
        if key in DATA_BINDING_KEYS + VALUE_MAP_KEYS and isinstance(value, dict):
            continue
        if key in VISIBLE_FIELDS and isinstance(value, str) and value.strip():
            if _is_not_copy(value, in_width, key in path_keys):
                continue
            counter[0] += 1
            hits.add(value)
        else:
            _walk(value, hits, counter, (key, parent_key))


def _manifest_files(root):
    """
    The manifest and every runtime-merged fragment.

    :param root: repository root.
    :return: list of paths in load order.
    """
    found = []
    main = os.path.join(root, "src", "manifest.json")
    if os.path.isfile(main):
        found.append(main)
    frag_dir = os.path.join(root, "src", "manifest.d")
    if os.path.isdir(frag_dir):
        for name in sorted(os.listdir(frag_dir)):
            if name.endswith(".json"):
                found.append(os.path.join(frag_dir, name))
    return found


# A locale bundle: `nl.json`, `pt_BR.json`, `sr@latin.json`. Dotfiles such as
# `.schema-l10n-baseline.json` are tooling, not a locale.
SHIPPED_LOCALE = re.compile(r"[a-z]{2,3}(?:[_@-][A-Za-z0-9]+)*\.json")


# A key the change adds must be in en.json (the source) and in this locale.
# Other shipped locales are reported (Ruben, 2026-12-01, on ADR-137 Decision 10).
REQUIRED_LOCALE = "nl.json"


def _translations(data):
    """
    The translations object of a Nextcloud l10n JSON bundle.

    :param data: the parsed bundle.
    :return: dict key -> value.
    """
    if isinstance(data, dict) and isinstance(data.get("translations"), dict):
        return data["translations"]
    return {}


def _is_empty(value):
    """
    Whether a translated value counts as missing.

    :param value: a string, or a list of plural forms.
    :return: True for an empty string, an empty list or a list of empty strings.
    """
    if isinstance(value, list):
        return not any(isinstance(v, str) and v.strip() for v in value)
    return not (isinstance(value, str) and value.strip())


def _base_keys(root, base):
    """
    The l10n/en.json keys at the base.

    :param root: repository root.
    :param base: the base ref.
    :return: set of keys (empty when en.json did not exist there), or None when
        the base cannot be resolved.
    """
    git = ["git", "-c", "safe.directory=*", "-C", root]
    try:
        resolved = subprocess.run(git + ["rev-parse", "--verify", "--quiet", base + "^{commit}"],
                                  capture_output=True, text=True)
        if resolved.returncode != 0:
            return None
        shown = subprocess.run(git + ["show", base + ":l10n/en.json"], capture_output=True, text=True)
    except OSError:
        return None
    if shown.returncode != 0:
        return set()
    try:
        return set(_translations(json.loads(shown.stdout)).keys())
    except ValueError:
        return set()


def _locale_gaps(root, base):
    """
    Keys of l10n/en.json that a shipped locale lacks or leaves empty.

    :param root: repository root.
    :param base: the base ref, or None.
    :return: None when there is nothing to compare, "base" when the base cannot
        be resolved, else (checked, locales, new_gaps, new_other, old_gaps)
        where each maps a locale file to its keys. new_gaps are keys the
        change adds that en.json or nl.json leaves empty or missing (these
        fail); new_other are added keys missing in another locale, and
        old_gaps keys missing from before (both reported).
    """
    l10n = os.path.join(root, "l10n")
    source = os.path.join(l10n, "en.json")
    if not os.path.isfile(source):
        return None
    try:
        with open(source, "r", encoding="utf-8") as handle:
            keys = _translations(json.load(handle))
    except (OSError, ValueError) as exc:
        print("SKIP l10n/en.json: unreadable (%s)" % exc)
        return None
    locales = sorted(n for n in os.listdir(l10n) if SHIPPED_LOCALE.fullmatch(n) and not n.startswith("en"))
    if not keys or not locales:
        return None
    added = set()
    if base:
        before = _base_keys(root, base)
        if before is None:
            return "base"
        added = set(keys) - before
    checked = 0
    new_gaps = {}
    new_other = {}
    old_gaps = {}
    for key in sorted(added):
        if _is_empty(keys[key]):
            new_gaps.setdefault("l10n/en.json", []).append(key)
    if added and "nl.json" not in locales:
        new_gaps.setdefault("l10n/nl.json", []).extend(sorted(added))
    for name in locales:
        try:
            with open(os.path.join(l10n, name), "r", encoding="utf-8") as handle:
                values = _translations(json.load(handle))
        except (OSError, ValueError) as exc:
            print("SKIP l10n/%s: unreadable (%s)" % (name, exc))
            continue
        for key in keys:
            checked += 1
            if key in values and not _is_empty(values[key]):
                continue
            if key not in added:
                bucket = old_gaps
            elif name == REQUIRED_LOCALE:
                bucket = new_gaps
            else:
                bucket = new_other
            bucket.setdefault("l10n/" + name, []).append(key)
    return checked, locales, new_gaps, new_other, old_gaps


def _excerpt(value, limit=120):
    return value if len(value) <= limit else value[:limit - 3] + "..."


def main(argv):
    """
    Entry point.

    :param argv: argv: [prog, root, "--base", ref]; root defaults to ".".
    :return: 0 covered, 1 uncovered manifest strings or new locale gaps,
        2 the base cannot be resolved, 4 nothing to check.
    """
    args = list(argv[1:])
    base = None
    if "--base" in args:
        at = args.index("--base")
        base = args[at + 1] if at + 1 < len(args) else None
        del args[at:at + 2]
    root = args[0] if args else "."

    gaps = _locale_gaps(root, base)
    if gaps == "base":
        print("ERROR the base %s cannot be resolved, so no key can be judged new" % base)
        return 2

    files = _manifest_files(root)
    catalogue = os.path.join(root, "l10n", "nl.json")
    keys = None
    if files and os.path.isfile(catalogue):
        try:
            with open(catalogue, "r", encoding="utf-8") as handle:
                keys = set((json.load(handle).get("translations") or {}).keys())
        except (OSError, ValueError) as exc:
            # An unreadable catalogue is not a coverage verdict. Say so.
            print("SKIP l10n/nl.json: unreadable (%s)" % exc)

    strings = set()
    counter = [0]
    if keys is not None:
        for path in files:
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
            except (OSError, ValueError) as exc:
                # A manifest that will not parse is gate-manifest-validation's
                # finding, not this gate's.
                print("SKIP %s: unreadable (%s)" % (os.path.relpath(path, root), exc))
                continue
            _walk(data, strings, counter)

    uncovered = sorted(s for s in strings if s not in keys) if keys is not None else []
    for value in uncovered:
        print("FAIL no nl.json key: %s" % _excerpt(value))

    if uncovered:
        print("")
        print("A manifest string with no catalogue key renders its ENGLISH source")
        print("to a Dutch user, and nothing else reports it: check:l10n-js compares")
        print("nl.json to nl.js, and a string absent from both is in sync.")
        print("Add the key to l10n/nl.json, then run `npm run l10n:build`.")

    new_count = 0
    if gaps is not None:
        checked, locales, new_gaps, new_other, old_gaps = gaps
        for name in sorted(new_gaps):
            for key in new_gaps[name]:
                new_count += 1
                print("FAIL %s: key added in this change is missing or empty: %s" % (name, _excerpt(key)))
        for name in sorted(new_other):
            sample = ", ".join("'%s'" % _excerpt(k, 60) for k in new_other[name][:3])
            print("REPORT %s: %d key(s) added in this change missing or empty (reported, not failed), e.g. %s"
                  % (name, len(new_other[name]), sample))
        for name in sorted(old_gaps):
            sample = ", ".join("'%s'" % _excerpt(k, 60) for k in old_gaps[name][:3])
            print("REPORT %s: %d older key(s) missing or empty, e.g. %s" % (name, len(old_gaps[name]), sample))
        if new_count:
            print("")
            print("A key a change adds carries a non-empty English and Dutch entry in the")
            print("same pull request (ADR-137 Decision 10). Other locales are reported.")
        print("checked %d locale key(s) in %d locale(s), %d older gap(s) reported, %d new-key gap(s) outside en and nl reported"
              % (checked, len(locales), sum(len(v) for v in old_gaps.values()),
                 sum(len(v) for v in new_other.values())))

    print("checked %d manifest string(s)" % counter[0])
    if counter[0] == 0 and gaps is None:
        return 4
    return 1 if uncovered or new_count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
