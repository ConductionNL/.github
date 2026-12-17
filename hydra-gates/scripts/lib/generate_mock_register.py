#!/usr/bin/env python3
"""Generate a `type: mock` register descriptor from an app's real ones.

WHY THIS IS GENERATED AND NOT WRITTEN

The fleet declares 578 schemas. 562 of them have no mock data. At the three
objects per schema the mock-data rule asks for, that is ~1,686 objects, across
payroll, archival, procurement, education and case management — domains whose
vocabulary an author outside them does not have.

Hand-writing them produces objects that LOOK right and are not: a `bsn` with a
failing 11-proef, a `status` outside the schema's own enum, a required field
quietly omitted. Demo data that does not satisfy its own schema is worse than
none, because the first thing it breaks is the demo.

🔴 SO NOTHING HERE IS INVENTED. Every value is derived from the schema that will
validate it — `enum` picks from the enum, `format` drives the shape, `minimum`
and `maxLength` are honoured, `required` is always populated. The output is
conformant BY CONSTRUCTION, and `--check` re-validates it against the same
schema so a drifted schema shows up as a failure rather than as a demo that
half-loads.

WHAT IT DELIBERATELY DOES NOT DO

It does not try to be plausible prose. `Voorbeeld Achternaam 2` is obviously
sample data, and that is the point: a demo dataset that reads like real records
invites somebody to treat it as real. Apps that want curated, domain-true data
for a headline schema override it — see `--keep`.

It also does not sample a schema the app keeps about ITSELF. A schema whose
rows the app writes as the record of an operation — the apps it has built,
the exports it has run — says so with `"x-openregister-demo-data": false` (or
a string reason) on its definition, and nothing is generated or demanded for
it. See `_excluded_schemas`.

USAGE
  generate-mock-register.py <app-dir> [--objects N] [--out FILE] [--check]

  --objects N   objects per schema (default 3: enough for a list to look like a
                list, for an empty state to be distinguishable from a populated
                one, and for a detail page to have siblings to page between)
  --check       validate an existing mock descriptor instead of writing one;
                exits non-zero when a schema and its mock have drifted apart.
                Also validates the objects of the app's example sets
                (`lib/Settings/example-sets/`) against its schemas, with
                placeholders replaced by stand-ins (ADR-138 Decision 8).
  --keep        preserve objects already present for a schema, and top up only
                the schemas that are short. Curated data survives regeneration.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from typing import Any

# Deterministic on purpose: a generator seeded by the clock produces a fresh
# diff on every run, and a mock descriptor that churns is one no reviewer reads.
# Values are derived from (schema, property, index) instead.
LOREM = ["Alfa", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel"]


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-") or "item"


def _from_format(fmt: str, index: int) -> Any:
    """A value whose SHAPE the declared format demands."""
    day = f"{((index % 28) + 1):02d}"
    table = {
        "date": f"2026-03-{day}",
        "date-time": f"2026-03-{day}T09:00:00+00:00",
        "time": f"09:{((index % 60)):02d}:00",
        "email": f"voorbeeld{index}@example.invalid",
        "uri": f"https://example.invalid/resource/{index}",
        "url": f"https://example.invalid/resource/{index}",
        "hostname": "example.invalid",
        "ipv4": f"192.0.2.{(index % 254) + 1}",
        "uuid": f"00000000-0000-4000-8000-{index:012d}",
        "duration": "PT1H",
        # A placeholder that marks itself. See the module docstring: sample data
        # that reads as real is sample data somebody acts on.
        "bsn": f"BSN-PLACEHOLDER-{index:04d}",
        "password": "CHANGE_ME",
    }
    return table.get(fmt, f"Voorbeeld {fmt or 'waarde'} {index}")


# Anchored concatenations of character classes with fixed lengths — which is
# what almost every real `pattern` in the fleet's schemas is: a hex colour, a
# postcode, a reference number. Anything more exotic falls through to the
# candidate search in _satisfy_pattern(), and if THAT fails the value is left
# alone so the validator reports it rather than the generator hiding it.
def _expand_class(body: str) -> str:
    """Expand a character-class body into the characters it admits.

    🔴 PARSED, NOT LOOKED UP. The first version matched class bodies against a
    hardcoded table (`"0-9"`, `"A-Za-z"`, …), which meant every compound class
    the fleet actually uses — `[a-z0-9-]`, `[a-zA-Z0-9-_]`, `[/a-zA-Z0-9/_-]` —
    fell straight through and produced a value failing its own pattern. A table
    of the classes I happened to think of is not a parser.
    """
    if body.startswith("^"):
        # A negated class: anything outside it. Lowercase letters are the safest
        # generic answer and are excluded by the negations seen in practice.
        return "abcdefghijklmnopqrstuvwxyz"

    out: list[str] = []
    i = 0
    while i < len(body):
        if body[i] == "\\" and i + 1 < len(body):
            out.extend({"d": "0123456789", "w": "abcdefghijklmnopqrstuvwxyz0123456789_",
                        "s": " "}.get(body[i + 1], body[i + 1]))
            i += 2
            continue
        # A range only counts when the '-' sits BETWEEN two characters; a
        # trailing or leading '-' is a literal hyphen, which is exactly how
        # `[a-z0-9-]` is written.
        if i + 2 < len(body) and body[i + 1] == "-" and body[i + 2] != "]":
            start, end = ord(body[i]), ord(body[i + 2])
            if start <= end:
                out.extend(chr(c) for c in range(start, end + 1))
                i += 3
                continue
        out.append(body[i])
        i += 1

    return "".join(dict.fromkeys(out)) or "abcdefghijklmnopqrstuvwxyz"


def _synthesise(pattern: str, index: int, min_len: int = 0) -> str | None:
    """Build a string for an anchored class-and-quantifier pattern, or None."""
    body = pattern
    # Lookarounds constrain but do not generate. Dropping them lets the class
    # walk below build a candidate; _satisfy_pattern then verifies against the
    # FULL pattern, so a candidate the lookaround rejects is still caught.
    body = re.sub(r"\(\?[=!<][^)]*\)", "", body)
    if body.startswith("^"):
        body = body[1:]
    if body.endswith("$"):
        body = body[:-1]

    # A GROUPED ALTERNATION resolves to its first branch. `^([01]\\d|2[0-3]):[0-5]\\d$`
    # — a clock time — is the shape this appears in throughout the fleet, and
    # the walk below cannot step over `(` or `|`. Taking the first branch turns
    # it back into a plain class-and-quantifier run; _satisfy_pattern still
    # verifies the result against the FULL pattern, so a wrong branch is caught
    # rather than shipped.
    # An OPTIONAL group contributes nothing to the shortest matching string, so
    # drop it. `^\\d+\\.\\d+\\.\\d+(?:[-+][\\w.-]+)?$` — semver with an optional
    # pre-release — could not be walked at all with the group present, so the
    # value fell through unchanged and failed its own pattern.
    body = re.sub(r"\((?:\?:)?[^()]*\)[?*]", "", body)

    while True:
        group = re.search(r"\((?:\?:)?([^()]*\|[^()]*)\)", body)
        if group is None:
            break
        body = body[:group.start()] + group.group(1).split("|")[0] + body[group.end():]

    # A remaining non-capturing group is just its contents.
    body = re.sub(r"\(\?:([^()]*)\)", r"\1", body)

    out = []
    pos = 0
    while pos < len(body):
        # NO optional leading backslash: it swallowed the one `\d` needs, so
        # `^CVE-\d{4}-\d{4,}$` tokenised as a literal and produced a string
        # failing its own pattern. The escape branch consumes its own backslash.
        # `\\(?P<esc>[dws])` alone left `\\.` matching NEITHER branch, so the walk
        # abandoned every semver pattern — `^[0-9]+\\.[0-9]+\\.[0-9]+$` produced a
        # value failing it. An escaped anything-else is a literal of itself.
        token = re.match(r"(\[(?P<cls>[^\]]+)\]|\\(?P<esc>[dws])|\\(?P<elit>.)|(?P<lit>[^\[\\{}()|+*?]))"
                         r"(?:\{(?P<n>\d+)(?:,(?P<m>\d*))?\}|(?P<one>[+*?]))?", body[pos:])
        if token is None:
            return None
        pos += token.end()

        literal = token.group("lit")
        if literal is None:
            literal = token.group("elit")
        if literal is not None:
            alphabet = literal
            fixed = True
        else:
            cls = token.group("cls")
            if cls is None:
                cls = {"d": "0-9", "w": "A-Za-z0-9", "s": " "}[token.group("esc")]
            alphabet = _expand_class(cls)
            fixed = False

        count = 1
        if token.group("n"):
            # `\d*` after the comma, not `\d+`: an OPEN upper bound writes
            # `{4,}` with nothing after it. Requiring a digit there left the
            # quantifier unconsumed, the walk stuck, and the whole pattern
            # abandoned — so `^CVE-\d{4}-\d{4,}$` produced a value failing it.
            # `{4,}` and `{4,8}` both satisfy at their MINIMUM — the smallest
            # string the pattern admits is the one least likely to trip a
            # maxLength somewhere else on the same property.
            count = int(token.group("n"))
        elif token.group("one") in {"+", "*"}:
            # 🔴 AN OPEN QUANTIFIER MUST REACH minLength. `+` expanded to a flat
            # three characters, so `minLength: 20` with
            # `pattern: ^[A-Za-z0-9+/=]+$` produced "ABC" — a value satisfying
            # its pattern and violating its length, which is the same defect as
            # one satisfying its length and violating its pattern.
            count = max(3, min_len) if token.group("one") == "+" else min_len

        if fixed:
            out.append(alphabet * max(count, 1) if token.group("n") else alphabet)
        else:
            out.append("".join(alphabet[(index + i) % len(alphabet)] for i in range(count)))

    return "".join(out) or None


def _satisfy_pattern(value: Any, pattern: str, index: int, min_len: int = 0) -> Any:
    """Return a value matching `pattern`, or the original when none can be built."""
    try:
        compiled = re.compile(pattern)
    except re.error:
        return value

    # The length check belongs HERE, not after. An early return on "the pattern
    # matches" handed back "ABC" for `minLength: 20` — pattern-valid and
    # length-invalid, because only one of the two constraints was consulted.
    if (
        isinstance(value, str)
        and compiled.search(value)
        and len(value) >= min_len
    ):
        return value

    built = _synthesise(pattern, index, min_len)
    if built is not None and compiled.search(built):
        return built

    # 🔴 LEFT ALONE ON PURPOSE when nothing can be built. Emitting a value that
    # silently fails its own pattern is what `--check` exists to catch; quietly
    # substituting a wrong-but-different value would hide it instead.
    return value


# 🔴 READ FROM THE GATE'S OWN FILE, NEVER COPIED. gate-60 (icon-vocabulary)
# validates icons against `schemas/semantic-icons.json`; an icon outside it
# "renders blank wherever it is not aliased locally". The generator emitted
# `Voorbeeld Icon 1` for a property called `icon`, and gate-60 correctly failed
# the very PR that added the demo data.
#
# Carrying a copy of the vocabulary here is how the producer and the judge drift
# apart — the defect this package already had once today. Same file, one truth.
_ICON_CACHE: list[str] | None = None


def _set_icon_scope(app_dir: str) -> None:
    """Restrict generated icons to ones THIS APP ACTUALLY REGISTERS.

    🔴 A VOCABULARY ICON THE APP DOES NOT REGISTER RENDERS NOTHING. `CnAppNav`
    resolves an MDI name only through the registry `registerIcons()` populates,
    with no fallback — that is the defect ADR-077 exists for. So picking a name
    that is merely IN the vocabulary is not enough: it has to be one the app
    imported.

    planninq failed gate-60 on exactly this. The demo data offered
    `BookOpenVariantOutline`, `MapMarkerPath` and `ViewDashboardOutline` — all
    canonical, none registered in its `src/icons.js`:

        FAIL src/icons.js: 3 icon name(s) used by the manifests are NOT
        registered — they render with no icon at all, not a fallback.

    Measured as a control: with the generated file removed the same checker
    reported 2 manifests and 0 failures. The demo data was the whole finding.

    🔴 THE INTERSECTION IS COMPUTED WITH GATE-60'S OWN EXTRACTOR, imported
    rather than reimplemented, so the producer and the judge cannot drift into
    disagreeing about what "registered" means.

    Falls back to the full vocabulary when the app has no bootstrap to inspect
    or registers nothing recognisable — in which case gate-60 reports it, which
    is the honest outcome rather than a silently iconless value.
    """
    global _ICON_CACHE  # noqa: PLW0603
    _ICON_CACHE = None
    vocabulary = _vocabulary_icons()

    registered: set[str] | None = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import check_icon_vocabulary as iv  # noqa: PLC0415

        registered, _problem = iv._registered_icon_names(app_dir)
    except Exception:  # noqa: BLE001
        registered = None

    if registered:
        allowed = [name for name in vocabulary if name in registered]
        if allowed:
            _ICON_CACHE = allowed


def _vocabulary_icons() -> list[str]:
    """Icon names gate-60 accepts, read from its own vocabulary file."""
    global _ICON_CACHE  # noqa: PLW0603
    if _ICON_CACHE is not None:
        return _ICON_CACHE

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "schemas", "semantic-icons.json")
    names: list[str] = []
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        # 🔴 THE VALUES, NOT THE KEYS. This file maps a SEMANTIC key to the MDI
        # component name — `"documentation": "BookOpenVariantOutline"` — and
        # gate-60 accepts the MDI name. Emitting the key produced `documentation`,
        # which the gate rejects in the same breath as the invented name it
        # replaced: "a kebab-case or lowercase spelling of an MDI name resolves
        # to nothing". Half-reading a vocabulary is not reading it.
        for tier in ("tierA", "tierB"):
            block = data.get(tier)
            if isinstance(block, dict):
                names.extend(
                    v for k, v in block.items()
                    if not k.startswith("_") and isinstance(v, str) and v
                )
    except (OSError, ValueError):
        names = []

    # An EMPTY list is not a silent fallback to invented names: with no
    # vocabulary readable the caller leaves the value alone and gate-60 reports
    # it, which is the honest outcome.
    _ICON_CACHE = names
    return _ICON_CACHE


def _default_is_usable(default: Any, spec: dict) -> bool:
    """Whether a declared `default` actually satisfies its own property schema.

    Authors write defaults as documentation of intent, and nothing validates
    them: shillinq's `JournalEntry.lawfulness` defaults to an object whose
    `summary_opinion` is null while the nested schema admits only four
    non-null strings. Emitting that default produced a demo object that failed
    the very schema the default is written into.

    🔴 UNAVAILABLE VALIDATION IS NOT A CLEAN BILL OF HEALTH — but here the safe
    direction is to KEEP the author's default, because rejecting every default
    when `jsonschema` is missing would discard good ones wholesale and change
    output based on what happens to be installed. `--check` performs the real
    validation either way, so a bad default that slips through is reported
    rather than shipped silently.
    """
    try:
        import jsonschema  # noqa: PLC0415
    except ImportError:
        return True

    checkable = {
        k: v for k, v in spec.items()
        if k in {"type", "properties", "required", "enum", "items", "pattern",
                 "minLength", "maxLength", "minimum", "maximum", "multipleOf"}
    }
    if not checkable:
        return True

    try:
        jsonschema.validate(instance=default, schema=_drop_refs(checkable))
    except jsonschema.ValidationError:
        return False
    except Exception:  # noqa: BLE001
        # A schema too broken to validate against says nothing about the
        # default. Leave it to `--check`, which reports invalid schemas by name.
        return True
    return True


def _value(name: str, spec: dict, index: int, depth: int = 0) -> Any:
    """One value for one property, derived from that property's own rules."""
    if not isinstance(spec, dict):
        return f"Voorbeeld {index}"

    # 🔴 ENUM FIRST, ALWAYS. A value outside a declared enum is the single most
    # common way generated demo data fails validation, and it fails at save
    # time — long after the descriptor was reviewed and merged.
    enum = spec.get("enum")
    if isinstance(enum, list) and enum:
        return enum[index % len(enum)]

    const = spec.get("const")
    if const is not None:
        return const

    # A `default: null` on a typed property is not a usable value — it is the
    # absence of one, and handing it back produced `None is not of type 'string'`
    # on real fleet schemas. Fall through and derive a value instead.
    #
    # 🔴 AND A NON-NULL DEFAULT IS NOT AUTOMATICALLY A VALID ONE. shillinq's
    # `JournalEntry.lawfulness` declares a default OBJECT that carries
    # `summary_opinion: null` while its own nested schema restricts that
    # property to four non-null strings. Returning the default wholesale
    # emitted a demo object that failed the schema the default belongs to. A
    # default is an author's convenience, not a validated value.
    if "default" in spec and spec["default"] is not None:
        if _default_is_usable(spec["default"], spec):
            return spec["default"]

    kind = spec.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), "string")

    if kind == "integer" or kind == "number":
        low = spec.get("minimum", spec.get("exclusiveMinimum", 1))
        try:
            # float(), not int(): `minimum: 0.01` truncated to 0 produced a value
            # BELOW its own minimum — the generator breaking the rule it was
            # reading. Integers are re-narrowed on return.
            low = float(low)
        except (TypeError, ValueError):
            low = 1.0
        if "exclusiveMinimum" in spec:
            low += 1
        value = low + index
        high = spec.get("maximum")
        if high is not None and not isinstance(high, bool):
            try:
                # float(), not int(), for the same reason as the minimum above:
                # `minimum: 0.5, maximum: 0.99` clamped to int(0.99) = 0, a
                # value BELOW its own minimum. dossiq's `stoppingRule.targetRecall`
                # carried 0.0 in all three demo rows because of it, and gate 101
                # then failed any pull request that changed the register. An
                # integer is clamped to the last whole number inside the band.
                import math  # noqa: PLC0415

                ceiling = float(high)
                if kind == "integer":
                    ceiling = float(math.floor(ceiling))
                value = min(value, ceiling)
            except (TypeError, ValueError):
                pass
        # 🔴 `multipleOf` IS A CONSTRAINT, AND FLOATS DO NOT SATISFY IT BY LUCK.
        # shillinq declares `amount` with `multipleOf: 0.01`; the natural value
        # 2.01 is rejected, because a validator computes 2.01 / 0.01 and gets
        # 200.99999999999997. Snapping through Decimal produces a value that is
        # an exact multiple in the arithmetic the validator actually uses.
        step = spec.get("multipleOf")
        if isinstance(step, (int, float)) and not isinstance(step, bool) and step > 0:
            import math  # noqa: PLC0415

            # 🔴 SNAP IN THE VALIDATOR'S ARITHMETIC, NOT IN EXACT ARITHMETIC.
            # A Decimal snap produces a mathematically perfect multiple and
            # still fails: jsonschema tests `instance / multipleOf` in FLOAT,
            # and 2.01 / 0.01 is 200.99999999999997. `amount` came out as
            # 0.01, 1.01, 2.01 — the first two passed and the third did not,
            # which is exactly the kind of near-miss that looks like a fluke
            # and is really a units bug.
            #
            # So walk multiples until one divides cleanly the way the checker
            # divides. The cap keeps a pathological step from spinning; the
            # value is returned unsnapped in that case and `--check` reports it
            # rather than the generator claiming success.
            start = max(int(math.ceil(value / step)), 1)
            for k in range(start, start + 1000):
                candidate = step * k
                high_bound = spec.get("maximum")
                if isinstance(high_bound, (int, float)) and not isinstance(high_bound, bool):
                    if candidate > high_bound:
                        break
                quotient = candidate / step
                if int(quotient) == quotient:
                    return int(candidate) if kind == "integer" else float(candidate)

        if kind == "integer":
            import math  # noqa: PLC0415
            return int(math.ceil(value))
        return float(value)

    if kind == "boolean":
        return index % 2 == 0

    if kind == "array":
        if depth >= 3:
            return []
        items = spec.get("items") if isinstance(spec.get("items"), dict) else {}
        count = max(int(spec.get("minItems", 1) or 1), 1)
        return [_value(name, items, index + i, depth + 1) for i in range(count)]

    if kind == "object":
        if depth >= 3:
            # 🔴 REQUIRED SURVIVES THE DEPTH CAP. Returning a bare {} here
            # produced `sections.N.items.N: 'x' is a required property` — the
            # recursion guard, not the schema, deciding an object could be
            # empty. Emit the required keys flat and stop recursing.
            deep_req = spec.get("required")
            deep_req = deep_req if isinstance(deep_req, list) else []
            deep_props = spec.get("properties")
            deep_props = deep_props if isinstance(deep_props, dict) else {}
            return {
                key: f"Voorbeeld {key} {index + 1}"
                if not isinstance(deep_props.get(key), dict)
                else _value(key, {k: v for k, v in deep_props[key].items()
                                  if k not in {"properties", "items"}}, index, depth)
                for key in deep_req[:8]
            }
        props = spec.get("properties")
        if not isinstance(props, dict):
            return {}
        nested_required = spec.get("required")
        nested_required = nested_required if isinstance(nested_required, list) else []
        # Required first here too — the cap below must never be what drops a
        # property the nested schema demands.
        ordered = [k for k in nested_required if k in props]
        ordered += [k for k in props if k not in ordered]
        return {
            key: _value(key, props.get(key, {}), index, depth + 1)
            for key in ordered[:8]
        }

    # 🔴 A `pattern` OUTRANKS A `format`. Both may be declared on one property,
    # and the format placeholder does not have to satisfy the pattern: procest's
    # `citizenServiceNumber` is `format: bsn` with `pattern: ^[0-9]{9}$`, and the
    # BSN placeholder is `BSN-PLACEHOLDER-0000` — letters and hyphens against a
    # nine-digit-only pattern. shillinq's `sourceDocumentUri` is the same shape:
    # a `uri` format under `^docudesk://attachments/[a-f0-9-]{36}/.+$`.
    #
    # Returning the format value directly skipped the pattern entirely. The
    # format still chooses the SHAPE; the pattern gets the last word.
    fmt = spec.get("format")
    if fmt:
        formatted = _from_format(str(fmt), index)
        fmt_pattern = spec.get("pattern")
        if isinstance(formatted, str) and isinstance(fmt_pattern, str) and fmt_pattern:
            return _satisfy_pattern(
                formatted,
                fmt_pattern,
                index,
                spec.get("minLength") if isinstance(spec.get("minLength"), int) else 0,
            )
        return formatted

    # A property NAMED for an icon must carry one. Everything else about the
    # value is generic on purpose; this one is checked by another gate.
    if kind in (None, "string") and re.fullmatch(r"(?i)icon|.*icon", name or ""):
        icons = _vocabulary_icons()
        if icons:
            return icons[index % len(icons)]

    text = f"Voorbeeld {name.replace('_', ' ').strip().title()} {index + 1}"

    # A generated value that violates the schema's OWN length bound is the same
    # defect as one violating its enum, just later in the file.
    max_len = spec.get("maxLength")
    if isinstance(max_len, int) and max_len > 0:
        text = text[:max_len]
    min_len = spec.get("minLength")
    if isinstance(min_len, int) and len(text) < min_len:
        text = (text + " " + LOREM[index % len(LOREM)] * min_len)[:min_len]

    # A declared `pattern` is as binding as a declared enum, and was the first
    # thing `--check` caught: `Voorbeeld Color 1` against `^#[0-9A-Fa-f]{6}$`.
    pattern = spec.get("pattern")
    if isinstance(pattern, str) and pattern:
        text = _satisfy_pattern(
            text, pattern, index, min_len if isinstance(min_len, int) else 0
        )

    return text


