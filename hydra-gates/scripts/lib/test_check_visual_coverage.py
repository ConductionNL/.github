#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""test_check_visual_coverage.py — gate-26 helper self-tests.

WHY THIS EXISTS
===============
``check_visual_coverage.py`` shipped with no test suite at all, and it
returned its FINDING COUNT as its exit status:

    return count          # -> sys.exit(count)

An exit status is one byte. Measured on openregister 2026-08-08 by planting
uncovered page components under ``src/views/``:

    260 findings  ->  exit 4  ->  runner printed "FAIL — 4 new page component(s)"
    256 findings  ->  exit 0  ->  runner printed "[gate-26] visual-coverage: PASS"

while this helper's own stdout read ``FAIL — 256 new page component(s)`` on
the very same run. Two numbers for one measurement means one of them came
through a lossy channel. It is the identical defect ConductionNL/.github#209
fixed in gate-19's helper.

``test_the_256_case`` below is the one that matters: it constructs exactly the
count whose low byte is zero, so the pre-fix helper reports success. The other
tests keep the repair honest in the opposite direction — an empty scope is not
a pass, and a covered page is not a finding.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The expected statuses are written as LITERALS, deliberately. Importing the
# module's own EXIT_* names would make the test agree with whatever the module
# currently believes, and a suite that cannot disagree with its subject is not
# a test. These are the values the runner's gate-26 branch reads.
EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_EMPTY_SCOPE = 3

_passed = 0
_failed: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    global _passed
    if cond:
        _passed += 1
        print(f"  PASS  {name}")
    else:
        _failed.append(name)
        print(f"  FAIL  {name}{(' — ' + detail) if detail else ''}")


PAGE = """<template>
\t<div class="p">x</div>
</template>

<script>
export default {{ name: 'P{n}' }}
</script>
"""


# keepiq#198: tests/e2e/visual/** is credited only when the app's CI Playwright
# config runs it. Every fixture below that proves coverage THROUGH the visual
# directory therefore ships this config, which declares a project collecting it.
_CI_CONFIG_RUNS_VISUAL = """import { defineConfig, devices } from '@playwright/test'
export default defineConfig({
	testDir: __dirname,
	projects: [
		{ name: 'chromium', testIgnore: ['**/visual/**'], use: { ...devices['Desktop Chrome'] } },
		{ name: 'visual', testMatch: /visual\\/.*\\.spec\\.(ts|js)/, use: { ...devices['Desktop Chrome'] } },
	],
})
"""

def _git(args: list[str], cwd: Path) -> None:
    subprocess.run(
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
        cwd=str(cwd),
        check=True,
        capture_output=True,
    )


