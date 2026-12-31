"""Guard the shared JetBrains pack against decorative/machine-bound drift.

The pack (.junie/guidelines.md, .run/ configurations,
requests/skyline-scout.http, docs/jetbrains-depth.md) only earns its
place if a fresh checkout can launch the app, run the tests, check the
docs, and exercise /api/report without editing configuration, adding
secrets, or depending on one developer's filesystem. These tests read
the artefacts as text/XML — they never import app.py or start a server,
so they stay fast and side-effect free; live HTTP behaviour is asserted
by the client.test blocks in the .http file itself.
"""

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDELINES = ROOT / ".junie" / "guidelines.md"
RUN_DIR = ROOT / ".run"
HTTP_FILE = ROOT / "requests" / "skyline-scout.http"
DEPTH_DOC = ROOT / "docs" / "jetbrains-depth.md"

# Absolute paths or credentials in a shared artefact break the next
# fresh checkout (or leak a secret); none of the pack files may carry
# them. The guidelines/doc mention these patterns in prose, so match
# concrete machine paths, not the words themselves.
MACHINE_PATH = re.compile(r"(/home/[^/\s'\"]+|/Users/[^/\s'\"]+|[A-Za-z]:\\\\)")
SECRET = re.compile(
    r"(Authorization\s*:|Bearer\s+\S+|api[_-]?key\s*[:=]\s*\S+|"
    r"password\s*[:=]\s*\S+)",
    re.IGNORECASE,
)


def pack_files():
    files = [GUIDELINES, HTTP_FILE, DEPTH_DOC]
    files.extend(sorted(RUN_DIR.glob("*.run.xml")))
    return files


def run_configurations():
    """Map configuration name -> {option name: value} for .run/*.run.xml."""
    configs = {}
    for path in sorted(RUN_DIR.glob("*.run.xml")):
        root = ET.parse(path).getroot()
        for config in root.iter("configuration"):
            options = {
                option.get("name"): option.get("value")
                for option in config.iter("option")
            }
            module = config.find("module")
            options["_module"] = module.get("name") if module is not None else None
            options["_type"] = config.get("type")
            configs[config.get("name")] = options
    return configs