def _object_for(register: str, schema_name: str, schema: dict, index: int) -> dict:
    props = schema.get("properties")
    props = props if isinstance(props, dict) else {}
    required = schema.get("required")
    required = required if isinstance(required, list) else []

    body: dict[str, Any] = {}
    # REQUIRED FIRST, so a schema with many optional properties cannot push a
    # required one past the cap below and produce an object that fails to save.
    for key in required:
        # 🔴 EMITTED EVEN WITH NO SPEC. A schema may list a property in
        # `required` that its `properties` map does not describe. Skipping it
        # produced objects failing their own `required` — the generator omitting
        # the one field the schema insists on. An untyped required key gets a
        # plain string, which is what an undescribed property most often is.
        body[key] = _value(key, props.get(key, {}), index)

    for key, spec in props.items():
        if key in body:
            continue
        if len(body) >= 24:
            break
        body[key] = _value(key, spec, index)

    label = body.get("name") or body.get("title") or f"{schema_name}-{index + 1}"

    # 🔴 THE SLUG, NOT THE DEFINITION KEY. The importer resolves
    # `@self.schema` as a SLUG ("Resolve a seed object's @self register +
    # schema slugs to their entities" — ImportHandler), so a reference by
    # definition key only works for apps whose keys happen to BE their slugs.
    # Most are, which is why this held: dossiq 0 of 150 differ, shillinq 0 of
    # 582, pipelinq 0 of 105.
    #
    # Where they differ the objects silently fail to resolve. Measured
    # 2026-08-28: larpinq ships a committed mock referencing `event` and `item`
    # whose real slugs are `larping_event` and `larping_item` — 2 of its 10
    # schemas' demo objects cannot attach. hermiq differs on 30 of 30 and
    # buildiq on 15 of 16, so both would have generated an entirely
    # unresolvable dataset.
    #
    # Falls back to the key when a definition declares no slug, which is the
    # shape the resolver already treats as slug-equals-key.
    schema_ref = schema.get("slug") if isinstance(schema.get("slug"), str) and schema.get("slug") else schema_name

    return {
        "@self": {
            "register": register,
            "schema": schema_ref,
            "slug": _slugify(f"{schema_ref}-{label}-{index + 1}"),
        },
        **body,
    }