def _repo(n_pages: int, *, covered: bool = False) -> tempfile.TemporaryDirectory:
    """A git repo whose HEAD commit ADDS ``n_pages`` page components."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    (root / "src" / "views").mkdir(parents=True)
    (root / "README.md").write_text("base\n")
    # `git init -b` is not available on older gits in the fleet images.
    _git(["init", "-q"], root)
    _git(["add", "-A"], root)
    _git(["commit", "-qm", "base"], root)
    for i in range(1, n_pages + 1):
        (root / "src" / "views" / f"P{i}.vue").write_text(PAGE.format(n=i))
    if covered:
        vis = root / "tests" / "e2e" / "visual"
        vis.mkdir(parents=True)
        (root / "tests" / "e2e" / "playwright.config.ts").write_text(_CI_CONFIG_RUNS_VISUAL)
        for i in range(1, n_pages + 1):
            (vis / f"p{i}.spec.js").write_text(
                f"test('P{i}', async () => {{ await expect(page)"
                f".toHaveScreenshot('P{i}.png') }})\n"
            )
    _git(["add", "-A"], root)
    _git(["commit", "-qm", "add pages", "--allow-empty"], root)
    return tmp


def _run(root: Path, base_ref: str | None) -> tuple[int, str]:
    env = dict(os.environ)
    env.pop("HYDRA_GATE_BASE_REF", None)
    if base_ref:
        env["HYDRA_GATE_BASE_REF"] = base_ref
    out = subprocess.run(
        [sys.executable, str(HERE / "check_visual_coverage.py"), str(root)],
        capture_output=True,
        text=True,
        env=env,
    )
    return out.returncode, out.stdout


def _reported_count(stdout: str) -> int | None:
    for line in stdout.splitlines():
        if "FAIL — " in line and "new page component" in line:
            return int(line.split("FAIL — ")[1].split()[0])
    return None


# ---------------------------------------------------------------------------
print("== gate-26 helper: an exit status is a STATUS, never a count ==")

with _repo(3) as t:
    rc, out = _run(Path(t), "HEAD~1")
    check(
        "3 uncovered pages -> exit status 1 (FAIL), not 3",
        rc == EXIT_FAIL,
        f"rc={rc}",
    )
    check("the count travels on stdout", _reported_count(out) == 3, out.strip()[-120:])

with _repo(256) as t:
    rc, out = _run(Path(t), "HEAD~1")
    # THE MUTANT-KILLING CASE. Pre-fix this returned 256, whose low byte is 0,
    # so the process exited SUCCESS and the runner printed PASS.
    check(
        "256 uncovered pages -> exit status 1, NOT 0 (the byte-wrap false green)",
        rc == EXIT_FAIL,
        f"rc={rc} — pre-fix this was 0 and gate-26 reported PASS",
    )
    check(
        "the helper still reports all 256 on stdout",
        _reported_count(out) == 256,
        out.strip()[-120:],
    )

with _repo(260) as t:
    rc, _ = _run(Path(t), "HEAD~1")
    check(
        "260 uncovered pages -> exit status 1, not 4 (260 mod 256)",
        rc == EXIT_FAIL,
        f"rc={rc}",
    )

# ---------------------------------------------------------------------------
print("== gate-26 helper: an empty scope is not a pass (#268) ==")

with _repo(0) as t:
    rc, out = _run(Path(t), "HEAD~1")
    check(
        "a diff that ADDS no page component -> EXIT_EMPTY_SCOPE, not PASS",
        rc == EXIT_EMPTY_SCOPE,
        f"rc={rc}",
    )
    check("...and says so", "EMPTY SCOPE" in out or "NOT APPLICABLE" in out, out.strip())

# ---------------------------------------------------------------------------
print("== gate-26 helper: covered pages pass (no widening) ==")

with _repo(3, covered=True) as t:
    rc, out = _run(Path(t), "HEAD~1")
    check("3 pages each with a visual baseline -> PASS", rc == EXIT_PASS, out.strip())

# ---------------------------------------------------------------------------
print("== gate-26 helper: no base ref means FULL TREE, not a silent diff (#242) ==")

with _repo(3) as t:
    # The pages are in the FIRST-PARENT history, so a diff against HEAD finds
    # nothing added. An unscoped caller must still see all three.
    rc, out = _run(Path(t), None)
    check(
        "no HYDRA_GATE_BASE_REF -> every page in the tree is audited",
        rc == EXIT_FAIL and _reported_count(out) == 3,
        f"rc={rc} out={out.strip()[-140:]}",
    )

with _repo(3, covered=True) as t:
    rc, out = _run(Path(t), None)
    check(
        "full-tree mode still passes when every page is baselined",
        rc == EXIT_PASS,
        out.strip()[-140:],
    )

# ---------------------------------------------------------------------------
# .github#309 — A DIRECTORY IS NOT A PAGE
# ---------------------------------------------------------------------------
# The `src/views/` rule is a path-shaped proxy: any child component living
# beside its page was called a page. Measured full-tree, openconnector reported
# 40 and softwarecatalog 17, the majority of both being rows, widgets, form
# fragments and NC settings panels.
#
# The remedy the finding offers a non-page is only ever `@visual exclude`, so
# an over-matching heuristic MANUFACTURES WAIVERS — and a fleet trained to
# waive false positives will waive true ones.
#
# The replacement asks for reachability and is conservative: a file is dropped
# only on POSITIVE evidence that it is somebody's child. Every arm below pairs
# a relaxation with the true positive it must not swallow.
print()
print("== gate-26: a directory is not a page (.github#309) ==")


def _repo_mixed(*, manifest: str | None = None,
                extra: dict[str, str] | None = None) -> tempfile.TemporaryDirectory:
    """A repo with one routed page and one child component beside it."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    (root / "src" / "views").mkdir(parents=True)
    (root / "README.md").write_text("base\n")
    _git(["init", "-q"], root)
    _git(["add", "-A"], root)
    _git(["commit", "-qm", "base"], root)
    (root / "src" / "views" / "FlowDetailPage.vue").write_text(PAGE.format(n=1))
    (root / "src" / "views" / "FlowStepRow.vue").write_text(PAGE.format(n=2))
    # The page imports the row: that import is the evidence of child-ness.
    (root / "src" / "views" / "FlowDetailPage.vue").write_text(
        "<template><div><FlowStepRow /></div></template>\n"
        "<script>\nimport FlowStepRow from './FlowStepRow.vue'\n"
        "export default { name: 'FlowDetailPage', components: { FlowStepRow } }\n"
        "</script>\n")
    if manifest is not None:
        (root / "src" / "manifest.json").write_text(manifest)
    for rel, body in (extra or {}).items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    _git(["add", "-A"], root)
    _git(["commit", "-qm", "add", "--allow-empty"], root)
    return tmp


