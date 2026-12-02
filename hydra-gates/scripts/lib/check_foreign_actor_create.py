#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-140 foreign-actor-create — a write that takes an actor id checks it.

ADR-132 Decision 4, "foreign actors on create". A mutating endpoint that takes
a user or member id from the caller (`grantorId`, `holderId`, `assigneeId`,
`ownerId`, ...) validates it: the id equals the caller, or the caller holds a
role that permits acting for others. Without that, any logged-in user can
create a grant, an assignment or an ownership in someone else's name.

The names are the ones that say WHO ACTS or WHO HOLDS the result: the
grantor, holder, assignee, owner, author. The counterparty of a grant (a
grantee, a member being added, a delegate) is named by the caller by design
and is not an actor.

A finding is a write (POST, PUT, PATCH, DELETE) reachable by a non-admin
(`#[NoAdminRequired]` or `#[PublicPage]`) that reads an actor id from the
request, as a method parameter, a `getParam('<name>')` or a `['<name>']`
array read, and in whose code (comments blanked; the method plus the
same-class helpers it calls one frame down):

* the id is never compared (`===`, `!==`, `==`, `!=`) with anything, and
* there is no role check: `requireAction()`, `authorize*()`, `isAdmin*()`,
  `requireAdmin()`, `hasRole*()`, `isInGroup()`, `can<Verb>()`.

Comparing the id is the "equals the caller" half; a role check is the "may act
for others" half. Either one clears the method. An endpoint that overwrites the
id from the session (`$ownerId = $user->getUID()`) does not take it from the
caller and is not reported.

Usage::

    check_foreign_actor_create.py <app-root> <php-file> [<php-file> ...]

Prints one finding per line, then `# checked <n> non-admin write(s) in <m>
file(s): <k> finding(s)`. Exits 0 when it ran.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controller_routes  # noqa: E402

_ACTOR = (
    r"(?:(?:grantor|granter|holder|assignee|owner|actor|author|creator|initiator|requester|"
    r"requestor|submitter|delegator|user)_?(?:Id|Uid|UserId)|createdBy|assignedTo|performedBy|"
    r"actingAs|onBehalfOf)"
)
_ACTOR_NAME_RE = re.compile(rf"^{_ACTOR}$", re.IGNORECASE)
_PARAM_RE = re.compile(r"\$(?P<name>\w+)")
_GETPARAM_RE = re.compile(rf"getParam\s*\(\s*['\"](?P<name>{_ACTOR})['\"]", re.IGNORECASE)
_KEYREAD_RE = re.compile(rf"\[\s*['\"](?P<name>{_ACTOR})['\"]\s*\]", re.IGNORECASE)

_ROLE_CHECK_RE = re.compile(
    r"\brequireAction\s*\(|\bauthorize\w*\s*\(|\bisAdmin\w*\s*\(|\brequireAdmin\s*\(|"
    r"\bhasRole\w*\s*\(|\bisInGroup\s*\(|(?:->|::)\s*can[A-Z]\w*\s*\(|\brequireRole\w*\s*\(",
)
_CMP = r"(?:===|!==|==|!=)"


def _actor_inputs(meth: controller_routes.Method) -> list[str]:
    names: list[str] = []
    for pm in _PARAM_RE.finditer(meth.params):
        if _ACTOR_NAME_RE.match(pm.group("name")):
            names.append(pm.group("name"))
    for rx in (_GETPARAM_RE, _KEYREAD_RE):
        for m in rx.finditer(meth.body):
            if m.group("name") not in names:
                names.append(m.group("name"))
    return names


def _overwritten_from_session(name: str, code: str) -> bool:
    return re.search(
        rf"\${re.escape(name)}\s*=\s*[^;]*(?:getUID\s*\(|getUser\s*\(|->userId\b)", code
    ) is not None


def _compared(name: str, code: str) -> bool:
    """The id, as a variable or an array key, sits on either side of a comparison."""
    ref = rf"(?:\${re.escape(name)}\b|\[\s*['\"]{re.escape(name)}['\"]\s*\])"
    if re.search(rf"{ref}[^;{{}}\n]{{0,80}}?{_CMP}|{_CMP}[^;{{}}\n]{{0,80}}?{ref}", code):
        return True
    # A local the id was read into, then compared: `$owner = $this->request->getParam('ownerId'); if ($owner !== $uid)`.
    for am in re.finditer(rf"\$(?P<local>\w+)\s*=\s*[^;]*{ref}", code):
        local = re.escape(am.group("local"))
        if re.search(rf"\${local}\b[^;{{}}\n]{{0,80}}?{_CMP}|{_CMP}[^;{{}}\n]{{0,80}}?\${local}\b", code):
            return True
    getparam = rf"getParam\s*\(\s*['\"]{re.escape(name)}['\"]"
    for am in re.finditer(rf"\$(?P<local>\w+)\s*=\s*[^;]*{getparam}", code):
        local = re.escape(am.group("local"))
        if re.search(rf"\${local}\b[^;{{}}\n]{{0,80}}?{_CMP}|{_CMP}[^;{{}}\n]{{0,80}}?\${local}\b", code):
            return True
    return False


def scan(app_root: str, files: list[str]) -> tuple[int, int, int]:
    routes = controller_routes.route_verbs(app_root)
    checked = findings = 0
    for path in files:
        _cls, routed, by_name = controller_routes.routed_methods(path, routes)
        for meth, verbs in routed:
            if not controller_routes.is_write(verbs) or not controller_routes.non_admin(meth):
                continue
            checked += 1
            code = controller_routes.surface(meth, by_name)
            if _ROLE_CHECK_RE.search(code):
                continue
            for name in _actor_inputs(meth):
                if _overwritten_from_session(name, code) or _compared(name, code):
                    continue
                verb = "/".join(sorted(verbs & controller_routes.WRITE_VERBS))
                print(
                    f"{path}:{meth.line} method={meth.name} actor={name} "
                    f"rule=foreign-actor-unchecked — {verb} reaches this non-admin method, it "
                    f"takes '{name}' from the caller, and nothing compares it with the caller "
                    f"or checks a role that may act for others. Refuse unless {name} equals "
                    f"the session user's UID, or the caller holds such a role (ADR-132 "
                    f"Decision 4)."
                )
                findings += 1
                break
    return checked, len(files), findings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: check_foreign_actor_create.py <app-root> <php-file>...", file=sys.stderr)
        return 2
    checked, nfiles, findings = scan(argv[1], argv[2:])
    print(f"# checked {checked} non-admin write(s) in {nfiles} file(s): {findings} finding(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