def _as_dict(value: object) -> dict:
    """`value` when it is a mapping, otherwise an empty one.

    Descriptor `components` blocks are not uniformly shaped: some ship
    `registers` as a LIST of register objects rather than a slug-keyed map.
    Anything reading `.keys()` off them without checking crashes on those.
    """
    return value if isinstance(value, dict) else {}


def _app_id(app_dir: str) -> str:
    """The app's id — `<id>` in appinfo/info.xml, never the directory name.

    🔴 `x-openregister.app` IS LOAD-BEARING. The descriptor inventory resolves
    a register to an app by that field, so writing the wrong value attributes
    the register to an app that does not exist — and the `--app=` command this
    generator prints into its own description then resolves nothing.

    Directory names lag the fleet rename: humaniq's checkout is still `hrmq`
    while its shipped `<id>` is already `humaniq`, and the same split will
    reach every app whose id moves. The id is the authority (CLAUDE.md), so
    read it rather than infer it from where the checkout happens to sit.

    Falls back to the directory basename when info.xml has no `<id>`, which is
    what a non-app directory looks like. abspath first: `basename(".")` is
    `"."`, a nonsense id (and filename) the gate would otherwise produce every
    time, since it always passes a relative dot.
    """
    info = os.path.join(app_dir, "appinfo", "info.xml")
    try:
        with open(info, encoding="utf-8") as handle:
            match = re.search(r"<id>\s*([^<\s]+)\s*</id>", handle.read())
        if match:
            return match.group(1)
    except OSError:
        pass
    return os.path.basename(os.path.abspath(app_dir))


def _merge_definition(existing: dict | None, incoming: dict) -> dict:
    """Combine two files' definitions of the SAME schema name.

    An extending file carries the properties the base does not, so the schema
    the demo data must satisfy is the union. Property maps and `required` lists
    are unioned; every other key keeps the first file's value, because a later
    file that merely extends has no business restating a `title` or a `slug`.

    The base is not privileged over the overlay for individual properties: a
    name defined in both keeps the FIRST seen, matching the previous behaviour
    for the only case where the two genuinely disagree.
    """
    if not isinstance(existing, dict):
        return incoming

    merged = dict(existing)

    old_props = existing.get("properties")
    new_props = incoming.get("properties")
    if isinstance(new_props, dict):
        props = dict(old_props) if isinstance(old_props, dict) else {}
        for prop_name, prop_spec in new_props.items():
            props.setdefault(prop_name, prop_spec)
        merged["properties"] = props

    old_req = existing.get("required")
    new_req = incoming.get("required")
    if isinstance(new_req, list):
        seen = list(old_req) if isinstance(old_req, list) else []
        for item in new_req:
            if item not in seen:
                seen.append(item)
        merged["required"] = seen

    for key, value in incoming.items():
        if key not in ("properties", "required"):
            merged.setdefault(key, value)

    return merged


def _component_files(app_dir: str, include_mock: bool = False) -> list[tuple[str, dict]]:
    """Every non-mock file an app ships that carries a `components` block.

    🔴 WIDER THAN `_descriptors`, DELIBERATELY. A schema definition does not
    have to live in the file that declares its register. hrmq declares the
    `humaniq` register with a list of 54 schema NAMES in one file and DEFINES
    all 54 across thirty others that declare no register at all.

    Sweeping definitions only from register-declaring files left every one of
    those names undefined; the resolver then dropped them as unresolvable and
    the generator announced "hrmq: declares no schemas — nothing to generate"
    and exited 0. Three apps — hrmq, doriath, hermiq — were written off as
    having no schemas on the strength of that sentence.

    The predicate that finds the files must be as wide as the thing being
    collected. Registers still come from the narrow set below.

    `include_mock` keeps `type: mock` descriptors too. Only the example-set
    check wants them: openregister's `brp` and `kvk` registers are mocks, and
    an example set writes its cast into them.
    """
    found = []
    for path in sorted(glob.glob(os.path.join(app_dir, "lib", "**", "*.json"), recursive=True)):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        components = data.get("components")
        if not isinstance(components, dict):
            continue
        registers = components.get("registers")
        schemas = components.get("schemas")
        has_registers = isinstance(registers, dict) and bool(registers)
        has_schemas = isinstance(schemas, dict) and bool(schemas)
        if not has_registers and not has_schemas:
            continue
        marker = data.get("x-openregister")
        marker = marker if isinstance(marker, dict) else {}
        if marker.get("type") == "mock" and not include_mock:
            continue
        found.append((path, data))
    return found