_MANIFEST_V2 = """{
  "pages": [
    {"id": "FlowDetail", "type": "custom", "route": "/flows/:id", "component": "FlowDetailPage"}
  ]
}"""

# arm 1 — the child component is no longer a finding; the routed page still is.
with _repo_mixed(manifest=_MANIFEST_V2) as t:
    rc, out = _run(Path(t), None)
    check(
        "arm 1: a child component beside its page is NOT reported",
        "FlowStepRow" not in out,
        out.strip()[-200:],
    )
    check(
        "arm 1: the routed page beside it IS still reported",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out and _reported_count(out) == 1,
        f"rc={rc} out={out.strip()[-200:]}",
    )

# arm 2 — THE TRUE POSITIVE. With nothing importing it, a page-dir component
# cannot be PROVED a child, so it stays in scope. Absence of evidence must not
# become evidence of absence.
with _repo(3) as t:
    rc, out = _run(Path(t), None)
    check(
        "arm 2: unimported page-dir components are all still reported",
        rc == EXIT_FAIL and _reported_count(out) == 3,
        f"rc={rc} out={out.strip()[-160:]}",
    )

# arm 3 — THE ABUSE CONTROL. A manifest page is ALWAYS in scope, even when some
# other component also imports it. Otherwise a single stray import anywhere in
# src/ would silence a genuinely routed screen — the blanket this must not be.
_IMPORTER = ("<template><div><FlowDetailPage /></div></template>\n"
             "<script>\nimport FlowDetailPage from './views/FlowDetailPage.vue'\n"
             "export default { name: 'Shell' }\n</script>\n")
with _repo_mixed(manifest=_MANIFEST_V2, extra={"src/Shell.vue": _IMPORTER}) as t:
    rc, out = _run(Path(t), None)
    check(
        "arm 3: a manifest-declared page stays in scope even when imported",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out,
        f"rc={rc} out={out.strip()[-200:]}",
    )

# arm 4 — a router reference is reachability too, with no manifest at all.
_ROUTER = ("import { createRouter } from 'vue-router'\n"
           "import FlowDetailPage from './views/FlowDetailPage.vue'\n"
           "export default createRouter({ routes: [{ path: '/flows/:id',"
           " component: FlowDetailPage }] })\n")
