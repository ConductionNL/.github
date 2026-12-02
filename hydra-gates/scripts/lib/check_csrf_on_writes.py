#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-139 csrf-on-writes — `#[NoCSRFRequired]` on a write follows the session.

ADR-132 Decision 5. CSRF protection exists to protect the session cookie, so:

* `#[NoCSRFRequired]` on a GET is allowed and not judged here;
* on a write (POST, PUT, PATCH, DELETE) it is allowed only when the method
  verifies its own signature or token (a webhook, an OAuth callback, a machine
  caller with a bearer token) AND says which check it relies on in a comment
  beside the attribute;
* on a write authenticated by the Nextcloud session it is never allowed. A
  public browser form keeps the request token too: `#[PublicPage]` is not a
  reason to drop it.

Two findings, both counted:

    rule=session-write-without-csrf     nothing in the method, or in a
                                        same-class helper one call down,
                                        verifies a signature or token
    rule=csrf-exemption-not-explained   it does, but no comment within two
                                        lines of the attribute names the check

"Verifies" is read from CODE (comments blanked, strings kept): an HMAC
compare, `hash_equals()`, a bearer or Authorization header, a signature or
token verifier, a password check. The session is not such a credential:
`getUser()` and `IUserSession` do not count, which is the point of the rule.

Usage::

    check_csrf_on_writes.py <app-root> <php-file> [<php-file> ...]

Prints one finding per line, then `# checked <n> write(s) carrying
#[NoCSRFRequired] in <m> file(s): <k> finding(s)`. Exits 0 when it ran; the
summary line is the evidence it finished.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controller_routes  # noqa: E402

# The request carries its own credential, and the code checks it.
_SELF_VERIFY_RE = re.compile(
    r"hash_hmac\s*\(|"
    r"hash_equals\s*\(|"
    r"openssl_verify\s*\(|"
    r"sodium_crypto_sign_verify\w*\s*\(|"
    r"password_verify\s*\(|"
    r"->\s*checkPassword\s*\(|"
    r"\bBearer\b|"
    r"HTTP_AUTHORIZATION|"
    r"->\s*getHeader\s*\(\s*['\"](?:Authorization|[\w-]*(?:Signature|Token|Key|Secret|Hmac)[\w-]*)['\"]|"
    r"->\s*(?:verify|validate|check|authenticate)\w*(?:Signature|Token|Hmac|Secret|ApiKey|Key|Jwt|Webhook|Request|Caller|Credentials?)\s*\(|"
    r"->\s*\w*(?:Signature|Hmac|Jwt)\w*\s*\(|"
    r"->\s*authenticate\w*\s*\(|"
    r"\b(?:token|secret|signature|apiKey|credential)\s*:\s*\$|"
    r"\b\w*(?:Signature|Token)\w*Exception\b|"
    r"\b(?:JWT|Jwt)::decode\s*\(",
    re.IGNORECASE,
)

# A comment beside the attribute that names the check relied on.
_EXPLAINED_RE = re.compile(
    r"signature|signed|hmac|token|bearer|api[-_ ]?key|secret|webhook|oauth|jwt|"
    r"shared key|machine caller|basic auth|password",
    re.IGNORECASE,
)
_COMMENT_RE = re.compile(r"//[^\n]*|#(?!\[)[^\n]*|/\*.*?\*/", re.S)


def _explained(head: str) -> bool:
    """A comment within two lines of the NoCSRFRequired marker names the check."""
    lines = head.split("\n")
    for i, line in enumerate(lines):
        if "NoCSRFRequired" not in line:
            continue
        window = "\n".join(lines[max(0, i - 2):i + 3]).replace("NoCSRFRequired", "")
        for cm in _COMMENT_RE.finditer(window):
            if _EXPLAINED_RE.search(cm.group(0)):
                return True
        # A docblock tag carries its reason on the same line: `* @NoCSRFRequired HMAC`.
        if re.match(r"^\s*\*", line) and _EXPLAINED_RE.search(line):
            return True
    return False


def scan(app_root: str, files: list[str]) -> tuple[int, int, int]:
    routes = controller_routes.route_verbs(app_root)
    checked = findings = 0
    for path in files:
        _cls, routed, by_name = controller_routes.routed_methods(path, routes)
        for meth, verbs in routed:
            if not controller_routes.is_write(verbs) or not meth.has("NoCSRFRequired"):
                continue
            checked += 1
            verb = "/".join(sorted(verbs & controller_routes.WRITE_VERBS))
            if not _SELF_VERIFY_RE.search(controller_routes.surface(meth, by_name)):
                print(
                    f"{path}:{meth.line} method={meth.name} rule=session-write-without-csrf — "
                    f"{verb} reaches this method, it carries #[NoCSRFRequired], and nothing in "
                    f"it verifies a signature or token of its own. A write authenticated by the "
                    f"Nextcloud session keeps the CSRF check (ADR-132 Decision 5): remove "
                    f"#[NoCSRFRequired] and make its frontend callers send requesttoken "
                    f"(@nextcloud/axios) or OCS-APIRequest: true in the same change (gate-48)."
                )
                findings += 1
            elif not _explained(meth.head):
                print(
                    f"{path}:{meth.line} method={meth.name} rule=csrf-exemption-not-explained — "
                    f"{verb} reaches this method and it verifies its own credential, but no "
                    f"comment beside #[NoCSRFRequired] says which check it relies on. Add one, "
                    f"e.g. `#[NoCSRFRequired] // HMAC signature in X-Signature` (ADR-132 Decision 5)."
                )
                findings += 1
    return checked, len(files), findings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: check_csrf_on_writes.py <app-root> <php-file>...", file=sys.stderr)
        return 2
    checked, nfiles, findings = scan(argv[1], argv[2:])
    print(f"# checked {checked} write(s) carrying #[NoCSRFRequired] in {nfiles} file(s): {findings} finding(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
