"""Exercise the documentation audit against the Rust product contract."""

from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


CI = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(CI), *sys.path]):
    policy = runpy.run_path(str(CI / "check-workspace-policy.py"))
    check_contract = policy["assert_rest_contract_defers_to_openapi"]


class MiniupnpPolicyTests(unittest.TestCase):
    def test_rust_requires_official_detached_tag_and_matching_pins(self):
        audit = policy["audit_miniupnp"]
        root = CI.parent
        path = r"repos\third_party\miniupnp"
        sha = "a" * 40
        origin = "https://github.com/miniupnp/miniupnp.git"
        pin = dict(mode="tag", branch="miniupnpc_2_3_5", url=origin, revision=sha)
        tag = "refs/tags/miniupnpc_2_3_5^{commit}"

        def check(*, url=origin, branch_status=1, head=sha, tagged=sha, rust=sha, topology=pin):
            def git(repo, args, **kwargs):
                self.assertEqual(repo, (root / path).resolve())
                return policy["GitResult"](*{
                    ("remote", "get-url", "origin"): (0, (url,)),
                    ("symbolic-ref", "--quiet", "HEAD"): (branch_status, ()),
                    ("rev-parse", tag): (0, (tagged,)),
                    ("rev-parse", "HEAD"): (0, (head,)),
                }[tuple(args)])

            data = '{"inputs":{"emulebb-miniupnp":"' + rust + '"}}'
            with patch.dict(audit.__globals__, run_git=git, read_text=lambda _: data):
                audit(root, {path: topology})

        check()
        other = "b" * 40
        for drift in (dict(url="https://example.invalid/fork"), dict(branch_status=0),
                      dict(branch_status=128), dict(head=other), dict(tagged=other), dict(rust=other),
                      dict(topology=pin | dict(revision=other)), dict(topology=pin | dict(mode="branch")),
                      dict(topology={})):
            with self.subTest(drift=drift), self.assertRaises(RuntimeError):
                check(**drift)


class WorkstreamPolicyTests(unittest.TestCase):
    def test_localization_helper_and_its_children_cannot_write_source_bytecode(self):
        audit = policy["audit_localization_policy"]
        with TemporaryDirectory() as directory:
            tooling = Path(directory)
            (tooling / r"helpers\rc-localization-preflight.py").parent.mkdir(exist_ok=True)
            (tooling / r"helpers\rc-localization-preflight.py").touch()
            with patch.dict(audit.__globals__, resolve_workspace_path=lambda *_: tooling):
                with patch.object(audit.__globals__["subprocess"], "run") as run:
                    run.return_value.returncode = 0
                    audit(tooling)
                    self.assertEqual(run.call_args.args[0][1], "-B")
                    self.assertEqual(run.call_args.kwargs["env"]["PYTHONDONTWRITEBYTECODE"], "1")

    def test_batch_checks_registered_docs_and_restores_canonical_selection(self):
        main = policy["main"]
        resolve = policy["resolve_workspace_path"]
        collect = policy["collect_current_doc_stale_reference_issues"]
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            tooling = root / "repos/emulebb-tooling"
            topic = root / "workspaces/agents/topic/emulebb-tooling"
            topic.mkdir(parents=True)
            (topic / "README.md").write_text("Fetch https://github.com/emulebb/amule.git\n", encoding="utf-8")
            calls = []

            def check(base):
                calls.append(base)
                self.assertEqual(resolve(base, r"repos\emulebb-tooling\README.md"), topic / "README.md")
                for name in ("repos/emulebb-tooling-extra", "repos/emulebb-build", "AGENTS.md"):
                    self.assertEqual(resolve(base, name), root / name)
                issues = collect(base)
                self.assertEqual(len(issues), 1)
                self.assertIn(str(topic), issues[0])

            with patch.dict(main.__globals__, AUDITS={"docs": check, "other": check},
                            workspace_root_from_env=lambda: root,
                            tracked_doc_paths=lambda *_: ("README.md",),
                            registered_sources=lambda *_: {tooling: topic}):
                self.assertEqual(main(["--workstream", "topic", "docs", "other"]), 0)
                self.assertEqual(calls, [root, root])
                self.assertEqual(resolve(root, "repos/emulebb-tooling"), tooling)

    def test_missing_registration_cannot_fall_back_to_canonical(self):
        main = policy["main"]
        calls = []
        with TemporaryDirectory() as directory:
            with patch.dict(main.__globals__, AUDITS={"docs": calls.append},
                            workspace_root_from_env=lambda: Path(directory)):
                self.assertEqual(main(["--workstream", "../outside", "docs"]), 1)
        self.assertFalse(calls)