with _repo_mixed(extra={"src/router.js": _ROUTER, "src/Shell.vue": _IMPORTER}) as t:
    rc, out = _run(Path(t), None)
    check(
        "arm 4: a router-referenced page stays in scope with no manifest",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out,
        f"rc={rc} out={out.strip()[-200:]}",
    )
    check(
        "arm 4: the child beside it is still dropped",
        "FlowStepRow" not in out,
        out.strip()[-200:],
    )

# ---------------------------------------------------------------------------
# arm 5 — a page-dir component the manifest ALSO declares is reached through
# its manifest id. An e2e test that opens `/apps/<app>/<id>` drives it, so the
# id must be a needle (openregister's SearchIndex, page id `tables`, opened by a
# dozen CI specs, was reported as uncovered). A test naming another id is not.
_E2E_BY_ID = ("import { test } from '@playwright/test'\n"
              "test('opens the flow', async ({ page }) => {\n"
              "  await page.goto('/index.php/apps/x/FlowDetail/1')\n"
              "})\n")
with _repo_mixed(manifest=_MANIFEST_V2,
                 extra={"tests/e2e/flow.spec.ts": _E2E_BY_ID}) as t:
    rc, out = _run(Path(t), None)
    check(
        "arm 5: an e2e test opening the manifest id covers the page-dir page",
        "FlowDetailPage.vue" not in out,
        f"rc={rc} out={out.strip()[-200:]}",
    )
with _repo_mixed(manifest=_MANIFEST_V2,
                 extra={"tests/e2e/flow.spec.ts": _E2E_BY_ID.replace("FlowDetail", "OtherPage")}) as t:
    rc, out = _run(Path(t), None)
    check(
        "arm 5: an e2e test opening another id does not cover it",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out,
        f"rc={rc} out={out.strip()[-200:]}",
    )

# .github#309 (second defect, found while fixing the first) — the manifest half
# of this gate was DEAD on every manifest-V2 app. `type:"page"` never occurs in
# a v2 manifest; screens are declared in a top-level `pages[]` array whose
# `type` is a RENDERER kind (index/detail/custom/…). Measured on openconnector:
# 35 declared pages, 0 resolved.
#
# And the `component` a v2 page names is the REGISTERED identifier, which need
# not match the filename — softwarecatalog's `/portfolio-report` names
# `PortfolioReportView`, aliased by `customComponents.js` to
# `views/organisaties/PortfolioReport.vue`. Without following that alias the
# reachability rule above drops a genuinely routed page.
print()
print("== gate-26: manifest-V2 pages resolve, including aliased components ==")

_MANIFEST_ALIASED = """{
  "pages": [
    {"id": "FlowDetail", "type": "custom", "route": "/flows/:id", "component": "FlowDetailView"}
  ]
}"""
_ALIAS_REGISTRY = ("import FlowDetailView from './views/FlowDetailPage.vue'\n"
                   "export default { FlowDetailView }\n")

sys.path.insert(0, str(HERE))
import check_visual_coverage as _cvc  # noqa: E402

with _repo_mixed(manifest=_MANIFEST_V2) as t:
    # Directly on the unit that was broken: 0 resolved on every v2 app.
    getattr(_cvc, '_ALIAS_CACHE', {}).clear()
    _mp = _cvc._manifest_page_components(Path(t.name if hasattr(t, "name") else str(t)))
    check(
        "a manifest-V2 pages[] entry resolves to its component file",
        list(_mp.values()) == ["FlowDetail"],
        f"resolved={_mp}",
    )

