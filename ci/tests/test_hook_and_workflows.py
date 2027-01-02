"""Protect staged edits and keep active documentation deployments running."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("commit_checks", ROOT / "helpers/git-pre-commit-editorconfig.py")
HOOK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HOOK)
SPEC = importlib.util.spec_from_file_location("local_checks", ROOT / "helpers/git-local-checks.py")
CHECKS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKS)


class HookAndWorkflowTests(unittest.TestCase):
    def test_localization_preflight_does_not_write_bytecode_in_canonical_helpers(self):
        with patch.object(HOOK, "resolve_workspace_root", return_value=ROOT), \
                patch.object(Path, "is_file", return_value=True), patch.object(HOOK.subprocess, "run") as run:
            HOOK.run_localization_preflight(ROOT)
            self.assertEqual(run.call_args.args[0][1], "-B")
            self.assertEqual(run.call_args.kwargs["env"]["PYTHONDONTWRITEBYTECODE"], "1")
            HOOK.run_normalizer(ROOT, b"README.md\0")
            self.assertEqual(run.call_args.args[0][1], "-B")
            self.assertEqual(run.call_args.kwargs["input"], b"README.md\0")
            self.assertIn("--paths-from-stdin0", run.call_args.args[0])
            self.assertNotIn("README.md", run.call_args.args[0])

    def test_hooks_route_normalization_and_checks_through_workspace_python(self):
        for name in ("pre-commit", "pre-push"):
            source = (ROOT / "hooks" / name).read_text(encoding="utf-8")
            self.assertIn('python_runner="$hook_dir/../helpers/workspace-python.py"', source)
            self.assertIn('python -B "$python_runner"', source)
            self.assertNotIn('exec python "$hook_dir/../helpers/git-local-checks.py"', source)

    def test_partial_staging_is_rejected_before_normalization(self):
        with patch.object(HOOK, "staged_paths", return_value=b"selected.txt\0"), patch.object(HOOK, "run_git") as git, patch.object(HOOK, "run_normalizer") as normalize:
            git.return_value.returncode = 1
            with self.assertRaisesRegex(RuntimeError, "Unstaged tracked edits"):
                HOOK.main(["--repo-root", str(ROOT)])
            normalize.assert_not_called()

    def test_localization_path_is_still_checked_after_normalization(self):
        paths = b"other.md\0helpers/rc-translate.py\0"
        with patch.object(HOOK, "staged_paths", return_value=paths), patch.object(HOOK, "run_git") as git, \
                patch.object(HOOK, "run_normalizer", return_value=(0, "")) as normalize, \
                patch.object(HOOK, "run_localization_preflight", return_value=(0, "")) as localize:
            git.return_value.returncode = 0
            repo = ROOT.parent / "emulebb-tooling"
            self.assertEqual(HOOK.main(["--repo-root", str(repo)]), 0)
            normalize.assert_called_once_with(repo, paths)
            localize.assert_called_once_with(repo)

    def test_documentation_cancellation_is_limited_to_build_job(self):
        text = (ROOT / ".github/workflows/docs-site.yml").read_text(encoding="utf-8")
        self.assertNotIn("\nconcurrency:", text)
        build, deploy = text.split("  deploy:\n")
        self.assertIn("group: docs-build-${{ github.ref }}", build)
        self.assertIn("cancel-in-progress: true", build)
        self.assertIn("group: pages-deploy", deploy)
        self.assertIn("cancel-in-progress: false", deploy)


class StagedNormalizerTests(unittest.TestCase):
    def setUp(self):
        output = os.environ.get("EMULEBB_WORKSPACE_OUTPUT_ROOT")
        parent = Path(output) / "tmp" if output else None
        if parent:
            parent.mkdir(parents=True, exist_ok=True)
        scratch = tempfile.TemporaryDirectory(dir=parent)
        self.addCleanup(scratch.cleanup)
        fixture = Path(scratch.name)
        self.repo = fixture / "repo"
        self.repo.mkdir()
        (self.repo / ".editorconfig").write_bytes(b"root = true")
        self.environment = CHECKS.validation_environment()
        self.environment["PYTHONIOENCODING"] = "utf-8"
        # Hosted baseline tests use stdlib Python. These UTF-8 fixtures need
        # no charset inference or EditorConfig overrides.
        if importlib.util.find_spec("editorconfig") is None:
            (fixture / "editorconfig.py").write_text("def get_properties(path): return {}\n", encoding="utf-8")
        if importlib.util.find_spec("charset_normalizer") is None:
            (fixture / "charset_normalizer.py").write_text("def from_bytes(data): raise AssertionError\n", encoding="utf-8")
        self.environment["PYTHONPATH"] = str(fixture)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.environment, stderr=subprocess.PIPE)

    def helper(self, name, *args, data=b""):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "helpers" / name), *args],
            cwd=self.repo, env=self.environment, input=data, capture_output=True,
        )

    def test_large_staged_set_preserves_unicode_options_and_git_overrides(self):
        self.git("init", "-q")
        (self.repo / ".gitattributes").write_bytes(b"*.txt text eol=crlf\n")
        # Even the first 200 names exceed CreateProcess's UTF-16 argument budget.
        for index in range(240):
            (self.repo / f"{index:03d}-{'a' * 160}.txt").write_bytes(b"sample\r\ntext")
        selected = self.repo / "--review \u2603 \U0001f30d.txt"
        selected.write_bytes(b"sample\ntext")
        self.git("add", "--", "*.txt")
        staged = self.git("diff", "--cached", "--name-only", "-z")
        self.assertGreater(len(staged.decode().encode("utf-16-le")) // 2, 40_000)
        untouched = self.repo / "untracked.txt"
        untouched.write_bytes(b"sample\n")
        result = self.helper("git-pre-commit-editorconfig.py")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(f"NORMALIZED: {selected.name} ".encode(), result.stdout)
        self.assertIn(b"re-stage", result.stdout)
        self.assertEqual(selected.read_bytes(), b"sample\r\ntext")
        self.assertEqual(untouched.read_bytes(), b"sample\n")
        self.git("add", "--", selected.name)
        result = self.helper("git-pre-commit-editorconfig.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"Scanned 241 file(s)", result.stdout)

    def test_empty_or_malformed_input_never_expands_or_writes(self):
        self.git("init", "-q")
        sample = self.repo / "sample.txt"
        original = b"\xef\xbb\xbfsample\n"
        sample.write_bytes(original)
        options = ("--write", "--paths-from-stdin0")
        result = self.helper("source-normalizer.py", *options)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sample.read_bytes(), original)
        for data in (b"sample.txt", b"sample.txt\0\0", b"sample.txt\0../other.txt\0"):
            with self.subTest(data=data):
                result = self.helper("source-normalizer.py", *options, data=data)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(sample.read_bytes(), original)
        result = self.helper("source-normalizer.py", *options, "sample.txt", data=b"sample.txt\0")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(sample.read_bytes(), original)

    def test_attribute_failure_blocks_hook_but_manual_directory_scans_still_work(self):
        sample = self.repo / "sample.txt"
        original = b"\xef\xbb\xbfsample\n"
        sample.write_bytes(original)
        result = self.helper("source-normalizer.py", "--write", "--paths-from-stdin0", data=b"sample.txt\0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"git check-attr failed", result.stderr)
        self.assertEqual(sample.read_bytes(), original)
        result = self.helper("source-normalizer.py", "--check", "sample.txt")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(b"WOULD-NORMALIZE: sample.txt", result.stdout)
        result = self.helper("source-normalizer.py", "--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sample.read_bytes(), b"sample")

    def test_truncated_or_misdirected_attribute_responses_are_rejected(self):
        spec = importlib.util.spec_from_file_location("normalizer", ROOT / "helpers/source-normalizer.py")
        normalizer = importlib.util.module_from_spec(spec)
        with patch.object(sys, "path", [str(self.repo.parent), *sys.path]), patch.dict(sys.modules, {spec.name: normalizer}):
            spec.loader.exec_module(normalizer)
        eol = b"sample.txt\0eol\0lf\0"
        encoding = b"sample.txt\0working-tree-encoding\0UTF-8\0"
        for data in (eol, eol + encoding[:-1], eol + encoding.replace(b"sample.txt", b"other.txt"), eol + eol):
            with self.subTest(data=data), patch.object(normalizer.subprocess, "run") as run:
                run.return_value = subprocess.CompletedProcess([], 0, stdout=data)
                with self.assertRaisesRegex(RuntimeError, "git check-attr"):
                    normalizer.get_git_file_attributes(self.repo, [self.repo / "sample.txt"], required=True)