class JetBrainsDepthTests(unittest.TestCase):
    def test_pack_files_exist(self):
        for path in (GUIDELINES, HTTP_FILE, DEPTH_DOC):
            self.assertTrue(path.is_file(), f"missing {path.relative_to(ROOT)}")
        run_files = sorted(RUN_DIR.glob("*.run.xml"))
        self.assertGreaterEqual(
            len(run_files), 3, "expected app/tests/check_docs run configurations")

    def test_guidelines_are_actionable_not_decorative(self):
        text = GUIDELINES.read_text(encoding="utf-8")
        for needle in (
            "python3 app.py",
            "http://127.0.0.1:8765",
            "python3 -m unittest discover -s tests",
            "python3 tools/check_docs.py",
            "requests/skyline-scout.http",
            ".run/",
            "standard library",
            ">=45%",
            ">=12",
        ):
            self.assertIn(needle, text)
        # The honesty rule: guidelines existing is not Junie execution.
        self.assertIn("not evidence that Junie executed", text)

    def test_run_configurations_are_portable_and_real(self):
        configs = run_configurations()
        self.assertEqual(
            set(configs),
            {"Skyline Scout (app.py)", "All tests (unittest)", "Check docs",
             "Reproduce Headline Results"},
        )
        for name, options in configs.items():
            with self.subTest(configuration=name):
                self.assertEqual(options["_type"], "PythonConfigurationType")
                self.assertEqual(options["_module"], "skyline-scout")
                self.assertEqual(options["WORKING_DIRECTORY"], "$PROJECT_DIR$")
                # Inherit the module SDK; a pinned SDK_HOME is a
                # machine-specific path that breaks fresh checkouts.
                self.assertEqual(options["IS_MODULE_SDK"], "true")
                self.assertIn(options.get("SDK_HOME"), (None, ""))

        app = configs["Skyline Scout (app.py)"]
        self.assertEqual(app["SCRIPT_NAME"], "$PROJECT_DIR$/app.py")
        self.assertEqual(app["MODULE_MODE"], "false")

        check_docs = configs["Check docs"]
        self.assertEqual(
            check_docs["SCRIPT_NAME"], "$PROJECT_DIR$/tools/check_docs.py")
        self.assertEqual(check_docs["MODULE_MODE"], "false")

        reproduce = configs["Reproduce Headline Results"]
        self.assertEqual(
            reproduce["SCRIPT_NAME"],
            "$PROJECT_DIR$/tools/reproduce_headline.py")
        self.assertEqual(reproduce["MODULE_MODE"], "false")

        # Every script-mode configuration must point at a file that
        # exists in the checkout, resolved through the macro.
        for options in (app, check_docs, reproduce):
            target = ROOT / options["SCRIPT_NAME"].removeprefix("$PROJECT_DIR$/")
            self.assertTrue(target.is_file(), f"missing script {target}")

        tests = configs["All tests (unittest)"]
        self.assertEqual(tests["MODULE_MODE"], "true")
        self.assertEqual(tests["SCRIPT_NAME"], "unittest")
        self.assertIn("discover", tests["PARAMETERS"])
        self.assertIn("tests", tests["PARAMETERS"])

    def test_http_requests_cover_valid_and_invalid_with_assertions(self):
        text = HTTP_FILE.read_text(encoding="utf-8")
        self.assertIn("@host = http://127.0.0.1:8765", text)
        self.assertIn("GET {{host}}/api/report?team=Team%20Nova", text)
        self.assertIn("map=Harbor", text)
        self.assertIn("side=defense", text)
        self.assertIn("mode=opponent", text)
        self.assertIn("GET {{host}}/api/report?mode=bogus", text)
        # Assertions, not just requests: both the 200 contract and the
        # 400 validation contract must be checked by the HTTP Client.
        self.assertGreaterEqual(text.count("client.test("), 3)
        self.assertIn("response.status === 200", text)
        self.assertIn("response.status === 400", text)
        self.assertIn("response.body.evidence.events", text)
        self.assertIn("response.body.facets.teams", text)
        self.assertIn("response.body.error", text)

    def test_http_contract_matches_server_source(self):
        # Tie the .http file to the real server statically: if the port
        # or the mode validation moves, this test forces the pack to
        # move with it instead of silently testing a dead contract.
        app_source = (ROOT / "app.py").read_text(encoding="utf-8")
        self.assertIn("PORT = 8765", app_source)
        self.assertIn('"/api/report"', app_source)
        analysis_source = (ROOT / "analysis.py").read_text(encoding="utf-8")
        self.assertIn("mode must be 'opponent' or 'self'", analysis_source)

    def test_no_machine_paths_or_secrets_in_pack(self):
        for path in pack_files():
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(
                    MACHINE_PATH.search(text),
                    f"machine-specific path in {path.relative_to(ROOT)}")
                self.assertIsNone(
                    SECRET.search(text),
                    f"possible secret in {path.relative_to(ROOT)}")

    def test_depth_doc_describes_fresh_checkout_flow(self):
        text = DEPTH_DOC.read_text(encoding="utf-8")
        for needle in (
            ".junie/guidelines.md",
            ".run/Skyline_Scout_app.run.xml",
            ".run/All_tests_unittest.run.xml",
            ".run/Check_docs.run.xml",
            "requests/skyline-scout.http",
            "tests/test_jetbrains_depth.py",
            "Fresh checkout",
            "mode=bogus",
            "400",
        ):
            self.assertIn(needle, text)
        # The doc must not dress the artefacts up as execution proof.
        self.assertIn("not, by", text)
        self.assertIn("evidence that Junie", text)


if __name__ == "__main__":
    unittest.main()