with _repo_mixed(manifest=_MANIFEST_ALIASED,
                 extra={"src/customComponents.js": _ALIAS_REGISTRY,
                        "src/Shell.vue": _IMPORTER}) as t:
    getattr(_cvc, '_ALIAS_CACHE', {}).clear()
    _mp = _cvc._manifest_page_components(Path(t.name if hasattr(t, "name") else str(t)))
    check(
        "a v2 page whose component is an ALIAS resolves to the aliased file",
        list(_mp.keys()) == ["src/views/FlowDetailPage.vue"],
        f"resolved={_mp}",
    )
    rc, out = _run(Path(t), None)
    check(
        "a v2 page whose component is an ALIAS still resolves and is reported",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out,
        f"rc={rc} out={out.strip()[-220:]}",
    )

# The control for the alias resolver: an alias that points at NOTHING must not
# invent a page.
_MANIFEST_DANGLING = """{
  "pages": [
    {"id": "Ghost", "type": "custom", "route": "/ghost", "component": "NoSuchView"}
  ]
}"""
with _repo_mixed(manifest=_MANIFEST_DANGLING) as t:
    rc, out = _run(Path(t), None)
    check(
        "a manifest component resolving to no file adds no page",
        "NoSuchView" not in out,
        out.strip()[-200:],
    )

# ---------------------------------------------------------------------------
# A COMMENT IS NOT A BASELINE (.github#358)
# ---------------------------------------------------------------------------
# `is_covered()` asks only whether the component's name appears anywhere in the
# concatenated e2e corpus, and the corpus was the RAW BYTES of every file. So a
# sentence saying you still OWE a baseline satisfied the gate that checks
# whether you have one — measured in the fleet as docudesk 7, openregister 6,
# opencatalogi 3, procest 2, softwarecatalog 2, pipelinq 2, and triggered by
# doriath *while writing the warning paragraph that documents it*.
#
# Both arms below are required. Without the second, "blank the whole corpus"
# would score as a repair — and blanking string literals specifically is the
# `.github#230` mistake (gate-58's evidence IS a string), so the accepted arm
# deliberately proves coverage through a string.
print()
print("== gate-26: a comment must not be enough (.github#358) ==")

_VISUAL_REAL = """import { test, expect } from '@playwright/test'
test('the page renders', async ({ page }) => {
\tawait page.goto('/index.php/apps/fx/#/flow-detail')
\tawait expect(page.locator('.page-1')).toBeVisible()
\tawait expect(page).toHaveScreenshot('FlowDetailPage.png')
})
"""

_VISUAL_COMMENT_ONLY = """import { test, expect } from '@playwright/test'
// NOTE: FlowDetailPage still owes a baseline — tracked separately. Do not
// add one in this file.
test('something else entirely', async ({ page }) => {
\tawait page.goto('/')
\tawait expect(page.locator('body')).toBeVisible()
})
"""

with _repo_mixed(extra={"tests/e2e/visual/x.spec.ts": _VISUAL_COMMENT_ONLY,
                         "tests/e2e/playwright.config.ts": _CI_CONFIG_RUNS_VISUAL}) as t:
    rc, out = _run(Path(t), None)
    check(
        "a comment saying a page still OWES a baseline is not coverage",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out,
        f"rc={rc} out={out.strip()[-220:]}",
    )

with _repo_mixed(extra={"tests/e2e/visual/x.spec.ts": _VISUAL_REAL,
                         "tests/e2e/playwright.config.ts": _CI_CONFIG_RUNS_VISUAL}) as t:
    rc, out = _run(Path(t), None)
    check(
        "a spec that navigates to the page and screenshots it still counts",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-220:]}",
    )

# The reference lives ONLY inside a string literal. Blanking string contents
# would make this arm red and turn the repair into a dead gate (.github#230).
_VISUAL_STRING_ONLY = """import { test, expect } from '@playwright/test'
test('baseline', async ({ page }) => {
\tawait page.goto('/')
\tawait expect(page).toHaveScreenshot('FlowDetailPage.png')
})
"""
with _repo_mixed(extra={"tests/e2e/visual/x.spec.ts": _VISUAL_STRING_ONLY,
                         "tests/e2e/playwright.config.ts": _CI_CONFIG_RUNS_VISUAL}) as t:
    rc, out = _run(Path(t), None)
    check(
        "a reference that exists only as a STRING literal still counts",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-220:]}",
    )