class DaemonDesignTests(unittest.TestCase):
    def test_policy_links_and_actionable_review_rows(self):
        check = policy["check_daemon_guidance"]
        issues = []
        check(issues, CI.parent)
        self.assertEqual(issues, [])

        def drifted(repo, relative):
            text = (repo / relative).read_text(encoding="utf-8")
            if relative.endswith("/PRODUCT-DIRECTION.md"):
                row = next(line for line in text.splitlines() if line.startswith("| Transactional persistence |"))
                return text.replace(row, row.rsplit("|", 2)[0] + "|  |").replace(
                    "| Event-driven execution |", "| Independent scheduling |")
            return text.replace("#daemon-design-principles", "#current-focus")

        with patch.dict(check.__globals__, get_optional_text=drifted):
            check(issues, CI.parent)
        for missing in ("Transactional persistence", "Event-driven execution", "Independent scheduling",
                        "reference/AGENT-POLICY.md", "design/architecture.md"):
            with self.subTest(missing=missing):
                self.assertTrue(any(missing in issue for issue in issues))


class ReferenceSourceTests(unittest.TestCase):
    def test_upgrade_guides_catch_drift_between_the_two_operator_paths(self):
        check = policy["check_upgrade_guidance"]
        issues = []
        check(issues, CI.parent)
        self.assertEqual(issues, [])
        for affected in ("GUIDE-RECOVERY", "GUIDE-GETTING-STARTED", "architecture"):
            with self.subTest(affected=affected):
                def stale(repo, relative):
                    text = (repo / relative).read_text(encoding="utf-8")
                    if affected not in relative:
                        return text
                    return text.replace("opens schema", "opens old schema").replace(
                        "Profile schema", "Retired profile schema"
                    )
                issues = []
                with patch.dict(check.__globals__, get_optional_text=stale):
                    check(issues, CI.parent)
                self.assertTrue(any(affected in issue for issue in issues))

    def test_protocol_guidance_covers_the_daemon_and_all_reference_roles(self):
        check = policy["check_protocol_guidance"]
        issues = []
        check(issues, CI.parent)
        self.assertEqual(issues, [])
        for name in ("Transmission's daemon model", "Stock eMule v0.72a", "amule-org/amule",
                     "andrey23127/ed2k-server", "njMule/njMule", "untaimed18/Ember-P2P",
                     "ModderMule/emule-qt", "ModderMule/eNode-go", "arvidn/libtorrent"):
            with self.subTest(name=name):
                issues = []
                def without_reference(repo, relative):
                    return (repo / relative).read_text(encoding="utf-8").replace(name, "missing")
                with patch.dict(check.__globals__, get_optional_text=without_reference):
                    check(issues, CI.parent)
                self.assertTrue(any(name in issue for issue in issues))

    def test_role_swap_and_missing_review_command_fail_even_with_both_links_present(self):
        check = policy["check_protocol_guidance"]

        def drifted(repo, relative):
            text = (repo / relative).read_text(encoding="utf-8")
            if relative == "docs/WORKSPACE-POLICY.md":
                return text.replace("| Client evolution |", "| placeholder |").replace(
                    "| Server behavior |", "| Client evolution |").replace("| placeholder |", "| Server behavior |")
            return text.replace("scripts/upstream-review.py", "missing")

        issues = []
        with patch.dict(check.__globals__, get_optional_text=drifted):
            check(issues, CI.parent)
        for expected in ("Client evolution", "Server behavior", "scripts/upstream-review.py"):
            self.assertTrue(any(expected in issue for issue in issues))

    def test_network_references_stay_in_their_role_even_when_both_links_remain(self):
        check = policy["check_protocol_guidance"]

        def wrong_role(repo, relative):
            return (repo / relative).read_text(encoding="utf-8").replace(
                "| Network design |", "| Server behavior |"
            )

        issues = []
        with patch.dict(check.__globals__, get_optional_text=wrong_role):
            check(issues, CI.parent)
        for expected in ("Server behavior", "ModderMule/eNode-go", "arvidn/libtorrent"):
            self.assertTrue(any(expected in issue for issue in issues))

    def test_design_references_cannot_replace_the_native_matrix(self):
        check = policy["check_protocol_guidance"]

        def drifted(repo, relative):
            text = (repo / relative).read_text(encoding="utf-8")
            return text.replace("njMule/njMule", "amule-org/amule").replace(
                "no interoperability requirement", "mandatory interoperability"
            )

        issues = []
        with patch.dict(check.__globals__, get_optional_text=drifted):
            check(issues, CI.parent)
        for expected in ("njMule/njMule", "no interoperability requirement"):
            self.assertTrue(any(expected in issue for issue in issues))

    def test_server_needs_no_workspace_gitignore_or_local_target(self):
        audit = policy["audit_output_root"]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            server = root / r"repos\ed2k-server"
            server.mkdir(parents=True)
            with patch.dict(audit.__globals__, run_git=lambda *_: policy["GitResult"](0, ())):
                audit(root)
                (server / "target").mkdir()
                with self.assertRaisesRegex(RuntimeError, "server build output"):
                    audit(root)

    def test_current_docs_reject_fork_references_but_preserve_history(self):
        collect = policy["collect_current_doc_stale_reference_issues"]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tooling = root / r"repos\emulebb-tooling"
            tooling.mkdir(parents=True)
            doc = tooling / "README.md"
            with patch.dict(collect.__globals__, tracked_doc_paths=lambda *_: (doc.name,)):
                for name in ("amule", "ed2k-server"):
                    with self.subTest(name=name):
                        url = f"https://github.com/emulebb/{name}"
                        doc.write_text(f"Fetch {url}.git\nHistorical source {url}\n", encoding="utf-8")
                        self.assertEqual(len(collect(root)), 1)


