#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 135 (check_application_lifecycle.py).

Run: python3 scripts/lib/test_check_application_lifecycle.py
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_application_lifecycle as lc  # noqa: E402

HEAD = "<?php\nclass Application extends App implements IBootstrap {\n"


def app(register: str = "", boot: str = "", extra: str = "") -> str:
    return (HEAD
            + " public function register(IRegistrationContext $context): void {\n" + register + "\n }\n"
            + " public function boot(IBootContext $context): void {\n" + boot + "\n }\n"
            + extra + "}\n")


def phases(src: str) -> list[tuple[str, str]]:
    return [(phase, detail.split(":", 1)[0]) for _, phase, detail in lc.judge(src)]


class RegisterTest(unittest.TestCase):
    def test_registration_calls_pass(self):
        self.assertEqual(lc.judge(app(
            "$context->registerService(Foo::class, function (ContainerInterface $c) {"
            " return new Foo($c->get(Bar::class)); });\n"
            "$context->registerEventListener(A::class, B::class);\n"
            "$context->registerServiceAlias(I::class, C::class);")), [])

    def test_container_resolution_is_found(self):
        self.assertEqual(phases(app("$x = $context->getServerContainer()->get(IConfig::class);")),
                         [("register", "container")])

    def test_static_server_locator_is_found(self):
        self.assertEqual(phases(app("$x = \\OCP\\Server::get(IConfig::class);")), [("register", "container")])

    def test_config_read_is_found(self):
        got = phases(app("if ($this->config->getValueBool('app', 'k')) { $context->registerMiddleware(M::class); }"))
        self.assertEqual(got, [("register", "config")])

    def test_class_exists_is_found(self):
        self.assertEqual(phases(app("if (class_exists('OCA\\\\X\\\\Y')) {}")), [("register", "class_exists")])

    def test_filesystem_and_database_are_found(self):
        got = phases(app("$j = file_get_contents(__DIR__ . '/x.json');\n$qb = $db->getQueryBuilder();"))
        self.assertEqual(sorted(got), [("register", "database"), ("register", "filesystem")])

    def test_arrow_function_body_is_deferred(self):
        self.assertEqual(lc.judge(app("$context->registerService(Foo::class, fn ($c) => new Foo($c->get(B::class)));")),
                         [])

    def test_same_class_helper_is_followed(self):
        found = lc.judge(app("$this->registerAppHost($context);", extra=(
            " private function registerAppHost($context): void {\n  if (class_exists('X')) {}\n }\n")))
        self.assertEqual(len(found), 1)
        self.assertIn("in registerAppHost(), called from register()", found[0][2])
        self.assertEqual(found[0][0], 10)

    def test_comment_is_not_code(self):
        self.assertEqual(lc.judge(app("// $c->get(X::class) is deliberately not called here")), [])


class BootTest(unittest.TestCase):
    def test_wiring_in_boot_passes(self):
        self.assertEqual(lc.judge(app(boot="$context->injectFn(function (IEventDispatcher $d) {"
                                           " $d->addListener(E::class, L::class); });")), [])

    def test_setup_call_is_found(self):
        for call in ("importConfiguration", "initializeRegisters", "ensureSchemas", "provisionGroups",
                     "validateSetup", "backfillOwners", "migrateLegacy"):
            with self.subTest(call=call):
                got = lc.judge(app(boot=f"$this->settings->{call}();"))
                self.assertEqual(len(got), 1)
                self.assertIn(f"calls {call}()", got[0][2])

    def test_inject_fn_closure_runs_now(self):
        got = lc.judge(app(boot="$context->injectFn(function (SettingsService $s) { $s->importDefaults(); });"))
        self.assertEqual(len(got), 1)

    def test_deferred_listener_closure_is_not_boot_work(self):
        self.assertEqual(lc.judge(app(boot="$d->addListener(E::class, function () use ($s) { $s->ensureX(); });")),
                         [])

    def test_boot_container_get_is_allowed(self):
        self.assertEqual(lc.judge(app(boot="$r = $context->getServerContainer()->get(Registry::class);")), [])


class MainTest(unittest.TestCase):
    def run_main(self, files: dict) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            for rel, body in files.items():
                p = Path(tmp, rel)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(body, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = lc.main([tmp])
            return rc, out.getvalue()

    def test_no_application_is_not_applicable(self):
        rc, out = self.run_main({"lib/Service/S.php": "<?php class S {}"})
        self.assertEqual(rc, 4)
        self.assertIn("checked 0 Application class(es)", out)

    def test_non_bootstrap_class_with_register_is_not_judged(self):
        rc, _ = self.run_main({"lib/AppInfo/Autoloader.php":
                               "<?php class Autoloader { public static function register() { is_dir('x'); } }"})
        self.assertEqual(rc, 4)

    def test_finding_names_file_line_and_phase(self):
        rc, out = self.run_main({"lib/AppInfo/Application.php": app(boot="$this->s->importAll();")})
        self.assertEqual(rc, 1)
        self.assertIn("lib/AppInfo/Application.php:7 [boot] calls importAll()", out)
        self.assertIn("checked 1 Application class(es), 1 finding(s) (0 in register(), 1 in boot())", out)
        self.assertIn("blind spot", out)

    def test_clean_application_passes(self):
        rc, out = self.run_main({"lib/AppInfo/Application.php": app("$context->registerService(A::class, B::class);")})
        self.assertEqual(rc, 0)
        self.assertIn("0 finding(s)", out)


if __name__ == "__main__":
    unittest.main()
