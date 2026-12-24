#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_phantom_cross_app_rpc (gate-27). Run with:

    python3 scripts/lib/test_check_phantom_cross_app_rpc.py

or via pytest:

    python3 -m pytest scripts/lib/test_check_phantom_cross_app_rpc.py
"""
from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_phantom_cross_app_rpc as pcar  # noqa: E402


def _scan(src: str) -> list[str]:
    """Write *src* to a temp .php file, scan it, return printed finding lines."""
    with tempfile.NamedTemporaryFile(
        suffix=".php", mode="w", encoding="utf-8", delete=False
    ) as fh:
        fh.write(src)
        fh_name = fh.name
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            pcar.scan_file(fh_name)
    finally:
        os.unlink(fh_name)
    return [ln for ln in buf.getvalue().splitlines() if ln.strip()]


# ---------------------------------------------------------------------------
# Rule E — phantom FOUNDATION call (removed OR method), receiver-discriminated.
# ---------------------------------------------------------------------------

class RuleEReceiverDiscriminationTest(unittest.TestCase):
    """Rule E must fire ONLY when a denylisted method is called on an
    OpenRegister handle — never on a same-named method of another receiver.

    Regression guard for the receiver-blind false positive that flagged every
    method literally named ``publish`` across pipelinq/decidesk/shillinq/
    procest/softwarecatalog (NC Activity ``$activityManager->publish()``, an
    app's own ``$this->publish()``, an app-local ``$svc->publish()``).
    """

    def test_or_objectservice_publish_flagged(self):
        src = "<?php\n$this->objectService->publish($register, $schema, $id);\n"
        out = _scan(src)
        self.assertEqual(len(out), 1, out)
        self.assertIn("rule=phantom-foundation-call", out[0])
        self.assertIn("publish()", out[0])

    def test_or_objectentity_setpublished_flagged(self):
        src = "<?php\n$objectEntity->setPublished(new DateTime());\n"
        out = _scan(src)
        self.assertEqual(len(out), 1, out)
        self.assertIn("setPublished()", out[0])

    def test_or_object_setdepublished_flagged(self):
        src = "<?php\n$object->setDepublished($when);\n"
        out = _scan(src)
        self.assertEqual(len(out), 1, out)
        self.assertIn("setDepublished()", out[0])

    def test_or_handle_getpublished_flagged(self):
        src = "<?php\n$this->or->getPublished();\n"
        out = _scan(src)
        self.assertEqual(len(out), 1, out)
        self.assertIn("getPublished()", out[0])

    def test_nc_activity_manager_publish_not_flagged(self):
        """NC's first-party Activity stream IManager::publish — legitimate."""
        src = "<?php\n$this->activityManager->publish($event);\n"
        self.assertEqual(_scan(src), [])

    def test_app_own_publish_method_not_flagged(self):
        """An app calling its OWN private publish() helper — legitimate."""
        src = "<?php\n$this->publish('subject', 'type', [], 'lead', $id);\n"
        self.assertEqual(_scan(src), [])

    def test_app_local_publication_service_publish_not_flagged(self):
        """An app-local PublicationService->publish() — legitimate, not OR."""
        src = "<?php\n$this->publicationService->publish($type, $uuid, $user);\n"
        self.assertEqual(_scan(src), [])

    def test_app_local_notificatie_service_publish_not_flagged(self):
        src = "<?php\n$this->notificatieService->publish($payload);\n"
        self.assertEqual(_scan(src), [])

    def test_ori_publication_service_publish_not_flagged(self):
        src = "<?php\n$this->oriPublicationService->publish($votingRoundId);\n"
        self.assertEqual(_scan(src), [])

    def test_comment_line_never_flagged(self):
        src = "<?php\n// $this->objectService->publish() is removed\n"
        self.assertEqual(_scan(src), [])


# ---------------------------------------------------------------------------
# Rules A–D — the original cross-app command RPC patterns (unchanged).
# ---------------------------------------------------------------------------

class RulesABCDStillFireTest(unittest.TestCase):
    def test_getleaf_flagged(self):
        src = "<?php\n$registry->getLeaf('decidesk')->createDecision($x);\n"
        out = _scan(src)
        self.assertTrue(any("phantom-getleaf" in ln for ln in out), out)

    def test_call_fleet_appid_flagged(self):
        src = "<?php\n$registry->call('docudesk', 'createSigningRequest', []);\n"
        out = _scan(src)
        self.assertTrue(any("phantom-registry-call" in ln for ln in out), out)

    def test_call_non_fleet_string_not_flagged(self):
        src = "<?php\n$registry->call('some-external-source', 'op', []);\n"
        self.assertEqual(_scan(src), [])

    def test_integration_service_fqn_flagged(self):
        src = "<?php\nuse OCA\\OpenRegister\\Service\\IntegrationService;\n"
        out = _scan(src)
        self.assertTrue(
            any("phantom-integration-service" in ln for ln in out), out
        )

    def test_app_local_integration_service_not_flagged(self):
        src = "<?php\nuse OCA\\Shillinq\\Service\\ShillinqIntegrationService;\n"
        self.assertEqual(_scan(src), [])


def _scan_ext(src: str, suffix: str) -> list[str]:
    """As :func:`_scan`, for a file type other than ``.php``."""
    with tempfile.NamedTemporaryFile(
        suffix=suffix, mode="w", encoding="utf-8", delete=False
    ) as fh:
        fh.write(src)
        fh_name = fh.name
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            pcar.scan_file(fh_name)
    finally:
        os.unlink(fh_name)
    return [ln for ln in buf.getvalue().splitlines() if ln.strip()]


class ACommentDoesNotManufactureAFinding(unittest.TestCase):
    """#415/#423 — the comment test was ``startswith`` applied per LINE.

    It therefore recognised only a comment-OPENING line. One clean fixture
    produced THREE findings: an interior line of an unindented ``/* */``
    block, a TRAILING ``//`` comment, and a string literal. The first two are
    closed by masking; the third is #424 and is asserted here as it STANDS,
    so that a later change to string handling cannot pass silently.

    R1, R4, R5, R6 are CONTROLS — they pass both before and after — and exist
    so the negatives cannot be had by switching a rule off.
    """

    def test_R1_control_a_live_getLeaf_call_still_fires(self):
        src = "<?php\nreturn $this->registry->getLeaf($id);\n"
        self.assertTrue(any("phantom-getleaf" in ln for ln in _scan(src)))

    def test_R2_an_interior_block_comment_line_is_not_a_call(self):
        src = (
            "<?php\n"
            "class Reader {\n"
            "    /*\n"
            "    Before ADR-041 this called\n"
            "    $registry->getLeaf('zaak') to reach the other app. Removed.\n"
            "    */\n"
            "    public function read($id) { return $this->store->find($id); }\n"
            "}\n"
        )
        self.assertEqual(_scan(src), [])

    def test_R3_a_trailing_comment_is_not_a_call(self):
        src = (
            "<?php\n"
            "return $this->store->find($id); // never do $reg->getLeaf($id) here\n"
        )
        self.assertEqual(_scan(src), [])

    def test_R4_control_a_string_literal_still_counts_it_is_424(self):
        # NOT a fix. Rule B's evidence — ->call('decidesk', …) — IS a string
        # literal, so blanking literals here would delete the rule. This arm
        # records the remaining false positive rather than hiding it, and it
        # is the anti-widening pair for R2/R3: if someone closes it by
        # blanking strings, R6 goes red.
        src = "<?php\nreturn 'do not call $registry->getLeaf( on the registry';\n"
        self.assertTrue(any("phantom-getleaf" in ln for ln in _scan(src)))

    def test_R5_a_commented_out_js_call_is_not_a_call(self):
        src = (
            "export function read(id) {\n"
            "\t/*\n"
            "\tBefore ADR-041 this called registry.getLeaf(id); it no longer does.\n"
            "\t*/\n"
            "\treturn store.find(id) // never registry.getLeaf(id)\n"
            "}\n"
        )
        self.assertEqual(_scan_ext(src, ".js"), [])

    def test_R6_control_rule_B_still_reads_its_string_literal_argument(self):
        src = "<?php\n$registry->call('decidesk', 'createDecision', []);\n"
        self.assertTrue(any("phantom-registry-call" in ln for ln in _scan(src)))

    def test_R7_control_a_live_getLeaf_in_a_js_file_still_fires(self):
        src = "export const go = (id) => registry.getLeaf(id)\n"
        self.assertTrue(
            any("phantom-getleaf" in ln for ln in _scan_ext(src, ".js"))
        )

    def test_R8_the_mask_is_actually_wired_into_scan_file(self):
        # An unapplied change looks exactly like a passing test.
        import inspect

        src = inspect.getsource(pcar.scan_file)
        self.assertIn("_code_text(path, text)", src)


# ---------------------------------------------------------------------------
# FLEET_APP_IDS — current ids plus the retired ones (ADR-134 Consequences).
# ---------------------------------------------------------------------------

class FleetAppIdsTest(unittest.TestCase):
    def test_current_ids_are_known(self):
        for app_id in ("filinq", "dossiq", "decidiq", "learniq", "integriq", "humaniq", "planninq"):
            self.assertIn(app_id, pcar.FLEET_APP_IDS, app_id)

    def test_retired_ids_stay_phantom_targets(self):
        for app_id in ("docudesk", "procest", "decidesk", "scholiq", "openconnector"):
            self.assertIn(app_id, pcar.FLEET_APP_IDS, app_id)

    def test_call_to_a_current_id_flagged(self):
        out = _scan("<?php\n$registry->call('filinq', 'generate', []);\n")
        self.assertTrue(any("phantom-registry-call" in ln for ln in out), out)


# ---------------------------------------------------------------------------
# Rule F — the filinq channel (ADR-134 Decision 10). WARN lines only.
# ---------------------------------------------------------------------------

def _scan_as(src: str, self_app: str, suffix: str = ".php") -> list[str]:
    with tempfile.NamedTemporaryFile(
        suffix=suffix, mode="w", encoding="utf-8", delete=False
    ) as fh:
        fh.write(src)
        fh_name = fh.name
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            pcar.scan_file(fh_name, self_app)
    finally:
        os.unlink(fh_name)
    return [ln for ln in buf.getvalue().splitlines() if ln.strip()]


def _rules(out: list[str]) -> list[str]:
    return [ln.split(" rule=")[1].split(" ")[0] for ln in out]


class RuleFFilinqChannelTest(unittest.TestCase):
    def test_every_rule_f_line_is_a_warning(self):
        src = (
            "<?php\n"
            "$svc = $this->container->get(\\OCA\\Filinq\\Service\\PdfService::class);\n"
            "$pdf = \"%PDF-1.4\\n\";\n"
        )
        out = _scan_as(src, "dossiq")
        self.assertEqual(len(out), 2, out)
        self.assertTrue(all(" severity=warn " in ln for ln in out), out)

    def test_F1_internal_class_flagged(self):
        out = _scan_as("<?php\nuse OCA\\Filinq\\Service\\DocumentService;\n", "dossiq")
        self.assertEqual(_rules(out), ["filinq-internal-class"], out)

    def test_F1_string_class_name_flagged(self):
        out = _scan_as("<?php\nconst S = 'OCA\\\\DocuDesk\\\\Service\\\\PdfService';\n", "decidiq")
        self.assertEqual(_rules(out), ["filinq-internal-class"], out)

    def test_F1_contract_event_not_flagged(self):
        src = "<?php\nuse OCA\\Filinq\\Event\\DocumentGenerationRequestedEvent;\n"
        self.assertEqual(_scan_as(src, "dossiq"), [])

    def test_F1_bare_namespace_root_not_flagged(self):
        src = "<?php\n$map = ['filinq' => ['OCA\\Filinq', 'OCA\\DocuDesk']];\n"
        self.assertEqual(_scan_as(src, "launchpad"), [])

    def test_F1_filinq_itself_not_flagged(self):
        src = "<?php\nuse OCA\\Filinq\\Service\\DocumentService;\n"
        self.assertEqual(_scan_as(src, "filinq"), [])

    def test_F2_loopback_with_session_still_flagged(self):
        src = (
            "<?php\n"
            "$client = $this->clientService->newClient();\n"
            "$client->post($base . '/index.php/apps/filinq/api/pdf', [\n"
            "    'headers' => ['Cookie' => $cookie],\n"
            "]);\n"
        )
        out = _scan_as(src, "pipelinq")
        self.assertEqual(_rules(out), ["filinq-loopback-http"], out)

    def test_F2_docudesk_route_flagged(self):
        src = (
            "<?php\n"
            "$url = $this->urlGenerator->linkToRouteAbsolute('docudesk.pdf.render');\n"
            "$r = $this->clientService->newClient()->post($url, ['headers' => ['requesttoken' => $t]]);\n"
        )
        out = _scan_as(src, "decidiq")
        self.assertEqual(_rules(out), ["filinq-loopback-http"], out)

    def test_F2_link_for_the_browser_not_flagged(self):
        src = "<?php\n$link = $this->urlGenerator->linkToRoute('filinq.page.index');\n"
        self.assertEqual(_scan_as(src, "dossiq"), [])

    def test_F2_not_double_counted_with_rule_D(self):
        src = (
            "<?php\n"
            "$url = $this->urlGenerator->linkToRoute('filinq.pdf.render');\n"
            "$this->clientService->newClient()->post($url, ['body' => $x]);\n"
        )
        out = _scan_as(src, "dossiq")
        self.assertEqual(_rules(out), ["phantom-http-rpc"], out)

    def test_F3_pdf_bytes_flagged(self):
        out = _scan_as("<?php\n$pdf = \"%PDF-1.4\\n\" . $body;\n", "openregister")
        self.assertEqual(_rules(out), ["pdf-byte-assembly"], out)

    def test_F3_sprintf_pdf_bytes_flagged(self):
        out = _scan_as("<?php\nreturn sprintf(\"%%PDF-1.7\\n%s\", $x);\n", "integriq")
        self.assertEqual(_rules(out), ["pdf-byte-assembly"], out)

    def test_F3_js_pdf_bytes_flagged(self):
        out = _scan_as("const pdf = '%PDF-1.4\\n' + body\n", "dossiq", ".js")
        self.assertEqual(_rules(out), ["pdf-byte-assembly"], out)

    def test_F3_magic_byte_check_not_flagged(self):
        src = (
            "<?php\n"
            "if (str_starts_with($bytes, '%PDF-') === true) { return; }\n"
            "if (substr($bytes, 0, 8) === '%PDF-1.4') { return; }\n"
        )
        self.assertEqual(_scan_as(src, "opencatalogi"), [])

    def test_F3_filinq_itself_not_flagged(self):
        self.assertEqual(_scan_as("<?php\n$pdf = \"%PDF-1.7\\n\";\n", "filinq"), [])

    def test_F3_comment_not_flagged(self):
        self.assertEqual(_scan_as("<?php\n// writes %PDF-1.4 by hand\n", "dossiq"), [])

    def test_F4_other_apps_vendor_flagged(self):
        src = "<?php\n$a = $this->appManager->getAppPath('openregister').'/vendor/autoload.php';\n"
        out = _scan_as(src, "integriq")
        self.assertEqual(_rules(out), ["foreign-vendor-autoload"], out)

    def test_F4_relative_path_into_a_sibling_flagged(self):
        src = "<?php\nrequire_once __DIR__ . '/../../../filinq/vendor/autoload.php';\n"
        out = _scan_as(src, "dossiq")
        self.assertEqual(_rules(out), ["foreign-vendor-autoload"], out)

    def test_F4_applies_inside_filinq_too(self):
        src = "<?php\nrequire_once \\OC_App::getAppPath('openregister') . '/vendor/autoload.php';\n"
        out = _scan_as(src, "filinq")
        self.assertEqual(_rules(out), ["foreign-vendor-autoload"], out)

    def test_F4_own_vendor_not_flagged(self):
        src = (
            "<?php\n"
            "include_once __DIR__ . '/../../vendor/autoload.php';\n"
            "$p = $this->appManager->getAppPath('dossiq') . '/vendor/autoload.php';\n"
        )
        self.assertEqual(_scan_as(src, "dossiq"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