# ---------------------------------------------------------------------------
# A CATALOGUE SCHEMA ALREADY HOLDS ITS ROWS, AND INVENTING MORE DUPLICATES THEM
# ---------------------------------------------------------------------------
#
# Most schemas that carry seeded rows WANT demo rows beside them: dossiq seeds
# 38 such schemas and every one of them takes three generated demo objects with
# no slug collision, because more demo cases is the point.
#
# A catalogue is the exception. Its seeded rows are the complete, curated
# truth, not a sample. dossiq's `dossiqIntegration` is one: twelve rows with
# stable human slugs (`integration-brp`, `integration-zgw`) from
# `lib/Settings/register.d/96-integrations.json`, and that list IS the set of
# connections the app supports. `ImportHandler` upserts a seed object on
# (register, schema, slug), so three machine-slugged rows never collapse into
# the twelve: an instance with demo data installed carried two BRP rows and two
# ZGW rows.
#
# That is not cosmetic. It broke dossiq's `integrations-page.spec.ts` twice,
# and both failures read as product defects rather than as duplicate data: one
# died on a Playwright strict-mode violation with two rows matching /BRP/i, and
# the other read `status: error` for StUF out of an invented row claiming a
# circuit was open on a connection nobody had measured, which is the exact
# claim that test exists to forbid. dossiq pinned the removal with a guard
# test, and the gate then contradicted the guard: satisfying `--check`
# reintroduced the defect the guard existed to prevent.
#
# 🔴 THIS CANNOT BE INFERRED. "Has seeded rows" does not distinguish a
# catalogue from the 38 schemas that legitimately carry both; measured on
# dossiq, such a rule would exempt 38 schemas to fix 1 and gut the gate. The
# difference is what the rows MEAN, so the app states it:
#
#     "dossiqIntegration": { "x-openregister-catalogue": true, ... }
#
# on the schema definition in the app's own descriptor. Nothing is generated
# for a catalogue and nothing is demanded of it.
def _catalogue_schemas(app_dir: str) -> set[str]:
    """Schema names the app declares as catalogues.

    Read from every non-mock descriptor, so a schema defined apart from the
    file that declares its register is still seen.
    """
    catalogues: set[str] = set()
    for _path, data in _component_files(app_dir):
        block = _as_dict(data.get("components", {}).get("schemas"))
        for name, sch in block.items():
            if isinstance(sch, dict) and sch.get("x-openregister-catalogue") is True:
                catalogues.add(name)
    return catalogues


# ---------------------------------------------------------------------------
# A CONTROL-PLANE SCHEMA HAS NOTHING TO SAMPLE, AND SAMPLING IT SHIPS RUBBLE
# ---------------------------------------------------------------------------
#
# A catalogue is exempt because its rows already exist. This is the opposite
# case: rows that must NOT exist, because the app writes them itself as the
# record of an operation, and a generated one records an operation that never
# happened or points at an object that was never created.
#
# buildiq is the measured case. Its register holds the schemas buildiq keeps
# about itself — the apps it has built, their versions, the slug→app route
# index, the template store, the export jobs. Three generated objects per
# schema put three apps in the Apps list and on the dashboard that CANNOT BE
# OPENED: the matching `applicationVersion` rows carry
# `application: "00000000-0000-4000-8000-000000000000"` (the placeholder a
# `format: uuid` property gets) and a manifest with zero pages, so the detail
# page renders empty and `/apps/buildiq/builder/<slug>/` never resolves. Three
# more landed in the template store beside the four real built-ins and would
# clone into an equally empty app, and three `export-job` rows appeared as
# finished exports nobody ran. Found on 2026-09-18 while recording a demo, on
# app `c5a2e155-432b-4ea8-a965-56661b991463`, slug `ccdc`.
#
# 🔴 EVERY ONE OF THOSE OBJECTS SATISFIES ITS SCHEMA. That is why `--check` was
# green on the dataset that broke the demo: conformance is about the object's
# shape, and nothing in a schema says whether its rows are content somebody
# authors or bookkeeping the app writes. So the app states it, the same way a
# catalogue does:
#
#     "Application": { "x-openregister-demo-data": false, ... }
#
# A string is accepted in place of `false` and is printed as the reason, so the
# SKIP line says why rather than only that. `true` and absence both mean
# "generate", which is what every schema in the fleet already does.
def _excluded_schemas(app_dir: str) -> dict[str, str]:
    """Schema names the app declares as carrying no demo data, and why.

    Read from every non-mock descriptor, so a schema defined apart from the
    file that declares its register is still seen.
    """
    excluded: dict[str, str] = {}
    for _path, data in _component_files(app_dir):
        block = _as_dict(data.get("components", {}).get("schemas"))
        for name, sch in block.items():
            if not isinstance(sch, dict):
                continue
            declared = sch.get("x-openregister-demo-data", True)
            if declared is False:
                excluded.setdefault(name, "the app declares x-openregister-demo-data: false")
            elif isinstance(declared, str) and declared.strip():
                excluded[name] = declared.strip()
    return excluded


def _descriptors(app_dir: str, include_mock: bool = False) -> list[tuple[str, dict]]:
    """The subset that DECLARES a register — the authority on register->schema.

    Kept narrow on purpose: the `fallback` rule below ("a register that names
    no list carries the schemas defined beside it") is only meaningful in a
    file where the register is actually declared. Widening this set would
    restore the cross-product the map exists to prevent.
    """
    return [
        (path, data)
        for path, data in _component_files(app_dir, include_mock)
        if isinstance(data["components"].get("registers"), dict)
        and bool(data["components"]["registers"])
    ]


def _owns_register(data: dict, app_id: str | None) -> bool:
    """Whether THIS app owns the register a descriptor declares.

    🔴 A DESCRIPTOR IN AN APP'S TREE IS NOT NECESSARILY THAT APP'S REGISTER.
    openregister ships `n8n_workflows.openregister.json`, which declares
    `x-openregister.app: n8n` — the n8n app's register, carried here so it
    installs alongside. Generating demo data for it put five foreign schemas
    into openregister's descriptor, under a register openregister does not
    own, and openregister's own `validate-register` rejected them for missing
    `slug` (a field n8n's schemas do not declare).

    This is the same rule the descriptor INVENTORY already applies — attribute
    by the DECLARING app, not by which tree the file sits in. The generator
    disagreed with the inventory, so the two tools described different fleets.

    A descriptor with no `app` marker is this app's own, which is the ordinary
    single-app case.
    """
    if app_id is None:
        return True
    marker = data.get("x-openregister")
    marker = marker if isinstance(marker, dict) else {}
    declared = marker.get("app")
    if not isinstance(declared, str) or not declared:
        return True
    return declared == app_id


def _register_schema_map(
    app_dir: str, app_id: str | None = None, include_mock: bool = False
) -> tuple[dict[str, dict], dict[str, list[str]], dict[str, dict]]:
    """Resolve which schemas each register actually carries.

    🔴 THE REGISTER'S OWN `schemas` LIST IS THE AUTHORITY, and honouring it is
    not optional. Fleet descriptors are MODULAR: pipelinq declares one register
    across twenty files, each contributing a few schemas, and one file may
    declare several registers at once. Pairing every register in a file with
    every schema in that file is a cross-product — it generated six objects for
    `client` instead of three, attributed schemas to registers that do not carry
    them, and validated objects against a same-named schema defined in a
    different file.

    Falls back to "every schema in this file" only for a register that declares
    no list, which is what a single-register descriptor looks like.

    @return (registers, register->schema names, schema name->definition)
    """
    registers: dict[str, dict] = {}
    owns: dict[str, set[str]] = {}
    definitions: dict[str, dict] = {}
    fallback: dict[str, set[str]] = {}

    # Definitions are swept from EVERY component file, register-declaring or
    # not — see _component_files. The register pairing below stays narrow.
    #
    # 🔴 MERGED, NOT first-wins. A fleet app may define one schema across more
    # than one file: pipelinq ships a base `ticket` and a separate CTI overlay
    # that adds `telephony_platform` and friends, with its own comment saying
    # "the overlay must land here or OpenRegister's magic-table columns for
    # these fields never exist". `setdefault` kept whichever file sorted first
    # and silently discarded the other — so which half of `ticket` the demo
    # data was generated against depended on a filename. Neither outcome is
    # wrong-looking: both produce a valid object against a real schema.
    for _path, data in _component_files(app_dir, include_mock):
        decl_schemas = data["components"].get("schemas")
        if isinstance(decl_schemas, dict):
            for name, spec in decl_schemas.items():
                if isinstance(spec, dict):
                    definitions[name] = _merge_definition(definitions.get(name), spec)

    for _path, data in _descriptors(app_dir, include_mock):
        # A register another app declares is not this app's to seed — see
        # _owns_register.
        if not _owns_register(data, app_id):
            continue

        components = data["components"]
        decl_registers = components.get("registers") or {}
        decl_schemas = components.get("schemas") or {}

        for slug, reg in (decl_registers or {}).items():
            if not isinstance(reg, dict):
                continue
            if slug not in registers or len(reg) > len(registers[slug]):
                registers[slug] = reg
            # 🔴 UNION, NOT else. A modular register declares its `schemas` list
            # in SOME files and not others — pipelinq names it in one file and
            # omits it in twenty more that each define a few schemas. Treating
            # the list as authoritative wherever it appeared, and ignoring the
            # rest, dropped scholiq from 118 schemas to 1 and launchpad to 0.
            #
            # A register carries the union of every list it declares AND the
            # schemas defined alongside it in files where it declares none.
            listed = reg.get("schemas")
            if isinstance(listed, list) and listed:
                owns.setdefault(slug, set()).update(str(x) for x in listed)
            if isinstance(decl_schemas, dict) and decl_schemas:
                fallback.setdefault(slug, set()).update(decl_schemas.keys())

    resolved: dict[str, list[str]] = {}
    for slug in registers:
        names = set(owns.get(slug, set())) | set(fallback.get(slug, set()))
        # Only schemas that are actually DEFINED somewhere: a register may list
        # a name whose definition ships in a file this app does not have.
        resolved[slug] = sorted(n for n in names if n in definitions)

    return registers, resolved, definitions


