#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_human_task_mechanism. Run with:

    python3 scripts/lib/test_check_human_task_mechanism.py
"""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_human_task_mechanism as htm  # noqa: E402


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _register(schemas: dict) -> str:
    return json.dumps({"openapi": "3.0.0", "components": {"schemas": schemas}})


class TaskShapedTest(unittest.TestCase):
    def test_named_task(self):
        self.assertIsNotNone(htm.task_shaped("crmTask", {"properties": {"subject": {}}}))

    def test_named_by_slug(self):
        self.assertIsNotNone(htm.task_shaped("ActionItem", {"slug": "action-item", "properties": {"x": {}}}))

    def test_todo(self):
        self.assertIsNotNone(htm.task_shaped("todo", {"properties": {"x": {}}}))

    def test_task_prefix_is_not_a_task(self):
        self.assertIsNone(htm.task_shaped("taskReport", {"properties": {"title": {}}}))

    def test_fragment_without_properties_is_skipped(self):
        self.assertIsNone(htm.task_shaped("crmTask", {"properties": {}}))
        self.assertIsNone(htm.task_shaped("crmTask", {"x-openregister": {}}))

    def test_shape_alone_is_not_a_task(self):
        # A case carries a handler, a status and a deadline; it is not a task.
        self.assertIsNone(htm.task_shaped("case", {"properties": {"assignee": {}, "status": {}, "dueDate": {}}}))


class ServiceShapedTest(unittest.TestCase):
    def test_task_service(self):
        self.assertTrue(htm.service_shaped("lib/Service/TaskService.php"))
        self.assertTrue(htm.service_shaped("lib/Service/ScheduledTaskService.php"))
        self.assertTrue(htm.service_shaped("lib/Db/CrmTaskMapper.php"))

    def test_action_item(self):
        self.assertTrue(htm.service_shaped("lib/Service/ActionItemWriter.php"))

    def test_db_entity(self):
        self.assertTrue(htm.service_shaped("lib/Db/CrmTask.php"))
        self.assertFalse(htm.service_shaped("lib/Service/CrmTask.php"))

    def test_interfaces_controllers_jobs_are_not_services(self):
        self.assertFalse(htm.service_shaped("lib/Kernel/Contracts/TaskServiceInterface.php"))
        self.assertFalse(htm.service_shaped("lib/Controller/TaskController.php"))
        self.assertFalse(htm.service_shaped("lib/BackgroundJob/BackupTask.php"))

    def test_camel_case_words_not_substrings(self):
        # Mastodon and ToDossier contain "todo" case-insensitively.
        self.assertFalse(htm.service_shaped("lib/Service/MastodonService.php"))
        self.assertFalse(htm.service_shaped("lib/Service/DelegatesToDossierService.php"))
        self.assertFalse(htm.service_shaped("lib/Service/TaskbarService.php"))


class VtodoTest(unittest.TestCase):
    def test_begin_vtodo(self):
        self.assertTrue(htm.writes_vtodo("$ics = \"BEGIN:VTODO\\r\\n\";"))

    def test_caldav_write_with_vtodo(self):
        self.assertTrue(htm.writes_vtodo("$t = 'VTODO';\n$backend->createCalendarObject($id, $uri, $ics);"))

    def test_vtodo_constant_alone_is_not_a_writer(self):
        self.assertFalse(htm.writes_vtodo("private const COMPONENTS = ['VEVENT', 'VTODO'];"))

    def test_comment_does_not_count(self):
        code = htm.code_lines("<?php\n/**\n * BEGIN:VTODO lives here one day\n */\nclass A {}\n")
        self.assertFalse(htm.writes_vtodo(code))


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def _run(self) -> list[list[str]]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(htm.main(["x", "lib"]), 0)
        return [line.split("\t") for line in buf.getvalue().splitlines()]

    def test_missing_root_inspects_nothing(self):
        self.assertEqual(self._run(), [["inspected", "0", "0"]])

    def test_register_schema_finding(self):
        _write(Path("lib/Settings/app_register.json"), _register({"crmTask": {"properties": {"subject": {}}}}))
        rows = self._run()
        self.assertEqual(rows[0], ["inspected", "1", "0"])
        self.assertIn("finding", rows[1][0])
        self.assertEqual(rows[1][1:3], ["schema", "lib/Settings/app_register.json"])

    def test_mock_and_example_registers_are_skipped(self):
        schema = _register({"crmTask": {"properties": {"subject": {}}}})
        _write(Path("lib/Settings/app_mock_register.json"), schema)
        _write(Path("lib/Settings/example-sets/demo.json"), schema)
        self.assertEqual(self._run(), [["inspected", "0", "0"]])

    def test_non_register_json_is_not_counted(self):
        _write(Path("lib/Settings/connections.json"), json.dumps({"connections": []}))
        _write(Path("lib/Settings/broken.json"), "{not json")
        self.assertEqual(self._run(), [["inspected", "0", "0"]])

    def test_or_consumer_is_compliant(self):
        _write(Path("lib/Service/ActionItemWriter.php"),
               "<?php\nuse OCA\\OpenRegister\\Service\\Task\\TaskService;\nclass ActionItemWriter {}\n")
        rows = self._run()
        self.assertEqual(rows[1][0], "compliant")
        self.assertEqual(rows[1][1:3], ["service", "lib/Service/ActionItemWriter.php"])

    def test_or_consumer_by_string_constant(self):
        _write(Path("lib/Service/ApprovalTaskBridge.php"),
               "<?php\nclass X { const C = 'OCA\\\\OpenRegister\\\\Service\\\\Task\\\\TaskService'; "
               "function f() { return \"BEGIN:VTODO\"; } }\n")
        kinds = {(r[0], r[1]) for r in self._run()[1:]}
        self.assertEqual(kinds, {("compliant", "vtodo")})

    def test_docblock_naming_or_does_not_make_a_consumer(self):
        _write(Path("lib/Service/TaskService.php"),
               "<?php\n/**\n * Should use OCA\\OpenRegister\\Service\\Task\\TaskService.\n */\nclass TaskService {}\n")
        rows = self._run()
        self.assertEqual(rows[1][:3], ["finding", "service", "lib/Service/TaskService.php"])

    def test_nextcloud_ai_task_is_not_a_human_task(self):
        _write(Path("lib/Service/SummaryTaskService.php"),
               "<?php\nuse OCP\\TaskProcessing\\IManager;\nclass SummaryTaskService {}\n")
        rows = self._run()
        self.assertEqual(rows[1][0], "compliant")

    def test_consumer_through_an_app_seam(self):
        _write(Path("lib/Service/Task/EngineTaskGateway.php"),
               "<?php\nclass EngineTaskGateway implements EngineTaskGatewayInterface {\n"
               "    private const TASK_SERVICE = 'OCA\\OpenRegister\\Service\\Task\\TaskService';\n}\n")
        _write(Path("lib/Service/Task/EngineTaskStore.php"),
               "<?php\nclass EngineTaskStore { public function __construct(private EngineTaskGatewayInterface $g) {} }\n")
        _write(Path("lib/Service/Task/OwnTaskStore.php"), "<?php\nclass OwnTaskStore {}\n")
        rows = {(r[0], r[2]) for r in self._run()[1:]}
        self.assertIn(("compliant", "lib/Service/Task/EngineTaskStore.php"), rows)
        self.assertIn(("finding", "lib/Service/Task/OwnTaskStore.php"), rows)

    def test_vtodo_writer_and_service_both_reported(self):
        _write(Path("lib/Service/TaskCalendarExportService.php"),
               "<?php\nclass TaskCalendarExportService { function f($b) { "
               "$b->createCalendarObject(1, 'u', 'VTODO'); } }\n")
        rows = {(r[0], r[1]) for r in self._run()[1:]}
        self.assertEqual(rows, {("finding", "service"), ("finding", "vtodo")})


if __name__ == "__main__":
    unittest.main()
