#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-7 no-admin-idor — brace-aware PHP controller method scanner.

Every ``public function`` in a controller file that is annotated with
``#[NoAdminRequired]`` / ``@NoAdminRequired`` must contain an
authorisation guard in its body, or qualify for one of the documented
exemptions below.

Recognised guard patterns (body must contain at least one):
  - ``OCSForbiddenException`` thrown
  - ``isAdmin(`` check
  - ``->authorize*(`` / ``->require*(`` / ``->ensure*(`` service call
  - ``#[PublicPage]`` / ``@PublicPage`` — but only when no caller-supplied
    identifier reaches a lookup the caller can steer.  "May be called
    without a session" is not "every object it can reach is public"; see
    the Pattern 8 commentary.
  - ``Http::STATUS_UNAUTHORIZED`` or ``Http::STATUS_FORBIDDEN``
  - ``TemplateResponse`` return — SPA renderers; NC middleware already
    guarantees an authenticated session so there is no object access to gate

WHAT IS *NOT* A GUARD, AND IS THE MOST IMPORTANT LINE IN THIS FILE
(``ConductionNL/.github#365``): an AUTHENTICATION check.

    $user = $this->userSession->getUser();
    if ($user === null) { return new JSONResponse([], Http::STATUS_UNAUTHORIZED); }

answers "is anyone logged in?". This gate exists to answer "may THIS caller
touch THIS object?". Under ``#[NoAdminRequired]`` the framework has already
settled the first question before the method runs, so the clause cannot even
fail — and it was clearing the gate. Measured: gate-7 reported **0 in all
eighteen fleet apps** while **453 of 791** controller files carried that
preamble. An ``if`` whose condition tests only whether a caller identity is
ABSENT, and whose consequent refuses, is therefore blanked out of the text
every guard pattern here reads — WHATEVER STATUS IT ANSWERS WITH, because
authentication-ness is a property of the condition, not of the status code.
See the ``#365`` commentary further down for the three controls that keep that
blanking from eating a real guard.

Two additional *delegated*-guard patterns are recognised so the gate stops
emitting whole-repo false positives on codebases that centralise their
authorisation one call-hop away from the routed method:

  Pattern 1 — private guard-helper delegation (app-agnostic).
    A routed method that invokes a same-class helper which itself performs
    the authorisation (throws / returns a 401/403/404 Response / checks
    ``isAdmin`` / ``getUser() === null`` / is a ``is*Admin`` / ``can*Access`` /
    ``assert*`` / ``guard*`` / ``require*`` / ``ensure*`` / ``authorize*``
    predicate) is considered guarded.  A light two-pass first collects the
    class's guard-bearing helpers, then clears any public method that calls
    one of them *before its first data mutation*.  Conservative: the helper
    must actually exist in the class and be invoked — a bare method name is
    never assumed to guard.

  Pattern 2 — OpenRegister data-layer RBAC delegation (ADR-022).
    Inside the OpenRegister app itself (``namespace OCA\\OpenRegister``), a
    ``@NoAdminRequired`` method whose data access goes through
    ``ObjectService`` / ``$this->objectService->`` / a ``*Mapper`` is treated
    as having per-object authorisation delegated to OR's register RBAC +
    multitenancy layer, which is enforced on every fetch/save.  This pattern
    is deliberately scoped to the ``OCA\\OpenRegister`` namespace: consumer
    apps (decidesk, pipelinq, …) that merely *call* ObjectService still need
    an explicit controller-level guard for their OWN data layer.  See
    "Pattern 2 boundary" below, and Pattern 2b for OR delegation from a leaf.

  Pattern 2b — OpenRegister RBAC delegation from a LEAF app (ADR-022).
    A consumer app that reaches its objects through OpenRegister's
    ``ObjectService`` facade has delegated per-object authorisation to OR's
    register RBAC, and is guarded.  ADR-022 requires apps to consume OR's
    abstractions *including RBAC on data*; before this pattern the gate failed
    them for doing exactly that (measured 2026-08-14: openbuild 6, pipelinq
    50).  Narrower than Pattern 2 on three axes, so a leaf app's own storage
    is still held to an explicit guard:

      * the OR **facade only** — a leaf app's ``*Mapper`` is its own storage
        and delegates no authorisation, so it clears nothing;
      * the file must **import** ``OCA\\OpenRegister\\…\\ObjectService`` — a
        local class of that name clears nothing;
      * an explicit ``_rbac: false`` **withdraws** the clear, because that is
        the app declaring in code that OR is not authorising this fetch.

  Pattern 4 — delegated guard reached through a chain and/or a collaborator.
    Patterns 1–3 all require the guard to be *one* call-hop away and on
    ``$this``.  Real controllers routinely centralise authorisation in an
    injected responder/guard collaborator, and route several thin public
    actions through private helpers before reaching it.  Measured on decidesk
    2026-08-04, that shape produced 11 findings and **every one was guarded**:
    8 reached ``$this->responder->staffAction()`` → ``requireStaff()`` (which
    checks ``currentUid() !== null`` AND ``isStaff()``), 3 reached
    ``citizenAction()`` (401 for an anonymous caller), and ``validateProposal``
    took three hops (``validateProposal`` → ``approveProposal`` /
    ``rejectProposal`` → ``applyProposalDecision`` → ``staffAction``).

    Pattern 4 therefore does two things, both evidence-based:

      a. *Cross-class resolution.* The controller's typed constructor-promoted
         properties and property declarations give ``$prop -> ClassName``.  The
         class is resolved to a real file under the app's ``lib/`` tree (PSR-4
         basename, confirmed by an actual ``class <Name>`` declaration) and
         **that file is parsed**.  A call ``$this->prop->method(`` clears the
         routed method only when ``method`` is demonstrably guard-bearing in
         the collaborator's own source.  Nothing is assumed from the name of
         the property or of the class — an unresolvable class clears nothing.

      b. *Transitive closure.* A same-class method that reaches a guard (by
         (a) or by a strict in-body signal) before its first data mutation is
         itself guard-bearing, and the closure is iterated to a fixpoint, so an
         arbitrarily long intra-class delegation chain is followed.

    Propagation deliberately uses a **stricter** signal than the one-hop
    Pattern 1 (``_STRICT_GUARD_BODY_RE``): a bare ``throw`` or a 404 does not
    seed a chain, because a method that throws ``NotFoundException`` is not an
    authorisation guard and chaining would let that leak arbitrarily far.  Only
    an explicit deny (401/403, ``OCSForbiddenException``, ``isAdmin``, an
    ``authorize*``/``require*``/``ensure*``/``assert*``/``guard*`` call, or an
    anonymous-session rejection) starts or continues a chain.  Every hop must
    also occur before the caller's first data mutation, so a guard that runs
    only after the write still fails the gate.

  Pattern 6 — session-identity hand-off (``.github#365``).
    Every call that receives a caller-supplied value ALSO receives a
    session-derived identity, so the object reference is resolved under a
    scope the caller cannot forge (``findOwned(entryId: $id, userId: $uid)``).

  Pattern 7 — in-body ownership comparison (``.github#365``).
    A refusing ``if`` that compares a session-derived identity against object
    data is an authorisation guard whatever status it answers with — including
    the 404 chosen deliberately so a 403 cannot become an existence oracle.

Exemptions (method skipped entirely):
  1. ``__construct`` — not a routed action, the 20-line look-back window can
     accidentally catch it when a constructor follows an annotated method.
  2. Methods whose name starts with ``preflightedCors`` (case-insensitive
     prefix ``preflightedcors``) — Nextcloud OCS/CORS preflight handlers.
     OPTIONS pre-flight requests are sent by browsers *without credentials*
     before the real credentialed request; an auth guard would break CORS.
     The fleet convention names these ``preflightedCors`` (exact match used
     in opencatalogi, openconnector, etc.) or ``preflightedCorsItem`` /
     ``preflightedCorsNested`` (variant suffixes). Any method whose
     lower-cased name begins with ``preflightedcors`` is considered a CORS
     preflight handler and is never an IDOR vector.
  3. Methods whose body *only* sets ``Access-Control-*`` headers
     (or calls ``applyCorsHeaders``) without any object/data access —
     catches oddly-named CORS-only handlers. Real endpoints that also
     emit CORS headers while fetching objects are **not** exempted.
  4. Methods whose docblock carries ``@no-admin-idor-exempt <reason>`` —
     deliberately app-wide endpoints (read-only proxies, availability
     probes) that take no caller-supplied object id. The reason text is
     REQUIRED; a bare tag does not exempt. Mirrors the reason-bearing
     exclude conventions of gate-16 (``@spec exclude``) and gate-19
     (``@e2e exclude``); reviewers verify the stated reason.

Prints one ``<file>:<line> method=<name> rule=no-auth-guard-in-body`` line
per violation — the same format the bash gate consumes — and exits 0 always
(the caller counts lines).

Usage::

    python3 scripts/lib/check_no_admin_idor.py lib/Controller/FooController.php …

"""
from __future__ import annotations

import json
import os
import re
import sys

# ---------------------------------------------------------------------------
# PHP source text helpers (shared pattern with check_semantic_auth.py)
# ---------------------------------------------------------------------------

_METHOD_RE = re.compile(
    r"\bpublic\s+function\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*\(",
)

# Every function declaration (any visibility) — used by the Pattern-1 pass to
# collect same-class helper methods that may carry an authorisation guard.
_ANY_FUNC_RE = re.compile(
    r"\bfunction\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*\(",
)


def _strip_strings_and_comments(src: str, *, keep_strings: bool = False) -> str:
    """Replace string literals and comments with same-length whitespace.

    Preserves byte offsets so brace positions in the cleaned string match
    those in the original source.

    With *keep_strings*, string literals and heredocs survive and ONLY the
    comments go. That is the text guard detection runs against — see
    ``_guard_source``. The two callers want opposite things and both are
    right: brace/paren structure must not be confused by a `{` inside a
    string, while guard EVIDENCE is sometimes an argument that is a string.
    """
    out: list[str] = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        # `#` comment — but `#[` opens a PHP 8 ATTRIBUTE, and `#[NoAdminRequired]`
        # is the single token this entire gate is triggered by. Blanking it
        # would not widen the gate, it would switch it off.
        if c == "#" and not (i + 1 < n and src[i + 1] == "["):
            j = src.find("\n", i)
            if j == -1:
                j = n
            out.append(" " * (j - i))
            i = j
            continue
        # Single-line comment // …
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            if j == -1:
                j = n
            out.append(" " * (j - i))
            i = j
            continue
        # Block comment / docblock /* … */
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            if j == -1:
                j = n
            else:
                j += 2
            out.append(" " * (j - i))
            i = j
            continue
        # Heredoc / nowdoc
        if c == "<" and src[i:i + 3] == "<<<":
            m = re.match(r"<<<['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?\s*\n", src[i:])
            if m:
                label = m.group(1)
                end_pat = re.compile(rf"^\s*{re.escape(label)}\s*;?\s*$", re.MULTILINE)
                tail = src[i + m.end():]
                em = end_pat.search(tail)
                stop = i + m.end() + (em.end() if em else len(tail))
                out.append(src[i:stop] if keep_strings else " " * (stop - i))
                i = stop
                continue
        # Single / double quoted string
        if c in ("'", '"'):
            quote = c
            j = i + 1
            while j < n:
                if src[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if src[j] == quote:
                    j += 1
                    break
                j += 1
            out.append(src[i:j] if keep_strings else " " * (j - i))
            i = j
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _body_span(cleaned: str, start: int):
    """Return ``(body_start, body_end)`` for the function whose declaration
    begins at *start* in *cleaned*, or ``None`` for a bodyless declaration
    (abstract/interface method ending in ``;``).

    Offsets are valid in the original source too — ``cleaned`` preserves byte
    offsets — so callers may slice the raw ``src`` with them.
    """
    n = len(cleaned)
    paren_depth = 0
    j = start
    while j < n:
        c = cleaned[j]
        if c == "(":
            paren_depth += 1
        elif c == ")":
            paren_depth -= 1
        elif c == "{" and paren_depth == 0:
            break
        elif c == ";" and paren_depth == 0:
            return None
        j += 1
    if j >= n or cleaned[j] != "{":
        return None
    body_start = j
    depth = 0
    k = j
    while k < n:
        ck = cleaned[k]
        if ck == "{":
            depth += 1
        elif ck == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    if depth != 0:
        return None
    return body_start, k + 1


def _all_method_spans(cleaned: str):
    """Yield ``(name, body_start, body_end)`` for *every* function in *cleaned*.

    Unlike :func:`_find_method_bodies` this includes private/protected helpers
    — the Pattern-1 pass needs them to find guard-bearing helper methods.
    """
    for m in _ANY_FUNC_RE.finditer(cleaned):
        span = _body_span(cleaned, m.start())
        if span is not None:
            yield m.group("name"), span[0], span[1]


def _find_method_bodies(src: str):
    """Yield ``(name, head_start, sig_start, body_start, body_end, line_no)``
    for every ``public function`` in *src*.

    *head_start* points to the character immediately after the previous
    method's closing brace (or 0 for the first method).  This slice is the
    docblock / attribute region from which annotations are read.

    *sig_start* points to the ``public function`` keyword so that the function
    signature (including the return-type hint, e.g. ``: TemplateResponse``) can
    be included in guard checks.  This mirrors the bash gate's behaviour of
    starting ``_body`` at the function declaration line.
    """
    cleaned = _strip_strings_and_comments(src)
    method_starts: list[tuple[int, str, int]] = []
    for m in _METHOD_RE.finditer(cleaned):
        method_starts.append(
            (m.start(), m.group("name"), src.count("\n", 0, m.start()) + 1)
        )

    for idx, (start, name, line_no) in enumerate(method_starts):
        # Advance past the parameter list to find the opening `{`.
        paren_depth = 0
        j = start
        while j < len(cleaned):
            c = cleaned[j]
            if c == "(":
                paren_depth += 1
            elif c == ")":
                paren_depth -= 1
            elif c == "{" and paren_depth == 0:
                break
            j += 1
        if j >= len(cleaned) or cleaned[j] != "{":
            continue
        body_start = j
        depth = 0
        k = j
        while k < len(cleaned):
            ck = cleaned[k]
            if ck == "{":
                depth += 1
            elif ck == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        if depth != 0:
            continue
        body_end = k + 1

        # Head = text after the previous method's `}` up to this method's `{`.
        head_start = 0
        if idx > 0:
            pj = method_starts[idx - 1][0]
            paren_d = 0
            while pj < len(cleaned):
                cj = cleaned[pj]
                if cj == "(":
                    paren_d += 1
                elif cj == ")":
                    paren_d -= 1
                elif cj == "{" and paren_d == 0:
                    break
                pj += 1
            pdepth = 0
            pk = pj
            while pk < len(cleaned):
                ck = cleaned[pk]
                if ck == "{":
                    pdepth += 1
                elif ck == "}":
                    pdepth -= 1
                    if pdepth == 0:
                        break
                pk += 1
            head_start = pk + 1

        yield (name, head_start, start, body_start, body_end, line_no)


# ---------------------------------------------------------------------------
# Annotation and guard patterns
# ---------------------------------------------------------------------------

# Look-back annotation patterns: anchored so prose inside a docblock
# like "(no @NoAdminRequired)" does not fire.
#
# ⚠️ THE ATTRIBUTE MAY BE WRITTEN FULLY QUALIFIED (2026-08-08). `#[NoAdminRequired`
# only matches the imported short form. PHP equally permits
#
#     #[\OCP\AppFramework\Http\Attribute\NoAdminRequired]
#
# and with that spelling the method fell out of scope entirely — an unguarded
# endpoint reported PASS. Measured by planting a textbook IDOR (caller-supplied
# `$id`, no ownership check) with the FQ attribute: gate-7 reported PASS; the
# byte-identical body under `#[NoAdminRequired]` reported FAIL. No fleet file
# uses the FQ form today, so this closes a hole before it is stepped in rather
# than after — a false NEGATIVE on a security gate leaves no log to notice.
_FQ = r"(?:\\?(?:OCP\\+AppFramework\\+Http\\+Attribute\\+))?"
_NO_ADMIN_RE = re.compile(
    r"^\s*\*\s*@NoAdminRequired\b|^\s*#\[\s*" + _FQ + r"NoAdminRequired\b",
    re.MULTILINE,
)
_PUBLIC_PAGE_ANNOTATION_RE = re.compile(
    r"^\s*\*\s*@PublicPage\b|^\s*#\[\s*" + _FQ + r"PublicPage\b",
    re.MULTILINE,
)
# Reason-bearing explicit exemption: `@no-admin-idor-exempt <reason>` in the
# method docblock. The reason text is mandatory — a bare tag stays flagged.
_IDOR_EXEMPT_RE = re.compile(
    r"^\s*\*\s*@no-admin-idor-exempt[ \t]+\S",
    re.MULTILINE,
)

# Guard patterns that satisfy gate-7 when found in the method body.
#
# The numeric ``401`` / ``403`` alternatives are a *parity* fix: many
# controllers return ``new JSONResponse(..., statusCode: 403)`` /
# ``new JSONResponse($e, 403)`` rather than the ``Http::STATUS_FORBIDDEN``
# constant.  The gate already accepts the constant form as a guard, so the
# numeric literal — matched only in response-construction position
# (``statusCode: 40x`` or ``, 40x)``) to avoid catching unrelated magic
# numbers — is recognised identically.  This does not widen what counts as a
# guard shape, only the spelling of an already-accepted one.
#
# The ``::forbidden(`` / ``->unauthorized(`` alternatives are the same kind of
# *spelling* parity fix as the numeric ones: many controllers centralise their
# deny-responses in a small helper (``ResponseHelper::forbidden(...)``,
# ``$this->responses->unauthorized()``) instead of constructing a JSONResponse
# with ``Http::STATUS_FORBIDDEN`` inline.  A method literally named
# ``forbidden`` / ``unauthorized`` / ``accessDenied`` called in response
# position *is* the deny path — recognising it does not widen what counts as a
# guard shape, only how that already-accepted shape may be written.
#
# `->canAccess(` IS DELIBERATELY *NOT* AN ALTERNATIVE HERE — see
# `_GUARD_VERB_CALL_RE` below for where that vocabulary lives and why.
_GUARD_BODY_RE = re.compile(
    r"OCSForbiddenException"
    r"|isAdmin\s*\("
    # `.github#365` follow-up: an authentication helper is NOT a guard even
    # when it is DELEGATED. `#365` blanked the inline `getUser() === null`
    # shape, but `$this->requireUserOr401()` still matched this alternative
    # on its NAME alone and cleared the method. MEASURED on decidesk
    # `ConflictOfInterestController` (2026-08-20): three `#[NoAdminRequired]`
    # methods took a caller-supplied id straight into a service with zero
    # caller scoping, and gate-7 reported PASS. A one-line probe carrying
    # ONLY `$this->requireUserOr401(...)` silenced a textbook IDOR.
    # The lookahead excludes verb+authentication-noun names (requireUser,
    # requireUserOr401, ensureSession, authorizeAuthenticated, ...) while
    # KEEPING every authorisation spelling: requireOwner, requireAdmin,
    # requireUserIsOwner, ensureAccess, authorizePermission — anything with
    # a real auth token after the noun still matches.
    r"|->\s*(?:authorize|require|ensure)(?!(?:LoggedIn|Login|UserSession|User|Session|Authenticated|Authentication|Auth)(?:Or\d{3})?\s*\()[A-Z][A-Za-z0-9_]*\s*\("
    r"|Http::STATUS_(?:UNAUTHORIZED|FORBIDDEN)"
    r"|(?:statusCode:\s*|,\s*)(?:401|403)\b"
    r"|(?:::|->)\s*(?:forbidden|unauthorized|accessDenied)\s*\("
    r"|TemplateResponse",
)

# A 403 that no caller identity was ever consulted for is not an authorisation
# decision.
#
# `_GUARD_BODY_RE` above clears a method when a 401/403 appears ANYWHERE in the
# body, whatever decided it. MEASURED on decidesk `IntegrationController`
# (2026-08-20): `subscribe()` takes a caller-supplied Decision UUID and WRITES
# `outcomeCallbackUrl` onto that object with no caller scoping at all, and
# gate-7 reported PASS — solely because an unrelated anti-SSRF branch answers
# `Http::STATUS_FORBIDDEN` for a callback URL outside the ADR-019 registry. Its
# sibling `getOutcome()`, identical in shape but with no SSRF branch, WAS
# reported. That is the whole defect: the same missing guard was visible in one
# method and invisible in the other because of a rejection that has nothing to
# do with who is calling. Reproduced on a minimal probe — adding an
# SSRF-shaped 403 to a bare IDOR silences the gate.
#
# So: when the ONLY guard evidence is a status-code spelling, require the body
# to consult caller identity at all. Every real authorisation guard does — it
# has to, in order to decide. A method that never asks who is calling cannot be
# authorising, whatever it returns.
#
# The named-guard spellings below clear on their own, exactly as before. They
# are NOT a widening: each was already accepted via `_GUARD_BODY_RE`, and this
# list only records which of them count as evidence *without* an accompanying
# identity reference.
_NON_STATUS_GUARD_RE = re.compile(
    r"OCSForbiddenException"
    r"|isAdmin\s*\("
    r"|->\s*(?:authorize|require|ensure)(?!(?:LoggedIn|Login|UserSession|User|Session|Authenticated|Authentication|Auth)(?:Or\d{3})?\s*\()[A-Z][A-Za-z0-9_]*\s*\("
    r"|(?:::|->)\s*(?:forbidden|unauthorized|accessDenied)\s*\("
    # Permission / access predicates — `canRead(`, `mayEdit(`, `hasPermission(`,
    # `hasAccess(`, `isOwner(`, `isParticipant(`, `isAllowed(`. These decide the
    # 403 on the caller's relationship to the object, which is precisely what a
    # status code on its own cannot evidence.
    r"|(?:can|may|has|is)(?:Read|Write|Edit|Delete|View|Manage|Access|Permission|Permissions|Role|Right|Rights|Owner|Member|Participant|Allowed|Authorized|Authorised|Signatory|Oversight)[A-Za-z0-9_]*\s*\("
    # Signature-verified webhooks: the SIGNATURE is the caller identity, and
    # such endpoints legitimately have no user session at all — e.g. procest's
    # `DwangsomPaymentCallbackController::callback()`, pinned by
    # `PublicPageRawBodyTest::test_raw_body_with_an_inline_401_clears`.
    r"|(?:validate|verify|check|is[A-Za-z]*)[A-Za-z0-9_]*Signature[A-Za-z0-9_]*\s*\("
    # DELEGATED authorisation surfaced as an exception. A 403 raised from
    # `catch (NotAuthorizedException $e)` IS an authorisation outcome — the
    # decision simply lives in the collaborator, which is the shape this gate
    # already trusts elsewhere (Pattern 2b). Without this arm the rule produced
    # FOUR fleet-wide findings and ALL FOUR were exactly this: openregister
    # `RevertController::revert` (whose `RevertHandler` calls
    # `permissionHandler->hasPermission()` and throws `NotAuthorizedException`)
    # and openconnector `DatasourceController::resolve` among them. The
    # unrelated-403 shape this rule targets returns its 403 from an `if`, never
    # from a `catch`.
    r"|catch\s*\([^)]*(?:NotAuthorized|Unauthorized|Unauthorised|Forbidden|AccessDenied|Permission)[A-Za-z0-9_]*(?:Exception|Error)?"
    r"|TemplateResponse",
)

# Any consultation of who the caller is. Deliberately GENEROUS — the job is to
# catch the method that never asks at all, not to audit how well it asks. A
# false negative here just preserves today's behaviour; a false positive would
# redden a real guard.
_IDENTITY_CONSULTED_RE = re.compile(
    r"getUID\s*\("
    r"|getUser\s*\("
    r"|[Uu]serSession"
    r"|isAdmin\s*\("
    r"|isInGroup\s*\("
    r"|getGroups\s*\("
    r"|\$\w*(?:[Uu]id|[Uu]ser)\b"
    r"|['\"]owner['\"]"
    r"|->\s*owner\b"
    r"|getOwner\s*\("
    r"|@self\.owner"
    r"|[Cc]urrentUser"
    r"|[Cc]allerUid"
    # Apps name their caller-identity primitive differently, and an app that
    # resolves the caller through its own vocabulary is still consulting
    # identity. MEASURED: portaliq's `ContributionController::schema()` decides
    # its 403 on `$this->subject()` — whether THAT subject's manifest
    # references the requested schema — which is a textbook per-caller guard
    # that an over-narrow identity list would have reddened.
    r"|[Ss]ubject\s*\("
    r"|\$\w*(?:[Ss]ubject|[Cc]aller|[Pp]rincipal|[Aa]ctor|[Tt]enant|[Ii]dentity)\b"
    r"|resolve(?:Caller|Subject|Principal|Actor|Tenant|Identity)[A-Za-z0-9_]*\s*\("
    r"|current(?:Subject|Principal|Actor|Tenant|Identity)[A-Za-z0-9_]*\s*\(",
)


def _guard_body_is_credible(text: str) -> bool:
    """Is this body's guard evidence actually about the caller?

    True when a named guard spelling appears, or when a status-code guard is
    accompanied by any reference to caller identity. False only for the
    status-code-only body that never consults who is calling — the
    `ssrf_rejected -> 403` shape.
    """
    if _NON_STATUS_GUARD_RE.search(text):
        return True

    return bool(_IDENTITY_CONSULTED_RE.search(text))

# The same set WITHOUT the ``TemplateResponse`` alternative, for `@PublicPage`
# methods. See the note at its use in ``scan_file``.
_PUBLIC_TEMPLATE_STRIPPED_RE = re.compile(
    _GUARD_BODY_RE.pattern.replace(r"|TemplateResponse", ""),
)

# Patterns that indicate a CORS-headers-only body (exemption 3).
_CORS_HEADER_RE = re.compile(r"Access-Control-Allow|applyCorsHeaders")
# Patterns that indicate data access (disqualifies exemption 3).
_DATA_ACCESS_RE = re.compile(
    r"findObject|findAll|ObjectService|Mapper"
    r"|->\s*(?:save|delete|update|create|insert)\s*\("
)

# ---------------------------------------------------------------------------
# Pattern 1 — private guard-helper delegation
# ---------------------------------------------------------------------------

# A same-class helper counts as guard-bearing if its NAME reads like an
# authorisation predicate.  An auth token (``Admin``/``Access``/``Permission``/
# ``Permitted``/``Owner``/``Allowed``/``Authorised``) is REQUIRED; it may sit
# anywhere after the ``is``/``has``/``can``/``may`` prefix as a complete
# CamelCase segment, not only at the end.  That admits the very common
# verb-object spelling where the object noun trails the auth token —
# ``canUserAccessAgent()``, ``canUserModifyAgent()``,
# ``hasOwnerPermissionForRun()`` — which are genuine authorisation predicates.
# ``canRender`` / ``hasChanges`` still deliberately do NOT match: they carry no
# auth token at all, in any position.
#
# Evidence for relaxing the position: ConductionNL/hermiq @ development
# (cd23f547), full-scope run 31490144919 / job 93776678440 — gate-7 reported
# FAIL with 3 methods, and all three were false positives caused by this
# anchoring: AgentsController::index (filters every result through
# ``canUserAccessAgent()`` in-body) and AgentVersionController::index / ::diff
# (both delegate to ``loadAccessibleAgent()``, which calls
# ``canUserAccessAgent()`` and returns null, on which the caller returns
# ``Http::STATUS_NOT_FOUND`` — the 404-style tenancy refusal this gate's own
# FAIL message endorses).  Gate-7 was confirmed NOT blind on that repo first:
# a textbook IDOR planted into the tracked AgentVersionController took the
# count 3 → 4.
#
# ``.github#360`` — THE TOKEN MAY ALSO COME FIRST.  ``#353`` relaxed where the
# auth token may sit, but left the segment before it MANDATORY
# (``[A-Z][A-Za-z0-9_]*`` with no ``?``), so the token could never be the first
# segment after the prefix.  ``hasPermission()`` and ``canAccess()`` — about as
# conventional as a per-object guard name gets — were therefore still reported
# as unguarded IDOR, before AND after ``#353``.  Making that segment repeatable
# and optional (``(?:[A-Z][a-z0-9_]*)*?``) admits the token in ANY position,
# first included.  Measured, old regex vs new:
#
#     hasPermission canAccess isOwner isAllowed mayAccess hasAccess   ✗ → ✓
#     canUserAccessAgent hasOwnerPermissionForRun isAdmin
#     canEditPermission canViewOwner hasACLAccess assertOwner         ✓ → ✓
#     canRender hasChanges canUserModifyAgent hasPendingRevision
#     isVisible canDelete hasItems                                    ✗ → ✗
#
# AN AUTH TOKEN IS STILL REQUIRED, and the token SET is unchanged: the newly
# admitted names are exactly ``{is,has,can,may}`` + token + optional object
# noun.  ``canRender``/``hasChanges`` remain non-guards, which is the abuse
# control — widening this to "any is/has/can/may method" would let gate-7 clear
# real IDORs.  ``canUserModifyAgent`` also stays unmatched, correctly: "Modify"
# is not an auth token, and an earlier note listing it beside
# ``canUserAccessAgent`` as fixed by ``#353`` was wrong.
#
# Also corrected for the record: the ``#353`` commit message says ``canAccess``
# matched.  Measured against BOTH the pre- and post-``#353`` regexes, it never
# did.  ``#353`` was still a clean widening — nothing it used to match was lost
# — but its message overstated the scope, and this comment is where that stops
# being repeated.
_GUARD_HELPER_NAME_RE = re.compile(
    r"^(?:is|has|can|may)(?:[A-Z][a-z0-9_]*)*?"
    r"(?:Admin|Access|Permission|Permitted|Owner|Allowed|Authori[sz]ed)"
    r"(?:[A-Z][A-Za-z0-9_]*)?$"
    r"|^(?:assert|guard|deny|verify|authori[sz]e)[A-Za-z0-9_]*$"
    r"|^(?:require|ensure|check)[A-Z][A-Za-z0-9_]*$"
    r"|^isAdmin$"
)

# ---------------------------------------------------------------------------
# THE `canAccess(` CALL-SITE GAP (`ConductionNL/.github` — shillinq
# `security-endpoint-guards`, 2026-08-20 wave-2 triage).
# ---------------------------------------------------------------------------
#
# `_GUARD_HELPER_NAME_RE` above already recognises an `is|has|can|may` +
# auth-token method NAME as guard-bearing, and that alone already clears
# shillinq's canonical guard: `#[NoAdminRequired] index() { … if
# ($this->context->canAccess($administrationId) === false) { throw … } }`
# resolves via Pattern 1 (same-class) or Pattern 4a (the `AdministrationContextService
# $context` typed collaborator, one call-hop out) exactly like `canAccess ✗ → ✓`
# above — CONFIRMED by running this checker against shillinq HEAD's 86 real
# controller files: 0 findings, and by `test_the_auth_token_may_be_the_first_segment`.
#
# Measured on shillinq (`security-endpoint-guards` design.md, Wave 2), though: a
# 105-candidate mechanical sweep using the SAME verb list `_GUARD_BODY_RE` has —
# `authorize*`/`require*`/`ensure*`/`isAdmin(`/`OCSForbiddenException`, with no
# collaborator-name resolution at all — produced **86/105 (82%) false
# positives**, "essentially all" `canAccess(`. That sweep is a cruder tool than
# this checker (no Pattern 1/4a), but it exposes a REAL residual gap in THIS
# checker too: whenever the callee cannot be resolved to a same-class helper or
# a typed collaborator class file (a private helper delegating one hop further
# to an UNRESOLVED sub-call, a same-class helper named e.g. `resolveScope()` —
# a real shillinq/decidesk idiom per the design doc — whose own body reaches
# `canAccess()` under a name that itself carries no auth token), the vocabulary
# below is what `_HELPER_GUARD_BODY_RE` / `_STRICT_GUARD_BODY_RE` use to
# recognise that BODY still performs a real access decision.
#
# THE GENERAL SHAPE, not one app's verb. A fleet grep (hrmq, decidesk, pipelinq,
# procest, openregister `lib/Controller/`) turns up `hasAccess`, `mayAccess`,
# `isAllowed`, `isAuthorized*`, `hasPermission`, `hasAccessToOrganisation` as
# real per-object/per-tenant guard calls across five OTHER apps — every one
# already an `is|has|can|may` + auth-token name, i.e. already inside
# `_GUARD_HELPER_NAME_RE`'s vetted vocabulary. So this reuses that SAME
# vocabulary as a call-site fragment, rather than special-casing `canAccess`.
# (The same grep also found `canManageOrganisationMembers` and `canDelete` —
# openregister and pipelinq respectively — which carry NO token this
# vocabulary recognises; left unmatched deliberately, same as `canRender`/
# `canDelete` below. Flagged as a fleet-wide follow-up, not fixed here: adding
# `Organisation`/`Tenant`/`Member`/`Delete` etc. as tokens needs its own
# false-positive/false-negative measurement, the way `#360` did for this set.)
#
# ⚠️ DELIBERATELY *NOT* ADDED TO `_GUARD_BODY_RE` (the top-level, resolution-
# free match applied directly to the ROUTED method). `_GUARD_BODY_RE` already
# trusts `->authorize*(`/`->require*(`/`->ensure*(` by NAME ALONE with no
# existence check on the callee — an accepted, pre-existing trade-off for that
# verb family (it is why `DBAController::ensureAdministrationAccess()` shipped
# as a documented no-op stub without gate-7 ever flagging it — see
# `shillinq/lib/Controller/DBAController.php`'s own docblock and
# `security-endpoint-guards/design.md`: "Both would mechanically PASS gate-7
# today"). Adding the wider `is|has|can|may` vocabulary to THAT SAME
# no-existence-check regex would have made the same trade-off for MORE verbs —
# and unlike `authorize*`/`require*`/`ensure*`, this vocabulary has its own
# abuse-control test guarding exactly that: `VerbObjectGuardHelperNames.
# test_shape_a_without_the_helper_is_still_reported` asserts a controller
# calling `$this->canUserAccessAgent(...)` with NO such method defined
# anywhere in the class stays FLAGGED. A first draft of this change added
# `_GUARD_VERB_CALL_RE` to `_GUARD_BODY_RE` too and that test went red — the
# call-site match cleared the method by name whether or not
# `canUserAccessAgent` existed, silently deleting Pattern 1's "the helper must
# actually exist in the class and be invoked — a bare method name is never
# assumed to guard" guarantee for this entire verb family. Restricting the
# addition to `_HELPER_GUARD_BODY_RE`/`_STRICT_GUARD_BODY_RE` keeps that
# guarantee: both are only ever consulted for a method whose EXISTENCE (as a
# same-class helper, via `_all_method_spans`, or as a typed collaborator class
# resolved to a real `class Name` declaration under `lib/`) is already
# confirmed before its body is read — this just widens what counts as evidence
# inside a body we already know is reachable and real.
#
# This does not weaken the no-op-stub case, because the stub was never caught
# by a body check in the first place — it shipped past `_GUARD_BODY_RE`'s
# unconditional NAME trust, which this change leaves untouched. What stays
# caught, unchanged: a bare unguarded method with NO guard-shaped call
# anywhere (`RealIdorViolationTest`) is unaffected, since `_GUARD_VERB_CALL_RE`
# only ever adds evidence, never removes the requirement that SOME guard
# signal be present. And the abuse control that already exists for the
# NAME-based route holds here identically: `canRender`/`hasChanges`/
# `canDelete`/`hasItems` carry no auth token and do not match this fragment
# either — see `_GUARD_HELPER_NAME_RE`'s own `#360` commentary for why that
# boundary is drawn where it is.
_GUARD_VERB_CALL_RE = (
    r"->\s*(?:is|has|can|may)(?:[A-Z][a-z0-9_]*)*?"
    r"(?:Admin|Access|Permission|Permitted|Owner|Allowed|Authori[sz]ed)"
    r"(?:[A-Z][A-Za-z0-9_]*)?\s*\("
)

# A same-class helper also counts as guard-bearing if its BODY performs a
# recognised authorisation action (throws, returns a 401/403/404, checks
# admin membership, denies an anonymous session, …). Also counts: the body
# reaching a further `is|has|can|may`+auth-token call one hop out — see
# `_GUARD_VERB_CALL_RE` above.
_HELPER_GUARD_BODY_RE = re.compile(
    r"OCSForbiddenException"
    r"|NotPermittedException"
    r"|ForbiddenException"
    r"|\bthrow\b[^;\n]{0,120}?"
    r"(?:Forbidden|Unauthori[sz]ed|NotPermitted|NotAllowed|AccessDenied"
    r"|Permission|NotAuthenticated|Authori[sz]ation|Tenan|Owner)"
    r"|isAdmin\s*\("
    r"|isCurrentUserAdmin\s*\("
    # Same `#365` exclusion as `_GUARD_BODY_RE` above — a helper whose body
    # only delegates to an AUTHENTICATION check is not guard-bearing either.
    r"|->\s*(?:authorize|require|ensure|check|assert|guard)(?!(?:LoggedIn|Login|UserSession|User|Session|Authenticated|Authentication|Auth)(?:Or\d{3})?\s*\()[A-Z][A-Za-z0-9_]*\s*\("
    r"|Http::STATUS_(?:UNAUTHORIZED|FORBIDDEN|NOT_FOUND)"
    r"|(?:statusCode:\s*|,\s*)(?:401|403|404)\b"
    r"|" + _GUARD_VERB_CALL_RE,
)
# `.github#365` removed a `getUser() === null` alternative from the line above.
# It named an AUTHENTICATION test as a guard, which is the whole defect; and in
# the only shape that matters — inside a refusing `if` — the clause is now
# blanked before this pattern ever runs, so the alternative was simultaneously
# dead and a re-entry point. Outside a refusing `if` it never described a guard
# at all (`$anon = $this->userSession->getUser() === null;` computes a flag).

# First data-mutation in a method body — used to enforce "guard before write".
_MUTATION_RE = re.compile(
    r"->\s*(?:save|delete|update|create|insert|remove|persist|store|patch)"
    r"[A-Za-z0-9_]*\s*\(",
)

# ---------------------------------------------------------------------------
# Pattern 4 — delegation chains and collaborator-hosted guards
# ---------------------------------------------------------------------------

# The signal that may START or CONTINUE a delegation chain.
#
# Deliberately STRICTER than _HELPER_GUARD_BODY_RE, which is kept as-is for the
# one-hop Pattern-1 clear.  Two alternatives are dropped here on purpose:
#
#   - a bare `throw`. A method that throws NotFoundException is not an
#     authorisation guard; accepting it at one hop is already generous, and
#     propagating it transitively would let "this function can fail" stand in
#     for "this function checks who you are" arbitrarily far up the call chain.
#   - `404` / STATUS_NOT_FOUND. Same reason: not-found is not access-denied.
#
# What remains is an explicit deny decision: a 401/403, a forbidden exception,
# an admin-membership test, a call to an authorize*/require*/ensure*/assert*/
# guard* predicate, a further is|has|can|may+auth-token predicate one hop out
# (`_GUARD_VERB_CALL_RE` — same class of explicit deny call, not the excluded
# bare-throw/404 shape), or the rejection of an anonymous session.
_STRICT_GUARD_BODY_RE = re.compile(
    r"OCSForbiddenException"
    r"|NotPermittedException"
    r"|ForbiddenException"
    r"|isAdmin\s*\("
    r"|isCurrentUserAdmin\s*\("
    r"|->\s*(?:authorize|authorise|require|ensure|assert|guard)[A-Z][A-Za-z0-9_]*\s*\("
    r"|Http::STATUS_(?:UNAUTHORIZED|FORBIDDEN)"
    r"|(?:statusCode:\s*|,\s*)(?:401|403)\b"
    r"|" + _GUARD_VERB_CALL_RE,
)
# `.github#365` removed the `(?:getUser|getUID|currentUid|getCurrentUserId)()
# === null` alternative from the line above — the "anonymous-session rejection"
# the Pattern-4 commentary lists as a legitimate chain seed. It is not one: an
# anonymous-session rejection is AUTHENTICATION, and seeding a delegation chain
# with it let a `citizenAction()`-style wrapper clear every action routed
# through it. decidesk's three `citizenAction()` callers were cleared exactly
# this way and become findings again with this change; that is the intended
# direction, not a regression.

# ---------------------------------------------------------------------------
# AUTHENTICATION IS NOT AUTHORISATION (ConductionNL/.github#365)
# ---------------------------------------------------------------------------
#
# THE DEFECT. Every guard regex above accepts `Http::STATUS_UNAUTHORIZED`, the
# numeric `401`, `->unauthorized(` and `getUser() === null` as a guard. Those
# tokens spell the house-style preamble
#
#     $user = $this->userSession->getUser();
#     if ($user === null) {
#         return new JSONResponse(['error' => 'Unauthorized'], Http::STATUS_UNAUTHORIZED);
#     }
#
# which answers "is anyone logged in?" — AUTHENTICATION. Gate-7 exists to ask
# "may THIS caller touch THIS object?" — AUTHORISATION. The preamble cannot
# answer that question, and under `#[NoAdminRequired]` it cannot even fail:
# Nextcloud's own middleware has already rejected the anonymous caller before
# the method runs, so the clause is dead defensive code that nonetheless
# silenced the gate.
#
# Measured with a three-arm committed-plant control (same file, same commit,
# same run, byte-identical data-access bodies):
#
#     bare unguarded method                          -> 1 finding
#     + a `no user -> 401` preamble, nothing else    -> 0 findings
#     + a real per-object ownership check            -> 0 findings  (correct)
#
# Fleet scale at the time of the fix: gate-7 reported 0 in ALL EIGHTEEN apps
# while 453 of 791 controller files carried that preamble.
#
# WHY THIS IS NOT "DROP 401 FROM THE REGEX". Two shapes make the token-level
# repair both too narrow and too wide, and both were measured:
#
#   TOO WIDE — a REAL per-object decision that answers with the wrong status:
#
#       if ($account['ownerId'] !== $user->getUID()) {
#           return new JSONResponse([], Http::STATUS_UNAUTHORIZED);
#       }
#
#     That is a genuine authorisation guard written with a 401. Deleting the
#     token turns it into a false POSITIVE — and false positives are exactly
#     how gate-7 lost its credibility (`#353`, `#360`), which is why its
#     silences were believed long enough for this defect to survive.
#
#   TOO NARROW — the same authentication clause answering 403:
#
#       if ($user === null) {
#           return new JSONResponse([], Http::STATUS_FORBIDDEN);
#       }
#
#     Still authentication. If only `401` were dropped, one character of
#     edit would buy the silence straight back — a gate made green by
#     weakening the code it inspects.
#
# So AUTHENTICATION-NESS IS A PROPERTY OF THE CONDITION, NOT OF THE STATUS
# CODE. What is neutralised below is an `if` statement whose condition tests
# only whether a caller identity is ABSENT and whose consequent refuses. The
# whole statement — condition and consequent — is blanked to same-length
# whitespace before any guard regex runs, so byte offsets, line numbers and
# every other pattern in this file are untouched. A method left with no other
# guard is then reported; a method that also carries a real check still clears
# on that check.
#
# THREE CONTROLS KEEP THE BLANKING NARROW, each one closing a way this could
# have eaten a real guard:
#
#   1. POLARITY. Only an ABSENCE test is blanked (`=== null`, `=== false`,
#      `empty()`, `!$user`, `!$user instanceof IUser`). A PRESENCE test is
#      not: `if ($user !== null) { ...whole method body... }` is a wrapper,
#      and blanking it would erase every guard inside it.
#   2. ZERO-ARGUMENT OPERANDS ONLY. The tested expression may contain no call
#      arguments and no array subscript, so `$this->access->canAccess($id,
#      $user)` and `$account['ownerId']` are never mistaken for an identity —
#      the first is a guard, the second is object data.
#   3. THE CONSEQUENT MUST REFUSE (`return` / `throw` / `exit` / `die`).
#      A conditional that merely computes something is not a guard clause and
#      is left alone.
#
# The identity test is deliberately spelling-AGNOSTIC. `#365`'s own re-audit
# built the opposite mistake into its triage tool — it enumerated three
# spellings of "who is the caller" (`getUID(`, `->uid(`, `getCurrentUserId(`),
# and doriath's `sessionUserId()` matched none, producing 19 false positives
# from one unrecognised name. A regex that enumerates spellings of a concept
# reports the spellings it does not know as ABSENCE, and on a security
# detector absence is the alarming answer. So identity is recognised by TOKEN
# (`user` / `uid` / `session` / `actor` / `caller` / `principal` / `login`)
# anywhere in a call-argument-free expression, plus a one-hop alias lookup for
# `$u = $this->userSession->getUser();`.

# Tokens that make an expression read as "the caller's identity". Deliberately
# excludes `account`, `owner`, `member` and similar: those name the OBJECT in
# the fleet's controllers (`$accountId`, `$ownerId`) and treating them as
# identity would blank real ownership comparisons.
_IDENTITY_TOKEN_RE = re.compile(
    r"user|uid|session|actor|caller|principal|logged_?in|login",
    re.IGNORECASE,
)

# ...but an AUTHORISATION token anywhere in the expression vetoes it, whatever
# else it spells. Caught by this suite's own `test_predicate_named_helper_
# clears_caller`, which the first draft of this fix broke:
#
#     if ($this->isCurrentUserAdmin() === false) { return new JSONResponse([], 403); }
#
# is an argument-free call containing `User`, compared against a falsy literal
# — structurally identical to an identity-absence test, and a REAL admin guard.
# Blanking it produced exactly the false positive that made gate-7 untrusted in
# the first place. The veto is what keeps this fix from re-entering that.
_AUTHORISATION_TOKEN_RE = re.compile(
    r"admin|access|permission|permitted|owner|allow|authori[sz]|grant|revoke"
    r"|role|scope|tenant|organisation|organization|entitle",
    re.IGNORECASE,
)

# The right-hand side of an absence comparison.
_NULLISH_LITERAL_RE = re.compile(r"^(?:null|false|''|\"\"|\[\s*\])$", re.IGNORECASE)

# A consequent that does not refuse is not a guard clause.
_REFUSAL_RE = re.compile(r"\b(?:return|throw|exit|die)\b")


def _matching_close(text: str, open_pos: int) -> int:
    """Index of the bracket closing the one at *open_pos*, or ``-1``."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    opener = text[open_pos]
    closer = pairs.get(opener)
    if closer is None:
        return -1
    depth = 0
    for i in range(open_pos, len(text)):
        if text[i] == opener:
            depth += 1
        elif text[i] == closer:
            depth -= 1
            if depth == 0:
                return i
    return -1


def _top_level_split(text: str, sep: str) -> list:
    """Split *text* on *sep* at bracket depth 0."""
    parts: list = []
    depth = 0
    start = 0
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and text.startswith(sep, i):
            parts.append(text[start:i])
            i += len(sep)
            start = i
            continue
        i += 1
    parts.append(text[start:])
    return [p.strip() for p in parts]


# A LEADING SCALAR CAST, stripped before the expression is classified
# (`ConductionNL/.github#414`).
#
# 🔴 THE SPELLING MOVED THE VERDICT, AND THE GUARD DID NOT. Control 2 below
# rejects "any call with arguments" with `\(\s*[^)\s]` — and a cast is written
# with exactly those bytes, so `(string)$user->getUID()` read as a call taking
# an argument and stopped being an identity. Measured on openbuild's
# `AppOverrideController::getUser()`, a method whose uid is never a request
# parameter, on one file with one token varying:
#
#     uid: (string)$user->getUID()          FAIL
#     uid: $user->getUID()                  PASS
#     $uid = (string)$user->getUID(); …     FAIL   <- through a local, too
#     appId: (string)$appId, uid: $user…    PASS   <- an unrelated cast is fine
#
# That is a FALSE POSITIVE WHOSE RECOMMENDED REPAIR IS WRONG: gate-7's FAIL
# text says "scope the object to the caller", and the object already was. And
# the cast is not a quirk — `IUser::getUID()` carries no PHP return type, only
# `@return string`, so Psalm/PHPStan actively encourage writing it.
#
# ⚠️ WHAT IS *NOT* STRIPPED, and why the list is short. `(array)` and
# `(object)` would launder a payload into an identity, so they are absent. The
# two surviving controls do the rest of the work AFTER the strip, which is what
# keeps this from widening anything: `(string)canAccess($id, $uid)` still has a
# real argument list and `(string)$account['ownerId']` still has a subscript,
# so both stay non-identities.
_LEADING_SCALAR_CAST_RE = re.compile(r"^\(\s*(?:string|int|integer)\s*\)\s*")


def _strip_leading_scalar_casts(expr: str) -> str:
    """Remove leading ``(string)`` / ``(int)`` casts — see `#414` above."""
    while True:
        stripped = _LEADING_SCALAR_CAST_RE.sub("", expr, count=1)
        if stripped == expr:
            return expr
        expr = stripped


def _is_identity_expression(expr: str, context: str = "") -> bool:
    """True when *expr* reads as "the caller's identity" and nothing else.

    Control 2 of the three listed above: the expression may carry no call
    ARGUMENTS and no array subscript, so a guard call (``canAccess($id, $uid)``)
    and object data (``$account['ownerId']``) can never be read as an identity
    however their names are spelled.

    A leading scalar cast is normalised away first (`#414`) — it is a SPELLING
    of the same expression, and control 2 could not tell it from a call.
    """
    expr = _strip_leading_scalar_casts(expr.strip())
    if expr == "":
        return False
    if expr[0] in ("'", '"'):
        # A string literal is never an identity. Without this, a status
        # constant like `'user_draft'` would read as one wherever a comparison
        # is classified.
        return False
    if re.search(r"\(\s*[^)\s]", expr):  # any call with arguments
        return False
    if "[" in expr:
        return False
    if _AUTHORISATION_TOKEN_RE.search(expr):
        return False
    if _IDENTITY_TOKEN_RE.search(expr):
        return True
    # One-hop alias: `$u = $this->userSession->getUser();` earlier in scope.
    m = re.fullmatch(r"\$([A-Za-z_][A-Za-z0-9_]*)", expr)
    if m is not None and context:
        assigns = re.findall(
            r"\$" + re.escape(m.group(1)) + r"\s*=\s*([^;\n]{1,200});", context
        )
        if assigns and _IDENTITY_TOKEN_RE.search(assigns[-1]):
            return True
    return False


def _is_identity_absence_atom(atom: str, context: str = "") -> bool:
    """True when *atom* asserts that a caller identity is ABSENT.

    Control 1: polarity is tracked through ``!``, so ``$user === null`` and
    ``!$user`` qualify while ``$user !== null`` — the wrapper shape — does not.
    """
    atom = atom.strip()
    negated = False
    while True:
        if atom.startswith("!"):
            negated = not negated
            atom = atom[1:].strip()
            continue
        if (
            atom.startswith("(")
            and atom.endswith(")")
            and _matching_close(atom, 0) == len(atom) - 1
        ):
            atom = atom[1:-1].strip()
            continue
        break
    if atom == "":
        return False

    m = re.fullmatch(r"(?:empty|is_null)\s*\((.*)\)", atom, re.S)
    if m is not None:
        # empty($user) / is_null($user) assert absence; negated, presence.
        return not negated and _is_identity_expression(m.group(1), context)
    m = re.fullmatch(r"isset\s*\((.*)\)", atom, re.S)
    if m is not None:
        return negated and _is_identity_expression(m.group(1), context)

    parts = _top_level_split(atom, " instanceof ")
    if len(parts) == 2:
        # `$user instanceof IUser` asserts presence; `!$user instanceof IUser`
        # asserts absence (instanceof binds tighter than `!` in PHP).
        return negated and _is_identity_expression(parts[0], context)

    op = None
    for candidate in ("===", "!==", "==", "!="):
        if candidate in atom:
            op = candidate
            break
    if op is not None:
        parts = _top_level_split(atom, op)
        if len(parts) != 2:
            return False
        lhs, rhs = parts
        if _NULLISH_LITERAL_RE.match(rhs):
            expr = lhs
        elif _NULLISH_LITERAL_RE.match(lhs):
            expr = rhs
        else:
            # Two substantive operands — this is a COMPARISON, the shape a real
            # per-object check takes. Never an authentication test.
            return False
        equality = op in ("===", "==")
        # `$user === null` is absence; `$user !== null` is presence; a leading
        # `!` flips whichever it was.
        return (equality is not negated) and _is_identity_expression(expr, context)

    # A relational operator means this is a magnitude test, not a presence
    # test. `->` and `=>` are stripped first: their `>` is not an operator, and
    # reading it as one made `!$this->userId` — one of the commonest spellings
    # of the whole defect — fall through unrecognised. Caught by the
    # spelling-agnosticism test rather than by review.
    if re.search(r"[<>]", atom.replace("->", "").replace("=>", "")):
        return False
    # Bare truthiness: `!$user` is absence, `$user` is presence.
    return negated and _is_identity_expression(atom, context)


def _is_authentication_only_condition(cond: str, context: str = "") -> bool:
    """True when *cond* tests ONLY whether a caller identity is absent."""
    cond = cond.strip()
    if cond == "":
        return False
    if re.search(r"\?(?!\?|->)", cond):  # a ternary is too complex to classify
        return False
    if re.search(r"\b(?:and|or|xor)\b", cond, re.IGNORECASE):
        return False
    atoms: list = []
    for chunk in _top_level_split(cond, "&&"):
        atoms.extend(_top_level_split(chunk, "||"))
    atoms = [a for a in atoms if a != ""]
    if not atoms:
        return False
    return all(_is_identity_absence_atom(a, context) for a in atoms)


def _consequent_end(cleaned: str, i: int) -> int:
    """End offset of the statement/block starting at *i*, or ``-1``."""
    n = len(cleaned)
    while i < n and cleaned[i].isspace():
        i += 1
    if i >= n:
        return -1
    if cleaned[i] == "{":
        close = _matching_close(cleaned, i)
        return -1 if close == -1 else close + 1
    if cleaned[i] == ":":
        # Alternative `if (): ... endif;` syntax — not classified.
        return -1
    depth = 0
    while i < n:
        c = cleaned[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ";" and depth == 0:
            return i + 1
        i += 1
    return -1


def _authentication_only_guard_spans(cleaned: str, src: str) -> list:
    """``(start, end)`` spans of every authentication-only guard clause.

    *cleaned* (strings and comments blanked, byte offsets preserved) is used to
    find structure; *src* is used to classify text, because
    ``_strip_strings_and_comments`` would have erased the ``''`` in
    ``$userId === ''``.
    """
    spans: list = []
    for m in re.finditer(r"\bif\s*\(", cleaned):
        open_paren = cleaned.find("(", m.start())
        close = _matching_close(cleaned, open_paren)
        if close == -1:
            continue
        end = _consequent_end(cleaned, close + 1)
        if end == -1:
            continue
        # Control 3: a clause that does not refuse is not a guard clause.
        if not _REFUSAL_RE.search(cleaned[close + 1:end]):
            continue
        context = src[max(0, m.start() - 1500):m.start()]
        if not _is_authentication_only_condition(src[open_paren + 1:close], context):
            continue
        spans.append((m.start(), end))
    return spans


def _blank_authentication_only_guards(cleaned: str, src: str) -> str:
    """*src* with every COMMENT and every authentication-only guard blanked out.

    Length-preserving and newline-preserving, so every offset, span and line
    number computed elsewhere in this module stays valid.

    A TODO NAMING THE GUARD IS NOT THE GUARD (#415).
    ------------------------------------------------
    The returned text is `gsrc`, and every guard lookup in `scan_file` runs
    against it. It used to be the RAW source with only the authentication
    spans removed, so prose in a method body answered "is this endpoint
    guarded?". Measured through the runner, one fixture, ONE ADDED LINE:

        #[NoAdminRequired] index(int $id) { return $this->service->find($id); }
          -> FAIL — 1 method(s) with NoAdminRequired + no guard   (correct)

        the same method with
          `// TODO: throw new OCSForbiddenException when the caller does not
           own $id.`
        inserted above the return
          -> PASS                                                <- the defect

    **This is gate-50's defect in the gate that found 167 real IDORs**, and
    the sentence that switches it off is the one an author writes while
    acknowledging the hole. gate-7's known failure mode has always been false
    POSITIVES, which is exactly why its silences get believed — so a false
    negative here is the most expensive kind in this package.

    STRING LITERALS ARE KEPT, deliberately, and this is the narrow reading on
    purpose. A guard's evidence is frequently an argument that IS a string —
    a scope name, a permission key, a route slug — and blanking literals in a
    2,800-line checker whose known failure mode is over-reporting would trade
    a measured false negative for an unmeasured wave of false positives on a
    gate the fleet already learned to distrust. A guard named only inside a
    string literal is a separate finding with its own direction; it is not
    smuggled in behind this one.
    """
    src = _strip_strings_and_comments(src, keep_strings=True)
    spans = _authentication_only_guard_spans(cleaned, src)
    if not spans:
        return src
    out = list(src)
    for start, end in spans:
        for i in range(start, min(end, len(out))):
            if out[i] != "\n":
                out[i] = " "
    return "".join(out)


# ---------------------------------------------------------------------------
# THE REQUEST-SOURCED OBJECT GUARD (ConductionNL/dossiq#799)
# ---------------------------------------------------------------------------
#
# `.github#365` established that an AUTHENTICATION check is not an
# authorisation guard, and blanked it. This is the same defect one level up:
# a check that IS shaped like authorisation, and still cannot refuse anybody,
# because the value it compares the caller's identity against was supplied BY
# THE CALLER.
#
# MEASURED on dossiq `InspectionChecklistController::submitResult()`
# (`#[NoAdminRequired]`, routed `POST /api/vth/cases/{id}/inspection-result`,
# WRITES an `inspectionResult` against an arbitrary case id). Open since
# 2026-08-11; gate-7 reported PASS on it every single run:
#
#     $params = $this->request->getParams();
#     ...
#     if ($this->groupManager->isAdmin($user->getUID()) === false) {
#         $assignedUid = $params['assignedInspector'] ?? '';
#         if ($assignedUid !== '' && $assignedUid !== $user->getUID()) {
#             throw new OCSForbiddenException('Not authorized ...');
#         }
#     }
#
# There is no input for which that throws. Omit `assignedInspector` and
# `$assignedUid` is `''`, so the `!== ''` conjunct is false and the branch is
# skipped; send your own uid and the second conjunct is false too. The field is
# not even a property of the `inspectionResult` schema, so nothing server-side
# was ever going to be compared against it.
#
# gate-7 cleared it at the COARSEST layer — `_GUARD_BODY_RE` matched
# `OCSForbiddenException`, and `_guard_body_is_credible` agreed the body
# consults identity (it does: `$user->getUID()` is right there). Pattern 7
# would have cleared it too: `_has_ownership_comparison_guard` asks only
# whether ONE SIDE of the comparison is an identity, never where the OTHER
# side came from.
#
# WHY THE RULE IS SPELLED SO NARROWLY
# -----------------------------------
# "Compared against request input" ALONE is not the defect, and shipping that
# would redden the correct code. Both of these are request-sourced and both are
# real guards:
#
#     if ($userId !== $user->getUID()) { throw; }      // $userId IS the lookup key
#     $doc = $this->mapper->find($id);                 // $id is caller-supplied,
#     if ($doc->getOwner() !== $uid) { throw; }        // $doc is STORED STATE
#
# The first constrains the caller-supplied reference to the caller — that is
# scoping, spelled as a comparison. The second compares stored state; the fact
# that a caller-supplied id was used to FETCH it does not make the fetched
# value caller-supplied. So:
#
#   * taint does NOT propagate through a `->`/`::` call. A value that came out
#     of a lookup is stored state. This is what keeps the second shape green,
#     and it is the opposite of `_taint_closure`'s policy, which is tuned for a
#     different question (does a steerable reference reach an unscoped call).
#
#   * a declared parameter is request-sourced as an ATOM but seeds nothing.
#
#   * and the branch is only demoted when the comparison demonstrably CANNOT
#     refuse, by one of two mechanical tells:
#
#       (a) DECIDES NOTHING — the compared value is never used anywhere else in
#           the method. It steers no lookup and reaches no call, so the
#           comparison is decorative. `$userId` above fails this clause
#           immediately (it is the lookup key), which is how the correct shape
#           stays green.
#
#       (b) ABSENCE SKIPS IT — the identity comparison is conjoined with a
#           PRESENCE test on the same value (`$x !== '' && $x !== $uid`), so
#           omitting the field from the body skips the refusal outright. This
#           is the exact bypass filed in dossiq#799 and it is unambiguous: a
#           guard you disable by sending less is not a guard.
#
# Demotion is spelled as BLANKING, exactly as `#365` blanked authentication,
# and for the same reason: every later pattern still gets its say. A method
# that also delegates to a real collaborator guard, hands the session identity
# into its lookups, or reaches OpenRegister's RBAC still clears. Only the
# method whose ONLY evidence was the unenforceable comparison is reported.
_REQUEST_READ_RE = re.compile(
    r"->\s*getParams?\s*\("
    r"|->\s*getQueryParam[A-Za-z0-9_]*\s*\("
    r"|->\s*getBody\s*\("
    r"|->\s*getUploadedFile\s*\("
    r"|\$_(?:GET|POST|REQUEST|COOKIE|FILES)\b"
)

# Any method/static call. Used as a taint STOP, not a taint source.
_ANY_CALL_RE = re.compile(r"(?:->|::)\s*[A-Za-z_][A-Za-z0-9_]*\s*\(")

# `$x !== ''`, `$x != null`, `isset($x)`, `empty($x) === false` — an assertion
# that a value is PRESENT. Conjoined with an identity comparison on the same
# value it means: send nothing, refuse nothing.
_PRESENCE_TEST_RE = re.compile(
    r"!==?\s*(?:''|\"\"|null)\b"
    r"|(?:''|\"\")\s*!==?"
    r"|\bnull\s*!==?"
    r"|\bisset\s*\("
    r"|\bempty\s*\([^)]*\)\s*===?\s*false\b"
    r"|\barray_key_exists\s*\(",
    re.IGNORECASE,
)


def _request_sourced_locals(body: str) -> set:
    """Local names in *body* bound to caller-supplied input.

    Propagation is deliberately PURE-ONLY: an assignment whose right-hand side
    performs any `->`/`::` call is NOT propagated, because its value came out
    of that call rather than off the wire. Without that stop,
    ``$doc = $this->mapper->find($id)`` would make every field of a fetched
    object "request-sourced" and the rule would redden the canonical correct
    ownership guard.
    """
    tainted: set = set()
    for _ in range(6):  # fixpoint; method bodies are far shallower
        grew = False
        for m in _TAINT_ASSIGN_RE.finditer(body):
            dst, expr = m.group(1), m.group(2)
            if dst in tainted:
                continue
            if _REQUEST_READ_RE.search(expr):
                tainted.add(dst)
                grew = True
                continue
            if _ANY_CALL_RE.search(expr):
                continue  # came out of a call — stored state, not the wire
            if any(re.search(r"\$" + re.escape(t) + r"\b", expr)
                   for t in tainted):
                tainted.add(dst)
                grew = True
        if not grew:
            break
    return tainted


def _request_sourced_atom(expr: str, tainted: set, declared: set) -> bool:
    """True when *expr* evaluates to something the caller supplied."""
    expr = _strip_leading_scalar_casts(expr.strip())
    if expr == "" or expr[0] in ("'", '"'):
        return False
    if _REQUEST_READ_RE.search(expr):
        return True
    if _ANY_CALL_RE.search(expr):
        return False  # a call result is stored state, whatever fed the call
    names = {m.group(1) for m in re.finditer(r"\$([A-Za-z_][A-Za-z0-9_]*)", expr)}
    if not names:
        return False
    return bool(names & (tainted | declared))


def _value_reference_tokens(expr: str) -> list:
    """The spellings by which *expr*'s value would be recognised elsewhere.

    ``$params['owner']`` is looked for whole — `$params` on its own is not a
    usable signal, because the whole array is routinely forwarded to the
    service while the one subscript the guard compared is forwarded nowhere.
    """
    expr = _strip_leading_scalar_casts(expr.strip())
    sub = re.fullmatch(
        r"(\$[A-Za-z_][A-Za-z0-9_]*\s*\[[^\]]{1,120}\])\s*(?:\?\?.*)?", expr, re.S)
    if sub is not None:
        return [re.sub(r"\s+", "", sub.group(1))]
    bare = re.fullmatch(r"\$[A-Za-z_][A-Za-z0-9_]*", expr)
    if bare is not None:
        return [expr]
    return []


def _value_decides_nothing(expr: str, body: str, span: tuple) -> bool:
    """True when *expr*'s value is never used outside the guard at *span*.

    A comparison whose subject reaches no call, no lookup and no payload
    cannot be constraining anything: the method behaves identically with the
    whole branch deleted. Occurrences that are the value's OWN assignment are
    not uses.

    Fails CLOSED: an expression whose value cannot be tracked (a property
    chain, a computed subscript) returns False and the branch keeps its guard
    status.
    """
    tokens = _value_reference_tokens(expr)
    if not tokens:
        return False
    start, end = span
    for token in tokens:
        pattern = re.compile(
            r"".join(
                (r"\s*" if ch.isspace() else re.escape(ch)) for ch in token
            ) + r"(?![A-Za-z0-9_])"
        )
        for m in pattern.finditer(body):
            if start <= m.start() < end:
                continue  # inside the guard itself
            tail = body[m.end():m.end() + 40]
            if re.match(r"\s*(?:\[[^\]]*\]\s*)*=(?!=)", tail):
                continue  # this occurrence is being ASSIGNED TO, not used
            return False
    return True


def _unenforceable_comparison_guard(cond: str, consequent_span: tuple,
                                    body: str, body_offset: int,
                                    tainted: set, declared: set,
                                    context: str) -> bool:
    """True when *cond* is an identity comparison that can never refuse.

    Requires, in order: at least one identity comparison; EVERY identity
    comparison putting a caller-supplied value on the other side; and then one
    of the two tells — the value decides nothing, or a presence test lets its
    absence skip the branch.
    """
    atoms: list = []
    for chunk in _top_level_split(cond, "&&"):
        atoms.extend(_top_level_split(chunk, "||"))

    compared: list = []
    for atom in atoms:
        op = None
        for candidate in ("===", "!==", "==", "!="):
            if candidate in atom:
                op = candidate
                break
        if op is None:
            continue
        parts = _top_level_split(atom, op)
        if len(parts) != 2:
            continue
        lhs, rhs = parts
        if _NULLISH_LITERAL_RE.match(lhs.strip()) or _NULLISH_LITERAL_RE.match(rhs.strip()):
            continue  # an absence test, not an ownership comparison
        # ⚠️ REQUEST-SOURCEDNESS IS ASKED FIRST, AND THAT ORDER IS THE WHOLE
        # RULE. `_is_identity_expression` reads ANY `$…Uid` / `$…User` name as
        # an identity, so in dossiq#799's own condition BOTH sides qualify:
        # `$assignedUid !== $user->getUID()`. Classifying by identity first
        # picked `$user->getUID()` as "the other side", found it not
        # request-sourced, and cleared the very defect this rule exists for.
        lhs_req = _request_sourced_atom(lhs, tainted, declared)
        rhs_req = _request_sourced_atom(rhs, tainted, declared)
        if lhs_req and not rhs_req and _is_identity_expression(rhs, context):
            compared.append(lhs)
        elif rhs_req and not lhs_req and _is_identity_expression(lhs, context):
            compared.append(rhs)
        elif _is_identity_expression(lhs, context) or _is_identity_expression(rhs, context):
            # An identity compared against something the caller does NOT
            # control — stored state, a constant, a session value. That is a
            # real guard and one of them is enough to keep the branch.
            return False
        else:
            continue

    if not compared:
        return False
    for other in compared:
        if not _request_sourced_atom(other, tainted, declared):
            return False

    # DECIDES NOTHING is REQUIRED, not one of two alternatives, and this is the
    # narrowing the first fleet measurement bought.
    #
    # It shipped with "a presence test lets absence skip the refusal" as an
    # INDEPENDENT trigger. Run across 761 controller files in the twenty core
    # apps it produced three findings, and two of them — openregister
    # `OrganisationController::join()` and `::leave()` — were exactly that
    # shape and exactly correct:
    #
    #     if ($userId !== null && $userId !== $currentUser->getUID()
    #         && $this->canManageOrganisationMembers($uuid) === false) { 403 }
    #     $this->organisationService->joinOrganisation($uuid, targetUserId: $userId);
    #
    # Omitting `userId` does skip the refusal, and skipping it is HARMLESS,
    # because the value is a real parameter the callee receives and resolves:
    # `$userId = $targetUserId ?? $currentUser->getUID()`. Absent means "me".
    #
    # A value the callee actually receives is a parameter, not a decoration,
    # and the gate cannot know what the callee does with it — so it must not
    # assume the worst. Requiring "decides nothing" first removes both of
    # those findings and keeps dossiq#799, whose `$assignedUid` is passed to
    # nothing, read by nothing, and stored nowhere.
    rel = (consequent_span[0] - body_offset, consequent_span[1] - body_offset)
    return all(_value_decides_nothing(other, body, rel) for other in compared)


def _request_sourced_guard_spans(cleaned: str, src: str) -> list:
    """``(start, end)`` spans of every refusal branch that cannot refuse."""
    spans: list = []
    for _name, bstart, bend in _all_method_spans(cleaned):
        body = src[bstart:bend]
        tainted = _request_sourced_locals(body)
        sig_open = cleaned.rfind("function", 0, bstart)
        declared: set = set()
        if sig_open != -1:
            params = _parameter_list(cleaned, sig_open)
            if params:
                declared = _declared_parameter_names(params)
        if not tainted and not declared:
            continue
        for m in re.finditer(r"\bif\s*\(", cleaned[bstart:bend]):
            at = bstart + m.start()
            open_paren = cleaned.find("(", at)
            if open_paren == -1 or open_paren >= bend:
                continue
            close = _matching_close(cleaned, open_paren)
            if close == -1 or close >= bend:
                continue
            end = _consequent_end(cleaned, close + 1)
            if end == -1 or end > bend:
                continue
            if not _REFUSAL_RE.search(cleaned[close + 1:end]):
                continue
            context = src[max(0, bstart):at]
            if _unenforceable_comparison_guard(
                    src[open_paren + 1:close], (at, end), body, bstart,
                    tainted, declared, context):
                spans.append((at, end))
    return spans


# An `isAdmin()` branch that WRAPS an unenforceable guard and does nothing else
# is not a guard either — it is the bypass half of one. `_GUARD_BODY_RE` and
# `_NON_STATUS_GUARD_RE` both clear a body on a bare `isAdmin(` anywhere in it,
# so blanking the inner comparison alone leaves dossiq#799 green.
#
# Deliberately restricted to a branch that, once the inner comparison is
# blanked, refuses nothing and carries no other guard evidence. An `isAdmin()`
# that leads to a real refusal, a real predicate, or a real delegation keeps
# every bit of its standing.
def _hollow_admin_wrapper_spans(cleaned: str, src: str, inner: list) -> list:
    """Spans of `isAdmin()` branches whose only content was an *inner* span."""
    if not inner:
        return []
    spans: list = []
    for m in re.finditer(r"\bif\s*\(", cleaned):
        open_paren = cleaned.find("(", m.start())
        close = _matching_close(cleaned, open_paren)
        if close == -1:
            continue
        end = _consequent_end(cleaned, close + 1)
        if end == -1:
            continue
        if not re.search(r"isAdmin\s*\(", src[open_paren + 1:close]):
            continue
        wrapped = [s for s in inner if close < s[0] and s[1] <= end]
        if not wrapped:
            continue
        rest = list(src[close + 1:end])
        for s_start, s_end in wrapped:
            for i in range(s_start - (close + 1), min(s_end - (close + 1), len(rest))):
                if rest[i] != "\n":
                    rest[i] = " "
        rest_text = "".join(rest)
        if _REFUSAL_RE.search(rest_text):
            continue
        if _NON_STATUS_GUARD_RE.search(rest_text):
            continue
        if _HELPER_GUARD_BODY_RE.search(rest_text):
            continue
        spans.append((m.start(), end))
    return spans


def _blank_spans(text: str, spans: list) -> str:
    """*text* with every span replaced by spaces; length and lines preserved."""
    if not spans:
        return text
    out = list(text)
    for start, end in spans:
        for i in range(start, min(end, len(out))):
            if out[i] != "\n":
                out[i] = " "
    return "".join(out)


def _blank_unenforceable_guards(cleaned: str, src: str):
    """``(gsrc, spans)`` — *src* minus authentication AND minus every guard
    whose comparison the caller controls. *spans* are the demoted regions, so
    a reported method can name WHICH rule demoted it."""
    gsrc = _blank_authentication_only_guards(cleaned, src)
    spans = _request_sourced_guard_spans(cleaned, gsrc)
    if not spans:
        return gsrc, []
    wrappers = _hollow_admin_wrapper_spans(cleaned, gsrc, spans)
    return _blank_spans(gsrc, spans + wrappers), spans


def _guard_source(src: str, cleaned: str = None) -> str:
    """The text guard patterns are matched against: *src* minus authentication."""
    if cleaned is None:
        cleaned = _strip_strings_and_comments(src)
    return _blank_authentication_only_guards(cleaned, src)


# ---------------------------------------------------------------------------
# Pattern 6 — the SESSION-IDENTITY HAND-OFF (the other half of `.github#365`)
# ---------------------------------------------------------------------------
#
# WHY THIS SHIPS IN THE SAME CHANGE AS THE #365 FIX, AND MUST.
#
# Blanking the authentication preamble takes away a clear that ~453 of 791
# fleet controller files were relying on. Most of those files deserve the
# finding. Some do not, and they fail in one specific, RECOGNISABLE shape —
# doriath writes almost every endpoint this way:
#
#     $userId = $this->sessionUserId();
#     if ($userId === null) { return ... 401 ... }          <- authentication
#     $this->attachmentService->delete(attachmentId: $id, userId: $userId);
#
# and `AttachmentService::loadOwnedSecret()` two frames down does
#
#     if ($secret->getOwnerId() !== $userId) { throw ... 'Not authorized' }
#
# The caller supplies `$id`; the SCOPE it is resolved under is an identity the
# caller cannot forge. That is not an IDOR — it is the correct way to write the
# endpoint. doriath's whole gate-7 exposure was hand-read as ZERO for exactly
# this reason, and shipping the #365 fix without this pattern would have
# reported 45 findings in that one app, all false.
#
# THE FALSE-POSITIVE HISTORY IS WHY THIS IS NOT OPTIONAL. gate-7's #365 defect
# survived because its known failure mode was false POSITIVES (`#353`, `#360` —
# verb-object predicates, `hasPermission`, `canAccess`), so reviewers were
# trained to distrust its findings and therefore to trust its silences. Fixing a
# false negative by manufacturing 45 false positives would restart that cycle
# with the same gate.
#
# THE RULE, and it is deliberately an ALL-quantifier rather than an ANY:
#
#   EVERY method call that receives a CALLER-SUPPLIED PARAMETER must ALSO
#   receive a SESSION-DERIVED IDENTITY.
#
# `any` would be far too generous — a method that reads one object unscoped and
# then calls `$this->audit->logForUser($userId)` would clear itself with the log
# line. `all` says: wherever the caller's own value reaches a call, the caller's
# identity is alongside it. One unqualified data call and the method reports.
#
# SESSION-DERIVED is load-bearing and is checked, not assumed:
#   * a local assigned in this body from an argument-free identity expression
#     (`$this->sessionUserId()`, `$this->userSession->getUser()?->getUID()`) —
#     the same argument-free / no-subscript / no-authorisation-token test the
#     blanking uses, so it stays spelling-agnostic; or
#   * an argument-free identity expression written inline (`$this->userId`).
#   * NEVER a declared parameter. `find($id, $userId)` where `$userId` came off
#     the route proves nothing at all, and that exclusion is what stops this
#     pattern from being a blanket.
#
# WHAT THIS DELIBERATELY DOES NOT CATCH, stated because it is a real residual:
# a callee that ACCEPTS the identity and ignores it. pipelinq's `NotesService`
# resolves `$currentUserId` and uses it only to compute an `isOwn` display flag.
# Gate-7 sees one method body by contract — its own FAIL message says the guard
# may live two frames down — so this residual is symmetrical with the guidance
# already printed to reviewers, and it is the price of not re-poisoning the
# gate's credibility. It is narrowed, not eliminated, by the ALL-quantifier.

# A method call: `->name(` or `::name(`. Used to locate argument lists.
_METHOD_CALL_RE = re.compile(r"(?:->|::)\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def _declared_parameter_names(params: str) -> set:
    """Variable names declared in a raw parameter-list text."""
    if not params:
        return set()
    return set(re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", params))


# An identity written INTO an array, at any subscript depth:
#
#     $options['participants'] = [$orgUuid];
#     $filters['owner'][]      = $userId;
#
# The base name is captured; what the key is called is the app's business.
_IDENTITY_INTO_ARRAY_RE = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*(?:\[[^\]\n]{0,120}\]\s*)+=\s*([^;\n]{1,200});")


def _expression_carries_identity(expr: str, session: set) -> bool:
    """True when *expr* evaluates to — or is a list containing — the caller's identity."""
    expr = expr.strip()
    m = re.fullmatch(r"\[(.*)\]", expr, re.S)
    if m is not None:
        return any(_expression_carries_identity(part, session)
                   for part in _split_arguments(m.group(1)))
    if _SESSION_IDENTITY_RE.search(expr):
        return True
    m = re.fullmatch(r"\$([A-Za-z_][A-Za-z0-9_]*)",
                     _strip_leading_scalar_casts(expr))
    return m is not None and m.group(1) in session


def _identity_carrier_names(body: str, session: set, declared: set = None) -> set:
    """Names of arrays the caller's identity has been written INTO.

    🔴 PATTERN 6'S BLIND SPOT: AN IDENTITY WRITTEN INTO A TAINTED ARRAY.

    Pattern 6 asks whether every call receiving a caller-supplied value also
    receives the session identity. It read that identity only out of a whole-
    variable assignment, so the fleet's canonical way of FORCING a scope onto a
    caller-supplied query was invisible to it. MEASURED on softwarecatalog
    `GebruikController::getGebruikenForDeelnemer`:

        $options = $this->request->getParams();     <- caller-supplied
        $options['participants'] = [$orgUuid];      <- session-derived scope,
                                                       written AFTER getParams()
                                                       so the caller cannot
                                                       override it
        $this->gebruikService->getGebruiken(options: $options);

    The single argument carries BOTH the caller's values and an identity the
    caller cannot forge, and Pattern 6 saw only the first half — so it reported
    "a caller-controlled value reaching an unscoped call" about a call that is
    scoped. A gate that is red for a reason that is false is how reviewers
    learn to wave its output through.

    THESE NAMES ARE DELIBERATELY *NOT* SUBTRACTED BY `declared`. That is the
    whole shape: the array is tainted AND scoped at once, and the existing
    `session - declared` subtraction exists to stop a CALLER-CHOSEN value being
    read as an identity — which cannot happen here, because what promotes the
    name is an assignment whose right-hand side is itself a session identity.

    The array is treated as the carrier at the same epistemic level as every
    other hand-off this pattern recognises: it cannot verify that the callee
    honours the key, exactly as it cannot verify that a callee honours a
    `userId:` argument. Same bar, same evidence.

    Closed to a fixpoint so `$scope['org'] = $orgUuid; $q['scope'] = $scope;`
    is followed.

    ⚠️ IT ALSO HAS TO FOLLOW ONE DERIVATION, or it does not fire on the shape
    it was written for. `_is_identity_expression` refuses any call WITH
    ARGUMENTS — deliberately, so `canAccess($id, $uid)` can never read as an
    identity — and softwarecatalog's org uuid comes from
    `getUserValue($user->getUID(), 'core', 'organisation')`. That is a value
    DERIVED from the session, and the derivation carries arguments.

    So a local is treated as session-derived when its right-hand side mentions
    a session identity AND mentions no caller-supplied name. The second half is
    the safety: the moment a declared/tainted name appears in the derivation,
    the caller has influenced the value and it is not an identity any more.
    """
    out: set = set(session)
    declared = declared or set()
    tainted_re = re.compile(
        "|".join(r"\$" + re.escape(d) + r"\b" for d in sorted(declared))
    ) if declared else None
    for _ in range(4):  # fixpoint; these chains are one or two links long
        grew = False
        # (a) `$orgUuid = <expression mentioning the session, and nothing the
        #      caller supplied>` — one derivation hop.
        for m in re.finditer(
                r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;\n]{1,200});", body):
            name, rhs = m.group(1), m.group(2)
            if name in out or name in declared:
                continue
            if tainted_re is not None and tainted_re.search(rhs):
                continue
            if _expression_carries_identity(rhs, out):
                out.add(name)
                grew = True
        # (b) `$options['participants'] = [$orgUuid];` — the array carrier.
        for m in _IDENTITY_INTO_ARRAY_RE.finditer(body):
            name, rhs = m.group(1), m.group(2)
            if name in out:
                continue
            if _expression_carries_identity(rhs, out):
                out.add(name)
                grew = True
        if not grew:
            break
    return out - set(session)


def _session_identity_names(body: str, declared: set) -> set:
    """Locals in *body* assigned from an argument-free identity expression."""
    out: set = set()
    for m in re.finditer(r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;\n]{1,200});", body):
        name, rhs = m.group(1), m.group(2)
        if name in declared:
            # A reassigned parameter is still a name the caller chose the first
            # value of. Refuse it rather than reason about flow.
            continue
        if _is_identity_expression(rhs):
            out.add(name)
    return out


def _split_arguments(arg_text: str) -> list:
    """Split a raw argument list on top-level commas."""
    return [a.strip() for a in _top_level_split(arg_text, ",") if a.strip() != ""]


def _argument_is_session_identity(arg: str, declared: set, session: set) -> bool:
    """True when one argument carries the caller's session-derived identity."""
    arg = arg.strip()
    # Named-argument syntax: `userId: $userId`.
    named = re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*:\s*(?!:)(.*)$", arg, re.S)
    if named is not None:
        arg = named.group(1).strip()
    # `#414`: normalise the cast HERE TOO, and before the bare-variable test —
    # not only inside `_is_identity_expression`. `(string)$otherUid` must still
    # reach the `in declared` branch below and be refused as caller-supplied;
    # stripping the cast only in `_is_identity_expression` would have routed it
    # past that check and let a caller-chosen parameter whose NAME happens to
    # contain "uid" pass for a session identity. That is the direction this
    # gate must never move in, so the strip is applied where the declared-name
    # veto can still see it.
    arg = _strip_leading_scalar_casts(arg)
    m = re.fullmatch(r"\$([A-Za-z_][A-Za-z0-9_]*)", arg)
    if m is not None:
        if m.group(1) in session:
            return True
        if m.group(1) in declared:
            return False  # caller-supplied: proves nothing
        return False
    return _is_identity_expression(arg)


# Locals bound from the request are caller-supplied exactly as parameters are.
_REQUEST_BOUND_ASSIGN_RE = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*[^;\n]*"
    r"(?:->\s*getParams?\s*\(|->\s*getQueryParam|->\s*getBody\s*\("
    r"|->\s*getUploadedFile\s*\(|\$_(?:GET|POST|REQUEST|COOKIE|FILES)\b)"
)

# ---------------------------------------------------------------------------
# Pattern 6, clause 2: which calls can actually RESOLVE AN OBJECT
# (`ConductionNL/.github#398`)
# ---------------------------------------------------------------------------
#
# Clause 2 vetoes when "a caller-controlled value reaches an unscoped call".
# It used to treat EVERY method call as such a call, so a method that was
# already correctly scoped was flipped to a finding by a line that touches no
# store at all. Isolated in both directions on one body:
#
#     $safeKey = $this->sanitizeKey($key);       <- ADDING this line: 0 -> 1
#     return $this->store->find($key, $uid);     <- unchanged, still scoped
#
# and adding a session identity to the SANITISER's own argument list cleared it
# again — which is the tell that the veto, not the data access, was deciding.
#
# ⚠️ ADDING AN AUTHORISATION GUARD IS THE WRONG REPAIR for that shape. The
# method is already scoped; a guard would be dead code written to satisfy a
# misreading, and gate-7's whole credibility problem is that the fleet learned
# to trust its silences.
#
# THE FIX IS IN TWO HALVES AND *BOTH* ARE REQUIRED. The second one alone is a
# recall regression, which is the trap this class is laid over:
#
#   (A) TAINT PROPAGATION. A local assigned from an expression mentioning a
#       caller-supplied value IS caller-supplied. Before this, `$safeKey` was
#       invisible to clause 2 — so
#
#           $safeKey = $this->sanitizeKey($key);
#           return $this->store->find($safeKey);      // REAL IDOR
#
#       was reported ONLY BY ACCIDENT, via the same veto that produced the
#       false positive above. Exempting the sanitiser without (A) would have
#       silently cleared that method. (A) is a recall INCREASE and lands first.
#
#   (B) A same-class `$this->helper(...)` that demonstrably resolves nothing
#       does not, by itself, veto. The helper is looked up in this class's own
#       source and ITS BODY IS READ — nothing is inferred from its name, for
#       the same reason Pattern 4 refuses to infer anything from a property
#       name. A body that performs any data access, any mutation or any
#       request read is NOT clearable, and an unresolvable callee is NOT
#       clearable. Fail-closed in every direction.
#
# With both, the sanitiser case clears and the IDOR case above still reports —
# proven by the `SanitiserHelperFalsePositiveTest` near-miss arms.
_TAINT_ASSIGN_RE = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;\n]{1,400});")
_TAINT_FOREACH_RE = re.compile(
    r"\bforeach\s*\(\s*([^)]{1,200}?)\s+as\s+(?:\$[A-Za-z_][A-Za-z0-9_]*\s*=>\s*)?"
    r"\$([A-Za-z_][A-Za-z0-9_]*)")

# PSR-3 logging is the other call shape that cannot resolve an object. The
# interface is fixed, every method returns void, and a controller that puts a
# caller-supplied id into its error message is doing diagnostics, not a
# lookup. Measured while hand-reading the sample: openbuild's
# `AppOverrideController::getUser` is correctly scoped
# (`getUserDelta(appId: $appId, uid: $user->getUID())`) and would STILL have
# been reported after (B), purely because of
# `$this->logger->error('... appId '.$appId, ...)`.
# Exempting it can only suppress a finding whose sole unscoped call was a log
# line — i.e. one where nothing was resolved at all. The
# `test_logger_exempt_does_not_hide_a_real_lookup` arm pins that.
_PSR3_LOG_RECEIVER_RE = re.compile(
    r"\$this\s*->\s*(?:logger|log|psrLogger)\s*$")
_PSR3_LOG_LEVELS = frozenset(
    ("debug", "info", "notice", "warning", "warn", "error",
     "critical", "alert", "emergency", "log"))

# A helper body containing any data-access, mutation or request-input token is
# treated as capable of resolving or changing an object, so it keeps its veto.
# `_is_non_resolving_helper` reads `_DATA_ACCESS_RE` / `_MUTATION_CALL_RE` /
# `_REQUEST_INPUT_RE` by NAME at call time — they are defined further down this
# module. That indirection is deliberate: this rule must stay the UNION of the
# gate's existing vocabularies, and re-spelling them here would let the two
# copies drift, which is how a checker quietly stops checking.
#
# ⚠️ NOTE FOR A FUTURE READER: `_DATA_ACCESS_RE` is defined TWICE in this file
# (once around the Pattern-3 block, once in the Pattern-3b block). Python keeps
# the LAST one, which is the object-access spelling — the one wanted here. The
# earlier definition is dead. Left as found rather than fixed blind; recorded
# so nobody "tidies" the surviving one away.


def _class_method_bodies(cleaned: str, src: str) -> dict:
    """name -> body text for EVERY method declared in this file.

    Private helpers included: Pattern 6's clause 2 has to reason about the
    helper a routed method delegates to, and those are private by design.
    """
    out: dict = {}
    for name, start, end in _all_method_spans(cleaned):
        out.setdefault(name, src[start:end])
    return out


def _is_non_resolving_helper(name: str, bodies: dict, _seen=None,
                             _depth: int = 0) -> bool:
    """True when same-class helper *name* provably resolves/changes nothing.

    Fail-closed: an unknown callee, a recursion, a body past the depth limit,
    or any data-access / mutation / request-read token all return False.
    """
    if _depth > 3:
        return False
    if name not in bodies:
        return False  # not a same-class method — nothing was read, clear nothing
    _seen = set() if _seen is None else _seen
    if name in _seen:
        # A cycle. Purity here is a GREATEST fixpoint, so assuming it on the
        # back-edge is sound rather than lax: every body in the cycle has
        # already run the three impure-token checks below — those happen
        # BEFORE this function recurses — so a data access anywhere in the
        # cycle has already returned False. Refusing instead was measured
        # wrong on openregister's `SecurityService::sanitizeInput`, which
        # recurses through `array_map` to sanitise array members and is
        # otherwise pure string handling.
        return True
    _seen = _seen | {name}
    body = bodies[name]
    for rx in (_DATA_ACCESS_RE, _MUTATION_CALL_RE, _REQUEST_INPUT_RE):
        if rx.search(body):
            return False
    # EVERY outbound call must be accounted for. Only two shapes are:
    #   * a plain PHP function (`trim`, `preg_replace`, `array_map`, …) — no
    #     `->` / `::` receiver, so it reaches no collaborator; and
    #   * a same-class `$this->helper(` that is itself non-resolving.
    # ANYTHING ELSE — `$this->prop->method(`, `Foo::bar(`, `$var->method(` —
    # returns False.
    #
    # ⚠️ THIS LOOP USED TO ONLY FOLLOW `$this->name(`, AND THAT WAS FAIL-OPEN.
    # Caught by hand-reading the cleared set rather than by any arm I had
    # written: procest's `ZaakdossierDownloadController::downloadZip` calls
    # `$this->zipExporter->collectDocuments(caseId: $caseId)` with NO session
    # identity, and `collectDocuments` resolves the dossier via
    # `$this->dossierService->getDossierForCase(caseId: $caseId)`. That call
    # matches none of the three vocabularies above — `getDossierForCase` is
    # not `getObject`/`getBy`/`find`/`load` — and the old loop did not follow
    # a `$this->prop->` hop at all, so the helper was declared "pure" and a
    # REAL unguarded case download was SILENTLY CLEARED. Pinned by
    # `test_helper_delegating_to_a_collaborator_is_not_pure`.
    for m in _METHOD_CALL_RE.finditer(body):
        receiver = body[max(0, m.start() - 60):m.start()]
        if re.search(r"\$this\s*$", receiver):
            if _is_non_resolving_helper(m.group(1), bodies, _seen, _depth + 1):
                continue
        return False
    return True


def _taint_closure(body: str, seeds: set, session: set) -> set:
    """Names carrying a caller-supplied value, closed to a fixpoint.

    A local assigned from — or a `foreach` variable iterated over — an
    expression mentioning a tainted name is itself tainted. Without this,
    laundering a parameter through ANY expression made it invisible to
    clause 2 (see the commentary above); this is the half of `#398` that
    ADDS findings.

    ⚠️ TAINT STOPS AT A SCOPED RESULT, and leaving that out is a false-RED
    generator. Measured on the fleet before this clause existed: **6 new
    findings, and all six were false** —

        $result   = $this->userService->revokeApiToken($currentUser, $id);
        $response = new JSONResponse(data: $result);
        return $this->securityService->addSecurityHeaders(response: $response);

    `revokeApiToken` is correctly scoped (it takes the session user), but the
    taint flowed out of it into `$result`, then into `$response`, and the
    header decorator — which resolves nothing whatsoever — became "a
    caller-controlled value reaching an unscoped call".

    The rule that fixes it is the same one Pattern 6 is built on: a value
    produced by a call that ALSO received the caller's own identity was
    resolved under a scope the caller cannot forge, so it is data, not a
    steerable reference. Propagation stops there. A call that did NOT receive
    the identity keeps tainting its result — and that call has already vetoed
    on its own account anyway.
    """
    tainted = set(seeds)
    scoped_re = re.compile(
        "|".join([r"\$" + re.escape(s) + r"\b" for s in sorted(session)])
    ) if session else None

    def _is_scoped_rhs(expr: str) -> bool:
        if _SESSION_IDENTITY_RE.search(expr):
            return True
        return scoped_re is not None and scoped_re.search(expr) is not None

    for _ in range(8):  # fixpoint; bodies are far shallower than this
        grew = False
        for rx, src_grp, dst_grp in (
                (_TAINT_ASSIGN_RE, 2, 1), (_TAINT_FOREACH_RE, 1, 2)):
            for m in rx.finditer(body):
                dst, expr = m.group(dst_grp), m.group(src_grp)
                if dst in tainted or dst in session:
                    continue
                if _is_scoped_rhs(expr):
                    continue
                if any(re.search(r"\$" + re.escape(t) + r"\b", expr)
                       for t in tainted):
                    tainted.add(dst)
                    grew = True
        if not grew:
            break
    return tainted


def _has_session_identity_handoff(body: str, params, helper_bodies=None,
                                  collaborator_bodies=None) -> bool:
    """Pattern 6 — see the commentary above.

    Three clauses, and all three are required:

      1. a session-derived identity exists in this body;
      2. EVERY method call that receives a caller-supplied value (a declared
         parameter, or a local bound from the request) ALSO receives that
         identity;
      3. at least ONE method call receives the identity — the positive
         evidence that the data access is actually scoped, without which
         clause 2 is vacuously true over a method that never uses its input.

    `#398`: clause 2 now applies only to calls that could RESOLVE something —
    see the commentary above `_TAINT_ASSIGN_RE`. *helper_bodies* is this
    class's `name -> body` map; when it is None no helper is clearable, so a
    caller that cannot supply it keeps the old, stricter behaviour.
    """
    if params is None:
        return False
    declared = _declared_parameter_names(params)
    declared |= set(_REQUEST_BOUND_ASSIGN_RE.findall(body))
    # `session` is computed from the UNTAINTED seed set, exactly as before, so
    # this change cannot move which names count as a session identity.
    session = _session_identity_names(body, declared) - declared
    if not session and not _IDENTITY_TOKEN_RE.search(body):
        return False
    # `#398` half (A): follow the caller's value through the locals it is
    # laundered into, so half (B) below cannot silently drop a real IDOR.
    declared = _taint_closure(body, declared, session)
    # Arrays the identity was WRITTEN INTO carry it as an argument even though
    # they are themselves caller-supplied — see `_identity_carrier_names`. They
    # are added AFTER the taint closure on purpose: an array that carries the
    # scope is still tainted, so clause 2 keeps asking about it, and the only
    # thing this changes is that the answer can now be "yes, and it also
    # carries the identity".
    carriers = _identity_carrier_names(body, session, declared)

    saw_scoped_call = False
    for m in _METHOD_CALL_RE.finditer(body):
        open_paren = body.find("(", m.start())
        close = _matching_close(body, open_paren)
        if close == -1:
            continue
        args = _split_arguments(body[open_paren + 1:close])
        if not args:
            continue
        identity_here = any(
            _argument_is_session_identity(a, declared, session | carriers)
            for a in args
        )
        caller_value_here = any(
            re.search(r"\$" + re.escape(p) + r"\b", a) for a in args for p in declared
        )
        if caller_value_here and not identity_here:
            # `#398` half (B): a call that provably resolves NOTHING is not
            # evidence of an unscoped lookup. Two shapes, both fail-closed —
            # anything not positively cleared here still vetoes.
            receiver = body[max(0, m.start() - 60):m.start()]
            callee = m.group(1)
            if (_PSR3_LOG_RECEIVER_RE.search(receiver)
                    and callee.lower() in _PSR3_LOG_LEVELS):
                continue  # PSR-3 diagnostics: returns void, resolves nothing
            if (helper_bodies is not None
                    and re.search(r"\$this\s*$", receiver)
                    and _is_non_resolving_helper(callee, helper_bodies)):
                continue  # same-class helper, body READ, resolves nothing
            if collaborator_bodies:
                pm = re.search(
                    r"\$this\s*->\s*([A-Za-z_][A-Za-z0-9_]*)\s*$", receiver)
                if (pm is not None
                        and pm.group(1) in collaborator_bodies
                        and _is_non_resolving_helper(
                            callee, collaborator_bodies[pm.group(1)])):
                    continue  # collaborator method, body READ, resolves nothing
            return False  # a caller-controlled value reaching an unscoped call
        if identity_here:
            saw_scoped_call = True
    return saw_scoped_call


# ---------------------------------------------------------------------------
# Pattern 7 — an in-body OWNERSHIP comparison, whatever status it answers with
# ---------------------------------------------------------------------------
#
# The dual of the `#365` rule. If authentication-ness is a property of the
# CONDITION rather than of the status code, so is authorisation-ness — and
# `_GUARD_BODY_RE` recognises a guard only by the code it returns. It
# deliberately excludes 404, because not-found is not access-denied. But the
# fleet's most careful controllers answer an ownership mismatch with 404 ON
# PURPOSE, so that a 403 cannot become an existence oracle for another user's
# ids — which is the reasoning gate-7's OWN FAIL message prints to reviewers:
#
#     "a deliberate 404-style tenancy refusal IS a guard, chosen so a 403
#      cannot become an existence oracle for another tenant's ids."
#
# Until now that sentence was advice to a human, not something the checker
# could act on, and Pattern 5 only implemented it for ORGANISATION-level
# tenancy (`belongsTo`, `activeOrganisation`). Per-USER ownership was left out,
# so doriath's
#
#     if ($secret->getOwnerType() !== 'user' || $secret->getOwnerId() !== $userId) {
#         return new JSONResponse(['message' => 'Not found'], Http::STATUS_NOT_FOUND);
#     }
#
# — a textbook correct guard — was invisible. It did not MATTER before `#365`,
# because the 401 preamble above it cleared the method anyway. Removing that
# clear is what exposes it, so it belongs in this change rather than after it.
#
# The rule: a refusing `if` whose condition COMPARES a session-derived identity
# against a substantive non-identity operand is an authorisation guard. Both
# halves are required, and the nullish-literal case is excluded — that is the
# authentication shape this same change just finished demoting.


# A consequent that DENIES, as opposed to one that merely returns.
#
# `_REFUSAL_RE` accepts any `return`, which is right inside a routed method —
# there is nothing to return but the answer. It is WRONG inside a predicate
# HELPER, where `return true` is a GRANT written in the same shape. The
# package's own abuse control caught this: `canRenderAgent()` doing
# `if ($agent->getOwner() === $userId) { return true; }` is a tokenless
# predicate the fleet has decided must NOT clear the gate (`#353`/`#360`
# coordinator note: "Modify"/"Render" are not auth tokens), and reading it as
# an ownership guard silently reversed that decision.
_DENIAL_CONSEQUENT_RE = re.compile(
    r"\bthrow\b"
    r"|return\s+null\b"
    r"|return\s*;"
    r"|return\s+(?:false|\[\s*\])\s*;"
    r"|Http::STATUS_"
    r"|(?:statusCode:\s*|,\s*)(?:401|403|404)\b"
    r"|Response\s*\(",
)


def _has_ownership_comparison_guard(cleaned: str, src: str, start: int, end: int,
                                    require_denial: bool = False) -> bool:
    """True when the body compares a caller identity against object data and refuses.

    *require_denial* tightens ``refuses`` from "any return" to an actual
    denial — used when the body being read is a HELPER rather than a routed
    method. See ``_DENIAL_CONSEQUENT_RE``.
    """
    for m in re.finditer(r"\bif\s*\(", cleaned[start:end]):
        at = start + m.start()
        open_paren = cleaned.find("(", at)
        close = _matching_close(cleaned, open_paren)
        if close == -1 or close >= end:
            continue
        stop = _consequent_end(cleaned, close + 1)
        if stop == -1 or stop > end:
            continue
        consequent = cleaned[close + 1:stop]
        if not _REFUSAL_RE.search(consequent):
            continue
        if require_denial and not _DENIAL_CONSEQUENT_RE.search(consequent):
            continue
        cond = src[open_paren + 1:close]
        atoms: list = []
        for chunk in _top_level_split(cond, "&&"):
            atoms.extend(_top_level_split(chunk, "||"))
        for atom in atoms:
            op = None
            for candidate in ("===", "!==", "==", "!="):
                if candidate in atom:
                    op = candidate
                    break
            if op is None:
                continue
            parts = _top_level_split(atom, op)
            if len(parts) != 2:
                continue
            lhs, rhs = parts
            if _NULLISH_LITERAL_RE.match(lhs) or _NULLISH_LITERAL_RE.match(rhs):
                continue  # an absence test — authentication, already demoted
            if _is_identity_expression(lhs) or _is_identity_expression(rhs):
                return True
    return False


# ---------------------------------------------------------------------------
# Pattern 5 — the TENANCY guard (ConductionNL/.github#160)
#
# `_STRICT_GUARD_BODY_RE` above deliberately excludes a bare `throw` and a
# 404, on the reasoning that "NotFoundException is not an authorisation
# guard". For a MULTI-TENANT codebase that reasoning inverts, and gate-7
# ended up ANTI-CORRELATED with the property it checks.
#
# OpenRegister's FlowService says why, in its own comment:
#
#     A flow the caller may not see raises the SAME exception as a flow that
#     does not exist. Distinguishing them would turn every read into an
#     oracle for enumerating other tenants' flow ids.
#
#     public function find(string $uuid): Flow {
#         $flow = $this->mapper->findByUuid($uuid);
#         if ($flow->belongsTo($this->activeOrganisation()) === false) {
#             throw new DoesNotExistException('No such flow');
#         }
#         return $flow;
#     }
#
# THAT IS THE GUARD. It is indistinguishable from a 404 on purpose, because
# a 403 here leaks the existence of another tenant's object. So gate-7
# flagged exactly the code that got tenancy right — and would have gone
# GREEN if the 404 were replaced with a 403, i.e. if the code were made to
# leak. `FlowController::state()` WAS a real IDOR, was fixed by routing
# through `FlowService::find()`, and gate-7 reported it identically before
# and after. A verdict that does not move when the defect does is not
# measuring the defect.
#
# The signal below is evidence-based in the same way Pattern 4a is: the
# collaborator's SOURCE is parsed, and what clears it is a comparison
# against a SESSION-DERIVED scope followed by a refusal. Both halves are
# required. A body that merely mentions `belongsTo` and never refuses is
# not a guard; a body that throws with no tenancy comparison is not seeded
# by THIS rule (it may still be seeded by the strict one, which is correct).
_TENANCY_SCOPE_RE = re.compile(
    r"->\s*belongsTo[A-Za-z0-9_]*\s*\("
    r"|->\s*(?:getActiveOrganisation|activeOrganisation|getActiveTenant"
    r"|activeTenant|currentOrganisation|currentTenant)\s*\("
    r"|->\s*apply(?:Organisation|Organization|Tenant)Filter\s*\("
    r"|\bMultiTenancyTrait\b"
)

# The refusal half. A tenancy comparison that leads to nothing is not a
# guard — it is a computed value nobody acted on.
_TENANCY_REFUSAL_RE = re.compile(
    r"\bthrow\b"
    r"|DoesNotExistException"
    r"|NotFoundException"
    r"|return\s*\[\s*\]"
    r"|return\s+null\b"
)


def _has_tenancy_guard(body: str) -> bool:
    """True when *body* compares against a session-derived tenant scope AND
    refuses on mismatch. Both halves required — see Pattern 5 above."""
    return bool(_TENANCY_SCOPE_RE.search(body) and _TENANCY_REFUSAL_RE.search(body))


# Typed property declarations and constructor-promoted properties:
#   private readonly ParticipationResponder $responder,
#   protected ?FooGuard $guard;
# Captures (ClassName, propertyName). Scalar/builtin types are filtered out by
# _COLLABORATOR_SKIP_TYPES so `private string $key` never becomes a lookup.
_PROPERTY_DECL_RE = re.compile(
    r"\b(?:private|protected|public)\s+(?:readonly\s+)?\??"
    r"([A-Za-z_][A-Za-z0-9_]*(?:\\[A-Za-z_][A-Za-z0-9_]*)*)\s+"
    r"\$([A-Za-z_][A-Za-z0-9_]*)"
)

_COLLABORATOR_SKIP_TYPES = frozenset(
    {
        "array", "bool", "boolean", "callable", "float", "int", "integer",
        "iterable", "mixed", "object", "string", "self", "static", "null",
        "readonly", "false", "true", "void",
    }
)

_CLASS_DECL_TEMPLATE = r"\b(?:abstract\s+|final\s+|readonly\s+)*class\s+%s\b"

# Per-repo index of `ClassName -> [path, ...]` under the app's lib/ tree, built
# lazily and cached. Bounded to lib/ so a scan never walks node_modules/vendor.
_CLASS_INDEX_CACHE: dict = {}
# Per-file cache of the strict guard-bearing method set of a collaborator class.
_COLLABORATOR_GUARD_CACHE: dict = {}


def _app_root_for(path: str):
    """Return the app root for *path* — the parent of its ``lib/`` directory.

    Gate-7 is only ever handed ``lib/Controller/*.php``, so the root is the
    directory containing the ``lib`` segment.  Returns ``None`` when there is
    no such segment (the caller then resolves no collaborators at all, which
    fails closed: unresolved means unguarded means flagged).
    """
    parts = os.path.abspath(path).split(os.sep)
    for i in range(len(parts) - 1, -1, -1):
        if parts[i] == "lib":
            return os.sep.join(parts[:i]) or os.sep
    return None


def _class_index(root: str) -> dict:
    """Map ``ClassName -> [file, ...]`` for every PHP file under ``root/lib``.

    PSR-4 basename indexing: the fleet's apps all name the file after the
    class.  Candidates are *verified* by the caller against an actual ``class
    <Name>`` declaration, so a basename collision cannot silently resolve to
    the wrong file.
    """
    cached = _CLASS_INDEX_CACHE.get(root)
    if cached is not None:
        return cached
    index: dict = {}
    lib_dir = os.path.join(root, "lib")
    for dirpath, dirnames, filenames in os.walk(lib_dir):
        dirnames[:] = [
            d for d in dirnames if d not in ("vendor", "node_modules", ".git")
        ]
        for fn in filenames:
            if fn.endswith(".php"):
                index.setdefault(fn[:-4], []).append(os.path.join(dirpath, fn))
    _CLASS_INDEX_CACHE[root] = index
    return index


def _strict_guard_methods(cleaned: str, src: str) -> set:
    """Names of methods in one class that reach a strict guard, transitively.

    Seeded with methods whose name is an authorisation predicate
    (``_GUARD_HELPER_NAME_RE``) or whose body carries a strict deny signal
    (``_STRICT_GUARD_BODY_RE``), then closed over same-class calls: a method
    that invokes a known guard-bearing method *before its first data mutation*
    becomes guard-bearing itself.  Iterated to a fixpoint, so a chain of any
    length is followed.
    """
    spans = list(_all_method_spans(cleaned))
    known: set = set()
    for name, body_start, body_end in spans:
        if _GUARD_HELPER_NAME_RE.match(name):
            known.add(name)
        elif _STRICT_GUARD_BODY_RE.search(src[body_start:body_end]):
            known.add(name)
        elif _has_tenancy_guard(src[body_start:body_end]):
            known.add(name)
    changed = True
    while changed:
        changed = False
        for name, body_start, body_end in spans:
            if name in known:
                continue
            if _calls_guard_helper_before_mutation(src[body_start:body_end], known):
                known.add(name)
                changed = True
    return known


_SCHEMA_SLUG_RE = re.compile(r"""schema:\s*['"]([a-z0-9][a-z0-9-]*)['"]|setSchema\s*\(\s*['"]([a-z0-9][a-z0-9-]*)['"]""")

_AUTHORISED_SCHEMAS_CACHE: dict = {}


def _schemas_with_authorization(root: str) -> set:
    """Slugs of every schema in *root* that DECLARES an ``authorization`` block.

    Reads the app's own register JSON — ``lib/Settings/*register*.json`` plus
    any ``lib/Settings/register.d/*.json`` fragments — and collects the slug of
    each schema carrying a non-empty ``authorization`` block, at the top level
    (where OpenRegister reads it) or under ``x-openregister``.

    Why this exists (measured, decidesk 2026-08-20).  Pattern 2b clears a
    routed method because its collaborator reaches OpenRegister's facade with
    RBAC left on, on the theory that OpenRegister then applies register RBAC.
    That theory holds ONLY where the target schema actually declares an
    authorization block: in OpenRegister an ABSENT block leaves the schema
    OPEN, so "reaches the facade" guards precisely nothing.

    ``ConflictOfInterestController``'s three ``#[NoAdminRequired]`` routes took
    a caller-supplied id straight into ``ConflictOfInterestService``, which has
    no caller scoping, against a ``conflict-of-interest`` schema declaring no
    authorization block at all — and gate-7 reported PASS. Any authenticated
    user could read any member's conflict declarations and record actions on
    them.

    Fails OPEN on an unreadable/absent register (returns the sentinel below),
    because a gate that cannot read the register must not start failing every
    app in the fleet on a file-layout difference; the seed test then behaves
    exactly as it did before this check existed.
    """
    cached = _AUTHORISED_SCHEMAS_CACHE.get(root)
    if cached is not None:
        return cached
    settings = os.path.join(root, "lib", "Settings")
    files = []
    if os.path.isdir(settings):
        for name in os.listdir(settings):
            if name.endswith(".json") and "register" in name.lower():
                files.append(os.path.join(settings, name))
        frag = os.path.join(settings, "register.d")
        if os.path.isdir(frag):
            files.extend(
                os.path.join(frag, n) for n in os.listdir(frag)
                if n.endswith(".json")
            )
    if not files:
        _AUTHORISED_SCHEMAS_CACHE[root] = None      # sentinel: unknown
        return None
    slugs: set = set()
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        schemas = (data.get("components") or {}).get("schemas") or {}
        for _name, body in schemas.items():
            if not isinstance(body, dict):
                continue
            # OpenRegister reads the top-level `authorization` block (gate 121
            # checks that spelling); `x-openregister.authorization` is kept
            # for the registers that carry it there.
            xo = body.get("x-openregister") or {}
            declared = body.get("authorization") or (
                xo.get("authorization") if isinstance(xo, dict) else None
            )
            if declared:
                slug = body.get("slug")
                if isinstance(slug, str) and slug:
                    slugs.add(slug)
    _AUTHORISED_SCHEMAS_CACHE[root] = slugs
    return slugs


def _or_clear_is_credible(class_file: str, src: str) -> bool:
    """Whether an OpenRegister-RBAC clear can be believed for *class_file*.

    True when the file names no schema at all (nothing to contradict the
    assumption), when the register cannot be read (fail-open, see above), or
    when at least one schema it names declares an authorization block.
    False when EVERY schema slug it names is declared WITHOUT one — there the
    facade applies no restriction and the clear would be imaginary.
    """
    root = _app_root_for(class_file)
    if root is None:
        return True
    authorised = _schemas_with_authorization(root)
    if authorised is None:
        return True
    # COMMENT-FREE SOURCE WITH STRINGS KEPT: `cleaned` blanks string literals,
    # so the slug would vanish and every class would look like it names none;
    # raw `src` would let a slug mentioned in a docblock make the clear look
    # credible — a security gate switched off by prose.
    scan = _strip_strings_and_comments(src, keep_strings=True)
    named = {a or b for a, b in _SCHEMA_SLUG_RE.findall(scan) if (a or b)}
    if not named:
        return True
    return bool(named & authorised)


def _or_delegating_methods(cleaned: str, guard_text: str) -> set:
    """Methods in this file that resolve their objects through OpenRegister.

    Pattern 2b's engine, shared by the same-class pass and the collaborator
    pass so both answer the question identically.

    Seeds on a body that calls the OR **facade** with RBAC left on, then closes
    transitively over same-class calls, because the facade is routinely wrapped
    several hops down — openbuild's ``schema()`` reaches it as
    ``findRuleSet() -> query() -> searchObjectsBySlug(..., _rbac: true)``.

    The caller is responsible for establishing that this file actually imports
    ``OCA\\OpenRegister\\…\\ObjectService``; without that check a local class
    named ObjectService would qualify.

    🔴 `_rbac: false` VETOES THE CLOSURE, NOT ONLY THE SEED — and it did not.

    The seed test has always withdrawn on `_rbac: false`. The CLOSURE below did
    not re-apply it, so a method that reached the facade through a helper kept
    the clear even though its own call turns OpenRegister's authorisation off.
    That was latent until the seed set grew to include a bare accessor.
    MEASURED on softwarecatalog `GebruikController::getGebruikenForDeelnemer`:

        GebruikService::getObjectService()   -> seeded (obtains the facade)
        GebruikService::getGebruiken()       -> calls it, so the closure added it
            ... searchObjectsPaginated(query: $options, _rbac: false,
                                       _multitenancy: false)

    and the controller above it cleared — on a query whose own arguments say
    OpenRegister is NOT authorising this fetch, which is exactly the case the
    leaf app must guard for itself. A widening that un-finds THAT is a
    regression, so the veto now applies wherever a name enters the set.
    """
    def _rbac_off(text: str) -> bool:
        return bool(_RBAC_DISABLED_RE.search(text))

    seeds: set = set()
    spans = list(_all_method_spans(cleaned))
    for name, body_start, body_end in spans:
        body = guard_text[body_start:body_end]
        if _OR_FACADE_CALL_RE.search(body) and not _rbac_off(body):
            seeds.add(name)
    changed = True
    while changed:
        changed = False
        for name, body_start, body_end in spans:
            if name in seeds:
                continue
            body = guard_text[body_start:body_end]
            if _rbac_off(body):
                continue
            if _calls_guard_helper_before_mutation(body, seeds):
                seeds.add(name)
                changed = True
    return seeds


# ---------------------------------------------------------------------------
# Pattern 4c — the delegation chain is longer than ONE class, and part of it
#              lives in a TRAIT
# ---------------------------------------------------------------------------
#
# `_collaborator_guard_methods` reads the immediate collaborator's own file and
# stops there. That is one hop, and the fleet's real chains are three:
#
#     procest  TemplateController::activate
#         -> TemplateLibraryService::activateTemplate
#         -> SettingsService::getObjectService()
#         -> OpenRegister\Service\ObjectService
#
#     zaakafhandelapp  ZakenController::index
#         -> ZaakAfhandelApp\Service\ObjectService::getResultArrayForRequest
#         -> MapperService::getOpenRegisters()
#         -> OpenRegister\Service\ObjectService
#
# The middle class names OpenRegister nowhere, so a one-hop pass sees an
# ordinary app service and reports the controller as unguarded — for a
# delegation ADR-022 tells the app to write.
#
# ⚠️ AND A WIDER TYPE MATCH DOES NOT REACH IT. The obvious alternative — accept
# a collaborator whose declared type IS OpenRegister's ObjectService — fails on
# the shape the fleet actually ships: procest's accessors are declared
# `getObjectService(): ?object` and zaakafhandelapp's `getOpenRegisters():
# ?\OCA\OpenRegister\Service\ObjectService`, so the type on the property is
# `object` or absent. What generalises is following the CALL, bounded.
#
# TRAITS ARE PART OF THE SAME PROBLEM. procest puts its OpenRegister bridge in
# `use SearchesObjects;` — 89 classes — and a trait's methods are callable as
# `$this->method()` while living in a different file entirely, so every span
# scan in this module is blind to them.
#
# BOUNDED, and the bound is the point:
#   * depth 3 — measured against the two chains above, which are the longest in
#     the fleet. An unbounded walk would eventually reach some class that names
#     OpenRegister and clear everything above it.
#   * a cycle stack, so `A -> B -> A` terminates.
#   * a resolved file only — an unresolvable type or trait contributes nothing,
#     and the routed method keeps its finding. That is the fail-closed
#     direction and it is why this widening cannot go green on ignorance.
#   * every hop still requires the hop's OWN file to name OpenRegister's
#     ObjectService in CODE (comments stripped), and an `_rbac: false` anywhere
#     on the seeding call still withdraws the clear.
_OR_DELEGATION_MAX_DEPTH = 3

# Per-(file, depth) cache of the transitively OR-delegating method names.
_OR_DELEGATION_CACHE: dict = {}

# The first type declaration in the file. Everything before it is a namespace
# import; a `use X;` AFTER it is a trait composition. Distinguishing the two by
# position is what keeps `use OCP\IRequest;` out of the trait resolver.
_TYPE_DECL_RE = re.compile(r"\b(?:class|trait|interface|enum)\s+[A-Za-z_]")

# `use SearchesObjects;` / `use A, B;` inside a class body. Deliberately
# unqualified-only: a trait imported by FQCN also carries a top-of-file `use`,
# which the class index resolves by short name anyway.
_TRAIT_USE_RE = re.compile(
    r"\buse\s+([A-Za-z_][A-Za-z0-9_]*(?:\s*,\s*[A-Za-z_][A-Za-z0-9_]*)*)\s*;"
)


# ``(root, short, kind) -> [file, ...]``. The transitive pass asks the same
# question many times over one repo; without this the walk re-reads and
# re-cleans every candidate file on every hop.
_TYPE_RESOLVE_CACHE: dict = {}


def _resolve_type_files(short: str, path: str, kind: str = "class") -> list:
    """Files under the app's ``lib/`` that actually declare ``<kind> <short>``.

    Shared by the collaborator and trait resolvers so both answer "which file
    is this?" identically. An unresolvable name yields ``[]``, which is the
    fail-closed answer everywhere it is used.
    """
    root = _app_root_for(path)
    if root is None:
        return []
    key = (root, short, kind)
    declaring = _TYPE_RESOLVE_CACHE.get(key)
    if declaring is None:
        decl_re = re.compile(r"\b(?:abstract\s+|final\s+|readonly\s+)*"
                             + kind + r"\s+" + re.escape(short) + r"\b")
        declaring = []
        for candidate in _class_index(root).get(short, []):
            try:
                with open(candidate, encoding="utf-8") as fh:
                    csrc = fh.read()
            except OSError:
                continue
            if decl_re.search(_strip_strings_and_comments(csrc)):
                declaring.append(candidate)
        _TYPE_RESOLVE_CACHE[key] = declaring
    # The self-exclusion is per CALLER, so it must not be cached with the
    # declaring set: the same class is "self" for one caller and a resolvable
    # collaborator for the next.
    here = os.path.abspath(path)
    return [c for c in declaring if os.path.abspath(c) != here]


def _trait_files(cleaned: str, path: str) -> list:
    """Files declaring the traits this class composes with ``use <Trait>;``."""
    decl = _TYPE_DECL_RE.search(cleaned)
    if decl is None:
        return []
    out = []
    for m in _TRAIT_USE_RE.finditer(cleaned, decl.end()):
        for name in (n.strip() for n in m.group(1).split(",")):
            if not name:
                continue
            out.extend(_resolve_type_files(name, path, kind="trait"))
    return out


def _or_delegating_methods_deep(class_file: str, depth: int,
                                stack: frozenset = frozenset()) -> set:
    """Methods of *class_file* that reach OpenRegister's facade within *depth* hops.

    Depth 0 is exactly :func:`_or_delegating_methods` — the class's own bodies,
    gated on the class's own file naming OpenRegister's ObjectService. Each
    further hop adds: the OR-delegating methods of a RESOLVED typed
    collaborator, reachable as ``$this-><prop>-><method>(``; and those of a
    RESOLVED composed trait, reachable as ``$this-><method>(``. The result is
    then closed over same-class calls, so an internal helper chain of any
    length inside one file is followed as it already was.
    """
    absolute = os.path.abspath(class_file)
    key = (absolute, depth)
    cached = _OR_DELEGATION_CACHE.get(key)
    if cached is not None:
        return cached
    if absolute in stack:
        return set()          # cycle — contributes nothing, fails closed
    try:
        with open(class_file, encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        _OR_DELEGATION_CACHE[key] = set()
        return set()
    cleaned = _strip_strings_and_comments(src)
    gsrc = _guard_source(src, cleaned)
    result: set = set()
    # This file's own reach, gated on this file naming OpenRegister in CODE.
    if _OR_IMPORT_RE.search(_strip_strings_and_comments(src, keep_strings=True)):
        result |= _or_delegating_methods(cleaned, gsrc)
    if depth > 0:
        deeper = stack | {absolute}
        # Composed traits: their methods are called as `$this->method(`, so
        # they join this class's own name set directly.
        for trait_file in _trait_files(cleaned, class_file):
            result |= _or_delegating_methods_deep(trait_file, depth - 1, deeper)
        # Typed collaborators: their methods are called as
        # `$this-><prop>-><method>(`, so they need the property name.
        child_map: dict = {}
        for type_name, prop in _PROPERTY_DECL_RE.findall(cleaned):
            short = type_name.rsplit("\\", 1)[-1]
            if short.lower() in _COLLABORATOR_SKIP_TYPES:
                continue
            for candidate in _resolve_type_files(short, class_file):
                child = _or_delegating_methods_deep(candidate, depth - 1, deeper)
                if child:
                    child_map.setdefault(prop, set()).update(child)
        if child_map:
            for name, body_start, body_end in _all_method_spans(cleaned):
                if name in result:
                    continue
                body = gsrc[body_start:body_end]
                # `_rbac: false` withdraws the clear at EVERY hop, not only at
                # the seed — see the note in `_or_delegating_methods`.
                if _RBAC_DISABLED_RE.search(body):
                    continue
                if _calls_collaborator_guard_before_mutation(body, child_map):
                    result.add(name)
    if result:
        spans = list(_all_method_spans(cleaned))
        changed = True
        while changed:
            changed = False
            for name, body_start, body_end in spans:
                if name in result:
                    continue
                body = gsrc[body_start:body_end]
                if _RBAC_DISABLED_RE.search(body):
                    continue
                if _calls_guard_helper_before_mutation(body, result):
                    result.add(name)
                    changed = True
    _OR_DELEGATION_CACHE[key] = result
    return result


# Nested collaborator delegation (openregister gate 7, 23 Dec 2026). A
# collaborator often does not hold the guard itself but delegates it one more
# class out: openregister's `ArchivalListViews::refuseListsRead()` and
# `ArchivalReviewAssignments::assignReviewerFor()` both open with
# `$this->access->checkArchivistRole()`, whose 403 arm is the real guard. The
# controller reaches them as `$this->desks->views->refuseListsRead()`. Each
# extra hop follows a RESOLVED type only, read from its own source, and the
# depth is bounded, so an unresolvable link still fails closed.
_COLLABORATOR_MAX_DEPTH = 2

# A public property of a collaborator, read as `$this->a->b->method()`. Only
# PUBLIC properties form a chain: a private one cannot be reached from outside.
_PUBLIC_PROPERTY_DECL_RE = re.compile(
    r"\bpublic\s+(?:readonly\s+)?\??"
    r"([A-Za-z_][A-Za-z0-9_]*(?:\\[A-Za-z_][A-Za-z0-9_]*)*)\s+"
    r"\$([A-Za-z_][A-Za-z0-9_]*)"
)


def _collaborator_guard_methods(class_file: str, depth: int = 0) -> set:
    """Guard-bearing method names declared by the class in *class_file*.

    At *depth* 0 these are its strict in-body guards (plus the OpenRegister
    delegation below). At *depth* > 0 a method also counts when it calls a
    guard of one of the class's OWN resolved collaborators before its first
    write, closed over same-class calls.
    """
    cache_key = (class_file, depth)
    cached = _COLLABORATOR_GUARD_CACHE.get(cache_key)
    if cached is not None:
        return cached
    try:
        with open(class_file, encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        _COLLABORATOR_GUARD_CACHE[cache_key] = set()
        return set()
    cleaned = _strip_strings_and_comments(src)
    # `.github#365`: a collaborator whose only "guard" is a `no user -> 401`
    # preamble (decidesk's `citizenAction()` is the measured example) must not
    # seed a delegation chain either — the defect is the same one call-hop away.
    gsrc = _guard_source(src, cleaned)
    result = _strict_guard_methods(cleaned, gsrc)
    # Pattern 2b, one class out. A controller routinely reaches OpenRegister
    # through an injected service rather than calling the facade itself —
    # openbuild's `RulesController::evaluate` delegates to
    # `RuleEngineService::evaluate`, whose own docblock reads "@throws ... not
    # found / NOT OWNED" and which resolves via `searchObjectsBySlug(...,
    # _rbac: true)`. Without this the same delegation clears from a private
    # helper but not from a collaborator, which is an arbitrary distinction.
    #
    # Gated on the collaborator's OWN file naming OpenRegister's ObjectService.
    #
    # Read from COMMENT-FREE SOURCE WITH STRINGS KEPT. `cleaned` blanks string
    # literals, so the container form vanished from it and every
    # container-resolved file was silently missed. Raw `src` would fix that and
    # introduce a worse bug: a class merely NAMED in a docblock would qualify
    # the file — a security gate switched off by prose.
    #
    # `_or_delegating_methods_deep` is the same question asked to a bounded
    # depth (Pattern 4c): depth 0 is the previous behaviour exactly, and each
    # further hop follows a RESOLVED collaborator or composed trait. It carries
    # its own `_OR_IMPORT_RE` gate per hop, so the check that used to guard the
    # call now lives inside it.
    # An OpenRegister-RBAC clear is only credible when the schema this class
    # actually names declares an `authorization` block — an ABSENT block leaves
    # the schema OPEN, so "reaches the facade" would guard nothing. See
    # `_schemas_with_authorization` for the measured decidesk case.
    if _or_clear_is_credible(class_file, src):
        result = result | _or_delegating_methods_deep(
            class_file, _OR_DELEGATION_MAX_DEPTH
        )
    if depth > 0:
        # Seed the cache first: a collaborator cycle (A holds B, B holds A)
        # then reads the partial answer instead of recursing forever.
        _COLLABORATOR_GUARD_CACHE[cache_key] = result
        nested = _collaborator_guard_map(cleaned, class_file, depth - 1)
        if nested:
            result = result | _delegated_guard_methods(cleaned, gsrc, nested)
    _COLLABORATOR_GUARD_CACHE[cache_key] = result
    return result


# An interface-typed collaborator (``private readonly FooGuardInterface
# $guard``) names no class, so the resolver above found nothing and every
# routed method delegating to it kept its finding. Apps that put their
# services behind ``Kernel/Contracts`` interfaces (decidiq: 15 of 20 gate-7
# findings on main, 15 Dec 2026, every one guarded in the implementation) were
# failed for the indirection, not for a missing guard.
#
# The interface is resolved to its implementation only when that is
# UNAMBIGUOUS: exactly one class under the app's lib/ declares
# ``implements ... <Interface>``. Two or more implementers (or none) resolve
# to nothing, which keeps the finding: the gate cannot tell which one the
# container injects, and guessing would clear on the weaker one.
_IMPLEMENTERS_CACHE: dict = {}


def _interface_implementer_files(short: str, path: str, index: dict) -> list:
    """The single class file implementing interface *short*, or ``[]``."""
    root = _app_root_for(path)
    if root is None:
        return []
    key = (root, short)
    cached = _IMPLEMENTERS_CACHE.get(key)
    if cached is not None:
        return cached
    iface_re = re.compile(r"\binterface\s+" + re.escape(short) + r"\b")
    impl_re = re.compile(
        r"\bclass\s+[A-Za-z_][A-Za-z0-9_]*[^{;]*?\bimplements\s+[^{]*?"
        r"(?<![A-Za-z0-9_])" + re.escape(short) + r"(?![A-Za-z0-9_])"
    )
    is_interface = False
    for candidate in index.get(short, []):
        try:
            with open(candidate, encoding="utf-8") as fh:
                if iface_re.search(_strip_strings_and_comments(fh.read())):
                    is_interface = True
        except OSError:
            continue
    found = []
    if is_interface:
        for files in index.values():
            for candidate in files:
                try:
                    with open(candidate, encoding="utf-8") as fh:
                        csrc = fh.read()
                except OSError:
                    continue
                if short not in csrc:
                    continue
                if impl_re.search(_strip_strings_and_comments(csrc)):
                    found.append(candidate)
    result = found if len(found) == 1 else []
    _IMPLEMENTERS_CACHE[key] = result
    return result


def _collaborator_class_files(short: str, path: str, index: dict,
                              decl_re) -> list:
    """Files declaring class *short*, else the sole implementer of interface *short*."""
    here = os.path.abspath(path)
    out = []
    for candidate in index.get(short, []):
        if os.path.abspath(candidate) == here:
            continue
        try:
            with open(candidate, encoding="utf-8") as fh:
                csrc = fh.read()
        except OSError:
            continue
        if decl_re.search(_strip_strings_and_comments(csrc)):
            out.append(candidate)
    if not out:
        out = [c for c in _interface_implementer_files(short, path, index)
               if os.path.abspath(c) != here]
    return out


def _collaborator_guard_map(cleaned: str, path: str,
                            depth: int = _COLLABORATOR_MAX_DEPTH) -> dict:
    """Map ``propertyName -> {guard method names}`` for this class's collaborators.

    Reads the typed constructor-promoted properties and property declarations,
    resolves each type to a real file under the app's ``lib/`` tree, confirms
    the file actually declares that class, and parses it for guard-bearing
    methods.  A type that cannot be resolved contributes nothing — the routed
    method then stays flagged, which is the fail-closed direction.

    With *depth* > 0 two more shapes resolve, each one resolved hop at a time:
    a collaborator method that delegates to ITS collaborator's guard, and a
    property chain through a collaborator's PUBLIC property, keyed
    ``"desks->access"`` for ``$this->desks->access->checkArchivistRole()``.
    """
    root = _app_root_for(path)
    if root is None:
        return {}
    index = _class_index(root)
    out: dict = {}
    for type_name, prop in _PROPERTY_DECL_RE.findall(cleaned):
        short = type_name.rsplit("\\", 1)[-1]
        if short.lower() in _COLLABORATOR_SKIP_TYPES:
            continue
        guards: set = set()
        decl_re = re.compile(_CLASS_DECL_TEMPLATE % re.escape(short))
        for candidate in _collaborator_class_files(short, path, index, decl_re):
            guards |= _collaborator_guard_methods(candidate, depth)
            if depth > 0:
                for sub, sub_guards in _public_property_guard_map(
                    candidate, depth - 1
                ).items():
                    out.setdefault(prop + "->" + sub, set()).update(sub_guards)
        if guards:
            out.setdefault(prop, set()).update(guards)
    return out


def _public_property_guard_map(class_file: str, depth: int) -> dict:
    """``{publicProperty: {guard methods}}`` for the class in *class_file*."""
    try:
        with open(class_file, encoding="utf-8") as fh:
            ccleaned = _strip_strings_and_comments(fh.read())
    except OSError:
        return {}
    public = {prop for _t, prop in _PUBLIC_PROPERTY_DECL_RE.findall(ccleaned)}
    if not public:
        return {}
    nested = _collaborator_guard_map(ccleaned, class_file, depth)
    return {prop: guards for prop, guards in nested.items() if prop in public}


def _collaborator_method_bodies(cleaned: str, path: str) -> dict:
    """Map ``propertyName -> {methodName: body}`` for this class's collaborators.

    The read-only twin of :func:`_collaborator_guard_map`, resolving types the
    same way and for the same reason: `#398`'s clause-2 exemption must READ the
    callee, never infer it from a name. An unresolvable type contributes
    nothing, so the routed method keeps its veto — the fail-closed direction.

    Needed because the sanitiser false positive also occurs ONE HOP OUT.
    Measured on openregister `UserController::updateMe`, which is correctly
    scoped (`updateUserProperties(user: $currentUser, data: $sanitizedData)`)
    yet was vetoed by `$this->securityService->sanitizeInput(input: $value)`.
    Restricting the exemption to same-class `$this->helper()` would have left
    that one — and it was a false positive this change itself created, by
    tainting the `foreach` variable that reaches the sanitiser.
    """
    root = _app_root_for(path)
    if root is None:
        return {}
    index = _class_index(root)
    out: dict = {}
    for type_name, prop in _PROPERTY_DECL_RE.findall(cleaned):
        short = type_name.rsplit("\\", 1)[-1]
        if short.lower() in _COLLABORATOR_SKIP_TYPES:
            continue
        decl_re = re.compile(_CLASS_DECL_TEMPLATE % re.escape(short))
        for candidate in index.get(short, []):
            if os.path.abspath(candidate) == os.path.abspath(path):
                continue
            try:
                with open(candidate, encoding="utf-8") as fh:
                    csrc = fh.read()
            except OSError:
                continue
            ccleaned = _strip_strings_and_comments(csrc)
            if not decl_re.search(ccleaned):
                continue
            bodies = _class_method_bodies(ccleaned, csrc)
            if bodies:
                out.setdefault(prop, {}).update(bodies)
    return out


def _calls_collaborator_guard_before_mutation(body: str, guard_map: dict) -> bool:
    """True when *body* calls ``$this-><prop>-><guard>(`` before its first write.

    *guard_map* comes from :func:`_collaborator_guard_map`, so every method
    named here was read out of the collaborator's own source — this is a
    resolved delegation, not a naming convention.
    """
    if not guard_map:
        return False
    mutation = _MUTATION_RE.search(body)
    mutation_pos = mutation.start() if mutation is not None else None
    for prop, methods in guard_map.items():
        for method in methods:
            chain = r"\s*->\s*".join(re.escape(p) for p in prop.split("->"))
            call_re = re.compile(
                r"\$this\s*->\s*" + chain + r"\s*->\s*"
                + re.escape(method) + r"\s*\("
            )
            for m in call_re.finditer(body):
                if mutation_pos is None or m.start() < mutation_pos:
                    return True
    return False


def _delegated_guard_methods(cleaned: str, src: str, guard_map: dict) -> set:
    """Same-class methods that reach a guard through *any* resolved route.

    Seed = strict in-body guards (``_strict_guard_methods``) plus methods that
    delegate straight to a resolved collaborator guard; then closed over
    same-class calls to a fixpoint.  This is what clears decidesk's
    ``validateProposal`` → ``approveProposal`` → ``applyProposalDecision`` →
    ``$this->responder->staffAction()`` three-hop chain.
    """
    spans = list(_all_method_spans(cleaned))
    known = _strict_guard_methods(cleaned, src)
    for name, body_start, body_end in spans:
        if name in known:
            continue
        if _calls_collaborator_guard_before_mutation(src[body_start:body_end], guard_map):
            known.add(name)
    changed = True
    while changed:
        changed = False
        for name, body_start, body_end in spans:
            if name in known:
                continue
            if _calls_guard_helper_before_mutation(src[body_start:body_end], known):
                known.add(name)
                changed = True
    return known


# Local-instance collaborators (openregister gate 7, 23 Dec 2026). A controller
# that splits its work into per-request helpers does not inject them; it
# builds one in the method body and calls it there:
#
#     $statistics = new DeletedStatistics(services: $this->services);
#     ... $statistics->deletedCounts() ...
#
#     $calls = $this->brokerCalls();            // private function brokerCalls(): CredentialBrokerCalls
#     return $calls->brokered(...);
#
#     (new DeletedListing(...))->listing(...)
#
# Pattern 4 only reads typed PROPERTIES, so every one of these stayed flagged
# however well the helper guards. The type is taken from the `new` expression
# itself, or from the DECLARED return type of a same-class factory, resolved to
# a real file exactly as a property type is. A variable assigned more than
# once, or from anything else, resolves to nothing (fail closed).
#
# Inside OpenRegister a local helper method also counts when it reads through
# OR's RBAC-enforcing data layer (ObjectService or a *Mapper), closed over
# same-class calls: the rule `_collect_guard_helpers` already applies to a
# same-class helper, one class out. Unlike that rule it is VETOED by a literal
# `_rbac: false` anywhere in the method, so a helper that switches RBAC off
# clears nothing.
_LOCAL_NEW_ASSIGN_RE = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*new\s+\\?"
    r"([A-Za-z_][A-Za-z0-9_]*(?:\\[A-Za-z_][A-Za-z0-9_]*)*)\s*\("
)
_LOCAL_FACTORY_ASSIGN_RE = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\$this\s*->\s*"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*\(\s*\)\s*;"
)
_LOCAL_ANY_ASSIGN_TEMPLATE = r"\$%s\s*(?:=(?!=)|\.=|\?\?=)"
_INLINE_NEW_CALL_RE = re.compile(
    r"\(\s*new\s+\\?([A-Za-z_][A-Za-z0-9_]*(?:\\[A-Za-z_][A-Za-z0-9_]*)*)\s*\("
)
_FACTORY_RETURN_TEMPLATE = (
    r"\bfunction\s+%s\s*\(\s*\)\s*:\s*\\?"
    r"([A-Za-z_][A-Za-z0-9_]*(?:\\[A-Za-z_][A-Za-z0-9_]*)*)\b"
)
_LOCAL_GUARD_CACHE: dict = {}


def _or_rbac_reading_methods(class_file: str) -> set:
    """OpenRegister only: methods of *class_file* reading through OR's RBAC data layer."""
    try:
        with open(class_file, encoding="utf-8") as fh:
            cleaned = _strip_strings_and_comments(fh.read())
    except OSError:
        return set()
    if not _OR_NAMESPACE_RE.search(cleaned):
        return set()
    spans = list(_all_method_spans(cleaned))
    vetoed = {name for name, s, e in spans
              if _RBAC_DISABLED_RE.search(cleaned[s:e])}
    seeds = {name for name, s, e in spans
             if name not in vetoed and _OR_RBAC_ACCESS_RE.search(cleaned[s:e])}
    changed = True
    while changed:
        changed = False
        for name, s, e in spans:
            if name in seeds or name in vetoed:
                continue
            if _calls_guard_helper_before_mutation(cleaned[s:e], seeds):
                seeds.add(name)
                changed = True
    return seeds


def _local_type_guards(type_name: str, path: str) -> set:
    """Guard-bearing methods of class *type_name*, resolved from *path*'s app."""
    short = type_name.rsplit("\\", 1)[-1]
    if short.lower() in _COLLABORATOR_SKIP_TYPES:
        return set()
    key = (os.path.abspath(path), short)
    cached = _LOCAL_GUARD_CACHE.get(key)
    if cached is not None:
        return cached
    root = _app_root_for(path)
    guards: set = set()
    if root is not None:
        index = _class_index(root)
        decl_re = re.compile(_CLASS_DECL_TEMPLATE % re.escape(short))
        for candidate in _collaborator_class_files(short, path, index, decl_re):
            guards |= _collaborator_guard_methods(candidate, _COLLABORATOR_MAX_DEPTH)
            guards |= _or_rbac_reading_methods(candidate)
    _LOCAL_GUARD_CACHE[key] = guards
    return guards


def _calls_local_collaborator_guard_before_mutation(body: str, cleaned: str,
                                                    path: str) -> bool:
    """True when *body* calls a guard of a helper it builds itself, before its first write."""
    mutation = _MUTATION_RE.search(body)
    limit = mutation.start() if mutation is not None else len(body)

    def _guarded_call(receiver_re: str, guards: set, start: int) -> bool:
        for method in guards:
            call_re = re.compile(receiver_re + r"\s*->\s*" + re.escape(method) + r"\s*\(")
            m = call_re.search(body, start)
            if m is not None and m.start() < limit:
                return True
        return False

    local_types: dict = {}
    for m in _LOCAL_NEW_ASSIGN_RE.finditer(body):
        local_types.setdefault(m.group(1), []).append((m.group(2), m.end()))
    for m in _LOCAL_FACTORY_ASSIGN_RE.finditer(body):
        ret = re.search(_FACTORY_RETURN_TEMPLATE % re.escape(m.group(2)), cleaned)
        if ret is not None:
            local_types.setdefault(m.group(1), []).append((ret.group(1), m.end()))
    for var, assigned in local_types.items():
        # One assignment only: a reassigned variable has no single type.
        if len(assigned) != 1:
            continue
        if len(re.findall(_LOCAL_ANY_ASSIGN_TEMPLATE % re.escape(var), body)) != 1:
            continue
        type_name, end = assigned[0]
        guards = _local_type_guards(type_name, path)
        if guards and _guarded_call(r"\$" + re.escape(var) + r"\b", guards, end):
            return True
    for m in _INLINE_NEW_CALL_RE.finditer(body):
        close = _matching_close(body, m.start())
        if close == -1:
            continue
        guards = _local_type_guards(m.group(1), path)
        tail = re.match(r"\s*->\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(", body[close + 1:])
        if guards and tail is not None and tail.group(1) in guards and m.start() < limit:
            return True
    return False


# ---------------------------------------------------------------------------
# Pattern 2 — OpenRegister data-layer RBAC delegation (ADR-022)
# ---------------------------------------------------------------------------

# Inside the OpenRegister app, ANY data-layer access (ObjectService or any
# ``*Mapper``) equates to per-object authorisation, because every one of those
# fetches runs OR's own RBAC.
_OR_NAMESPACE_RE = re.compile(r"\bnamespace\s+OCA\\OpenRegister\b")

# ---------------------------------------------------------------------------
# Pattern 2b — OpenRegister RBAC delegation FROM A LEAF APP (ADR-022)
# ---------------------------------------------------------------------------
#
# Pattern 2 used to be scoped to ``OCA\OpenRegister`` on the reasoning that a
# consumer app "merely calling" ObjectService should still guard for itself.
# That contradicted ADR-022, which is explicit that apps consume OpenRegister's
# abstractions *including RBAC on data* — so the fleet was told to delegate and
# then failed a gate for delegating. Measured 2026-08-14: 6 findings on
# openbuild and 50 on pipelinq, and every openbuild one resolved through
# ``searchObjectsBySlug(..., _rbac: true)``, with RuleEngineService's own
# docblock reading "@throws … not found / NOT OWNED".
#
# So a leaf app MAY rely on OpenRegister for per-object authorisation. The
# clear is deliberately narrower than Pattern 2's, on two axes, because the
# thing that must not be masked is a leaf app's own unguarded data layer:
#
#   1. It matches the OpenRegister FACADE ONLY — ``objectService`` /
#      ``ObjectService``. A bare ``*Mapper`` does NOT clear a leaf app: in
#      OpenRegister a mapper IS the RBAC-enforcing layer, but in a leaf app
#      ``$this->invoiceMapper->`` is that app's own storage and carries no
#      OR authorisation whatsoever. This is the "with the exception of when
#      they have their own services" half of the rule.
#   2. It requires the file to actually IMPORT OpenRegister's ObjectService.
#      A local class that happens to be named ObjectService clears nothing.
#
# And it is withdrawn when the call turns RBAC OFF: ``_rbac: false`` is the
# app saying, in code, that OR is not authorising this fetch — at which point
# the delegation the clear rests on does not exist.
#
# Two ways a file can name OpenRegister's ObjectService, and both count:
#
#   use OCA\OpenRegister\Service\ObjectService;              — the import
#   $this->container->get('OCA\OpenRegister\Service\ObjectService')
#
# The second is not a stylistic variant. A leaf app cannot hard-depend on a
# class from an app that may not be installed, so resolving it lazily out of
# the container is the CORRECT shape — and it is the majority shape: measured
# on pipelinq 2026-08-14, 75 of 160 service files resolve it that way against
# 11 that import it. Recognising only the import declared those 75 unguarded,
# which is how this gate reported 50 findings against an app that delegates.
# ⚠️ AND THE CONTRACT SPELLING COUNTS TOO — `ObjectServiceInterface`.
#
# `ObjectService\b` does NOT match `ObjectServiceInterface`: `\b` needs a
# non-word character after the `e`, and `I` is a word character. So the moment
# a repo adopted ADR-084 and replaced the container-string lookup with
#
#     use OCA\OpenRegister\Contract\ObjectServiceInterface;
#
# the delegation this pattern exists to recognise became invisible, and the
# gate reported the app as unguarded for doing exactly what the ADR told it to
# do. MEASURED 2026-08-16 on real `origin/development` trees: decidesk went
# **5 -> 12 with no controller edit**, and adding `(?:Interface)?` puts it back
# to 5. This is the third `\b`-against-an-identifier-fragment defect this fleet
# has paid for, and all three failed in the same direction — silently, toward
# "no match". See `ObjectServiceInterfaceIsTheSameContract` in
# test_check_no_admin_idor.py, which pins both halves: the interface spelling
# must match, and `ObjectServiceHelper` / a leaf app's own `ObjectService`
# still must not.
#
# ⚠️ AND A THIRD SPELLING EXISTED ALL ALONG — THE TYPE-POSITION FQCN.
#
# The two alternatives this pattern used to carry were `use <FQCN>;` and a
# QUOTED `'<FQCN>'`. Neither matches the file that skips the import and writes
# the fully-qualified name where the type goes:
#
#     private readonly \OCA\OpenRegister\Contract\ObjectServiceInterface $svc,
#     $this->container->get(\OCA\OpenRegister\Service\ObjectService::class)
#
# Both name OpenRegister's ObjectService as unambiguously as an import does,
# and the pattern's own stated question — "does this file name OpenRegister's
# ObjectService?" — is answered yes by all three. So the three alternatives
# collapse into one: the FQCN itself, wherever it appears in code.
#
# `\\{1,2}` covers the single backslash of source position and the escaped
# double backslash of a single-quoted PHP string; the interior
# `(?:[A-Za-z0-9_]+\\{1,2})*` covers `Service\`, `Contract\` and any future
# sub-namespace. The trailing `\b` is what keeps `ObjectServiceHelper` and
# `ObjectServiceInterfaceFactory` out.
#
# THE ANCHOR IS THE SAFETY, AND IT IS UNCHANGED: every alternative still
# begins `OCA\OpenRegister\`, so a leaf app's own `OCA\Foo\Service\
# ObjectService` — which is that app's OWN storage and carries no OR
# authorisation — still contributes nothing. And the caller passes
# COMMENT-FREE source, so a class merely named in a docblock cannot qualify a
# file: a security gate must not be switchable off by prose.
_OR_IMPORT_RE = re.compile(
    r"\bOCA\\{1,2}OpenRegister\\{1,2}(?:[A-Za-z0-9_]+\\{1,2})*"
    r"ObjectService(?:Interface)?\b"
)

# The OR facade only. Note the absence of a ``*Mapper`` alternative: that is
# the whole point of this pattern versus Pattern 2.
#
# `getObjectService()` is the accessor wrapping the container lookup, so the
# call site reads `$this->getObjectService()->findAll(...)`. Matching only a
# property would miss every container-resolved app. Safe because the file must
# ALSO name OpenRegister's ObjectService (see _OR_IMPORT_RE).
#
# ⚠️ AND IT MISSED THE TWO SHAPES THE FLEET ACTUALLY WRITES MOST.
#
# The three alternatives above all require the facade to be the RECEIVER of
# the very next `->`. That is one way to reach it, and it is not the common
# one. Measured 2026-08-16 on `origin/development`:
#
#   zaakafhandelapp  lib/Service/ObjectService.php
#       $orService = $this->mapperService->getOpenRegisters();   // then used
#   procest          lib/Service/SettingsService.php
#       return $this->container->get('OCA\OpenRegister\Service\ObjectService');
#   procest          89 classes
#       $objectService = $this->settingsService->getObjectService();
#       $this->searchObjectsAsArrays($objectService, …)          // PASSED ON
#
# In every one of these the code has OBTAINED OpenRegister's facade — which is
# the question this pattern asks — and then assigned it, returned it, or handed
# it to a helper instead of dereferencing it in place. Requiring the trailing
# `->` answered a narrower question than the one the pattern is named for, and
# answered it "no".
#
# So a CONTAINER RESOLUTION of OpenRegister's ObjectService is added — that is
# the app naming the class it is obtaining, in code — and the reach of an
# ACCESSOR is left to the transitive pass to establish from the accessor's own
# BODY rather than from its name.
#
# 🔴 AND THE NAME MUST NOT BE ENOUGH, WHICH THIS CHANGE LEARNED THE HARD WAY.
# A first version added `->getObjectService()` (no trailing `->`) as an
# alternative here, and the package's own acceptance matrix caught it:
# `comment-silenced-guard/planted` — `.github#373`'s planted defect — is a
# SERVICE LOCATOR called `getObjectService()` whose body is
#
#     if (!class_exists('\OCA\OpenRegister\Service\ObjectService')) { throw … }
#     return $this->themes;                       // a LOCAL service
#
# It names OpenRegister and returns something else entirely. Matching the
# accessor by name cleared `ThemeController::show`, and the fixture went from
# naming its planted method to naming a different one. The rule that survives
# is the one the rest of this module already applies to collaborators: READ THE
# CALLEE, never infer it from what it is called.
#
# What is NOT relaxed either: `->objectService` and `$objectService` still
# require the arrow, because those are NAMES and a name alone is not a call.
#
# The safety is unchanged and it is upstream of this pattern: a clear also
# requires the FILE to name `OCA\OpenRegister\…\ObjectService` in code
# (`_OR_IMPORT_RE`), and an explicit `_rbac: false` still withdraws it.
_OR_CONTAINER_GET_RE = re.compile(
    r"->\s*get\s*\(\s*(?:id\s*:\s*)?['\"]?\\{0,2}OCA\\{1,2}OpenRegister\\{1,2}"
    r"(?:[A-Za-z0-9_]+\\{1,2})*ObjectService(?:Interface)?\b"
)

_OR_FACADE_CALL_RE = re.compile(
    r"->\s*objectService\s*->"
    r"|\$objectService\s*->"
    r"|->\s*getObjectService\s*\(\s*\)\s*->"
    r"|" + _OR_CONTAINER_GET_RE.pattern
)

# ``_rbac: false`` (or ``_rbac : FALSE``) anywhere in the call — the app has
# explicitly opted out of the authorisation it would otherwise be delegating.
# ``_multitenancy: false`` is deliberately NOT disqualifying: a system-wide
# register is a legitimate shape (openbuild's rules register is one) and it is
# RBAC, not multitenancy, that answers "may this caller have this object".
_RBAC_DISABLED_RE = re.compile(r"_rbac\s*:\s*false\b", re.IGNORECASE)

# Data access routed through OR's RBAC-enforcing layer: the ObjectService
# facade or any ``*Mapper``.  Every fetch/save on these enforces register
# RBAC + multitenancy, so per-object authz is delegated by design.
_OR_RBAC_ACCESS_RE = re.compile(
    r"->\s*objectService\s*->"
    r"|\$objectService\s*->"
    r"|\bObjectService\b"
    r"|->\s*[A-Za-z0-9_]*[Mm]apper\s*->"
    r"|\$[A-Za-z0-9_]*[Mm]apper\s*->"
    r"|->\s*mapper\s*->"
)


# ---------------------------------------------------------------------------
# Pattern 3 — session-scoped endpoint with no caller-supplied object reference
# ---------------------------------------------------------------------------
#
# IDOR requires a *direct object reference the caller controls*. A routed
# method that accepts no parameters at all AND reads nothing from the request
# has no such reference to manipulate — the only identity in play is the one
# the session supplies. ``GET /api/acknowledgements/pending`` is the canonical
# shape: it returns the current user's own pending items and there is no id an
# attacker could substitute.
#
# Deriving identity from the session instead of from a parameter is the
# *correct* way to write these endpoints — strictly safer than accepting an id
# and then checking it. Before this pattern the gate flagged them anyway,
# because it looked for the presence of a guard *call* and these have nothing
# to guard. That trains reviewers to wave through gate-7 output, which is worse
# than the false positive itself.
#
# All three conditions must hold, so the clear stays narrow:
#   1. zero declared parameters — nothing bound from the route path;
#   2. no request reads (``getParam``/``$_GET``/raw body/uploads) — nothing
#      bound from the query string or request body either;
#   3. the body references a session-derived identity — positive evidence the
#      method is scoped to the caller rather than reading globally.
#
# Scope note: this clears *IDOR* only, which is what gate-7 is named for. A
# zero-input method that returns instance-wide data is a different defect class
# (broken access control / information disclosure) and is out of this gate's
# contract — condition 3 is what keeps such a method from being cleared here.
#
# ---------------------------------------------------------------------------
# Pattern 3b — zero-input READ, without the session-identity requirement
# ---------------------------------------------------------------------------
#
# .github#297. Condition 3 above is positive evidence of caller-scoping, and it
# is the right requirement for an endpoint that returns the caller's OWN data.
# But it also withheld the clear from a method that reads nothing caller-
# specific at all — a static catalogue, a published public key, a feature flag
# — and for those the scope note's own reasoning cuts the other way: the
# finding is filed under `no-admin-idor`, and IDOR is *structurally impossible*
# when the caller controls no value whatsoever. Every authenticated user
# receives a byte-identical response; there is no reference to substitute.
#
# THIS DELIBERATELY MOVES THE LINE THE SCOPE NOTE ABOVE DREW, so it is bounded
# by measurement rather than by argument. All six fleet findings that satisfy
# it were read individually; every one is a single delegation to a
# ZERO-ARGUMENT service call:
#
#   nldesign      CatalogController::tokenSets        -> getPublicCatalogue()
#   openregister  FederatedConfigController::types    -> types()
#   openregister  FederatedConfigController::publicKey-> publicKey()   (public by design)
#   openregister  FlowController::eventCatalog        -> getCatalog()  (static triggers)
#   doriath       SettingsController::getPolicy       -> getPolicy()
#   procest       AssistantController::availability    -> isAvailable()
#
# None takes an argument, so no caller-controlled value can reach storage.
#
# THE ABUSE CONTROL is that this clears READS ONLY. A zero-input method that
# MUTATES (`->save*`, `->delete*`, `->reset*`, `->purge*`, …) is still
# reported: "the caller names no object" is not a reason to let an unguarded
# side effect through, and a zero-parameter `purgeAll()` is precisely the shape
# that argument would otherwise wave past. See
# `ZeroInputReadOnlyEndpoints` in test_check_no_admin_idor.py, where each arm
# ships with the true positive it must not swallow.
#
# What is NOT cleared, and stays out of contract as before: a zero-input method
# that returns instance-wide data is still not an IDOR, but if it also writes,
# or if it reads the request at all, this pattern does not apply.

# Anything that pulls caller-controlled input in through the request object.
# Presence of ANY of these disqualifies the pattern: the method then has an
# attacker-influenceable value, which is exactly what IDOR manipulates.
#
# ⚠️ `IRequest::getContent()` WAS MISSING, and it is the same read as
# `php://input` — which this list has always carried (`#413`). Without it, a
# parameterless `#[PublicPage]` handler that reads its envelope with
# `$this->request->getContent()` was cleared by Pattern 3b as a "zero-input
# READ", one branch AFTER Pattern 8b had correctly put it in scope. Two clauses
# disagreeing about whether the same line is caller input is how a widening
# quietly buys nothing. The alternative is anchored on the REQUEST receiver so
# that `$file->getContent()` and `$response->getContent()` — neither of which
# is caller input — are untouched.
_REQUEST_INPUT_RE = re.compile(
    r"->\s*getParams?\s*\("
    r"|->\s*getQueryParam"
    r"|->\s*getUploadedFile\s*\("
    r"|->\s*getBody\s*\("
    r"|(?:\$this\s*->\s*request|\$request)\s*->\s*getContent\s*\("
    r"|\$_(?:GET|POST|REQUEST|COOKIE|FILES)\b"
    r"|php://input"
)

# OBJECT ACCESS. Pattern 3b's second condition, and the one that keeps it from
# becoming a blanket.
#
# The first draft of Pattern 3b cleared any zero-input READ, and that was too
# wide — it swallowed
#
#     public function listEverything() { return $this->svc->findAll(); }
#     public function index() { $data = $this->mapper->findAll(); ... }
#
# which are unscoped instance-wide enumerations, and which this suite already
# pinned as findings (`test_zero_params_without_session_identity_still_flagged`,
# `test_cors_plus_data_access_not_exempted`). Six existing tests failed on that
# draft, which is exactly what they are for.
#
# So Pattern 3b also requires #297's own second condition: the body performs no
# OBJECT ACCESS. What remains clearable is the shape actually measured in the
# fleet — a single delegation to a zero-argument catalogue/config/status call
# (`getPublicCatalogue()`, `publicKey()`, `getCatalog()`, `isAvailable()`) —
# while anything that reaches the store still reports.
_DATA_ACCESS_RE = re.compile(
    r"->\s*(?:find|load|fetch|query|search|list|count)[A-Za-z0-9_]*\s*\("
    r"|->\s*getObjects?\s*\("
    r"|->\s*getBy[A-Za-z0-9_]*\s*\("
    r"|->\s*mapper\b"
    r"|->\s*objectService\b"
    r"|\bObjectService\b"
    r"|\bQueryBuilder\b"
    r"|->\s*getQueryBuilder\s*\(",
    re.IGNORECASE)

# A side effect. Pattern 3b clears READS ONLY: "the caller names no object" is
# not a reason to let an unguarded mutation through, and a zero-parameter
# `purgeAll()` / `resetSettings()` is exactly the shape that argument would
# otherwise wave past.
_MUTATION_CALL_RE = re.compile(
    r"->\s*(?:save|store|insert|update|delete|remove|create|persist|destroy"
    r"|purge|reset|truncate|drop|flush|clear|revoke|grant|enable|disable"
    r"|write|import|migrate|rebuild|regenerate|rotate|sync)[A-Za-z0-9_]*\s*\(",
    re.IGNORECASE)

# Positive evidence that the method is scoped to the *session* user.
_SESSION_IDENTITY_RE = re.compile(
    r"\$this\s*->\s*userId\b"
    r"|\$this\s*->\s*userSession\b"
    r"|->\s*getUID\s*\(\s*\)"
    r"|->\s*getUser\s*\(\s*\)"
    r"|getCurrentUserId\s*\("
)


def _parameter_list(cleaned: str, sig_start: int):
    """Return the raw parameter-list text of the function declared at *sig_start*.

    Brace-aware so default values containing parentheses (e.g.
    ``int $x = foo(1)``) do not truncate the span. Returns ``None`` when no
    parameter list can be located.
    """
    i = cleaned.find("(", sig_start)
    if i == -1:
        return None
    depth = 0
    j = i
    n = len(cleaned)
    while j < n:
        c = cleaned[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return cleaned[i + 1:j]
        j += 1
    return None


def _is_session_scoped_no_reference(params, body: str,
                                    raw_body: str = None) -> bool:
    """True when the method has no caller-supplied object reference (Pattern 3).

    See the Pattern 3 commentary above for why all three conditions are
    required. *params* is the raw parameter-list text (``None`` when it could
    not be parsed — treated as "not clearable", fail-closed).

    🔴 CONDITION 3 READS THE RAW BODY, AND UNTIL NOW IT DID NOT — WHICH MADE
    THE VERDICT DEPEND ON THE SPELLING OF THE PREAMBLE.
    ------------------------------------------------------------------------
    `#365` blanks authentication-only guard clauses so that "is anyone logged
    in" can never be mistaken for an authorisation guard. Condition 3 is not a
    guard test: it asks whether the method references a caller identity at all,
    as evidence that it is scoped to the caller rather than reading globally.
    Running it against the blanked text conflated the two questions, and the
    consequence was a verdict that turned on where the author put a variable:

        $user = $this->userSession->getUser();      <- survives the blanking
        if ($user === null) { return 401; }
        return $this->service->findPendingForCurrentUser();     -> CLEARED

        if ($this->userSession->getUser() === null) { return 401; }
        return $this->service->findPendingForCurrentUser();     -> FINDING

    Two spellings of one preamble, two verdicts, because the inline form put
    the body's ONLY session token inside the clause `#365` deletes. Measured on
    procest, where three findings were exactly this and nothing else — and the
    right response was never to hoist the assignment, which is a semantic no-op
    whose only effect is moving a regex past a checker.

    Conditions 1 and 2 still read the blanked body and are unchanged; they are
    the ones that carry the "no caller-controlled value exists" argument.

    ⚠️ WHAT THIS DOES NOT FIX, stated rather than left to be discovered:
    Pattern 3 has no mutation veto, so a zero-input method that mutates and
    carries only an authentication preamble clears. That was already true via
    the assignment spelling; this change makes the inline spelling agree with
    it rather than introducing it. Pattern 3b — which does veto mutation — is
    unaffected. Closing it is a separate decision about Pattern 3's contract.
    """
    if params is None:
        return False
    if params.strip() != "":
        return False
    if _REQUEST_INPUT_RE.search(body):
        return False
    return bool(_SESSION_IDENTITY_RE.search(
        body if raw_body is None else raw_body))


def _is_zero_input_read_only(params, body: str) -> bool:
    """True when the caller controls NO value and the method only reads.

    Pattern 3b (.github#297). With no parameters and no request reads there is
    no direct object reference to substitute, so IDOR is structurally
    impossible. Two further conditions keep the clear narrow:

      * no MUTATION — "the caller names no object" is not a reason to let an
        unguarded `purgeAll()` through;
      * no OBJECT ACCESS — a zero-input `findAll()` is an unscoped instance-wide
        enumeration, which this gate has always reported and still must.

    What is left is the shape actually measured in the fleet: one delegation to
    a zero-argument catalogue / config / status call.
    """
    if params is None:
        return False
    if params.strip() != "":
        return False
    if _REQUEST_INPUT_RE.search(body):
        return False
    if _MUTATION_CALL_RE.search(body):
        return False
    if _DATA_ACCESS_RE.search(body):
        return False
    return True


# ---------------------------------------------------------------------------
# Pattern 8 — a `#[PublicPage]` handler must resolve a caller-supplied
# identifier inside a DECLARED-PUBLIC SCOPE
# ---------------------------------------------------------------------------
#
# THE SECOND BLINDING EXEMPTION, and the larger of the two.
#
# Until now this file skipped every `#[PublicPage]` method unconditionally,
# commented "intentionally open to unauthenticated callers". That conflates
# "may be called WITHOUT A SESSION" with "every object it can reach is
# PUBLIC". The second does not follow from the first, and the exemption
# carried no stated reason, so there was nothing to audit.
#
# It is not safe by construction. opencatalogi#856, merged as `963f832a`,
# was exactly this shape: `GET /api/themes/{id}` was `@PublicPage` and its
# `find()` carried no register and no schema, so it fell through to
# OpenRegister's `findAcrossAllMagicTables()` path and served an anonymous
# caller — no session at all — a municipal `zaak` status record out of an
# unrelated register. That commit's own message records the second half of
# the lesson: "`_rbac: true` was never sufficient on its own: OpenRegister
# grants read by default on a schema that declares no authorization block".
#
# MEASURED, at package `57bcb2b`, on a nine-arm rig in one file/commit/run:
# a byte-identical IDOR plant carrying `#[PublicPage]` — including an
# UNAUTHENTICATED WRITE to an arbitrary `$id` — reported PASS.
#
# 🔑 AND THE EXEMPTION IS NOT WHERE THE BLINDING MOSTLY LIVES. Deleting it
# and changing nothing else moves ONLY the arm that carries BOTH attributes.
# A `#[PublicPage]`-only method never reaches the exemption at all: it is
# dropped one branch earlier by the `_NO_ADMIN_RE` scope filter. Across the
# fleet's `lib/Controller` trees that is 267 of 357 public methods — 75% —
# invisible to any edit of the exemption. Hence this pattern widens the
# SCOPE FILTER as well, and a `#[PublicPage]` method is now judged.
#
# THE PREDICATE, and why it is not the `#[NoAdminRequired]` one. There is no
# "current user" to compare an owner against, so ownership guards do not
# transfer. What a correct public endpoint does instead — measured on the
# fix opencatalogi shipped, and on doriath's machine-credential endpoints —
# is CONSTRAIN THE LOOKUP TO A SCOPE IT DECLARES PUBLIC rather than resolve
# the caller's identifier globally. So:
#
#   in scope   a caller-supplied SCALAR value reaches a selection call
#              (`array $data` is a payload, not a selector; a `$token` /
#              `$secret` IS the authorisation — Nextcloud's own public-share
#              convention — and neither is a selector).
#
#   cleared    every such value reaches at least one selection that is
#              CONSTRAINED, by any of five measured spellings:
#                a. an argument the caller did not supply and that carries a
#                   value (`$themeConfig['register']`). A bare literal does
#                   NOT constrain — `_rbac: true` is the counter-example the
#                   opencatalogi fix names by name;
#                b. a callee whose name declares publicness as a COMPLETE
#                   CamelCase segment (`findPublished`), so that
#                   `getPublicationById` is not read as one;
#                c. a receiver already carrying the scope as STATE —
#                   `$svc->setRegister(...); $svc->setSchema(...); $svc->find($id)`
#                   is how OpenRegister's ObjectService is scoped fleet-wide;
#                d. a CONTAINER RESOLUTION: this call's own result constrains
#                   a later selection AND an unresolvable container is
#                   refused. That is opencatalogi's own fix shape — resolve
#                   the catalog, refuse if it does not exist, then look the
#                   id up inside it;
#                e. one resolved delegation hop — `publicationDownload($id)`
#                   handing straight to `PublicationService::download()`,
#                   which opens with `isObjectInCatalogScope($id) === false
#                   -> 404`. Read out of the collaborator's own file, never
#                   assumed from a name.
#              plus a whole-body clear: a refusing `if` whose CONDITION tests
#              a publication / visibility / enablement predicate. That is the
#              dual of Pattern 7 — the decision was made just after the read
#              rather than inside it.
#
# PER SELECTOR, NOT PER CALL. Once a value has been resolved inside a scope,
# later uses of that same value are "verify in scope, then act" — the
# commonest correct public shape in the fleet (opencatalogi's `attachments()`
# proves the object is in the catalog, refuses 404 if not, and only then
# fetches by id). Judging each call in isolation reports the second half of
# a correct method.
#
# ⚠️ THE FAILURE MODE BEING REPAIRED HERE IS DISTRUST. gate-7's KNOWN defect
# was false POSITIVES (`#353`, `#360`), which is exactly why the fleet came
# to trust its silences. A public-page rule that lights up the apps getting
# it right would restart that cycle, so clears a–e were each derived from a
# shape that was READ in a fleet app, and the two-directional control is
# `ThemesController::show` before and after `963f832a`: FLAGGED at
# `f6e86ab`, SILENT at `963f832`, same file, same method, same checker.

# A capability identifier: the value IS the authorisation, so substituting
# another one is not an authorisation bypass but a guess at a secret. This is
# Nextcloud's own public-share convention and doriath's link-share,
# ephemeral-send and secret-request-fill routes.
_PUBLIC_CAPABILITY_RE = re.compile(
    r"(?:^|_)(?:token|secret|hash|signature|nonce|otp|key)s?$"
    r"|[a-z](?:Token|Secret|Hash|Signature|Nonce|Otp|Key)s?$",
)

# Publicness declared as a COMPLETE CamelCase segment or snake word. The
# segment requirement is the same device `_GUARD_HELPER_NAME_RE` uses, and it
# is what stops `getPublicationById` — a plain object read — being mistaken
# for a publicness constraint because its name happens to start with "public".
_PUBLICNESS_SEGMENT_RE = re.compile(
    r"(?:^|_)(?:public|published|publicly|publishable|anonymous|guest|visible"
    r"|listable|unauthenticated)(?![a-z])"
    r"|(?<=[a-z0-9])(?:Public|Published|Publicly|Publishable|Anonymous"
    r"|Guest|Visible|Listable|Unauthenticated)(?![a-z])",
)

# The same, widened for the whole-body REFUSAL test only: a public endpoint
# that refuses when the resource is not switched on for public consumption has
# made the publication decision, whatever noun it uses for it.
_PUBLICNESS_REFUSAL_RE = re.compile(
    _PUBLICNESS_SEGMENT_RE.pattern
    + r"|(?:^|_|(?<=[a-z0-9]))(?:Enabled|Disabled|Harvestable|Exposed|Listed)"
      r"(?![a-z])"
    + r"|(?:^|_)(?:enabled|disabled|harvestable|exposed|listed)(?![a-z])",
)

_PUBLIC_CALL_RE = re.compile(r"(?:->|::)\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(")

# A call that RESOLVES an identifier: reads that select a record, and writes
# that target one. A bare `create`/`submit` selects nothing, which is why a
# public form submission — portaliq's entire reason for existing — is not in
# scope here.
_PUBLIC_SELECTION_RE = re.compile(
    r"^(?:find|load|fetch|get|query|search|read|show|render|resolve|lookup"
    r"|save|store|update|patch|delete|remove|destroy|revoke|publish|depublish"
    r"|unpublish|download|serve|stream|attach|detach|assign|handle|process)",
    re.IGNORECASE)

# `array $data` is a request BODY, not a selector.
_PUBLIC_PAYLOAD_TYPE_RE = re.compile(r"\b(?:array|object|iterable)\b")

# A non-caller argument only CONSTRAINS if it carries a value.
_PUBLIC_SUBSTANTIVE_RE = re.compile(r"\$[A-Za-z_]|::|->|\bself\b|\bstatic\b")

_PUBLIC_RECEIVER_CALL_RE = re.compile(
    r"(\$[A-Za-z_]\w*(?:\s*->\s*\w+)*?)\s*->\s*([A-Za-z_]\w*)\s*\(")
_PUBLIC_SCOPE_SETTER_RE = re.compile(
    r"^(?:set|with|scope|restrict|constrain|limit)[A-Z]")

_PUBLIC_ASSIGN_RE = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;\n]{1,400});")
_PUBLIC_FOREACH_RE = re.compile(
    r"foreach\s*\(([^)]{1,200}?)\s+as\s+"
    r"(?:\$[A-Za-z_]\w*\s*=>\s*)?\$([A-Za-z_]\w*)\s*\)")
_PUBLIC_THIS_PROP_CALL_TEMPLATE = (
    r"\$this\s*->\s*%s\s*->\s*([A-Za-z_]\w*)\s*\(")


def _public_declared_names(params, body: str) -> set:
    """EVERY caller-supplied name, payload and capability ones included.

    Used to disqualify an argument from CONSTRAINING: `save($id, $data)` is
    not scoped by its own payload.
    """
    out = set(re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", params or ""))
    out |= set(_REQUEST_BOUND_ASSIGN_RE.findall(body))
    return out


def _public_tainted_names(params, body: str) -> set:
    """Caller-supplied values that could SELECT an object.

    Taint propagates through casts, concatenation and array indexing, but NOT
    through a `->method()` call: the caller chose WHICH record, and the values
    inside the record the server handed back are the server's. Every
    laundering hop through a selection call is itself judged by this pattern,
    so nothing is lost by stopping taint there.
    """
    tainted = set()
    for chunk in _top_level_split(params or "", ","):
        m = re.search(r"\$([A-Za-z_][A-Za-z0-9_]*)", chunk)
        if m is None:
            continue
        if _PUBLIC_PAYLOAD_TYPE_RE.search(chunk[:m.start()]):
            continue
        if _PUBLIC_CAPABILITY_RE.search(m.group(1)):
            continue
        tainted.add(m.group(1))
    for name in _REQUEST_BOUND_ASSIGN_RE.findall(body):
        if not _PUBLIC_CAPABILITY_RE.search(name):
            tainted.add(name)

    for _ in range(4):  # bounded fixpoint
        grew = False
        for m in _PUBLIC_ASSIGN_RE.finditer(body):
            name, rhs = m.group(1), m.group(2)
            if name in tainted:
                continue
            if _PUBLIC_CALL_RE.search(rhs):
                continue
            if re.search(r"::\s*[A-Za-z_]\w*\s*\[", rhs):
                # Read out of a CLASS CONSTANT — `self::RESOURCE_MAP[$resource]`.
                # The caller picked the key; the VALUE is one the app wrote
                # down, so it is not a caller-supplied selector.
                continue
            if any(re.search(r"\$" + re.escape(t) + r"\b", rhs) for t in tainted):
                tainted.add(name)
                grew = True
        if not grew:
            break
    return tainted


def _public_derivation(body: str) -> dict:
    """``name -> names it was derived from`` (assignments and foreach binds)."""
    out: dict = {}
    for m in _PUBLIC_ASSIGN_RE.finditer(body):
        out.setdefault(m.group(1), set()).update(
            re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", m.group(2)))
    for m in _PUBLIC_FOREACH_RE.finditer(body):
        out.setdefault(m.group(2), set()).update(
            re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", m.group(1)))
    return out


def _public_origins(name: str, deriv: dict, depth: int = 6) -> set:
    """Transitive closure of what *name* was derived from."""
    seen: set = set()
    frontier = {name}
    for _ in range(depth):
        nxt: set = set()
        for n in frontier:
            for src in deriv.get(n, ()):  # noqa: SIM118
                if src not in seen:
                    seen.add(src)
                    nxt.add(src)
        if not nxt:
            break
        frontier = nxt
    return seen


def _public_refused_on(var: str, body: str) -> bool:
    """True when a refusing ``if`` tests *var* — the container-resolution gate."""
    for m in re.finditer(r"\bif\s*\(", body):
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        if not re.search(r"\$" + re.escape(var) + r"\b", body[op + 1:cl]):
            continue
        end = _consequent_end(body, cl + 1)
        if end > cl and _REFUSAL_RE.search(body[cl:end]):
            return True
    return False


def _public_refuses_on_publicness(body: str) -> bool:
    """A refusing ``if`` whose CONDITION tests a publication predicate."""
    for m in re.finditer(r"\bif\s*\(", body):
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        if not _PUBLICNESS_REFUSAL_RE.search(body[op + 1:cl]):
            continue
        end = _consequent_end(body, cl + 1)
        if end > cl and _REFUSAL_RE.search(body[cl:end]):
            return True
    return False


def _public_refuses_on_scope_predicate(body: str) -> bool:
    """A refusing ``if`` whose CONDITION calls an authorisation/scope predicate.

    opencatalogi's `PublicationService::download()` opens with

        if ($this->isObjectInCatalogScope(objectId: $id) === false) {
            return new JSONResponse(['error' => 'Not Found'], 404);
        }

    — a real per-object scope decision, deliberately answered 404 so a 403
    cannot become an existence oracle for an anonymous caller. `_GUARD_BODY_RE`
    cannot see it (no 401/403, no `authorize*`/`require*` prefix) and Pattern 7
    cannot either (no identity to compare — there is no session here). Same
    reasoning as Pattern 7 and as `#365` itself: recognise the DECISION by its
    CONDITION, not by the status code it answers with.
    """
    for m in re.finditer(r"\bif\s*\(", body):
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        cond = body[op + 1:cl]
        if "(" not in cond:
            continue  # a predicate CALL, not a bare field comparison
        if not _AUTHORISATION_TOKEN_RE.search(cond):
            continue
        end = _consequent_end(body, cl + 1)
        if end > cl and _REFUSAL_RE.search(body[cl:end]):
            return True
    return False


def _public_state_scoped_receivers(body: str, declared: set) -> dict:
    """Receivers handed a scope as STATE before the lookup runs."""
    out: dict = {}
    for m in _PUBLIC_RECEIVER_CALL_RE.finditer(body):
        recv, callee = m.group(1).strip(), m.group(2)
        if not _PUBLIC_SCOPE_SETTER_RE.match(callee):
            continue
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        args = _split_arguments(body[op + 1:cl])
        if not args:
            continue
        if any(re.search(r"\$" + re.escape(d) + r"\b", a)
               for a in args for d in declared):
            continue  # a scope the CALLER chose is not a scope
        if not any(_PUBLIC_SUBSTANTIVE_RE.search(a) for a in args):
            continue
        out.setdefault(recv, cl)
    return out


def _public_collaborator_files(cleaned: str, path: str) -> dict:
    """``propertyName -> [class file]`` for this class's typed collaborators.

    Same resolution rule as Pattern 4: PSR-4 basename, confirmed by an actual
    ``class <Name>`` declaration. A type that does not resolve contributes
    nothing, which is the fail-closed direction.
    """
    root = _app_root_for(path)
    if root is None:
        return {}
    index = _class_index(root)
    out: dict = {}
    for type_name, prop in _PROPERTY_DECL_RE.findall(cleaned):
        short = type_name.rsplit("\\", 1)[-1]
        if short.lower() in _COLLABORATOR_SKIP_TYPES:
            continue
        decl_re = re.compile(_CLASS_DECL_TEMPLATE % re.escape(short))
        for candidate in index.get(short, []):
            if os.path.abspath(candidate) == os.path.abspath(path):
                continue
            try:
                with open(candidate, encoding="utf-8") as fh:
                    csrc = fh.read()
            except OSError:
                continue
            if decl_re.search(_strip_strings_and_comments(csrc)):
                out.setdefault(prop, []).append(candidate)
    return out


def _public_delegate_scopes(prop: str, method: str, files) -> bool:
    """One resolved hop: does ``<prop>-><method>()`` scope its own lookups?

    The callee's body is READ out of the collaborator's file and put through
    the same predicate, with every one of its own parameters treated as
    caller-supplied. No recursion: a second hop is not resolved, so an
    unscoped delegate two frames down still reports.

    ⚠️ POSITIVE EVIDENCE IS REQUIRED, and the first draft of this hop did not
    demand it. "The callee has no unscoped selector" is VACUOUSLY TRUE of a
    leaf data-access method — `ThemeService::find($id) { return $row; }` has
    no selection call of its own — so the probe cleared every delegation to
    the data layer, which is precisely the shape being hunted. Caught by the
    rig: all three plants went silent. The callee must now SHOW a guard, a
    declared-publicness refusal, or a lookup it scoped itself.
    """
    for class_file in files or ():
        try:
            with open(class_file, encoding="utf-8") as fh:
                csrc = fh.read()
        except OSError:
            continue
        ccleaned = _strip_strings_and_comments(csrc)
        cguard = _blank_authentication_only_guards(ccleaned, csrc)
        for (cname, _chead, csig, cbstart, cbend, _cline) in _find_method_bodies(csrc):
            if cname != method:
                continue
            cparams = _parameter_list(ccleaned, csig)
            cbody = cguard[cbstart:cbend]
            if _GUARD_BODY_RE.search(csrc[csig:cbstart] + cbody):
                return True
            if _public_refuses_on_publicness(cbody):
                return True
            if _public_refuses_on_scope_predicate(cbody):
                return True
            selects, validated = _public_selection_scope(cbody, cparams, None)
            if selects and not (selects - validated):
                return True
    return False


def _public_unscoped_selectors(body: str, params, delegate_probe=None) -> list:
    """Caller-supplied selectors that NEVER reach a scoped lookup.

    Empty list = nothing to report: either the method takes no selector, no
    selector reaches a selection call, or every one of them was resolved
    inside a declared scope. *delegate_probe* is an optional
    ``(prop, method) -> bool`` used for the one-hop collaborator clear.
    """
    if params is None:
        return []
    if _public_refuses_on_publicness(body):
        return []
    if _public_refuses_on_scope_predicate(body):
        return []
    selects, validated = _public_selection_scope(body, params, delegate_probe)
    return sorted(selects - validated)


def _public_selection_scope(body: str, params, delegate_probe=None):
    """``(selectors that reach a lookup, those that reach a SCOPED one)``."""
    if params is None:
        return (set(), set())
    tainted = _public_tainted_names(params, body)
    if not tainted:
        return (set(), set())

    declared = _public_declared_names(params, body)
    capability = {d for d in declared if _PUBLIC_CAPABILITY_RE.search(d)}
    state_scoped = _public_state_scoped_receivers(body, declared)
    deriv = _public_derivation(body)

    # ALLOW-LIST VALIDATION. A caller value used as a subscript into a class
    # constant, with a refusal when it does not resolve, can only ever name a
    # member of a closed set the app wrote down. decidesk's `OriController`
    # does exactly this — `self::RESOURCE_MAP[$resource] ?? null`, unknown =>
    # 404 — and there is no object to steer afterwards.
    for t in list(tainted):
        for am in re.finditer(
                r"\$([A-Za-z_]\w*)\s*=\s*[^;\n]{0,80}?"
                r"(?:self|static|parent|[A-Za-z_]\w*)::[A-Za-z_]\w*\s*\[\s*\$"
                + re.escape(t) + r"\b", body):
            if _public_refused_on(am.group(1), body):
                tainted.discard(t)
                break

    # Everything that constrains SOME selection, and everything those values
    # were derived from. A call whose RESULT lands in here resolved a
    # container rather than an object.
    constraint_origins: set = set()
    for m in _PUBLIC_CALL_RE.finditer(body):
        if not _PUBLIC_SELECTION_RE.match(m.group(1)):
            continue
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        for arg in _split_arguments(body[op + 1:cl]):
            if any(re.search(r"\$" + re.escape(d) + r"\b", arg) for d in declared):
                continue
            for var in re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", arg):
                constraint_origins.add(var)
                constraint_origins |= _public_origins(var, deriv)

    selects: set = set()
    validated: set = set()

    # CAPABILITY VALIDATION. A caller value checked ALONGSIDE an unguessable
    # capability, with a refusal on the result, has been authorised by the
    # secret. shillinq's `lookupByToken` does
    #
    #     $result = $this->tokens->validate($appointmentId, $token);
    #     if ($result['ok'] === false) { return ...; }
    #     $appointment = $this->loadAppointment(appointmentId: $appointmentId);
    #
    # — the later load carries no token, but by then the pair has been proven.
    if capability:
        for m in _PUBLIC_CALL_RE.finditer(body):
            op = body.find("(", m.start())
            cl = _matching_close(body, op)
            if cl == -1:
                continue
            args = _split_arguments(body[op + 1:cl])
            if not any(re.search(r"\$" + re.escape(c) + r"\b", a)
                       for a in args for c in capability):
                continue
            paired = {t for t in tainted
                      if any(re.search(r"\$" + re.escape(t) + r"\b", a) for a in args)}
            if not paired:
                continue
            lhs = re.search(r"\$([A-Za-z_]\w*)\s*=\s*[^;\n]{0,200}$", body[:m.start()])
            if lhs is not None and _public_refused_on(lhs.group(1), body):
                validated |= paired
    for m in _PUBLIC_CALL_RE.finditer(body):
        callee = m.group(1)
        if not _PUBLIC_SELECTION_RE.match(callee):
            continue
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        args = _split_arguments(body[op + 1:cl])
        if not args:
            continue
        here = set()
        for t in tainted:
            if any(re.search(r"\$" + re.escape(t) + r"\b", a) for a in args):
                here.add(t)
        if not here:
            continue
        selects |= here

        scoped = False
        if _PUBLICNESS_SEGMENT_RE.search(callee):
            scoped = True
        # A CAPABILITY alongside the identifier constrains it: shillinq's
        # `lookupByToken` resolves the appointment by an unguessable token and
        # merely NARROWS with `appointmentId`. The secret is the scope.
        if not scoped and any(
                re.search(r"\$" + re.escape(c) + r"\b", a)
                for a in args for c in capability):
            scoped = True
        if not scoped:
            for arg in args:
                if any(re.search(r"\$" + re.escape(d) + r"\b", arg)
                       for d in declared):
                    continue
                if (_PUBLICNESS_SEGMENT_RE.search(arg)
                        or _PUBLIC_SUBSTANTIVE_RE.search(arg)):
                    scoped = True
                    break
        if not scoped:
            before = body[:m.start()].rstrip()
            for recv, setpos in state_scoped.items():
                if setpos < m.start() and before.endswith(recv):
                    scoped = True
                    break
        if not scoped:
            lhs = re.search(
                r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*[^;\n]{0,200}$",
                body[:m.start()])
            if (lhs is not None and lhs.group(1) in constraint_origins
                    and _public_refused_on(lhs.group(1), body)):
                scoped = True
        if not scoped and delegate_probe is not None:
            prop = re.search(
                r"\$this\s*->\s*([A-Za-z_]\w*)\s*->\s*$", body[:m.start() + 2])
            if prop is None:
                prop = re.search(
                    r"\$this\s*->\s*([A-Za-z_]\w*)\s*$", body[:m.start()])
            if prop is not None and delegate_probe(prop.group(1), callee):
                scoped = True
        if scoped:
            validated |= here

    return (selects, validated)


# ---------------------------------------------------------------------------
# Pattern 8b — the RAW REQUEST BODY (`ConductionNL/.github#413`)
# ---------------------------------------------------------------------------
#
# 🔴 PATTERN 8 IS KEYED ON THE METHOD SIGNATURE, SO A SOAP ENDPOINT IS
# STRUCTURALLY INVISIBLE TO IT.
#
# Everything above decides scope by asking whether a caller-supplied SCALAR
# reaches a selection call, and every source of such a scalar it knows about is
# either a declared parameter or a `->getParam()`-family read. That is right for
# REST and it has no opinion at all about the shape where the method takes NO
# PARAMETERS and the selector arrives inside the request body.
#
# MEASURED, three arms in one file varying only the selector's SOURCE:
#
#     armVisible(string $id)  -> $this->dispatcher->find($id)        1 finding
#     armRawBody()            -> $this->dispatcher->dispatch(
#                                    rawBody: file_get_contents('php://input'))
#                                                                    0 findings
#     armRawBodyVerified()    -> ->dispatchVerified(rawBody: …)      0 findings
#
# The middle arm is the defect: the same delegate, the same unscoped
# resolution, and the gate cannot see it. The live instance is procest's
# `StufController::zaken()` / `::personen()` — `#[PublicPage]` +
# `#[NoCSRFRequired]`, reaching a responder that dispatches `zakLk01` (case
# create/update), `zakLv01` (case query), `npsLv01` (PERSON QUERY BY BSN) and
# `edcLk01` (document create/update) with no authentication of any kind.
# gate-7 reported ZERO findings on that app's 79 public methods.
#
# 🔑 THE SILENCE WAS RIGHT 77 TIMES AND WRONG TWICE, which is precisely the
# ratio that makes a silence persuasive — the failure mode Pattern 8's own
# commentary warns about, one level up.
#
# THE PREDICATE.
#
#   in scope   a `#[PublicPage]` method reads the RAW REQUEST BODY and hands a
#              value derived from it to a `->` / `::` method call. The raw body
#              is not `array $data`: a payload is bound by the route to one
#              resource, whereas an envelope handed to a collaborator names its
#              own OPERATION as well as its subject, so the caller chose both.
#              A raw body that is only decoded, measured or logged reaches no
#              collaborator and is not in scope — PSR-3 diagnostics are
#              excluded by the same receiver/level test Pattern 6 uses.
#
#   cleared    NOTHING NEW. This clause widens the SCOPE ONLY; every clear that
#              already exists then applies unchanged — the whole-body publicness
#              and scope-predicate refusals here, and after this returns, the
#              401/403 body guard, Pattern 7's ownership comparison, Pattern 1's
#              same-class guard helper and Pattern 4's RESOLVED collaborator
#              guard in scan_file. That is deliberate: inventing a second
#              vocabulary for "this webhook authenticated its sender" is how a
#              gate acquires a clear nobody can audit. All five fleet apps that
#              get this right are cleared by machinery that was already here —
#              `checkSignature()` and `verifyWsse()` by Pattern 1/4's name
#              rules, `validateSignature()` by the inline 401 it answers with,
#              and procest's repaired `dispatch()` by Pattern 4 reading
#              `authenticateSender()`'s `STATUS_UNAUTHORIZED` out of the
#              collaborator's own file.

_PUBLIC_RAW_BODY_RE = re.compile(
    r"php://input"
    r"|(?:\$this\s*->\s*request|\$request)\s*->\s*getContent\s*\(",
)


def _public_raw_body_names(body: str) -> set:
    """Locals carrying a value derived from the raw request body.

    Propagation stops at a `->method()` call for the same reason
    `_public_tainted_names` stops there — past that hop the value is the
    server's answer, and that hop is itself judged. Plain FUNCTION calls
    (`json_decode`, `simplexml_load_string`, `trim`) are not method calls and
    do propagate: decoding a body does not make it the server's.
    """
    names: set = set()
    for _ in range(4):  # bounded fixpoint
        grew = False
        for m in _PUBLIC_ASSIGN_RE.finditer(body):
            name, rhs = m.group(1), m.group(2)
            if name in names:
                continue
            if _PUBLIC_RAW_BODY_RE.search(rhs):
                names.add(name)
                grew = True
                continue
            if _PUBLIC_CALL_RE.search(rhs):
                continue
            if any(re.search(r"\$" + re.escape(t) + r"\b", rhs) for t in names):
                names.add(name)
                grew = True
        if not grew:
            break
    return names


def _public_argument_is_capability(arg: str) -> bool:
    """True when *arg* carries an unguessable credential.

    Both spellings count, because both were MEASURED. `handle($rawBody,
    $signature)` names it in the VARIABLE (pipelinq's
    `BrpController::mutationWebhook`) and `handleWebhook(rawBody: $rawBody,
    signature: $signatureArg)` names it in the NAMED-ARGUMENT LABEL
    (`CtiController::webhook`) — the same idiom, and reading only one of them
    would report one of those two while clearing the other.
    """
    named = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(?!:)", arg)
    if named is not None and _PUBLIC_CAPABILITY_RE.search(named.group(1)):
        return True
    return any(_PUBLIC_CAPABILITY_RE.search(v)
               for v in re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", arg))


def _public_raw_body_reaches_collaborator(body: str) -> bool:
    """True when the raw body — or a value derived from it — is handed on
    WITHOUT the sender's credential travelling with it.

    ⚠️ THE CREDENTIAL CLEAR IS NOT A NEW IDEA, it is Pattern 8's own. The
    scalar-selector half already holds that "a `$token` / `$secret` IS the
    authorisation — Nextcloud's own public-share convention", and clears a
    lookup that carries one. A webhook signature is the same object: an
    unguessable value the caller cannot forge, collected from the request and
    handed to the verifier alongside the bytes it authenticates.

    MEASURED before this clear existed: the widening produced exactly two new
    findings across the eighteen core apps, and BOTH were this shape —
    pipelinq's BRP and CTI webhooks, each reading an `X-…-Signature` header and
    forwarding it. Neither was reachable by the existing clears (the CTI one
    refuses on `$result['valid'] === false`, a bare field comparison that
    `_public_refuses_on_scope_predicate` deliberately does not read), so both
    would have been false positives whose only remedy was an exempt tag.

    The residual risk is stated rather than hidden: an app that collects a
    signature and never verifies it clears here. That is precisely the risk
    Pattern 8 already accepts for `$token`, and it is a smaller one than the
    raw-body blindness this pattern exists to close.
    """
    names = _public_raw_body_names(body)
    for m in _PUBLIC_CALL_RE.finditer(body):
        op = body.find("(", m.start())
        cl = _matching_close(body, op)
        if cl == -1:
            continue
        args = _split_arguments(body[op + 1:cl])
        if not args:
            continue
        carries = any(_PUBLIC_RAW_BODY_RE.search(a) for a in args) or any(
            re.search(r"\$" + re.escape(n) + r"\b", a) for a in args for n in names)
        if not carries:
            continue
        receiver = body[max(0, m.start() - 60):m.start()]
        if (_PSR3_LOG_RECEIVER_RE.search(receiver)
                and m.group(1).lower() in _PSR3_LOG_LEVELS):
            continue  # diagnostics: returns void, resolves nothing
        if any(_public_argument_is_capability(a) for a in args):
            continue  # the sender's proof travels with the envelope
        return True
    return False


def _public_raw_body_is_unjudged(body: str) -> bool:
    """Pattern 8b entry point — see the commentary above."""
    if not _PUBLIC_RAW_BODY_RE.search(body):
        return False
    if _public_refuses_on_publicness(body):
        return False
    if _public_refuses_on_scope_predicate(body):
        return False
    return _public_raw_body_reaches_collaborator(body)


def _public_page_lookup_is_unscoped(cleaned: str, path: str, sig_start: int,
                                    body: str) -> bool:
    """Pattern 8 entry point — see the commentary above."""
    params = _parameter_list(cleaned, sig_start)
    if params is None:
        return False  # unparsed signature judges nothing
    files = None

    def probe(prop, method):
        nonlocal files
        if files is None:
            files = _public_collaborator_files(cleaned, path)
        return _public_delegate_scopes(prop, method, files.get(prop))

    if _public_unscoped_selectors(body, params, probe):
        return True
    # `#413`: the selector that never appears in a signature.
    return _public_raw_body_is_unjudged(body)


# ---------------------------------------------------------------------------
# Exemption helpers
# ---------------------------------------------------------------------------

def _is_preflight_cors_method(name: str) -> bool:
    """True when *name* matches the Nextcloud CORS preflight handler convention.

    The fleet uses ``preflightedCors`` as the canonical name, with optional
    suffixes for sub-resource variants (``preflightedCorsItem``, etc.).
    The check is case-insensitive so ``PreflightedCors`` variants are also
    caught.  A plain ``preflight`` prefix is intentionally *not* exempted
    here — use the broader body-CORS check (exemption 3) for those.

    Nextcloud's OCS framework sends OPTIONS pre-flight requests without
    credentials; adding an auth guard to these handlers would reject all
    cross-origin requests before they start.  They are never IDOR vectors.
    """
    return name.lower().startswith("preflightedcors")


def _with_trait_methods(src: str, path: str) -> str:
    """*src* followed by the method text of the traits its class composes.

    Pattern 1 and its closure read a class's own methods, so a guard written
    once in a trait of the app's own lib/ (``use AnswersCaseNotYours;``
    carrying ``notYours()``, ``use FindsCaseWriter;`` carrying ``writerOf()``)
    was invisible and every controller composing it flagged. The trait bodies
    are APPENDED, so every offset and line number of the class is unchanged and
    a trait method is never reported (it carries no routing annotation); the
    same-class passes then judge it by the same tests as an own helper. A trait
    that cannot be resolved adds nothing, which is the fail-closed answer.
    """
    extra = []
    for trait_file in _trait_files(_strip_strings_and_comments(src), path):
        try:
            with open(trait_file, encoding="utf-8") as fh:
                tsrc = fh.read()
        except OSError:
            continue
        m = re.search(r"\btrait\s+[A-Za-z_][A-Za-z0-9_]*\s*\{", tsrc)
        end = tsrc.rfind("}")
        if m is not None and end > m.end():
            extra.append(tsrc[m.end():end])
    if not extra:
        return src
    return src + "\n" + "\n".join(extra) + "\n"


def _collect_guard_helpers(cleaned: str, src: str, is_or_repo: bool,
                           leaf_or_delegation: bool = False) -> set:
    """Return the set of same-class method names that carry an auth guard.

    A method is guard-bearing when its name reads like an authorisation
    predicate (``_GUARD_HELPER_NAME_RE``) OR its body performs a recognised
    authorisation action (``_HELPER_GUARD_BODY_RE``).  These are the helpers a
    routed method may delegate its guard to (Pattern 1).

    Inside the OpenRegister app (*is_or_repo*), a helper whose body fetches or
    saves through OR's RBAC-enforcing data layer (``_OR_RBAC_ACCESS_RE`` —
    ObjectService / a ``*Mapper``) also counts: it resolves the object under
    register RBAC + multitenancy, so a routed method that loads its object via
    such a helper (e.g. ``validateObject()``) has per-object authz delegated
    exactly as Pattern 2 intends — just one call-hop away.  Still OR-scoped,
    so leaf-app helpers are never assumed to guard.
    """
    # 🔴 THE BODY TEST READS COMMENT-FREE TEXT, and it did not used to.
    #
    # `src` here is the AUTH-BLANKED SOURCE, which still contains every
    # comment — so `_HELPER_GUARD_BODY_RE` was matching prose. MEASURED on
    # hermiq `AgentWebhookController::loadOwnedAgent`, whose body contains no
    # `throw` statement at all; the word appears only in a code comment
    # explaining why the helper CATCHES one:
    #
    #     // caller invokes this helper OUTSIDE its own try block — so the throw
    #     // would escape as a framework 500 …
    #
    # That comment made the helper guard-bearing, and Pattern 1 then cleared
    # all four routed methods that call it. A gate that can be silenced by a
    # sentence in a comment is not measuring the code. `_blank_…(cleaned,
    # cleaned)` keeps the `#365` blanking while dropping comments and string
    # literals, so an authentication-only helper still does not qualify.
    guard_text = _blank_authentication_only_guards(cleaned, cleaned)
    helpers: set = set()
    for name, body_start, body_end in _all_method_spans(cleaned):
        if _GUARD_HELPER_NAME_RE.match(name):
            helpers.add(name)
            continue
        body = guard_text[body_start:body_end]
        if _HELPER_GUARD_BODY_RE.search(body):
            helpers.add(name)
            continue
        # An OWNERSHIP COMPARISON is a guard wherever it is written, including
        # in a helper that answers with `null` rather than a status code —
        # hermiq's `loadOwnedAgent()` is exactly that, and it is the reason the
        # narrowed `throw` alternative above costs no true clear. Same rule as
        # Pattern 7: recognise the decision by its CONDITION.
        if _has_ownership_comparison_guard(cleaned, src, body_start, body_end,
                                           require_denial=True):
            helpers.add(name)
            continue
        if is_or_repo and _OR_RBAC_ACCESS_RE.search(body):
            helpers.add(name)
            continue
        # Pattern 2b, one hop away. A leaf app almost never calls OR's facade
        # from the routed method itself — openbuild's RulesController routes
        # evaluate/schema/testAll through a private `query()` that wraps
        # `searchObjectsBySlug(..., _rbac: true)`. Marking that wrapper
        # guard-bearing lets the existing Pattern-1 closure carry the clear
        # up the chain, instead of Pattern 2b only ever seeing the wrong body.
    # Pattern 2b, same class. Delegated to the shared engine so this pass and
    # the collaborator pass cannot drift apart — two copies of an
    # authorisation rule that disagree is the failure the gates exist to
    # catch. Gated on leaf_or_delegation, so with the flag off the returned
    # set is byte-identical to what it was before Pattern 2b existed.
    if leaf_or_delegation:
        helpers |= _or_delegating_methods(cleaned, guard_text)
    return helpers


def _calls_guard_helper_before_mutation(body: str, helpers: set) -> bool:
    """True when *body* invokes a guard-bearing helper before its first write.

    The helper must be called on ``$this`` / ``self`` / ``static`` / ``parent``
    and appear *before* the first data mutation in the body (a read-only method
    with no mutation qualifies on invocation alone).  This keeps the clear
    conservative: a guard that runs only *after* the object has been mutated
    does not protect the write.
    """
    if not helpers:
        return False
    mutation = _MUTATION_RE.search(body)
    mutation_pos = mutation.start() if mutation is not None else None
    for h in helpers:
        call_re = re.compile(
            r"(?:\$this|self|static|parent)\s*(?:->|::)\s*" + re.escape(h) + r"\s*\("
        )
        for m in call_re.finditer(body):
            if mutation_pos is None or m.start() < mutation_pos:
                return True
    return False


def _is_cors_only_body(body: str) -> bool:
    """True when *body* only sets CORS headers and does not access objects.

    Catches oddly-named CORS-only handlers that are not covered by the
    ``preflightedCors*`` name exemption.  Real endpoints that also emit
    ``Access-Control-*`` headers while fetching or mutating data are *not*
    considered CORS-only and must still carry a guard.
    """
    return bool(_CORS_HEADER_RE.search(body)) and not bool(_DATA_ACCESS_RE.search(body))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def scan_file(path: str) -> int:
    """Scan *path* for gate-7 violations; print each one and return the count."""
    try:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        return 0

    src = _with_trait_methods(src, path)
    # One-time, per-file context for the two delegated-guard patterns.
    cleaned = _strip_strings_and_comments(src)
    # `.github#365`: every guard lookup below runs against `gsrc`, which is
    # `src` with authentication-only guard clauses blanked to same-length
    # whitespace. Offsets, spans and line numbers are unchanged — only the text
    # the guard patterns get to see is. `src` itself is still what gets
    # reported, so findings name real lines.
    #
    # dossiq#799 adds the second blanking on the same principle: a guard whose
    # comparison value the CALLER supplies, and which therefore cannot refuse,
    # is demoted here rather than vetoed later, so every subsequent pattern
    # still gets its say. `demoted_spans` records where, so a method reported
    # below can name THIS rule instead of the generic one.
    gsrc, demoted_spans = _blank_unenforceable_guards(cleaned, src)
    is_or_repo = bool(_OR_NAMESPACE_RE.search(cleaned))
    # Pattern 2b context: does this leaf-app file name OpenRegister's
    # ObjectService? Comment-free source with strings KEPT — the container form
    # is a string literal (absent from `cleaned`), and a docblock mention must
    # not qualify a file.
    imports_or_object_service = bool(
        _OR_IMPORT_RE.search(_strip_strings_and_comments(src, keep_strings=True))
    )
    guard_helpers = _collect_guard_helpers(
        cleaned, gsrc, is_or_repo,
        leaf_or_delegation=(imports_or_object_service and not is_or_repo),
    )
    # Pattern 4 context: resolve this class's typed collaborators to real files
    # and read their guard-bearing methods out of their own source, then close
    # the same-class delegation graph over that. Both are lazy/cached; a file
    # with no @NoAdminRequired method never pays for them.
    collaborator_guards = _collaborator_guard_map(cleaned, path)
    delegated_guards = _delegated_guard_methods(cleaned, gsrc, collaborator_guards)
    # `#398` Pattern 6 context: this class's own method bodies, so clause 2 can
    # READ a `$this->helper()` it is about to veto on instead of assuming.
    helper_bodies = _class_method_bodies(cleaned, gsrc)
    collaborator_bodies = _collaborator_method_bodies(cleaned, path)

    violations = 0
    for name, head_start, sig_start, body_start, body_end, line_no in _find_method_bodies(src):
        head = src[head_start:body_start]
        # ``sig`` is the function declaration line (return type, parameter
        # types etc.) — included in guard checks so that ``TemplateResponse``
        # in the return-type hint is recognised (mirrors the bash gate's
        # behaviour of starting _body at the function declaration line).
        sig = src[sig_start:body_start]
        # `.github#365`: guard lookups read the de-authenticated body. Only the
        # authentication-only clauses differ from `src[body_start:body_end]`,
        # and those carry no data access, so the CORS and zero-input patterns
        # below are unaffected by reading it too.
        body = gsrc[body_start:body_end]
        # dossiq#799 — was any unenforceable comparison demoted inside THIS
        # method? Computed here because two places below need it.
        demoted_here_early = any(
            body_start <= s < body_end for s, _e in demoted_spans)

        # ---- Exemption 1: constructor -----------------------------------
        if name == "__construct":
            continue

        # ---- Exemption 2: CORS preflight handler by name ----------------
        # Nextcloud convention: preflightedCors / preflightedCorsItem / etc.
        # These are OPTIONS handlers that MUST be unauthenticated — the
        # browser sends them without credentials. Adding an auth guard here
        # would break all cross-origin preflight requests.
        if _is_preflight_cors_method(name):
            continue

        # Methods carrying @NoAdminRequired / #[NoAdminRequired] are in scope,
        # and so — since Pattern 8 — are @PublicPage ones. Before that, a
        # PublicPage method with no NoAdminRequired was dropped HERE, one
        # branch before the exemption that was blamed for the blindness: 267
        # of the fleet's 357 public controller methods never reached it. See
        # the Pattern 8 commentary.
        is_public_page = bool(_PUBLIC_PAGE_ANNOTATION_RE.search(head))
        if not _NO_ADMIN_RE.search(head) and not is_public_page:
            continue

        # ---- Exemption 3: CORS-headers-only body ------------------------
        # Catches oddly-named preflight handlers not covered by exemption 2.
        if _is_cors_only_body(body):
            continue

        # ---- Exemption 3b: @PublicPage that resolves nothing global -------
        # WAS: `@PublicPage` on the same method exempted it unconditionally,
        # "intentionally open to unauthenticated callers". That is a claim
        # about the CALLER, and the gate's question is about the OBJECT.
        # A public page still exempts — but only once Pattern 8 has read the
        # body and found that no caller-supplied identifier reaches a lookup
        # it can steer. Everything else in this loop still applies, so a
        # public method that carries a real guard, a resolved delegation or a
        # reason-bearing exempt tag clears exactly as it would have.
        if is_public_page and not _public_page_lookup_is_unscoped(
                cleaned, path, sig_start, body):
            continue

        # ---- Exemption 4: reason-bearing explicit exempt tag -------------
        # `@no-admin-idor-exempt <reason>` in the method docblock marks a
        # deliberately app-wide endpoint (read-only proxy, availability
        # probe, …) that takes no caller-supplied object id. The reason is
        # REQUIRED — a bare tag does not exempt (mirrors gate-16/19 exclude
        # conventions) — and reviewers treat the reason as a claim to verify.
        if _IDOR_EXEMPT_RE.search(head):
            continue

        # ---- dossiq#799: A GUARD THE CALLER DECIDES IS ITS OWN FINDING ---
        # Reported HERE, before every clearing pattern, and that placement is
        # the rule rather than an accident.
        #
        # Every pattern below answers "is this endpoint guarded somewhere?".
        # This one answers a different question — "does this method contain a
        # per-object check that cannot refuse?" — and the two are independent.
        # dossiq `InspectionChecklistController::submitResult()` proved it:
        # after the comparison was demoted, FOUR separate patterns still
        # cleared the method (a same-class helper, a collaborator, Pattern 2b's
        # OpenRegister delegation, and Pattern 6's session hand-off), so an
        # "unless something else clears it" spelling reported nothing at all
        # and the gate stayed exactly as blind as before.
        #
        # A comparison that can never refuse is dead authorisation code even
        # when a real guard sits beside it — that is gate-9 orphan-auth's whole
        # premise — and it is worse than absent, because an author opening the
        # file reads "already guarded" and moves on. The finding names the
        # method and the rule, and the runner reports this rule WARN-only, so
        # the cost of a wrong one is a line to read rather than a red build.
        #
        # The precision lives entirely in the demotion test, not here: see
        # `_unenforceable_comparison_guard`, which demands that every identity
        # comparison in the condition put a caller-supplied value on the other
        # side AND that the value either decides nothing or be skippable by
        # omitting it. A documented exemption above still wins.
        if demoted_here_early:
            print(f"{path}:{line_no} method={name} "
                  f"rule=request-sourced-object-guard")
            violations += 1
            continue

        # At least one authorisation guard must appear in the body OR the
        # function signature (e.g. TemplateResponse in the return type hint).
        #
        # ⚠️ The TemplateResponse alternative is withheld from a `@PublicPage`
        # method. Its stated reason — "NC middleware already guarantees an
        # authenticated session so there is no object access to gate" — is
        # true under `@NoAdminRequired` and FALSE under `@PublicPage`, which
        # is the annotation that turns the session guarantee off. A public
        # renderer that resolves a caller-supplied id into its template
        # parameters is the same exposure as a JSON one. An exemption's
        # reason is a testable claim; this one does not survive the move.
        if (_PUBLIC_TEMPLATE_STRIPPED_RE if is_public_page
                else _GUARD_BODY_RE).search(sig + body):
            # ...but a status-code-only body that never consults caller
            # identity is not authorising anything — see
            # `_guard_body_is_credible`. Falling through here does NOT report
            # the method; every later pattern still gets its say.
            if _guard_body_is_credible(sig + body):
                continue

        # ---- Pattern 7: in-body ownership comparison --------------------
        # An ownership mismatch answered with 404 rather than 403 is the
        # deliberate anti-oracle choice this gate's own FAIL message endorses.
        # Recognised by the CONDITION, for the same reason authentication is
        # demoted by the condition rather than by the status code.
        if _has_ownership_comparison_guard(cleaned, gsrc, body_start, body_end):
            continue

        # ---- Pattern 1: private guard-helper delegation -----------------
        # The routed method calls a same-class helper that performs the auth
        # (throws / returns 401/403/404 / is an is*Admin/assert*/guard*/
        # require*/ensure*/authorize* predicate) before its first mutation.
        if _calls_guard_helper_before_mutation(body, guard_helpers):
            continue

        # ---- Pattern 4: resolved delegation chain / collaborator guard ---
        # Either the routed method hands straight to a collaborator method
        # that was READ and found guard-bearing in its own file
        # ($this->responder->staffAction()), or it reaches one through a chain
        # of same-class helpers. Every hop is required to occur before the
        # first data mutation, and an unresolvable collaborator clears nothing.
        if _calls_collaborator_guard_before_mutation(body, collaborator_guards):
            continue
        if _calls_guard_helper_before_mutation(body, delegated_guards):
            continue
        if _calls_local_collaborator_guard_before_mutation(
                cleaned[body_start:body_end], cleaned, path):
            continue

        # ---- Pattern 2: OpenRegister data-layer RBAC delegation ---------
        # Inside the OpenRegister app, data access through ObjectService or a
        # *Mapper delegates per-object authz to OR's register RBAC +
        # multitenancy (ADR-022).
        if is_or_repo and _OR_RBAC_ACCESS_RE.search(body):
            continue

        # ---- Pattern 2b: a LEAF APP delegating to OpenRegister ----------
        # ADR-022 says apps consume OR's abstractions including RBAC, so a
        # leaf app that reaches its objects through OR's ObjectService has
        # delegated per-object authorisation and is guarded.
        #
        # Narrower than Pattern 2 on purpose: the facade only (a leaf app's
        # own *Mapper is its OWN storage and guards nothing), the import must
        # be OpenRegister's, and an explicit `_rbac: false` withdraws it —
        # that is the app declaring in code that OR is not authorising this
        # fetch, which is exactly when the leaf app must guard for itself.
        if (
            not is_or_repo
            and imports_or_object_service
            and _OR_FACADE_CALL_RE.search(body)
            and not _RBAC_DISABLED_RE.search(body)
        ):
            continue

        # ---- Pattern 3: session-scoped, no caller-supplied reference ----
        # Zero parameters + no request reads + a session-derived identity =
        # there is no direct object reference for an attacker to substitute,
        # so IDOR is not structurally possible. See the Pattern 3 commentary
        # for why all three conditions are required.
        _params = _parameter_list(cleaned, sig_start)
        # ⚠️ `cleaned`, never `src`: comments and string literals are blanked,
        # so a docblock naming `$this->userSession->getUser()` cannot satisfy
        # condition 3. `#415` — prose is not the guard, and it is not the
        # evidence either. Offsets are preserved, so the span is the same one.
        if _is_session_scoped_no_reference(_params, body,
                                           cleaned[body_start:body_end]):
            continue

        # ---- Pattern 3b: zero-input READ, no session identity needed ----
        # The caller controls no value at all, so there is no direct object
        # reference to substitute and IDOR is structurally impossible. Reads
        # only — a zero-input mutation still reports. See .github#297 and the
        # Pattern 3b commentary.
        if _is_zero_input_read_only(_params, body):
            continue

        # ---- Pattern 6: session-identity hand-off ------------------------
        # Every call that receives a caller-supplied parameter also receives a
        # session-derived identity, so the object reference is resolved under a
        # scope the caller cannot forge. This is the shape `.github#365`'s
        # blanking would otherwise have turned into 45 false positives in
        # doriath alone. See the Pattern 6 commentary.
        if _has_session_identity_handoff(body, _params, helper_bodies,
                                         collaborator_bodies):
            continue

        # NOTE (.github#315): the guidance that goes with this finding — that
        # the guard may live in a service or mapper two frames down — is
        # printed ONCE by the runner's gate-7 FAIL message, not appended here.
        # `filter_preexisting_methods.py` parses this line with
        # `rule=(?P<rule>.+)$`, so anything added after `rule=` becomes part of
        # the rule NAME and would silently break pre-existing filtering.
        # A `@PublicPage` finding gets its OWN rule name. The remedy differs:
        # there is no session identity to compare an owner against, so the
        # fix is to constrain the lookup to a scope the endpoint declares
        # public — not to add an ownership check. A distinct name also lets
        # triage separate the two populations without re-reading every hit.
        # dossiq#799: a method whose ONLY guard evidence was an unenforceable
        # caller-supplied comparison gets its OWN rule name. The remedy differs
        # from a bare missing guard — the code already contains something
        # guard-SHAPED, and "add a guard" reads as already-done to whoever
        # opens the file — and the runner reports this rule WARN-only while the
        # fleet works the population down, which needs the two separated.
        demoted_here = any(body_start <= s < body_end for s, _e in demoted_spans)
        if is_public_page:
            rule = "publicpage-unscoped-object-lookup"
        elif demoted_here:
            rule = "request-sourced-object-guard"
        else:
            rule = "no-auth-guard-in-body"
        print(f"{path}:{line_no} method={name} rule={rule}")
        violations += 1

    return violations


def main(argv: list[str]) -> int:
    total = 0
    for path in argv[1:]:
        total += scan_file(path)
    return 0  # exit 0 always — caller counts printed lines


if __name__ == "__main__":
    sys.exit(main(sys.argv))