def build(app_dir: str, app_id: str, per_schema: int, existing: dict | None) -> dict:
    keep: dict[tuple[str, str], list] = {}
    if existing:
        for obj in existing.get("components", {}).get("objects", []) or []:
            ref = obj.get("@self", {}) if isinstance(obj, dict) else {}
            keep.setdefault((ref.get("register", ""), ref.get("schema", "")), []).append(obj)

    _set_icon_scope(app_dir)
    decl_registers, owns, definitions = _register_schema_map(app_dir, app_id)
    catalogues = _catalogue_schemas(app_dir)
    excluded = _excluded_schemas(app_dir)

    registers: dict[str, Any] = {}
    schemas: dict[str, Any] = {}
    objects: list[dict] = []

    for reg_slug, reg in decl_registers.items():
        carried_names = owns.get(reg_slug) or []
        if not carried_names:
            continue

        registers[reg_slug] = {
            "slug": reg.get("slug", reg_slug),
            "title": f"{reg.get('title', reg_slug)} (demo)",
            "version": reg.get("version", "1.0.0"),
            "description": "Demo data for "
                           f"{reg.get('title', reg_slug)}. Generated from the register's own "
                           "schemas — see hydra-gates/scripts/lib/generate_mock_register.py.",
        }

        for sch_name in carried_names:
            # A catalogue's rows are the app's own curated list; see
            # `_catalogue_schemas`. Generating more duplicates them at import.
            if sch_name in catalogues:
                continue
            # 🔴 BEFORE `keep`, DELIBERATELY. A schema that becomes excluded
            # usually has objects in the descriptor already — they are the
            # defect being removed. Carrying them because `--keep` was passed
            # would leave regeneration unable to undo the thing it exists to
            # undo, and `--keep` is how apps with curated data regenerate.
            if sch_name in excluded:
                continue
            sch = definitions[sch_name]
            schemas.setdefault(sch_name, _strip_code_refs(sch))
            carried = keep.get((reg_slug, sch_name), [])
            objects.extend(carried)
            for index in range(len(carried), per_schema):
                objects.append(_object_for(reg_slug, sch_name, sch, index))

    return {
        "openapi": "3.0.0",
        "info": {
            "title": f"{app_id} demo data",
            "version": "1.0.0",
            "description": (
                "Demo data covering every schema this app supplies, offered as the first "
                "step of the app's setup walkthrough. Generated from the schemas "
                "themselves, so every object satisfies the schema that will validate it."
            ),
        },
        "x-openregister": {
            "type": "mock",
            "app": app_id,
            "description": (
                f"Demo data for {app_id}. NOT installed automatically — a mock register is "
                "imported on demand, from the setup walkthrough or "
                f"`occ openregister:descriptors:list --app={app_id} --import=<slug>`."
            ),
        },
        "paths": {},
        # 🔴 NO `schemas` BLOCK. The mock declares its REGISTER (the descriptor
        # lookup keys on that, and the importer needs somewhere to put the
        # objects) and its OBJECTS, and nothing else.
        #
        # Copying the schema definitions in duplicated every one of them inside
        # lib/Settings, and apps assert that they are unique: shillinq's
        # `testExactlyOneOrderSchemaDefinitionExists` globs
        # `lib/Settings/{*.json,register.d/*.json}` and counts definitions by
        # slug, so the mock turned "exactly 1" into 2 for every schema it
        # carried. opencatalogi failed the same way.
        #
        # Nothing needs the copy. The importer resolves an object's schema by
        # slug through `schemaMapper->find()` when the descriptor omits it, and
        # the real descriptor has always imported first (ADR-005 seeds it from a
        # Repair step at install). `--check` reads definitions from the app's
        # REAL descriptors too — `_component_files` skips `type: mock` — so
        # validation is unaffected.
        "components": {"registers": registers, "objects": objects},
    }


# The seven types JSON Schema itself defines. OpenRegister's vocabulary is a
# superset; anything outside this set is its own and jsonschema cannot judge it.
_JSON_SCHEMA_TYPES = {
    "string", "number", "integer", "boolean", "array", "object", "null",
}


# Keys gate-56 (register-handler-resolution) resolves to real PHP code.
# `class` is deliberately NOT here: it is a plausible name for an ordinary
# schema property, and stripping it would silently alter the shape the demo
# objects are validated against.
_CODE_REF_KEYS = ("handler", "guard", "requires", "save", "fallbackGuard", "preconditions")


def _strip_code_refs(node: Any) -> Any:
    """Remove behavioural blocks that point at PHP classes.

    🔴 A MOCK DESCRIPTOR IS DATA, NOT BEHAVIOUR. It exists so demo objects have
    a register to live in and a schema to be validated against. Carrying the
    schema's state machine across makes the demo data assert things about code,
    and shillinq shows what that costs: the generated mock referenced
    `OCA\\Shillinq\\Consolidation\\ConsolidationGuard`, a namespace no class on
    disk uses, and gate-56 failed with 6 unresolved handler references.

    Measured as a control: 6 findings with the mock in the gate's file list, 0
    without. The real descriptor is clean — it names
    `OCA\\Shillinq\\Service\\ConsolidationGuard`, which exists.

    The stale namespace came from THIS generator. Definitions are merged across
    every component file, so a lifecycle block from a non-canonical file is
    unioned into the copy alongside the canonical one — and the merge cannot
    tell which of two same-named schemas holds the reference that still
    resolves. Stripping the blocks removes the whole question: a mock never
    needs them, and `x-openregister-lifecycle` is not a JSON Schema keyword, so
    validation of the demo objects is unaffected.
    """
    if isinstance(node, dict):
        out: dict[str, Any] = {}
        for key, value in node.items():
            if key == "x-openregister-lifecycle":
                continue
            if key in _CODE_REF_KEYS and isinstance(value, str):
                continue
            out[key] = _strip_code_refs(value)
        return out

    if isinstance(node, list):
        return [_strip_code_refs(item) for item in node]

    return node


def _drop_refs(node: Any) -> Any:
    """Normalise an OpenAPI-flavoured schema into something jsonschema can judge.

    Two dialect differences, both of which produced FALSE FINDINGS:

    `$ref` in OpenRegister names a schema SLUG, not a URL — `{"$ref": "project"}`
    raises `RefResolutionError: unknown url type: 'project'`. Dropped, because
    this validator's question is "does the object satisfy the shape declared
    HERE"; a cross-schema reference is a relation OpenRegister owns.

    🔴 `nullable: true` IS OPENAPI, NOT JSON SCHEMA. Every descriptor in the
    fleet declares `"openapi": "3.0.0"` and uses it. jsonschema does not know
    the keyword, so a property declared nullable — and given `null` by the
    schema's OWN declared `default` — was reported as
    `None is not of type 'string'`. The data was right and the validator was
    wrong, which is the more dangerous direction: it would have had an author
    "fix" conformant demo data.

    Translated to `type: [T, "null"]`, which is what the keyword means.
    """
    if isinstance(node, dict):
        out = {k: _drop_refs(v) for k, v in node.items() if k != "$ref"}

        # 🔴 `required: true` ON A PROPERTY IS OPENAPI 2.0, NOT JSON SCHEMA,
        # where `required` is an ARRAY on the parent object. jsonschema reports
        # it as `True is not of type 'array'` — 62 such "errors" across two
        # apps, none of them a defect in the data.
        #
        # Measured before deciding: 38 of the 42 properties carrying the flag
        # are ALSO named in their parent's `required` array, so the flag is
        # redundant and consistent. Dropping it here judges the object against
        # what the parent actually declares.
        #
        # (The four that are NOT mirrored are a real finding — a field its
        # author marked required that nothing enforces — but that is a defect in
        # those schemas, and silently promoting them to required would change
        # what saves.)
        if out.get("required") is True or out.get("required") is False:
            out.pop("required", None)

        # An EMPTY `required` is "too short" to jsonschema. OpenRegister's own
        # validator unsets it — `if required is not null and empty: unset` — so
        # matching that is reading the same rule, not relaxing it.
        if isinstance(out.get("required"), list) and not out["required"]:
            out.pop("required", None)

        # 🔴 BUILDER PLACEHOLDERS ARE "UNSET", NOT A CONSTRAINT. These schemas are
        # emitted by a form builder that writes EVERY keyword, using `null` or
        # `[]` for the ones that do not apply:
        #
        #     "minLength": null, "maximum": null, "oneOf": []
        #
        # `oneOf: []` means "validate against exactly one of NOTHING", which no
        # value can satisfy — 144 properties in one app carried it. Read as
        # written they are unsatisfiable; read as intended they are absent.
        # Absent is what the author meant and what OpenRegister does.
        for key in ("oneOf", "anyOf", "allOf", "enum"):
            if key in out and (out[key] is None or out[key] == []):
                out.pop(key)
        # 🔴 ANY keyword holding null, not a list I maintain. The first version
        # enumerated minLength/maxLength/minimum/maximum/minItems/maxItems/
        # pattern/format — and still left twenty failures, because the builder
        # also writes `multipleOf: null`, `exclusiveMinimum: null` and others.
        # An enumeration of the keywords I happened to think of is the same
        # mistake as the icon table it replaced, one file apart.
        #
        # `default` and `const` are exempt: null is a legitimate VALUE for both,
        # and dropping them would discard what the schema actually declares.
        for key in [k for k, v in out.items()
                    if v is None and k not in ("default", "const")]:
            out.pop(key)

        # 🔴 OpenRegister's TYPE VOCABULARY IS WIDER THAN JSON SCHEMA'S.
        # `PropertyValidatorHandler::$validTypes` accepts `file`, `geo`, `color`,
        # `recurrence`, `NcFile`, `NcMail`, `NcContact`, `NcNote`, `NcTodo` —
        # `type: "file"` with `format: "base64"` is a first-class property type
        # here, handled at PropertyValidatorHandler:244. jsonschema knows none of
        # them, so it called twelve legitimate declarations invalid.
        #
        # Dropped rather than mapped: what these carry is app-specific and this
        # validator's question is only whether the demo VALUE is well-formed for
        # the shape declared. A `type` that is a dict is builder noise and goes
        # the same way.
        kind = out.get("type")
        if isinstance(kind, str) and kind not in _JSON_SCHEMA_TYPES:
            out.pop("type")
        elif not isinstance(kind, (str, list)) and kind is not None:
            out.pop("type")

        if out.pop("nullable", None) is True:
            kind = out.get("type")
            if isinstance(kind, str):
                out["type"] = [kind, "null"]
            elif isinstance(kind, list) and "null" not in kind:
                out["type"] = [*kind, "null"]

        # 🔴 BOOLEAN `exclusiveMinimum` IS DRAFT-04, NOT A DEFECT. Draft-04 and
        # OpenAPI 3.0 spell "strictly greater than 0" as
        # `{"minimum": 0, "exclusiveMinimum": true}`; 2020-12 spells it
        # `{"exclusiveMinimum": 0}`. jsonschema speaks 2020-12 and rejects the
        # boolean with "True is not of type 'number'".
        #
        # THE RUNTIME ACCEPTS BOTH. Measured against opis/json-schema, the
        # validator OpenRegister actually uses, both spellings reject 0 and
        # accept 0.5, 1 and 2 — identically. So a schema written in draft-04 is
        # correct, and reporting it invalid is this checker mistaking its own
        # dialect for the app's. That mistake has already been made once in this
        # programme: "55 invalid schemas" was retracted for exactly this reason,
        # and a real fragment was then rewritten to satisfy the checker, which
        # broke the app's own test asserting the draft-04 form.
        #
        # Normalised for VALIDATION ONLY — the descriptor on disk is untouched.
        for bound, exclusive in (("minimum", "exclusiveMinimum"), ("maximum", "exclusiveMaximum")):
            if out.get(exclusive) is True:
                if isinstance(out.get(bound), (int, float)):
                    out[exclusive] = out.pop(bound)
                else:
                    out.pop(exclusive)
            elif out.get(exclusive) is False:
                # Draft-04's explicit "not exclusive" — the bound alone says it.
                out.pop(exclusive)
        return out
    if isinstance(node, list):
        return [_drop_refs(v) for v in node]
    return node