# A .png baseline named after the component is the canonical proof and must be
# untouched by the corpus change — its filename is the whole reference.
with _repo_mixed(extra={"tests/e2e/playwright.config.ts": _CI_CONFIG_RUNS_VISUAL}) as t:
    _b = Path(t) / "tests" / "e2e" / "visual"
    _b.mkdir(parents=True)
    (_b / "FlowDetailPage.png").write_bytes(b"\x89PNG\r\n")
    rc, out = _run(Path(t), None)
    check(
        "a .png baseline named after the component still counts",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-220:]}",
    )

# ---------------------------------------------------------------------------
# keepiq#198: A BASELINE CI NEVER RUNS IS NOT A PROOF
# ---------------------------------------------------------------------------
# The fleet's CI Playwright configs (keepiq, pipelinq) give their only project
# `testIgnore: ['**/visual/**']`, because the PNG baselines are made on a
# developer machine. tests/e2e/visual/** was still credited, so a page whose
# only proof was a baseline passed while CI never opened it. Every arm that
# withholds credit is paired with one that keeps it, so "never credit visual"
# would not pass this block either.
print()
print("== gate-26: tests/e2e/visual counts only when CI runs it (keepiq#198) ==")

# The keepiq shape, verbatim in the part that matters: one project, with
# '**/visual/**' in its own testIgnore, and a COMMENT naming visual that must
# not be read as configuration.
_CI_CONFIG_IGNORES_VISUAL = """import { defineConfig, devices } from '@playwright/test'
export default defineConfig({
\ttestDir: __dirname,
\t// the visual project runs locally only: `npx playwright test --project visual`
\tprojects: [
\t\t{
\t\t\tname: 'chromium',
\t\t\ttestIgnore: [
\t\t\t\t'**/node_modules/**',
\t\t\t\t'**/visual/**',
\t\t\t],
\t\t\tuse: { ...devices['Desktop Chrome'] },
\t\t},
\t],
})
"""

_BASELINE_ONLY = {"tests/e2e/visual/x.spec.ts": _VISUAL_REAL}

with _repo_mixed(extra={**_BASELINE_ONLY,
                        "tests/e2e/playwright.config.ts": _CI_CONFIG_IGNORES_VISUAL}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198 RED-BEFORE: a baseline the CI config ignores does NOT cover the page",
        rc == EXIT_FAIL and "FlowDetailPage.vue" in out,
        f"rc={rc} out={out.strip()[-260:]}",
    )
    check(
        "#198: the run says WHY the visual directory earned no credit",
        "is NOT credited" in out and "no project collects" in out,
        out.strip()[-260:],
    )

with _repo_mixed(extra=dict(_BASELINE_ONLY)) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198: no CI Playwright config at all -> a baseline earns no credit",
        rc == EXIT_FAIL and "no CI Playwright config" in out,
        f"rc={rc} out={out.strip()[-260:]}",
    )

with _repo_mixed(extra={**_BASELINE_ONLY,
                        "tests/e2e/playwright.config.ts": _CI_CONFIG_RUNS_VISUAL}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198 control: a config with a project that runs visual/ keeps the credit",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-260:]}",
    )

# Executed e2e tests outside visual/ still count when visual/ is ignored.
_EXECUTED = """import { test, expect } from '@playwright/test'
test('flow detail opens', async ({ page }) => {
\tawait page.goto('/index.php/apps/fx/#/flow-detail')
\tawait expect(page.getByTestId('FlowDetailPage')).toBeVisible()
})
"""
with _repo_mixed(extra={**_BASELINE_ONLY,
                        "tests/e2e/workflows/flow.spec.ts": _EXECUTED,
                        "tests/e2e/playwright.config.ts": _CI_CONFIG_IGNORES_VISUAL}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198: an EXECUTED e2e test still covers the page when visual/ is ignored",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-260:]}",
    )

