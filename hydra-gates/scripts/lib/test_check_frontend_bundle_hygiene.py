#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 138 (check_frontend_bundle_hygiene.py).

Run: python3 scripts/lib/test_check_frontend_bundle_hygiene.py
"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_frontend_bundle_hygiene as gate  # noqa: E402

GOOD_WEBPACK = (
    "const webpackConfig = require('@nextcloud/webpack-vue-config')\n"
    "const isDev = process.env.NODE_ENV === 'development'\n"
    "webpackConfig.devtool = isDev ? 'cheap-source-map' : 'hidden-source-map'\n"
    "module.exports = webpackConfig\n"
)


def write(root: Path, rel: str, content) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")


def run(root: Path, *extra: str) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = gate.main([str(root), *extra])
    return rc, buf.getvalue()


class AppTree(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        write(self.root, "package.json", {"name": "demo", "dependencies": {"vue": "^3.5.0"}})
        write(self.root, "webpack.config.js", GOOD_WEBPACK)
        write(self.root, "src/main.js", "import { createApp } from 'vue'\ncreateApp({}).mount('#app')\n")

    def tearDown(self):
        self._tmp.cleanup()


class DevtoolTest(AppTree):
    def test_hidden_source_map_in_production_branch_passes(self):
        rc, out = run(self.root)
        self.assertEqual(rc, 0, out)
        self.assertIn("[gate-138] frontend-bundle-hygiene: checked webpack.config.js", out)

    def test_source_map_in_production_branch_fails(self):
        write(self.root, "webpack.config.js", GOOD_WEBPACK.replace("'hidden-source-map'", "'source-map'"))
        rc, out = run(self.root)
        self.assertEqual(rc, 1)
        self.assertIn("webpack.config.js:3: production devtool is 'source-map'", out)

    def test_false_in_production_branch_fails(self):
        write(self.root, "webpack.config.js", GOOD_WEBPACK.replace("'hidden-source-map'", "false"))
        rc, out = run(self.root)
        self.assertEqual(rc, 1)
        self.assertIn("production devtool is 'false'", out)

    def test_hidden_only_in_dev_branch_fails(self):
        write(self.root, "webpack.config.js",
              "webpackConfig.devtool = isDev ? 'hidden-source-map' : 'source-map'\n")
        rc, out = run(self.root)
        self.assertEqual(rc, 1, out)

    def test_production_condition_reads_the_true_branch(self):
        write(self.root, "webpack.config.js",
              "webpackConfig.devtool = isProduction ? 'hidden-source-map' : 'eval'\n")
        self.assertEqual(run(self.root)[0], 0)

    def test_object_literal_form(self):
        write(self.root, "webpack.config.js", "module.exports = {\n\tdevtool: 'hidden-source-map',\n}\n")
        self.assertEqual(run(self.root)[0], 0)

    def test_no_devtool_inherits_source_map(self):
        write(self.root, "webpack.config.js", "module.exports = require('@nextcloud/webpack-vue-config')\n")
        rc, out = run(self.root)
        self.assertEqual(rc, 1)
        self.assertIn("no devtool is set", out)

    def test_devtool_named_only_in_a_comment_does_not_count(self):
        write(self.root, "webpack.config.js",
              "// webpackConfig.devtool = 'hidden-source-map'\nwebpackConfig.devtool = 'source-map'\n")
        self.assertEqual(run(self.root)[0], 1)

    def test_last_assignment_wins(self):
        write(self.root, "webpack.config.js",
              GOOD_WEBPACK + "webpackConfig.devtool = 'source-map'\n")
        self.assertEqual(run(self.root)[0], 1)

    def test_vite_hidden_sourcemap(self):
        (self.root / "webpack.config.js").unlink()
        write(self.root, "vite.config.ts", "export default { build: { sourcemap: 'hidden' } }\n")
        self.assertEqual(run(self.root)[0], 0)
        write(self.root, "vite.config.ts", "export default { build: { sourcemap: true } }\n")
        self.assertEqual(run(self.root)[0], 1)


class DependencyTest(AppTree):
    def test_unused_dependency_fails(self):
        write(self.root, "package.json", {"dependencies": {"vue": "^3", "moment": "^2"}})
        rc, out = run(self.root)
        self.assertEqual(rc, 1)
        self.assertIn("dependency 'moment' is declared and imported nowhere", out)

    def test_subpath_scoped_and_dynamic_imports_count(self):
        write(self.root, "package.json", {"dependencies": {
            "vue": "^3", "lodash": "^4", "@nextcloud/l10n": "^3", "chart.js": "^4", "leaflet": "^1"}})
        write(self.root, "src/a.js", "import cloneDeep from 'lodash/cloneDeep'\n"
                                     "import { t } from '@nextcloud/l10n'\n"
                                     "const c = () => import('chart.js')\n")
        write(self.root, "src/b.vue", "<style>\n@import '~leaflet/dist/leaflet.css';\n</style>\n")
        self.assertEqual(run(self.root)[0], 0)

    def test_import_in_a_comment_does_not_count(self):
        write(self.root, "package.json", {"dependencies": {"vue": "^3", "moment": "^2"}})
        write(self.root, "src/a.js", "// import moment from 'moment'\n")
        self.assertEqual(run(self.root)[0], 1)

    def test_peer_of_a_declared_dependency_is_exempt(self):
        write(self.root, "package.json", {"dependencies": {
            "vue": "^3", "@conduction/nextcloud-vue": "^2", "@nextcloud/vue": "^9"}})
        write(self.root, "src/a.js", "import { CnAppRoot } from '@conduction/nextcloud-vue'\n")
        write(self.root, "package-lock.json", {"packages": {"node_modules/@conduction/nextcloud-vue": {
            "peerDependencies": {"@nextcloud/vue": "^9.0.0", "vue": "^3.5.0"}}}})
        self.assertEqual(run(self.root)[0], 0)

    def test_used_by_build_config_or_package_json_counts(self):
        write(self.root, "package.json", {"dependencies": {
            "vue": "^3", "@nextcloud/webpack-vue-config": "^6", "@nextcloud/browserslist-config": "^3"},
            "browserslist": ["extends @nextcloud/browserslist-config"]})
        write(self.root, "webpack.config.js",
              "const webpackConfig = require('@nextcloud/webpack-vue-config')\n" + GOOD_WEBPACK)
        self.assertEqual(run(self.root)[0], 0)

    def test_require_resolve_in_build_config_counts(self):
        write(self.root, "package.json", {"dependencies": {"vue": "^3", "path-browserify": "^1"}})
        write(self.root, "webpack.config.js",
              GOOD_WEBPACK + "webpackConfig.resolve = { fallback: { path: require.resolve('path-browserify') } }\n")
        self.assertEqual(run(self.root)[0], 0)

    def test_types_and_dev_dependencies_are_not_judged(self):
        write(self.root, "package.json", {"dependencies": {"vue": "^3", "@types/node": "^20"},
                                          "devDependencies": {"eslint": "^9"}})
        self.assertEqual(run(self.root)[0], 0)


class ImportTest(AppTree):
    def test_lodash_barrel_fails(self):
        write(self.root, "src/a.js", "import { debounce } from 'lodash'\n")
        rc, out = run(self.root)
        self.assertEqual(rc, 1)
        self.assertIn("src/a.js:1: imports the full lodash barrel", out)

    def test_lodash_require_fails_and_per_function_passes(self):
        write(self.root, "src/a.js", "const _ = require('lodash')\n")
        self.assertEqual(run(self.root)[0], 1)
        write(self.root, "src/a.js", "import debounce from 'lodash/debounce'\n")
        self.assertEqual(run(self.root)[0], 0)

    def test_vue_apexcharts_fails_in_vue_file(self):
        write(self.root, "src/Chart.vue",
              "<template><div /></template>\n<script>\nimport VueApexCharts from 'vue-apexcharts'\n</script>\n")
        rc, out = run(self.root)
        self.assertEqual(rc, 1)
        self.assertIn("src/Chart.vue:3: imports 'vue-apexcharts' directly", out)

    def test_vue3_apexcharts_fails(self):
        write(self.root, "src/a.js", "import VueApexCharts from 'vue3-apexcharts'\n")
        self.assertEqual(run(self.root)[0], 1)

    def test_apexcharts_in_an_html_comment_passes(self):
        write(self.root, "src/Chart.vue", "<!-- import from 'vue-apexcharts' -->\n<template><div /></template>\n")
        self.assertEqual(run(self.root)[0], 0)


class ScopeTest(AppTree):
    def scope(self, *paths: str) -> str:
        f = self.root / ".scope"
        f.write_text("\n".join(paths) + "\n", encoding="utf-8")
        return str(f)

    def test_no_package_json_is_not_applicable(self):
        (self.root / "package.json").unlink()
        rc, out = run(self.root)
        self.assertEqual(rc, 4)
        self.assertIn("no package.json", out)

    def test_diff_without_frontend_change_is_not_applicable(self):
        write(self.root, "webpack.config.js", "webpackConfig.devtool = 'source-map'\n")
        rc, out = run(self.root, "--changed-files-file", self.scope("lib/Foo.php"))
        self.assertEqual(rc, 4, out)

    def test_diff_judges_only_changed_sources(self):
        write(self.root, "webpack.config.js", "webpackConfig.devtool = 'source-map'\n")
        write(self.root, "src/old.js", "import _ from 'lodash'\n")
        write(self.root, "src/new.js", "import debounce from 'lodash/debounce'\n")
        self.assertEqual(run(self.root, "--changed-files-file", self.scope("src/new.js"))[0], 0)
        self.assertEqual(run(self.root, "--changed-files-file", self.scope("src/old.js"))[0], 1)
        self.assertEqual(run(self.root, "--changed-files-file", self.scope("webpack.config.js"))[0], 1)

    def test_diff_judges_only_added_dependencies(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        write(self.root, "package.json", {"dependencies": {"vue": "^3", "moment": "^2"}})
        git = ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-qm", "base"], check=True)
        base = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        write(self.root, "package.json", {"dependencies": {"vue": "^3", "moment": "^2", "dayjs": "^1"}})
        rc, out = run(self.root, "--changed-files-file", self.scope("package.json"), "--base", base)
        self.assertEqual(rc, 1, out)
        self.assertIn("'dayjs'", out)
        self.assertNotIn("'moment'", out)


if __name__ == "__main__":
    unittest.main()