def _validate(obj: dict, schema: dict) -> str | None:
    """Validate one object against its schema. Returns the first error, or None.

    🔴 REAL VALIDATION, NOT A COUNT. An earlier draft of this file claimed in its
    docstring that `--check` "re-validates against the same schema" while the
    code only counted objects. A generator that asserts conformance it never
    checks is the same defect as demo data that does not load: both look right
    until somebody depends on them.

    Falls back to a targeted check when `jsonschema` is unavailable, rather than
    silently reporting success — an unavailable validator is not a clean bill of
    health.
    """
    body = {k: v for k, v in obj.items() if k != "@self"}
    try:
        import jsonschema  # noqa: PLC0415

        stripped = {
            k: v for k, v in schema.items()
            if k in {"type", "properties", "required", "enum", "items",
                     "additionalProperties", "nullable"}
        }
        stripped.setdefault("type", "object")

        # 🔴 OpenRegister's `$ref` IS NOT A URL. A property may carry
        # `"$ref": "project"` — a reference to another schema BY SLUG, resolved
        # by OpenRegister at save time, not by a JSON Schema resolver. Handed to
        # jsonschema it raises RefResolutionError: unknown url type: 'project'.
        #
        # Dropped rather than followed: this validator's job is "does the object
        # satisfy the shape declared HERE", and a cross-schema reference is a
        # relation OpenRegister owns. Left in, every app with a relation would
        # crash the checker — and a crash reported as a finding is as wrong as a
        # crash reported as a pass.
        stripped = _drop_refs(stripped)

        try:
            jsonschema.validate(instance=body, schema=stripped)
        except jsonschema.ValidationError as err:
            return f"{'.'.join(str(p) for p in err.absolute_path) or '<root>'}: {err.message}"
        except jsonschema.SchemaError as err:
            return f"the SCHEMA itself is invalid: {err.message}"
        except Exception as err:  # noqa: BLE001 - see below
            # An UNEXPECTED validator error is not a clean bill of health. Say
            # what happened and let the caller treat it as a failure, rather than
            # returning None and calling unvalidated data validated.
            return f"the validator could not judge this object: {type(err).__name__}: {err}"
        return None
    except ImportError:
        pass

    for key in (schema.get("required") or []):
        if key not in body:
            return f"required property '{key}' is missing"
    props = schema.get("properties") or {}
    for key, value in body.items():
        spec = props.get(key)
        if not isinstance(spec, dict):
            continue
        enum = spec.get("enum")
        if isinstance(enum, list) and enum and value not in enum:
            return f"'{key}' = {value!r} is outside its enum"
    return None


def check(app_dir: str, app_id: str, per_schema: int, only: set[str] | None = None) -> int:
    """Report schemas whose mock coverage is missing, short, or INVALID.

    `only` limits the judgement to descriptors the caller named — the gate
    passes the PR's changed files, so a fleet that predates ADR-111 is not
    reddened for schemas nobody touched. Absent, every descriptor is judged
    (what a human running this by hand wants).
    """
    # 🔴 EVERY MOCK DESCRIPTOR, NOT ONE FILENAME. This read a single
    # `{app_id}_mock_register.json`, which was wrong twice over:
    #
    #   1. `app_id` comes from `basename(app_dir)`, and the gate passes `.` —
    #      so the target became `./lib/Settings/._mock_register.json` and every
    #      app reported zero demo objects, including apps that have them.
    #   2. The convention is not universal anyway. OpenRegister's five mocks are
    #      `bag_register.json`, `brp_register.json`, `dso_register.json` … — a
    #      checker keyed on a filename would have called all five missing.
    #
    # The marker is `x-openregister.type: mock`, the same thing the inventory
    # keys on. Read what the app declares, not what it was expected to name.
    have: dict[tuple[str, str], int] = {}
    objects_by_key: dict[tuple[str, str], list] = {}
    for path in sorted(glob.glob(os.path.join(app_dir, "lib", "**", "*.json"), recursive=True)):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        marker = data.get("x-openregister")
        if not isinstance(marker, dict) or marker.get("type") != "mock":
            continue
        for obj in (data.get("components", {}) or {}).get("objects", []) or []:
            ref = obj.get("@self", {}) if isinstance(obj, dict) else {}
            key = (ref.get("register", ""), ref.get("schema", ""))
            have[key] = have.get(key, 0) + 1
            objects_by_key.setdefault(key, []).append(obj)

    _regs, owns, definitions = _register_schema_map(app_dir, app_id)

    # 🔴 THE OBJECTS NAME THE SLUG; THIS SCOPE NAMES THE DEFINITION KEY.
    # `have` is keyed by whatever `@self.schema` holds, and since the generator
    # was corrected to emit the schema SLUG (the form the importer resolves)
    # that is the slug. `in_scope_pairs` below is built from `owns`, whose
    # members are DEFINITION KEYS. Where an app's keys are its slugs the two
    # agree and nothing surfaced this; where they differ every lookup misses
    # and the checker reports "0 demo object(s)" for objects sitting in the
    # file it just read.
    #
    # Measured on hermiq, whose 30 keys are PascalCase and whose slugs are
    # lower-case: a freshly generated, --check-valid dataset was reported as 30
    # schemas with no demo data at all.
    #
    # Normalised here rather than at the write site, so a descriptor generated
    # before the correction still counts.
    _slug_to_key = {
        v["slug"]: k
        for k, v in definitions.items()
        if isinstance(v, dict) and isinstance(v.get("slug"), str) and v["slug"] and v["slug"] != k
    }
    if _slug_to_key:
        _normalised: dict[tuple[str, str], int] = {}
        _normalised_objs: dict[tuple[str, str], list] = {}
        for (_reg, _sch), _n in have.items():
            _key = (_reg, _slug_to_key.get(_sch, _sch))
            _normalised[_key] = _normalised.get(_key, 0) + _n
            _normalised_objs.setdefault(_key, []).extend(objects_by_key.get((_reg, _sch), []))
        have = _normalised
        objects_by_key = _normalised_objs

    # Which (register, schema) pairs the caller's scope actually covers. Built
    # from the same authority the generator uses, so the producer and the judge
    # cannot disagree about which pairs exist.
    in_scope_pairs: list[tuple[str, str]] = []
    # 🔴 `_component_files`, NOT `_descriptors`. In a modular app a PR that adds
    # a schema touches a file declaring no register, so keying the delta scope
    # on register-declaring files would put that new schema out of scope — the
    # gate would pass a PR that shipped a schema with no demo data at all.
    for _path, decl in _component_files(app_dir):
        if only is not None and os.path.relpath(_path, app_dir) not in only:
            continue
        # 🔴 BOTH KEYS GUARDED. `components.registers` is not always a mapping:
        # openregister's `avg-bundle.json` and `report-bundle.json` use a LIST
        # of register objects. `_descriptors` required a dict, so widening
        # discovery to schema-only files let those through and this line died
        # with `'list' object has no attribute 'keys'` — a crashed checker, not
        # a finding. Their schemas still count; they contribute no slug here.
        touched = set(_as_dict(decl["components"].get("schemas")).keys())
        touched |= set(_as_dict(decl["components"].get("registers")).keys())
        for reg_slug, names in owns.items():
            for sch_name in names:
                if sch_name in touched or reg_slug in touched:
                    pair = (reg_slug, sch_name)
                    if pair not in in_scope_pairs:
                        in_scope_pairs.append(pair)

    checked = failures = 0
    catalogues = _catalogue_schemas(app_dir)
    excluded = _excluded_schemas(app_dir)
    for reg_slug, sch_name in in_scope_pairs:
        sch = definitions.get(sch_name)
        checked += 1
        key = (reg_slug, sch_name)
        # A DECLARED CATALOGUE IS EXEMPT, AND SAYS SO. Demanding demo rows for
        # one is how this gate came to contradict a guard test written to stop
        # the duplicates it caused. See `_catalogue_schemas`.
        if sch_name in catalogues:
            print(
                f"SKIP {app_id}: register '{reg_slug}' schema '{sch_name}' declares "
                f"x-openregister-catalogue, so its rows are the app's own curated list "
                f"and demo data would duplicate them at import (ADR-111 rule 1 does not apply)."
            )
            continue

        # A SCHEMA THE APP EXCLUDES IS EXEMPT FROM THE COUNT — AND FORBIDDEN
        # FROM CARRYING ONE. Only skipping it would leave the objects that are
        # already there in place for ever, and those objects ARE the defect:
        # a control-plane row nobody created. See `_excluded_schemas`.
        if sch_name in excluded:
            stale = have.get(key, 0)
            if stale > 0:
                failures += 1
                print(
                    f"FAIL {app_id}: register '{reg_slug}' schema '{sch_name}' declares "
                    f"x-openregister-demo-data, so it must carry none — {stale} demo object(s) "
                    f"are still in a mock descriptor. Regenerate with "
                    f"`python3 vendor/conduction/hydra-gates/scripts/lib/generate_mock_register.py .`"
                )
                continue
            print(
                f"SKIP {app_id}: register '{reg_slug}' schema '{sch_name}' carries no demo "
                f"data — {excluded[sch_name]} (ADR-111 rule 1 does not apply)."
            )
            continue

        count = have.get(key, 0)
        if count < per_schema:
            failures += 1
            print(
                f"FAIL {app_id}: register '{reg_slug}' schema '{sch_name}' has "
                f"{count} demo object(s), needs {per_schema} (ADR-111 rule 1). Regenerate "
                f"with `python3 vendor/conduction/hydra-gates/scripts/lib/generate_mock_register.py .`"
            )
            continue

        # 🔴 AND THE OBJECTS MUST SATISFY THE SCHEMA. Counting them only
        # proves somebody wrote something. Demo data that fails its own
        # schema fails at import, in front of whoever asked for a demo.
        if not isinstance(sch, dict):
            continue
        for obj in objects_by_key.get(key, []):
            error = _validate(obj, sch)
            if error is not None:
                failures += 1
                print(
                    f"FAIL {app_id}: register '{reg_slug}' schema '{sch_name}' has a "
                    f"demo object that does not satisfy its own schema — {error}"
                )
                break

    set_objects, set_failures = check_example_sets(app_dir, app_id, only)
    failures += set_failures

    print(f"checked {checked} schema(s), {set_objects} example-set object(s)")

    # 🔴 NOTHING INSPECTED IS NOT A PASS. A diff touching only lib/ JSON that is
    # neither a descriptor nor an example set judged nothing.
    if checked == 0 and set_objects == 0 and not failures:
        return 4

    return 1 if failures else 0


