#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for generate_mock_register (gates 99/100). Run with:

    python3 scripts/lib/test_generate_mock_register.py

WHY THIS SUITE EXISTS
---------------------
The generator had no tests, and three defects in it were each SILENT — every
one produced a plausible, valid-looking result and exited 0.

1. DISCOVERY WAS NARROWER THAN COLLECTION. Schema definitions were swept only
   from files that also DECLARE a register. humaniq declares its register with
   a list of 54 schema names in one file and defines all 54 across thirty
   others that declare no register, so every name resolved to no definition
   and the tool announced "declares no schemas — nothing to generate". Three
   apps were written off on the strength of that sentence.

2. A SCHEMA SPLIT ACROSS FILES WAS TRUNCATED TO WHICHEVER SORTED FIRST.
   pipelinq ships a base `ticket` and a separate CTI overlay whose own comment
   says the overlay must land there "or OpenRegister's magic-table columns for
   these fields never exist". `setdefault` kept one half and discarded the
   other. Both halves are real schemas, so both outcomes generate objects that
   validate — nothing could notice.

3. THE APP ID CAME FROM THE CHECKOUT DIRECTORY. `x-openregister.app` is what
   the descriptor inventory resolves a register to an app by. Five of eight
   fleet apps already ship an `<id>` that differs from their directory name,
   so their descriptors named an app that does not exist. A cross-app id is a
   runtime lookup: it does not error, it finds nobody.

Every class below plants the defect's input and asserts the generator handles
it, AND asserts the property that would be wrong under the old behaviour. An
arm that only ever sees input both versions handle proves nothing.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_mock_register as gmr  # noqa: E402


def _schema(properties: dict, **extra) -> dict:
    """A minimal schema the generator can actually synthesise against."""
    return {"type": "object", "properties": properties, **extra}


def _write(root: Path, relative: str, payload: dict) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def _app(root: Path, app_id: str | None = "widget") -> None:
    """Lay down appinfo/info.xml, or omit it when app_id is None."""
    if app_id is None:
        return
    path = root / "appinfo" / "info.xml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"<info><id>{app_id}</id></info>", encoding="utf-8")


