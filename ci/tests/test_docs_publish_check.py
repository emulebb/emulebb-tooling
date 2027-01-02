"""Check the lifetime and isolation of local MkDocs output."""

import importlib.util
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("docs_publish", ROOT / "scripts/docs-publish-check.py")
publish = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publish)


class DocsPublishTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.output = Path(scratch.name).resolve()
        roots = {"EMULEBB_WORKSPACE_ROOT": ROOT, "EMULEBB_WORKSPACE_OUTPUT_ROOT": self.output}
        paths = patch.object(publish, "require_path_env", side_effect=roots.__getitem__)
        paths.start()
        self.addCleanup(paths.stop)

    def test_build_and_feed_share_only_their_own_run(self):
        sites = []

        def run(args, *, cwd, env):
            self.assertEqual(cwd, ROOT)
            self.assertEqual(env["PYTHONDONTWRITEBYTECODE"], "1")
            scratch = Path(env["TEMP"])
            self.assertEqual(scratch.parent, self.output / "tmp")
            self.assertEqual(env["TMP"], env["TEMP"])
            self.assertEqual(env["TMPDIR"], env["TEMP"])
            if "--site-dir" in args:
                site = Path(args[args.index("--site-dir") + 1])
                self.assertEqual(site, scratch / "site")
                if "mkdocs" in args:
                    self.assertIn("--strict", args)
                    site.mkdir()
                    (site / "index.html").touch()
                    sites.append(site)
                else:
                    self.assertEqual(site, sites[-1])
                    self.assertTrue((site / "index.html").is_file())
                    return subprocess.CompletedProcess(args, result)
            return subprocess.CompletedProcess(args, 0)

        with patch.object(publish.subprocess, "run", side_effect=run):
            for result in (0, 7):
                self.assertEqual(publish.main(), result)
                self.assertFalse(sites[-1].parent.exists())
        self.assertEqual(len(set(sites)), 2)

    def test_guidance_failure_prevents_build_and_feed(self):
        def reject_guidance(args, *, cwd, env):
            self.assertEqual(args[1:], [
                "-B", "-m", "unittest", "discover", "-s", "ci/tests", "-p", "test_check_workspace_policy.py",
            ])
            return subprocess.CompletedProcess(args, 3)

        with patch.object(publish.subprocess, "run", side_effect=reject_guidance) as run:
            self.assertEqual(publish.main(), 3)
        run.assert_called_once()

    def test_redirected_tmp_is_rejected_before_a_run_is_created(self):
        original = Path.resolve

        def resolve(path):
            return ROOT if path == self.output / "tmp" else original(path)

        with patch.object(Path, "resolve", resolve):
            with self.assertRaisesRegex(SystemExit, "redirected"):
                publish.docs_scratch_root()
        self.assertFalse((self.output / "tmp").exists())