# ---------------------------------------------------------------------------
# EXAMPLE SETS ARE CHECKED STATICALLY TOO (ADR-138 Decision 8)
# ---------------------------------------------------------------------------
#
# An example set is the second kind of demo data: hand-written objects in
# `lib/Settings/example-sets/<set>.json` and `<set>.d/*.json`, with
# placeholders the loader fills at install (`{{cast:sanne.bsn}}`,
# `{{object:case.id}}`, `{{date:+7@thu}}`). Until now the only check was
# `occ openregister:example-set:install <set> --check` on a live instance with
# every app of the set enabled, and a pull request that skipped it shipped a
# fragment that refuses the whole set at install.
#
# This reads the same objects without an instance. Each placeholder is
# replaced with a stand-in of the shape the loader would write: a uuid for an
# object or lookup id, a date for `{{date:}}`, an ISO moment for
# `{{datetime:}}`. A placeholder whose value the static check cannot know (a
# cast member's field, a register id) gets a value derived from the property
# it fills, so only the shape of the declared data is judged. The filled
# object is then validated against the app's own schema with `_validate`, the
# same judge the mock register gets.
#
# Two things fail besides an invalid object, because the loader refuses them
# too: a placeholder of a kind the loader does not know, and an object that
# names a register this app owns but a schema it does not define.
#
# Not judged: `changes` (their target is found at install), and objects in a
# register another app owns (that app's schemas are not in this tree; the
# live `--check` still covers them). Both are counted as skipped.

EXAMPLE_SET_DIR = os.path.join("lib", "Settings", "example-sets")

_PLACEHOLDER = re.compile(r"\{\{([^{}]+)\}\}")
_WHOLE_PLACEHOLDER = re.compile(r"^\{\{([^{}]+)\}\}$")

# Every kind `ExampleSetValues` resolves. Anything else is a gap at install.
_PLACEHOLDER_KINDS = {
    "cast", "view", "task", "flow", "accessLink", "account",
    "lookup", "organisation", "instance", "register", "schema",
    "object", "file", "date", "datetime",
}

STAND_IN_UUID = "00000000-0000-4000-8000-000000000000"
STAND_IN_DATE = "2026-01-01"
STAND_IN_DATETIME = "2026-01-01T09:00:00+00:00"
STAND_IN_URL = "https://example.invalid"

# Cast fields whose shape a schema pattern checks, as text a pattern accepts.
# The cast lives in OpenRegister's tree, so the real value is not here.
_CAST_STAND_INS = {
    "bsn": "999990019",
    "kvk": "12345678",
    "vestigingsnummer": "000012345678",
    "postcode": "1234AB",
    "email": "stand-in@example.invalid",
    "birthDate": STAND_IN_DATE,
    "registeredOn": STAND_IN_DATE,
    "incorporatedOn": STAND_IN_DATE,
}


def _example_set_files(app_dir: str) -> list[str]:
    """Every example-set JSON file the app ships, relative to `app_dir`."""
    base = os.path.join(app_dir, EXAMPLE_SET_DIR)
    found = glob.glob(os.path.join(base, "*.json")) + glob.glob(os.path.join(base, "*.d", "*.json"))
    return sorted(os.path.relpath(path, app_dir) for path in found)


def _set_name(rel: str) -> str:
    """The set a file belongs to: `zuiddrecht.json` and `zuiddrecht.d/x.json` are both `zuiddrecht`."""
    parent = os.path.basename(os.path.dirname(rel))
    if parent.endswith(".d"):
        return parent[:-2]
    return os.path.splitext(os.path.basename(rel))[0]


def _load_json(path: str) -> Any:
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def _stand_in_for(inner: str, spec: Any, declared: dict[str, dict]) -> tuple[bool, Any]:
    """The stand-in for one placeholder, and whether its kind is one the loader knows.

    `spec` is the schema of the property the placeholder fills, or None.
    `declared` is the fragment's own objects by key, for `{{object:key.field}}`.
    """
    kind, _, rest = inner.partition(":")
    rest = rest.strip()
    if kind not in _PLACEHOLDER_KINDS:
        return False, None

    tail = rest.rsplit(".", 1)[-1] if "." in rest else ""
    if kind == "date":
        return True, STAND_IN_DATE
    if kind == "datetime":
        return True, STAND_IN_DATETIME
    if kind == "instance":
        return True, STAND_IN_URL
    if kind == "file":
        return True, 1
    if kind in ("lookup", "organisation"):
        return True, STAND_IN_UUID
    if kind == "object":
        key, _, path = rest.partition(".")
        # The loader fills `object:` only from an object of the same set's
        # fragment; any other key is a gap that refuses the set.
        if key not in declared or not path:
            return False, None
        if path in ("id", "uuid"):
            return True, STAND_IN_UUID
        value: Any = (declared.get(key) or {}).get("data")
        for part in path.split(".") if path else []:
            value = value.get(part) if isinstance(value, dict) else None
        if value is not None and not (isinstance(value, str) and "{{" in value):
            return True, value
    elif tail in ("id", "uuid") and kind in ("view", "task", "flow", "accessLink"):
        return True, STAND_IN_UUID
    elif tail == "url":
        return True, STAND_IN_URL
    elif kind == "cast" and tail in _CAST_STAND_INS and not isinstance(spec, dict):
        return True, _CAST_STAND_INS[tail]

    # A value only the live install knows (a cast field, a register id, a
    # field the register writes): derived from the property it fills.
    if isinstance(spec, dict):
        return True, _value(tail or kind, spec, 0)
    return True, "stand-in"


def _fill_stand_ins(value: Any, spec: Any, declared: dict[str, dict], unknown: list[str]) -> Any:
    """`value` with every placeholder replaced by a stand-in; unknown kinds are collected."""
    if isinstance(value, dict):
        props = spec.get("properties") if isinstance(spec, dict) else None
        props = props if isinstance(props, dict) else {}
        return {k: _fill_stand_ins(v, props.get(k), declared, unknown) for k, v in value.items()}
    if isinstance(value, list):
        items = spec.get("items") if isinstance(spec, dict) else None
        return [_fill_stand_ins(v, items, declared, unknown) for v in value]
    if not isinstance(value, str) or "{{" not in value:
        return value

    whole = _WHOLE_PLACEHOLDER.match(value)
    if whole:
        known, stand_in = _stand_in_for(whole.group(1).strip(), spec, declared)
        if not known:
            unknown.append(value)
            return value
        return stand_in

    def _as_text(match: re.Match) -> str:
        known, stand_in = _stand_in_for(match.group(1).strip(), None, declared)
        if not known:
            unknown.append(match.group(0))
            return match.group(0)
        if stand_in is True or stand_in is False:
            return "true" if stand_in else "false"
        return str(stand_in) if not isinstance(stand_in, (dict, list)) else "stand-in"

    return _PLACEHOLDER.sub(_as_text, value)


def _schema_by_slug(definitions: dict[str, dict], slug: str) -> dict | None:
    """The definition an object's `schema` names, by definition key or by `slug`."""
    if isinstance(definitions.get(slug), dict):
        return definitions[slug]
    for definition in definitions.values():
        if isinstance(definition, dict) and definition.get("slug") == slug:
            return definition
    return None


def _unique_lists(node: Any) -> Any:
    """`required` and `enum` without repeats: merged overlays concatenate them, and jsonschema rejects a repeat."""
    if isinstance(node, dict):
        out = {k: _unique_lists(v) for k, v in node.items()}
        for key in ("required", "enum"):
            if isinstance(out.get(key), list):
                seen: list = []
                for item in out[key]:
                    if item not in seen:
                        seen.append(item)
                out[key] = seen
        return out
    if isinstance(node, list):
        return [_unique_lists(item) for item in node]
    return node