class DefinitionsAcrossFiles(unittest.TestCase):
    """Defect 1: a schema defined in a file that declares no register."""

    def _modular_app(self, root: Path) -> None:
        # The register names its schemas but defines none of them — exactly
        # humaniq's shape.
        _write(
            root,
            "lib/Settings/widget_register.json",
            {
                "x-openregister": {"type": "application", "app": "widget"},
                "components": {
                    "registers": {"widget": {"schemas": ["Employee", "Payslip"]}},
                    "schemas": {},
                },
            },
        )
        # Definitions live elsewhere, in files declaring NO register.
        _write(
            root,
            "lib/Settings/schemas/employee.json",
            {"components": {"schemas": {"Employee": _schema({"name": {"type": "string"}})}}},
        )
        _write(
            root,
            "lib/Settings/schemas/payslip.json",
            {"components": {"schemas": {"Payslip": _schema({"gross": {"type": "number"}})}}},
        )

    def test_a_schema_defined_away_from_its_register_is_still_resolved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._modular_app(root)

            _registers, owns, definitions = gmr._register_schema_map(str(root))

            # 🔴 THE ASSERTION THAT FAILS UNDER THE OLD BEHAVIOUR. Sweeping
            # definitions only from register-declaring files left `definitions`
            # empty, so `owns['widget']` filtered down to [] and the generator
            # reported the app as carrying no schemas.
            self.assertEqual(sorted(definitions), ["Employee", "Payslip"])
            self.assertEqual(owns["widget"], ["Employee", "Payslip"])

    def test_it_generates_objects_for_those_schemas_rather_than_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._modular_app(root)

            built = gmr.build(str(root), "widget", 3, None)
            objects = built["components"]["objects"]

            self.assertEqual(len(objects), 6, "3 objects for each of 2 schemas")
            self.assertEqual(
                {o["@self"]["schema"] for o in objects}, {"Employee", "Payslip"}
            )

    def test_a_name_with_no_definition_anywhere_is_still_dropped(self):
        """The widening must not turn undefined names into phantom schemas.

        A register may legitimately list a schema whose definition ships in an
        app this one does not have. Those must stay out — otherwise the fix to
        defect 1 invents objects for schemas that do not exist.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            _write(
                root,
                "lib/Settings/widget_register.json",
                {
                    "components": {
                        "registers": {"widget": {"schemas": ["Employee", "FromAnotherApp"]}},
                        "schemas": {},
                    }
                },
            )
            _write(
                root,
                "lib/Settings/schemas/employee.json",
                {"components": {"schemas": {"Employee": _schema({"name": {"type": "string"}})}}},
            )

            _registers, owns, _definitions = gmr._register_schema_map(str(root))

            self.assertEqual(owns["widget"], ["Employee"])


class SchemaSplitAcrossFiles(unittest.TestCase):
    """Defect 2: a base definition plus an overlay that extends it."""

    def _overlaid_app(self, root: Path) -> None:
        _write(
            root,
            "lib/Settings/a_base.json",
            {
                "components": {
                    "registers": {"widget": {"schemas": ["ticket"]}},
                    "schemas": {
                        "ticket": _schema(
                            {"title": {"type": "string"}, "status": {"type": "string"}},
                            required=["title"],
                        )
                    },
                }
            },
        )
        # Sorts AFTER a_base.json, so first-wins discarded it.
        _write(
            root,
            "lib/Settings/z_overlay.json",
            {
                "components": {
                    "schemas": {
                        "ticket": _schema(
                            {"telephony_platform": {"type": "string"}},
                            required=["telephony_platform"],
                        )
                    }
                }
            },
        )

    def test_both_halves_of_a_split_schema_survive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._overlaid_app(root)

            _registers, _owns, definitions = gmr._register_schema_map(str(root))
            properties = definitions["ticket"]["properties"]

            # 🔴 UNDER first-wins ONLY `title`/`status` SURVIVED, and the demo
            # data satisfied half a schema while looking entirely valid.
            self.assertIn("title", properties)
            self.assertIn("status", properties)
            self.assertIn("telephony_platform", properties)
            self.assertEqual(
                sorted(definitions["ticket"]["required"]),
                ["telephony_platform", "title"],
                "`required` is unioned too, or the overlay's mandatory fields "
                "are generated as optional and may be omitted",
            )

    def test_the_overlay_reaches_the_generated_objects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._overlaid_app(root)

            built = gmr.build(str(root), "widget", 1, None)
            obj = built["components"]["objects"][0]

            self.assertIn("telephony_platform", obj)
            self.assertIn("title", obj)

    def test_a_property_defined_in_both_files_keeps_one_definition(self):
        """Merging must not produce a property that is two things at once."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            _write(
                root,
                "lib/Settings/a_base.json",
                {
                    "components": {
                        "registers": {"widget": {"schemas": ["ticket"]}},
                        "schemas": {"ticket": _schema({"title": {"type": "string"}})},
                    }
                },
            )
            _write(
                root,
                "lib/Settings/z_overlay.json",
                {"components": {"schemas": {"ticket": _schema({"title": {"type": "number"}})}}},
            )

            _registers, _owns, definitions = gmr._register_schema_map(str(root))

            self.assertEqual(definitions["ticket"]["properties"]["title"], {"type": "string"})