class ContractOwnershipTests(unittest.TestCase):
    def test_current_rust_documentation_owns_the_contract(self):
        issues = []
        check_contract(issues, CI.parent)
        self.assertEqual(issues, [])

    def test_legacy_files_cannot_replace_either_native_contract_file(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            legacy = root / "docs/rest"
            legacy.mkdir(parents=True)
            (legacy / "REST-API-CONTRACT.md").write_text(
                "**Source of truth:** [REST-API-OPENAPI.yaml](REST-API-OPENAPI.yaml)", encoding="utf-8")
            api = root / "docs/products/emulebb-rust/api"
            api.mkdir(parents=True)
            issues = []
            check_contract(issues, root)
            self.assertTrue(any("README.md" in issue for issue in issues))
            (api / "README.md").write_text("`REST-API-OPENAPI.yaml` here is the source of truth", encoding="utf-8")
            issues = []
            check_contract(issues, root)
            self.assertTrue(any("REST-API-OPENAPI.yaml" in issue for issue in issues))

    def test_competing_contract_or_duplicated_route_inventory_is_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            api = root / "docs/products/emulebb-rust/api"
            api.mkdir(parents=True)
            (api / "REST-API-OPENAPI.yaml").write_text("openapi: 3.1.0\n", encoding="utf-8")
            owner = "`REST-API-OPENAPI.yaml` here is the source of truth\n"
            for text in ("The MFC schema owns the contract.", owner + "- `GET /api/v1/downloads`",
                         owner + "| POST /api/v1/searches | Start a search |"):
                with self.subTest(text=text):
                    (api / "README.md").write_text(text, encoding="utf-8")
                    issues = []
                    check_contract(issues, root)
                    self.assertEqual(len(issues), 1)