def _as_openregister_judges(body: dict, schema: dict) -> tuple[dict, dict]:
    """The object and schema as OpenRegister's `ValidateObject` prepares them.

    The live `--check` runs that validator, so the static check reads the
    same rules or it reports objects the loader accepts:

    - a computed property (`computed` or `calculation`) is dropped from the
      object and from `required`;
    - an optional property accepts null, unless it is an enum without null;
    - an optional property holding `''`, `[]` (when its items are not
      constrained) or null on an enum is not validated;
    - a `translatable` property accepts a map of values by language.
    """
    schema = _unique_lists(schema)
    props = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
    computed = {
        name for name, spec in props.items()
        if isinstance(spec, dict) and (spec.get("computed") is not None or spec.get("calculation") is not None)
    }
    required = [r for r in schema.get("required") or [] if isinstance(r, str) and r not in computed] \
        if isinstance(schema.get("required"), list) else []

    new_props: dict[str, Any] = {}
    for name, spec in props.items():
        if not isinstance(spec, dict):
            new_props[name] = spec
            continue
        spec = dict(spec)
        enum = spec.get("enum")
        if name not in required and not (isinstance(enum, list) and enum and None not in enum):
            kind = spec.get("type")
            if isinstance(kind, str) and kind in _JSON_SCHEMA_TYPES:
                spec["type"] = [kind, "null"]
            elif isinstance(kind, list) and "null" not in kind:
                spec["type"] = [*kind, "null"]
        if spec.get("translatable") is True:
            scalar = {k: v for k, v in spec.items() if k != "translatable"}
            spec = {"anyOf": [scalar, {"type": "object", "additionalProperties": scalar}]}
        new_props[name] = spec

    kept: dict[str, Any] = {}
    for name, value in body.items():
        if name in computed:
            continue
        if name not in required:
            spec = props.get(name) if isinstance(props.get(name), dict) else {}
            if value == "" or value is None and isinstance(spec.get("enum"), list) and None not in spec["enum"]:
                continue
            if value == [] and not (
                (spec.get("minItems") or 0) > 0 or "maxItems" in spec or spec.get("uniqueItems") is True
            ):
                continue
        kept[name] = value

    prepared = {**schema, "properties": new_props}
    if required:
        prepared["required"] = required
    else:
        prepared.pop("required", None)
    return kept, prepared


def _deep_merge(base: Any, overlay: Any) -> Any:
    """OpenRegister's `RegisterDocumentLoader::deepMergeConfig`: maps merge by key, lists concatenate, scalars overlay."""
    if not isinstance(base, (dict, list)) or not isinstance(overlay, (dict, list)):
        return overlay
    if isinstance(base, list) and isinstance(overlay, list):
        return base + overlay
    if isinstance(base, dict) and isinstance(overlay, dict):
        merged = dict(base)
        for key, value in overlay.items():
            merged[key] = _deep_merge(merged[key], value) if key in merged else value
        return merged
    return overlay


def _example_set_schemas(app_dir: str, app_id: str) -> tuple[set[str], dict[str, dict]]:
    """The registers this app owns and the schema definitions to judge its example sets by.

    The app's real descriptors win. A mock descriptor only adds what they lack:
    openregister's `brp` and `kvk` registers exist only as mocks, while an app's
    generated mock may carry a stale copy of a schema its real descriptor has
    since changed.
    """
    registers, _owns, _first_wins = _register_schema_map(app_dir, app_id)
    mock_registers, _mock_owns, mock_definitions = _register_schema_map(app_dir, app_id, include_mock=True)

    # 🔴 MERGED THE WAY OPENREGISTER LOADS THEM, not first-wins. A
    # `register.d/` overlay widens a property: pipelinq's
    # `94-relationship-from-lead.json` adds `lead` to `relationship.fromType`,
    # and OpenRegister's `deepMergeConfig` concatenates the two enums. Keeping
    # the first file's property would call every `lead` row invalid.
    files = sorted(
        _component_files(app_dir),
        key=lambda item: ("register.d" in item[0].split(os.sep), item[0]),
    )
    definitions: dict[str, dict] = {}
    for _path, data in files:
        for name, spec in _as_dict(data["components"].get("schemas")).items():
            if isinstance(spec, dict):
                definitions[name] = _deep_merge(definitions.get(name, {}), spec)
    for name, definition in mock_definitions.items():
        definitions.setdefault(name, definition)
    owned: set[str] = set()
    for slug, reg in {**mock_registers, **registers}.items():
        owned.add(slug)
        if isinstance(reg.get("slug"), str):
            owned.add(reg["slug"])
    return owned, definitions


def check_example_sets(app_dir: str, app_id: str, only: set[str] | None = None) -> tuple[int, int]:
    """Validate the objects of the app's example sets against its schemas.

    `only` limits the judgement to the example-set files the caller named.
    Returns (objects checked, failures); prints a FAIL line per failure.
    """
    files = _example_set_files(app_dir)
    in_scope = [rel for rel in files if only is None or rel in only]
    if not in_scope:
        return 0, 0

    own_registers, definitions = _example_set_schemas(app_dir, app_id)

    # The objects of each set's whole fragment, by key: a `.d` file quotes
    # objects its main file declares, and the other way round.
    fragment_objects: dict[str, dict[str, dict]] = {}
    for rel in files:
        data = _load_json(os.path.join(app_dir, rel))
        objects = data.get("objects") if isinstance(data, dict) else None
        for obj in objects if isinstance(objects, list) else []:
            if isinstance(obj, dict) and isinstance(obj.get("key"), str):
                fragment_objects.setdefault(_set_name(rel), {})[obj["key"]] = obj

    checked = failures = skipped = 0
    for rel in in_scope:
        data = _load_json(os.path.join(app_dir, rel))
        if not isinstance(data, dict):
            failures += 1
            print(f"FAIL {app_id}: example set {rel} is not a readable JSON object")
            continue
        declared = fragment_objects.get(_set_name(rel), {})
        objects = data.get("objects")
        for obj in objects if isinstance(objects, list) else []:
            if not isinstance(obj, dict):
                continue
            key = obj.get("key", "<no key>")
            register = str(obj.get("register", ""))
            schema_slug = str(obj.get("schema", ""))
            if register not in own_registers:
                skipped += 1
                continue

            checked += 1
            schema = _schema_by_slug(definitions, schema_slug)
            if schema is None:
                failures += 1
                print(
                    f"FAIL {app_id}: example set {rel} object '{key}' names schema "
                    f"'{schema_slug}' in register '{register}', and this app defines no such "
                    f"schema (ADR-138 Decision 8). The loader refuses the set at install."
                )
                continue

            body = obj.get("data")
            if not isinstance(body, dict):
                failures += 1
                print(f"FAIL {app_id}: example set {rel} object '{key}' has no `data` object")
                continue

            verbatim = {f for f in obj.get("verbatimFields") or [] if isinstance(f, str)}
            unknown: list[str] = []
            filled = {
                field: value if field in verbatim
                else _fill_stand_ins(value, (schema.get("properties") or {}).get(field), declared, unknown)
                for field, value in body.items()
            }
            if unknown:
                failures += 1
                print(
                    f"FAIL {app_id}: example set {rel} object '{key}' uses placeholder(s) the "
                    f"loader cannot fill: {', '.join(sorted(set(unknown)))} (ADR-138 Decision 8). "
                    f"An `object:` placeholder names `<key>.<field>` of an object in this set's "
                    f"own fragment; a field that keeps its own placeholders belongs in `verbatimFields`."
                )
                continue

            for field in obj.get("jsonFields") or []:
                if isinstance(field, str) and isinstance(filled.get(field), (dict, list)):
                    filled[field] = json.dumps(filled[field])

            error = _validate(*_as_openregister_judges(filled, schema))
            if error is not None:
                failures += 1
                print(
                    f"FAIL {app_id}: example set {rel} object '{key}' "
                    f"({register}/{schema_slug}) does not satisfy its schema — {error} "
                    f"(ADR-138 Decision 8)"
                )

    if skipped:
        print(
            f"SKIP {app_id}: {skipped} example-set object(s) in a register another app owns; "
            f"that app's schemas are not in this tree, so the live `--check` judges them."
        )
    return checked, failures


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app_dir")
    parser.add_argument("--objects", type=int, default=3)
    parser.add_argument("--out")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--keep", action="store_true")
    parser.add_argument(
        "--only-changed",
        action="store_true",
        help="read changed files on stdin and judge only the descriptors among them",
    )
    args = parser.parse_args(argv[1:])

    app_dir = args.app_dir.rstrip("/") or "."
    app_id = _app_id(app_dir)

    if args.check:
        only = None
        if args.only_changed:
            changed = {
                line.strip() for line in sys.stdin.read().splitlines() if line.strip()
            }
            only = {c for c in changed if c.endswith(".json") and c.startswith("lib/")}
            if not only:
                # 🔴 A COUNT, PRINTED EVEN WHEN ZERO — the caller distinguishes
                # "ran and found nothing in scope" from "never ran" by this line.
                print("checked 0 schema(s)")
                return 4
        return check(app_dir, app_id, args.objects, only)

    out = args.out or os.path.join(app_dir, "lib", "Settings", f"{app_id}_mock_register.json")
    existing = None
    if args.keep and os.path.isfile(out):
        try:
            with open(out, encoding="utf-8") as handle:
                existing = json.load(handle)
        except (OSError, ValueError):
            existing = None

    built = build(app_dir, app_id, args.objects, existing)
    objects = len(built["components"]["objects"])
    # Counted from the OBJECTS, not from a schemas block — the descriptor no
    # longer carries one (it duplicated the app's own definitions and broke
    # their uniqueness tests). The objects are what was actually generated, so
    # they are the honest thing to count.
    schemas = len({o["@self"]["schema"] for o in built["components"]["objects"]})
    if schemas == 0:
        # 🔴 SAY WHICH ONE IS MISSING. "declares no schemas" was printed for
        # three DIFFERENT causes, and the docstring of _component_files records
        # what that cost: hrmq, doriath and hermiq were written off as having no
        # schemas on the strength of this sentence. Widening the file discovery
        # fixed the case where definitions live apart from the register; it did
        # not fix the sentence, which still reports a missing REGISTER as a
        # missing schema.
        #
        # Measured on hermiq 2026-08-28: 30 schema definitions in
        # lib/Settings/hermiq_register.json, and no `components.registers`
        # anywhere in lib/. Nothing can be generated — an object needs a
        # register to live in — but "declares no schemas" sends the reader to
        # look for schemas that are already there.
        defined = set()
        for _path, data in _component_files(app_dir):
            block = data.get("components", {}).get("schemas")
            if isinstance(block, dict):
                defined.update(block)
        registers = _descriptors(app_dir)
        if defined and not registers:
            print(
                f"{app_id}: defines {len(defined)} schema(s) but declares no register "
                f"(no `components.registers` under lib/), so there is nothing to attach "
                f"objects to. Declare the register that owns them, then re-run."
            )
        elif defined and registers:
            print(
                f"{app_id}: declares {len(registers)} register(s) and defines "
                f"{len(defined)} schema(s), but none resolved into objects — the "
                f"register's schema list and the definitions do not line up."
            )
        else:
            print(f"{app_id}: declares no schemas — nothing to generate.")
        return 0

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(built, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    print(f"{app_id}: wrote {objects} demo object(s) across {schemas} schema(s) -> {out}")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
