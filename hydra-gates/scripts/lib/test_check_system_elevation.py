#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate 97: elevation from a forbidden caller, including component directories."""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_system_elevation as cse  # noqa: E402

ELEVATING = "<?php\nclass X\n{\n    public function go(): void\n    {\n        $this->ctx->runAsSystem(fn () => 1);\n    }\n}\n"


class ForbiddenCallers(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="gate97-")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_on(self, rel, src=ELEVATING):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src)
        buf = io.StringIO()
        argv = sys.argv
        sys.argv = ["x", self.root]
        try:
            with contextlib.redirect_stdout(buf):
                rc = cse.main()
        finally:
            sys.argv = argv
        return rc, buf.getvalue()

    def test_a_controller_in_lib_controller_fails(self):
        rc, out = self.run_on("lib/Controller/ThingController.php")
        self.assertEqual(rc, 1, out)

    def test_a_controller_in_a_component_directory_fails(self):
        rc, out = self.run_on("lib/Search/Controller/ThingController.php")
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL  lib/Search/Controller/ThingController.php:6", out)

    def test_a_flow_node_in_a_component_directory_fails(self):
        rc, out = self.run_on("lib/Workflow/Service/Flow/Nodes/SendNode.php")
        self.assertEqual(rc, 1, out)

    def test_a_background_job_in_a_component_directory_may_elevate(self):
        rc, out = self.run_on("lib/Search/BackgroundJob/ReindexJob.php")
        self.assertEqual(rc, 0, out)

    def test_a_controller_directory_two_levels_down_is_not_a_component(self):
        rc, out = self.run_on("lib/Service/Thing/Controller/Helper.php")
        self.assertEqual(rc, 0, out)

    def test_a_layer_directory_is_not_read_as_a_component(self):
        rc, out = self.run_on("lib/Service/Flow/Engine/Runner.php")
        self.assertEqual(rc, 0, out)


def _php(body, ctor=""):
    return (
        "<?php\nuse OCA\\OpenRegister\\Kernel\\Contracts\\SystemOperationContextInterface;\n"
        "class X\n{\n" + ctor + "    public function go(): void\n    {\n" + body + "\n    }\n}\n"
    )


PROMOTED = "    public function __construct(private readonly SystemOperationContextInterface $scope)\n    {\n    }\n"
PROPERTY = "    private ?SystemOperationContextInterface $context = null;\n"


class InjectedContract(unittest.TestCase):
    """The contract form: `->run(` on a name the file types with SystemOperationContextInterface."""

    setUp = ForbiddenCallers.setUp
    tearDown = ForbiddenCallers.tearDown
    run_on = ForbiddenCallers.run_on

    def test_a_promoted_contract_property_run_in_a_controller_fails(self):
        rc, out = self.run_on("lib/Controller/C.php", _php("        $this->scope->run(fn () => 1);", PROMOTED))
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL  lib/Controller/C.php:", out)

    def test_a_nullable_typed_property_run_in_a_flow_node_fails(self):
        rc, out = self.run_on("lib/Flow/N.php", _php("        $this->context->run(fn () => 1);", PROPERTY))
        self.assertEqual(rc, 1, out)

    def test_a_typed_parameter_run_in_a_controller_fails(self):
        src = (
            "<?php\nclass X\n{\n    public function go(SystemOperationContextInterface $ctx): void\n"
            "    {\n        $ctx->run(fn () => 1);\n    }\n}\n"
        )
        rc, out = self.run_on("lib/Controller/C.php", src)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL  lib/Controller/C.php:6", out)

    def test_a_container_lookup_chained_to_run_fails(self):
        rc, out = self.run_on(
            "lib/Controller/C.php",
            _php("        $this->container->get(SystemOperationContextInterface::class)->run(fn () => 1);"),
        )
        self.assertEqual(rc, 1, out)

    def test_a_nullsafe_run_on_the_contract_fails(self):
        rc, out = self.run_on("lib/Controller/C.php", _php("        $this->context?->run(fn () => 1);", PROPERTY))
        self.assertEqual(rc, 1, out)

    def test_an_instance_built_in_place_and_run_fails(self):
        rc, out = self.run_on("lib/Controller/C.php", _php("        (new SystemOperationContext())->run(fn () => 1);"))
        self.assertEqual(rc, 1, out)

    def test_an_injected_scope_with_an_in_place_fallback_fails(self):
        rc, out = self.run_on(
            "lib/Flow/N.php",
            _php("        ($this->other ?? new \\OCA\\OpenRegister\\Service\\SystemOperationContext())->run(fn () => 1);"),
        )
        self.assertEqual(rc, 1, out)

    def test_the_injected_contract_in_a_migration_may_elevate(self):
        rc, out = self.run_on("lib/Migration/M.php", _php("        $this->scope->run(fn () => 1);", PROMOTED))
        self.assertEqual(rc, 0, out)
        self.assertIn("1 elevate", out)

    def test_asking_is_active_is_not_elevation(self):
        rc, out = self.run_on("lib/Controller/C.php", _php("        $this->scope->isActive();", PROMOTED))
        self.assertEqual(rc, 0, out)

    def test_run_on_an_untyped_name_is_not_elevation(self):
        rc, out = self.run_on("lib/Controller/C.php", _php("        $this->job->run(fn () => 1);", PROMOTED))
        self.assertEqual(rc, 0, out)

    def test_the_contract_named_in_a_comment_is_not_elevation(self):
        src = _php("        // SystemOperationContextInterface $job then $job->run(\n        $this->job->run(1);")
        rc, out = self.run_on("lib/Controller/C.php", src)
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
