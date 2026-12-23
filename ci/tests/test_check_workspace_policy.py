"""Exercise the documentation audit against the Rust product contract."""

from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


CI = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(CI), *sys.path]):
    check_contract = runpy.run_path(str(CI / "check-workspace-policy.py"))["assert_rest_contract_defers_to_openapi"]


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