with _repo_mixed(extra={**_BASELINE_ONLY,
                        "tests/e2e/playwright.config.ts": _CI_CONFIG_IGNORES_VISUAL}) as t:
    pg = Path(t) / "src" / "views" / "FlowDetailPage.vue"
    pg.write_text("<!-- @visual exclude rendered by the settings framework, not the SPA -->\n"
                  + pg.read_text())
    rc, out = _run(Path(t), None)
    check(
        "#198: @visual exclude <reason> still counts when visual/ is ignored",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-260:]}",
    )

# Playwright semantics: a project's own testIgnore REPLACES the top-level one.
_CI_CONFIG_TOP_IGNORE_OVERRIDDEN = """import { defineConfig } from '@playwright/test'
export default defineConfig({
\ttestIgnore: ['**/visual/**'],
\tprojects: [
\t\t{ name: 'chromium' },
\t\t{ name: 'visual', testIgnore: ['**/node_modules/**'] },
\t],
})
"""
with _repo_mixed(extra={**_BASELINE_ONLY,
                        "tests/e2e/playwright.config.ts": _CI_CONFIG_TOP_IGNORE_OVERRIDDEN}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198: a project whose own testIgnore replaces a top-level visual ignore runs it",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-260:]}",
    )

_CI_CONFIG_TOP_IGNORE_ONLY = _CI_CONFIG_TOP_IGNORE_OVERRIDDEN.replace(
    "{ name: 'visual', testIgnore: ['**/node_modules/**'] }", "{ name: 'firefox' }")
with _repo_mixed(extra={**_BASELINE_ONLY,
                        "tests/e2e/playwright.config.ts": _CI_CONFIG_TOP_IGNORE_ONLY}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198: a top-level visual ignore that every project inherits withholds credit",
        rc == EXIT_FAIL,
        f"rc={rc} out={out.strip()[-260:]}",
    )

# The CI config is found through the app's `playwright-test-path`, read from
# its caller workflow. openregister uses tests/e2e/ci, whose testDir does not
# reach tests/e2e/visual unless it says so.
_CALLER = """jobs:
  quality:
    uses: ConductionNL/.github/.github/workflows/quality.yml@main
    with:
      playwright-test-path: tests/e2e/ci
"""
_CI_SUBDIR_CONFIG = """import { defineConfig } from '@playwright/test'
export default defineConfig({
\ttestDir: __dirname,
\tprojects: [{ name: 'chromium' }],
})
"""
with _repo_mixed(extra={**_BASELINE_ONLY,
                        ".github/workflows/code-quality.yml": _CALLER,
                        "tests/e2e/ci/playwright.config.ts": _CI_SUBDIR_CONFIG}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198: a CI config whose testDir does not reach tests/e2e/visual withholds credit",
        rc == EXIT_FAIL,
        f"rc={rc} out={out.strip()[-260:]}",
    )

with _repo_mixed(extra={**_BASELINE_ONLY,
                        ".github/workflows/code-quality.yml": _CALLER,
                        "tests/e2e/ci/playwright.config.ts":
                            _CI_SUBDIR_CONFIG.replace("testDir: __dirname",
                                                      "testDir: path.join(__dirname, '..')")}) as t:
    rc, out = _run(Path(t), None)
    check(
        "#198: the same config with testDir reaching tests/e2e keeps the credit",
        rc == EXIT_PASS,
        f"rc={rc} out={out.strip()[-260:]}",
    )

print()
print(f"{_passed}/{_passed + len(_failed)} passed")
if _failed:
    print("FAILED: " + ", ".join(_failed))
    sys.exit(1)
sys.exit(0)