class AppIdentity(unittest.TestCase):
    """Defect 3: `x-openregister.app` took the directory name."""

    def test_the_app_id_comes_from_info_xml_not_the_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "hrmq"
            root.mkdir()
            _app(root, "humaniq")

            # 🔴 THE DIRECTORY IS `hrmq`; THE SHIPPED ID IS `humaniq`. Five of
            # eight fleet apps are in exactly this state.
            self.assertEqual(gmr._app_id(str(root)), "humaniq")

    def test_it_falls_back_to_the_directory_when_there_is_no_info_xml(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "somedir"
            root.mkdir()

            self.assertEqual(gmr._app_id(str(root)), "somedir")

    def test_a_relative_dot_does_not_become_the_app_id(self):
        """`basename(".")` is `"."` — a nonsense id, and the gate always passes
        a relative dot."""
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "myapp"
            root.mkdir()
            try:
                os.chdir(root)
                self.assertEqual(gmr._app_id("."), "myapp")
            finally:
                os.chdir(cwd)

    def test_main_uses_the_app_id_for_the_descriptor_and_the_filename(self):
        """🔴 THE CALL SITE, NOT JUST THE HELPER.

        The three tests above call `_app_id()` directly, so they all stayed
        GREEN when the fix was reverted — reverting it changes only which
        expression `main()` assigns to `app_id`, and a test that never runs
        `main()` cannot see that. Caught by reverting each defect in turn and
        noticing this class did not fail.

        This arm drives the whole generator over a directory whose name is not
        its id, and asserts on what actually lands on disk.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "hrmq"
            root.mkdir()
            _app(root, "humaniq")
            _write(
                root,
                "lib/Settings/widget_register.json",
                {
                    "components": {
                        "registers": {"humaniq": {"schemas": ["Employee"]}},
                        "schemas": {"Employee": _schema({"name": {"type": "string"}})},
                    }
                },
            )

            rc = gmr.main(["generate_mock_register.py", str(root)])
            self.assertEqual(rc, 0)

            written = sorted((root / "lib" / "Settings").glob("*_mock_register.json"))
            self.assertEqual(
                [p.name for p in written],
                ["humaniq_mock_register.json"],
                "the descriptor is named for the app id, not the directory",
            )
            payload = json.loads(written[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["x-openregister"]["app"], "humaniq")

    def test_info_xml_wins_over_the_directory_in_the_written_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "hrmq"
            root.mkdir()
            _app(root, "humaniq")
            _write(
                root,
                "lib/Settings/widget_register.json",
                {
                    "components": {
                        "registers": {"humaniq": {"schemas": ["Employee"]}},
                        "schemas": {"Employee": _schema({"name": {"type": "string"}})},
                    }
                },
            )

            built = gmr.build(str(root), gmr._app_id(str(root)), 1, None)

            self.assertEqual(built["x-openregister"]["app"], "humaniq")
            # The `--app=` hint the descriptor prints must resolve too.
            self.assertIn("--app=humaniq", built["x-openregister"]["description"])


class IconScope(unittest.TestCase):
    """A vocabulary icon the app does not REGISTER renders nothing.

    `CnAppNav` resolves an MDI name only through the registry `registerIcons()`
    populates, with no fallback — the defect ADR-077 exists for. So an icon
    being canonical is not sufficient; the app has to have imported it.

    planninq failed gate-60 on exactly this. The generated demo data offered
    `BookOpenVariantOutline`, `MapMarkerPath` and `ViewDashboardOutline` — all
    in the vocabulary, none in its `src/icons.js`. Control: with the generated
    file removed the same checker reported 2 manifests and 0 failures, so the
    demo data was the whole finding.
    """

    def _app_registering(self, root: Path, *names: str) -> None:
        (root / "src").mkdir(parents=True, exist_ok=True)
        (root / "src" / "main.js").write_text(
            "import { registerIcons } from 'x'\nregisterIcons(icons)\n", encoding="utf-8"
        )
        imports = "\n".join(
            f"import {n} from 'vue-material-design-icons/{n}.vue'" for n in names
        )
        (root / "src" / "icons.js").write_text(
            imports + "\nexport default {\n" + "".join(f"\t{n},\n" for n in names) + "}\n",
            encoding="utf-8",
        )

    def _icon_app(self, root: Path) -> None:
        _write(
            root,
            "lib/Settings/widget_register.json",
            {
                "components": {
                    "registers": {"widget": {"schemas": ["Thing"]}},
                    "schemas": {
                        "Thing": _schema({"icon": {"type": "string"}}, required=["icon"])
                    },
                }
            },
        )

    def test_generated_icons_come_only_from_what_the_app_registers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._icon_app(root)
            # A small registry on purpose: if the scope were ignored, the value
            # would come from the full vocabulary and almost certainly not be
            # one of these two.
            self._app_registering(root, "Cog", "FolderOutline")

            gmr._set_icon_scope(str(root))
            built = gmr.build(str(root), "widget", 3, None)
            icons = {o["icon"] for o in built["components"]["objects"]}

            self.assertTrue(icons, "the required icon property must be populated")
            self.assertTrue(
                icons <= {"Cog", "FolderOutline"},
                f"generated icons {icons} must come from what the app registers",
            )

    def test_it_falls_back_to_the_vocabulary_when_the_app_registers_nothing(self):
        """An app with no bootstrap must still get a canonical icon.

        Silently emitting no icon would trade a gate-60 failure for an empty
        value, which is worse: the gate would go quiet and the demo would show
        a blank where an icon belongs.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._icon_app(root)

            gmr._set_icon_scope(str(root))
            built = gmr.build(str(root), "widget", 1, None)

            icon = built["components"]["objects"][0]["icon"]
            self.assertIn(icon, gmr._vocabulary_icons())


class RegisterOwnership(unittest.TestCase):
    """A descriptor in an app's tree is not necessarily that app's register.

    openregister ships `n8n_workflows.openregister.json`, which declares
    `x-openregister.app: n8n` — the n8n app's register, carried along so it
    installs together. Generating demo data for it put five FOREIGN schemas
    into openregister's own descriptor, and openregister's `validate-register`
    rejected them for missing `slug`, a field n8n's schemas do not declare:

        [validate-register] ERROR openregister_mock_register.json › workflow:
        missing string "slug"

    Two CI checks failed on it. The descriptor INVENTORY already attributes by
    the declaring app; the generator did not, so the two tools described
    different fleets.
    """

    def _app_carrying_a_foreign_register(self, root: Path) -> None:
        _write(
            root,
            "lib/Settings/widget_register.json",
            {
                "x-openregister": {"type": "application", "app": "widget"},
                "components": {
                    "registers": {"widget": {"schemas": ["Employee"]}},
                    "schemas": {"Employee": _schema({"name": {"type": "string"}})},
                },
            },
        )
        _write(
            root,
            "lib/Settings/partner_workflows.widget.json",
            {
                "x-openregister": {"type": "application", "app": "partner"},
                "components": {
                    "registers": {"partner-workflows": {"schemas": ["Workflow"]}},
                    "schemas": {"Workflow": _schema({"steps": {"type": "string"}})},
                },
            },
        )

    def test_a_register_another_app_declares_is_not_seeded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_carrying_a_foreign_register(root)

            _registers, owns, _definitions = gmr._register_schema_map(str(root), "widget")

            self.assertIn("widget", owns)
            self.assertNotIn(
                "partner-workflows",
                owns,
                "a register declared by another app must not be seeded here",
            )

    def test_the_foreign_schemas_stay_out_of_the_written_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_carrying_a_foreign_register(root)

            built = gmr.build(str(root), "widget", 1, None)

            self.assertEqual(list(built["components"]["registers"]), ["widget"])
            # The mock no longer copies schema DEFINITIONS (they duplicated the
            # app's own and broke uniqueness tests), so ownership is asserted on
            # the objects — which is the thing that would actually be seeded.
            self.assertNotIn(
                "Workflow",
                {o["@self"]["schema"] for o in built["components"]["objects"]},
            )
            self.assertEqual(
                {o["@self"]["register"] for o in built["components"]["objects"]},
                {"widget"},
            )

    def test_a_descriptor_with_no_app_marker_is_treated_as_our_own(self):
        """The ordinary single-app case must not be filtered out."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            _write(
                root,
                "lib/Settings/widget_register.json",
                {
                    "components": {
                        "registers": {"widget": {"schemas": ["Employee"]}},
                        "schemas": {"Employee": _schema({"name": {"type": "string"}})},
                    }
                },
            )

            _registers, owns, _definitions = gmr._register_schema_map(str(root), "widget")

            self.assertEqual(owns["widget"], ["Employee"])


class UnusualComponentShapes(unittest.TestCase):
    """A crashed checker is not a finding.

    `components.registers` is not always a slug-keyed map: openregister's
    `avg-bundle.json` and `report-bundle.json` ship a LIST of register
    objects. The old discovery required a dict, so those files never reached
    the code that reads `.keys()`. Widening discovery to schema-defining files
    let them through and `--check` died with

        AttributeError: 'list' object has no attribute 'keys'

    on the app that owns the gate.
    """

    def _app_with_a_list_shaped_register(self, root: Path) -> None:
        _write(
            root,
            "lib/Settings/widget_register.json",
            {
                "components": {
                    "registers": {"widget": {"schemas": ["Employee"]}},
                    "schemas": {"Employee": _schema({"name": {"type": "string"}})},
                }
            },
        )
        _write(
            root,
            "lib/Resources/avg-bundle.json",
            {
                "components": {
                    "registers": [{"title": "AVG", "slug": "avg"}],
                    "schemas": {"Consent": _schema({"granted": {"type": "boolean"}})},
                }
            },
        )

    def test_check_does_not_crash_on_a_list_shaped_registers_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_a_list_shaped_register(root)
            gmr.main(["generate_mock_register.py", str(root)])

            rc = gmr.main(["generate_mock_register.py", str(root), "--check"])

            self.assertEqual(rc, 0, "a list-shaped registers block must not crash --check")

    def test_the_map_still_resolves_the_dict_shaped_register(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_a_list_shaped_register(root)

            _registers, owns, definitions = gmr._register_schema_map(str(root))

            # The bundle contributes its DEFINITIONS but no register slug —
            # this suite does not teach the generator the list dialect, it only
            # stops it dying on one.
            self.assertEqual(owns["widget"], ["Employee"])
            self.assertIn("Consent", definitions)
            self.assertNotIn("avg", owns)


class FractionalBounds(unittest.TestCase):
    """A number between two fractions gets a value between them.

    dossiq's `stoppingRule.targetRecall` is `minimum: 0.5, maximum: 0.99`. The
    maximum was clamped through int(), so 0.99 became 0 and every demo row
    carried 0.0: below its own minimum, and refused by the schema it was
    generated from.
    """

    def test_a_number_between_two_fractions_stays_between_them(self):
        spec = {"type": "number", "minimum": 0.5, "maximum": 0.99}
        for index in (1, 2, 3):
            value = gmr._value("targetRecall", spec, index)
            self.assertGreaterEqual(value, 0.5, f"index {index} gave {value}")
            self.assertLessEqual(value, 0.99, f"index {index} gave {value}")

    def test_the_generated_object_passes_its_own_schema(self):
        schema = {
            "type": "object",
            "required": ["targetRecall"],
            "properties": {
                "targetRecall": {"type": "number", "minimum": 0.5, "maximum": 0.99},
            },
        }
        for index in (1, 2, 3):
            obj = {"targetRecall": gmr._value("targetRecall", schema["properties"]["targetRecall"], index)}
            self.assertIsNone(gmr._validate(obj, schema))

    def test_an_integer_under_a_fractional_maximum_is_a_whole_number_inside_it(self):
        spec = {"type": "integer", "minimum": 0, "maximum": 2.5}
        for index in (1, 2, 3):
            value = gmr._value("count", spec, index)
            self.assertIsInstance(value, int)
            self.assertLessEqual(value, 2)

    def test_a_whole_maximum_clamps_as_before(self):
        self.assertEqual(gmr._value("n", {"type": "integer", "minimum": 1, "maximum": 2}, 3), 2)
        self.assertEqual(gmr._value("n", {"type": "number", "minimum": 0, "maximum": 100}, 3), 3.0)


class MockDescriptorsAreNotInput(unittest.TestCase):
    """The generator's own output must never be read back as a source.

    Widening discovery to any file with a `components` block brings the
    generated mock register itself into range — it has one. Feeding it back
    would let demo objects define schemas.
    """

    def test_a_mock_marked_file_is_skipped_by_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            _write(
                root,
                "lib/Settings/widget_register.json",
                {
                    "components": {
                        "registers": {"widget": {"schemas": ["Employee"]}},
                        "schemas": {"Employee": _schema({"name": {"type": "string"}})},
                    }
                },
            )
            _write(
                root,
                "lib/Settings/widget_mock_register.json",
                {
                    "x-openregister": {"type": "mock", "app": "widget"},
                    "components": {"schemas": {"GhostSchema": _schema({})}, "objects": []},
                },
            )

            _registers, _owns, definitions = gmr._register_schema_map(str(root))

            self.assertIn("Employee", definitions)
            self.assertNotIn("GhostSchema", definitions)


class ControlPlaneSchemasCarryNoDemoData(unittest.TestCase):
    """A schema the app keeps about ITSELF must not be sampled.

    buildiq's register holds the apps it has built, their versions and the
    exports it has run. Three generated objects per schema put three apps in
    the Apps list that cannot be opened — their `applicationVersion` rows point
    at `00000000-0000-4000-8000-000000000000` and carry a manifest with no
    pages, so the detail page renders empty.

    🔴 EVERY ONE OF THOSE OBJECTS SATISFIED ITS SCHEMA, which is why `--check`
    was green on the dataset that broke the demo. Conformance cannot tell
    content from bookkeeping, so the app declares it.
    """

    def _app_with_control_plane(self, root: Path, marker) -> None:
        _write(
            root,
            "lib/Settings/widget_register.json",
            {
                "x-openregister": {"type": "application", "app": "widget"},
                "components": {
                    "registers": {"widget": {"schemas": ["Application", "HelloMessage"]}},
                    "schemas": {
                        "Application": _schema(
                            {"name": {"type": "string"}},
                            slug="built-app",
                            **{"x-openregister-demo-data": marker},
                        ),
                        "HelloMessage": _schema(
                            {"message": {"type": "string"}}, slug="hello-message"
                        ),
                    },
                },
            },
        )

    def _schemas_generated(self, root: Path) -> set[str]:
        built = gmr.build(str(root), "widget", 3, None)
        return {obj["@self"]["schema"] for obj in built["components"]["objects"]}

    def test_a_schema_declaring_false_gets_no_objects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_control_plane(root, False)

            generated = self._schemas_generated(root)

            # 🔴 THE ASSERTION THAT FAILS WITHOUT THE FEATURE: `built-app` was
            # generated three times over, and those three rows are the defect.
            self.assertNotIn("built-app", generated)
            # And the control: the app's real content schema still generates,
            # so an empty result cannot pass this arm by accident.
            self.assertIn("hello-message", generated)

    def test_a_string_is_accepted_in_place_of_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_control_plane(root, "buildiq writes these itself")

            self.assertNotIn("built-app", self._schemas_generated(root))

    def test_true_and_absence_both_still_generate(self):
        """The control arm: the exclusion must not leak to ordinary schemas."""
        for marker in (True, None):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                _app(root)
                if marker is None:
                    _write(
                        root,
                        "lib/Settings/widget_register.json",
                        {
                            "components": {
                                "registers": {"widget": {"schemas": ["Application"]}},
                                "schemas": {
                                    "Application": _schema(
                                        {"name": {"type": "string"}}, slug="built-app"
                                    )
                                },
                            }
                        },
                    )
                else:
                    self._app_with_control_plane(root, marker)

                self.assertIn("built-app", self._schemas_generated(root), f"marker={marker!r}")

    def test_keep_does_not_carry_forward_the_objects_being_removed(self):
        """`--keep` must not defeat the regeneration that removes them.

        An app adopting the marker regenerates an existing descriptor, and the
        objects it wants gone are exactly the ones `--keep` preserves.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_control_plane(root, False)

            existing = {
                "components": {
                    "objects": [
                        {
                            "@self": {
                                "register": "widget",
                                "schema": "built-app",
                                "slug": "built-app-voorbeeld-1",
                            },
                            "name": "Voorbeeld Name 1",
                        }
                    ]
                }
            }

            built = gmr.build(str(root), "widget", 3, existing)
            schemas = {obj["@self"]["schema"] for obj in built["components"]["objects"]}

            self.assertNotIn("built-app", schemas)

    def _check_output(self, root: Path) -> tuple[int, str]:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = gmr.check(str(root), "widget", 3)
        return code, buffer.getvalue()

    def test_check_skips_an_excluded_schema_instead_of_demanding_three(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_control_plane(root, "buildiq writes these itself")
            _write(
                root,
                "lib/Settings/widget_mock_register.json",
                {
                    "x-openregister": {"type": "mock", "app": "widget"},
                    "components": {
                        "objects": [
                            {
                                "@self": {
                                    "register": "widget",
                                    "schema": "hello-message",
                                    "slug": f"hello-{index}",
                                },
                                "message": f"Voorbeeld Message {index}",
                            }
                            for index in range(3)
                        ]
                    },
                },
            )

            code, output = self._check_output(root)

            # 🔴 WITHOUT THE FEATURE this is a FAIL: "`Application` has 0 demo
            # object(s), needs 3" — the gate demanding the very rows the app
            # just removed, which is how a fix gets reverted.
            self.assertEqual(code, 0, output)
            self.assertIn("SKIP", output)
            self.assertIn("buildiq writes these itself", output)

    def test_check_fails_when_the_excluded_schema_still_carries_objects(self):
        """Skipping alone would leave the broken rows in place for ever."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            self._app_with_control_plane(root, False)
            _write(
                root,
                "lib/Settings/widget_mock_register.json",
                {
                    "x-openregister": {"type": "mock", "app": "widget"},
                    "components": {
                        "objects": [
                            {
                                "@self": {
                                    "register": "widget",
                                    "schema": "built-app",
                                    "slug": "built-app-voorbeeld-1",
                                },
                                "name": "Voorbeeld Name 1",
                            }
                        ]
                    },
                },
            )

            code, output = self._check_output(root)

            self.assertEqual(code, 1, output)
            self.assertIn("must carry none", output)


class ExampleSetsAreCheckedStatically(unittest.TestCase):
    """ADR-138 Decision 8: example-set objects validate against the app's schemas.

    Each arm plants one way a hand-written set is refused at install and
    asserts the static check finds it, beside the clean set it must pass.
    """

    SET = "lib/Settings/example-sets/zuiddrecht.json"

    def _app_with_schemas(self, root: Path) -> None:
        _app(root)
        _write(
            root,
            "lib/Settings/widget_register.json",
            {
                "components": {
                    "registers": {"widget": {"slug": "widget", "schemas": ["case", "deadline"]}},
                    "schemas": {
                        "case": _schema(
                            {
                                "title": {"type": "string", "translatable": True},
                                "status": {"type": "string", "enum": ["open", "closed"]},
                                "applicant": {"type": "string", "pattern": "^kvk:[0-9]{8}$"},
                                "verified": {"type": "boolean"},
                                "number": {"type": "string", "computed": "{{ id }}"},
                            },
                            required=["title", "number"],
                        ),
                        "deadline": _schema(
                            {
                                "case": {"type": "string", "format": "uuid"},
                                "due": {"type": "string", "format": "date"},
                                "days": {"type": "integer"},
                            },
                            required=["case", "due"],
                        ),
                    },
                }
            },
        )
        # An overlay widens the enum, as OpenRegister's deep merge does.
        _write(
            root,
            "lib/Settings/register.d/50-case-status.json",
            {"components": {"schemas": {"case": {"properties": {"status": {"enum": ["parked"]}}}}}},
        )

    def _clean_set(self) -> dict:
        return {
            "set": "zuiddrecht",
            "objects": [
                {
                    "key": "case-1",
                    "register": "widget",
                    "schema": "case",
                    "data": {
                        "title": {"nl": "Kapvergunning", "en": "Felling permit"},
                        "status": "parked",
                        "applicant": "kvk:{{cast:bakkerij.kvk}}",
                        "verified": None,
                    },
                },
                {
                    "key": "deadline-1",
                    "register": "widget",
                    "schema": "deadline",
                    "data": {"case": "{{object:case-1.id}}", "due": "{{date:+7@thu}}", "days": 7},
                },
                {
                    "key": "elsewhere",
                    "register": "pipelinq",
                    "schema": "client",
                    "data": {"name": 3},
                },
            ],
        }

    def _check(self, root: Path, only: set[str] | None = None) -> tuple[int, int, str]:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            checked, failures = gmr.check_example_sets(str(root), "widget", only)
        return checked, failures, buffer.getvalue()

    def _planted(self, mutate) -> tuple[int, int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._app_with_schemas(root)
            example = self._clean_set()
            mutate(example)
            _write(root, self.SET, example)
            return self._check(root)

    def test_a_clean_set_passes_and_counts_its_own_objects(self):
        checked, failures, output = self._planted(lambda example: None)
        self.assertEqual(failures, 0, output)
        # The pipelinq object is another app's register: skipped, not counted.
        self.assertEqual(checked, 2, output)
        self.assertIn("SKIP widget: 1 example-set object(s)", output)

    def test_a_value_outside_the_enum_fails(self):
        def mutate(example):
            example["objects"][0]["data"]["status"] = "lost"

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 1, output)
        self.assertIn("'case-1'", output)

    def test_a_missing_required_field_fails(self):
        def mutate(example):
            del example["objects"][1]["data"]["due"]

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 1, output)
        self.assertIn("'due' is a required property", output)

    def test_a_placeholder_is_replaced_by_a_stand_in_of_its_own_shape(self):
        # A date in an integer field: a stand-in derived from the property
        # would hide this, so `date:` keeps the shape the loader writes.
        def mutate(example):
            example["objects"][1]["data"]["days"] = "{{date:+7}}"

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 1, output)
        self.assertIn("days", output)

    def test_an_unknown_placeholder_kind_fails(self):
        def mutate(example):
            example["objects"][1]["data"]["case"] = "{{objekt:case-1.id}}"

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 1, output)
        self.assertIn("cannot fill", output)

    def test_an_object_placeholder_outside_the_fragment_fails(self):
        def mutate(example):
            example["objects"][1]["data"]["case"] = "{{object:no-such-case.id}}"

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 1, output)
        self.assertIn("no-such-case", output)

    def test_a_schema_the_app_does_not_define_fails(self):
        def mutate(example):
            example["objects"][1]["schema"] = "dedline"

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 1, output)
        self.assertIn("defines no such schema", output)

    def test_verbatim_fields_keep_their_own_placeholders(self):
        def mutate(example):
            example["objects"][0]["data"]["applicant"] = "kvk:12345678"
            example["objects"][0]["data"]["title"] = "Zaak {{zaakNummer}}"
            example["objects"][0]["verbatimFields"] = ["title"]

        _checked, failures, output = self._planted(mutate)
        self.assertEqual(failures, 0, output)

    def test_a_d_file_may_quote_an_object_of_the_main_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._app_with_schemas(root)
            _write(root, self.SET, self._clean_set())
            _write(
                root,
                "lib/Settings/example-sets/zuiddrecht.d/20-more.json",
                {"objects": [{"key": "deadline-2", "register": "widget", "schema": "deadline",
                              "data": {"case": "{{object:case-1.id}}", "due": "{{date:0}}"}}]},
            )
            checked, failures, output = self._check(root, {"lib/Settings/example-sets/zuiddrecht.d/20-more.json"})
            self.assertEqual((checked, failures), (1, 0), output)

    def test_only_the_touched_sets_are_judged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._app_with_schemas(root)
            broken = self._clean_set()
            broken["objects"][0]["data"]["status"] = "lost"
            _write(root, self.SET, broken)
            checked, failures, _output = self._check(root, {"lib/Settings/widget_register.json"})
            self.assertEqual((checked, failures), (0, 0))

    def test_the_gate_entry_point_fails_a_touched_broken_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._app_with_schemas(root)
            broken = self._clean_set()
            broken["objects"][0]["data"]["status"] = "lost"
            _write(root, self.SET, broken)
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer), \
                    unittest.mock.patch("sys.stdin", io.StringIO(self.SET + "\n")):
                code = gmr.main(["gmr", str(root), "--check", "--only-changed"])
            self.assertEqual(code, 1, buffer.getvalue())
            self.assertIn("checked 0 schema(s), 2 example-set object(s)", buffer.getvalue())

    def test_a_diff_that_inspects_nothing_is_not_applicable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _app(root)
            _write(root, "lib/Settings/settings.json", {"theme": "dark"})
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer), \
                    unittest.mock.patch("sys.stdin", io.StringIO("lib/Settings/settings.json\n")):
                code = gmr.main(["gmr", str(root), "--check", "--only-changed"])
            self.assertEqual(code, 4, buffer.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
