"""Verify the public brand and reader routes."""
import copy
import hashlib
from html import unescape
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("public_presence", ROOT / "helpers/public-presence.py")
presence = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = presence
SPEC.loader.exec_module(presence)


class PublicPresenceTests(unittest.TestCase):
    def setUp(self):
        self.contract = json.loads((ROOT / "manifests/public-presence.v1.json").read_text(encoding="utf-8"))

    def test_current_and_legacy_schema_one_contracts_validate(self):
        self.assertEqual(presence.validate_contract(self.contract), [])
        legacy = copy.deepcopy(self.contract)
        legacy["reader_routes"]["use"].pop("download_hub_url")
        legacy["reader_routes"].pop("discover")
        self.assertEqual(presence.validate_contract(legacy), [])
        legacy.pop("reader_routes")
        legacy.pop("branding")
        self.assertEqual(presence.validate_contract(legacy), [])

    def test_current_repository_entries_use_approved_identities(self):
        archived = next(repo for repo in self.contract["repositories"] if repo["key"] == "emulebb")
        extra = {
            **archived,
            "key": "another-server",
            "name": "another-server",
            "url": "https://github.com/example/another-server",
        }
        self.contract["repositories"].append(extra)
        errors = presence.validate_contract(self.contract)
        self.assertTrue(any("not a current repository" in error for error in errors))

        self.contract["repositories"].pop()
        archived["url"] = extra["url"]
        errors = presence.validate_contract(self.contract)
        self.assertTrue(any("canonical repository name and URL" in error for error in errors))

    def test_compatibility_inputs_must_use_their_official_sources(self):
        for key in ("ed2k-server", "amule-upstream"):
            with self.subTest(key=key):
                changed = copy.deepcopy(self.contract)
                references = changed["compatibility_references"]
                reference = next(item for item in references if item["key"] == key)
                reference["url"] = "https://github.com/example/fork"
                self.assertTrue(any("official source" in error for error in presence.validate_contract(changed)))
                references.remove(reference)
                self.assertTrue(any("missing required keys" in error for error in presence.validate_contract(changed)))

    def test_stable_discovery_rejects_pinned_urls_and_mixed_channels(self):
        for change in (
            lambda data: data["products"][0].update(release_url=presence.RUST_RELEASES_URL + "/latest"),
            lambda data: data["release_channels"].pop(0),
            lambda data: data["release_channels"][1].update(label="Stable"),
            lambda data: data["products"][0].update(display_name="eMuleBB Rust Client"),
        ):
            with self.subTest(change=change):
                changed = copy.deepcopy(self.contract)
                change(changed)
                self.assertTrue(presence.validate_contract(changed))

    def test_unrelated_urls_assets_and_incomplete_brand_metadata_are_rejected(self):
        changes = (
            lambda value: value["branding"].update(selection="proposal-1"),
            lambda value: value["branding"].update(source_manifest_path="../private.json"),
            lambda value: value["branding"].update(application_manifest_url="https://example.invalid/branding.json"),
            lambda value: value["reader_routes"]["use"].update(url="https://example.invalid/"),
            lambda value: value["branding"].update(readme_logo_url="https://example.invalid/logo.png"),
            lambda value: value["branding"].update(logo_path="../private.png"),
            lambda value: value["branding"]["assets"][0].update(path="assets/unapproved.png"),
            lambda value: value["branding"]["assets"][0].pop("width"),
            lambda value: value["branding"]["assets"][0].update(sha256="not-a-digest"),
            lambda value: value["branding"]["assets"].append(copy.deepcopy(value["branding"]["assets"][0])),
        )
        for change in changes:
            with self.subTest(change=change):
                modified = copy.deepcopy(self.contract)
                change(modified)
                self.assertTrue(presence.validate_contract(modified))

    def test_public_derivatives_match_the_retained_supplied_inventory(self):
        brand = self.contract["branding"]
        data = (ROOT / brand["source_manifest_path"]).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), brand["source_sha256"])
        source = json.loads(data)
        self.assertEqual(source["proposal"], brand["selection"])
        identities = {asset["name"]: (asset["bytes"], asset["sha256"]) for asset in source["files"]}
        names = {"logo": lambda asset: f'logo-tile-{asset["width"]}.png',
                 "touch-icon": lambda asset: "donkey-180.png",
                 "favicon": lambda asset: "favicon.ico",
                 "social-card": lambda asset: "rust-social-preview.png"}
        for asset in brand["assets"]:
            self.assertEqual((asset["bytes"], asset["sha256"]), identities[names[asset["role"]](asset)])

    def test_generated_profile_is_deterministic_and_keeps_maintenance_secondary(self):
        rendered = presence.render_org_profile(self.contract)
        self.assertEqual(rendered, presence.render_org_profile(copy.deepcopy(self.contract)))
        for route in self.contract["reader_routes"].values():
            self.assertIn(f'**{route["label"]}**', rendered)
            self.assertIn(route["url"], rendered)
        docs_url = self.contract["products"][0]["docs_url"].rstrip("/")
        self.assertIn(f"[Roadmap]({docs_url}/#roadmap)", rendered)
        self.assertIn('width="160" height="160" alt="eMuleBB Rust pixel donkey identity"', rendered)
        self.assertNotIn("few more weeks", rendered)
        for retired_story in ("historical", "migration", "beta.2", "uploadqueuemigration"):
            self.assertNotIn(retired_story, rendered.lower())
        self.assertIn(self.contract["products"][0]["release_url"], rendered)
        self.assertNotIn("/releases/tag/", rendered)
        self.assertLess(rendered.index("## Repositories"), rendered.index("<summary>Compatibility and diagnostics</summary>"))
        for repository in self.contract["repositories"]:
            self.assertIn(repository["url"], rendered)
            self.assertIn(repository["role"], unescape(rendered))
        for reference in self.contract["compatibility_references"]:
            self.assertIn(reference["url"], rendered)

    def test_repository_scope_keeps_compatibility_inputs_out_of_product_maintenance(self):
        product, compatibility = presence.render_org_profile(self.contract).split(
            "<summary>Compatibility and diagnostics</summary>"
        )
        for repository in self.contract["repositories"]:
            link = f'({repository["url"]})'
            if repository["key"] in presence.PRODUCT_REPOSITORY_KEYS:
                self.assertIn(link, product)
                self.assertNotIn(link, compatibility)
            else:
                self.assertIn(link, compatibility)
                self.assertNotIn(link, product)
        changed = copy.deepcopy(self.contract)
        archived = next(repository for repository in changed["repositories"] if repository["key"] == "emulebb")
        archived["lifecycle"] = "active-support"
        self.assertTrue(any("does not match its product or compatibility role" in error
                            for error in presence.validate_contract(changed)))

    def test_profile_uses_only_the_approved_artwork_and_download_badge(self):
        class Images(HTMLParser):
            def __init__(self):
                super().__init__()
                self.sources = []
                self.destination = None

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == "a":
                    self.destination = values["href"]
                if tag == "img":
                    self.sources.append((values["src"], values["alt"], self.destination))

            def handle_endtag(self, tag):
                if tag == "a":
                    self.destination = None

        rendered = presence.render_org_profile(self.contract)
        images = Images()
        images.feed(rendered)
        self.assertEqual(images.sources, [
            (self.contract["branding"]["readme_logo_url"], "eMuleBB Rust pixel donkey identity", None),
            (
                "https://img.shields.io/badge/Browse-Releases-0969DA?style=for-the-badge&logo=github",
                "Browse releases",
                self.contract["reader_routes"]["use"]["download_hub_url"],
            ),
        ])
        self.assertNotIn("<style", rendered)
        self.assertNotIn("<script", rendered)
        legacy = copy.deepcopy(self.contract)
        legacy.pop("branding")
        legacy.pop("reader_routes")
        self.assertIn("Use eMuleBB Rust", presence.render_org_profile(legacy))
        self.assertNotIn("pixel donkey", presence.render_org_profile(legacy))

    def test_public_copy_escapes_html(self):
        self.contract["organization"]["summary"] = 'Search <sample> & "share"'
        self.contract["repositories"][0]["role"] = "Rust <client> & console"
        rendered = presence.render_org_profile(self.contract)
        self.assertIn("Search &lt;sample&gt; &amp; &quot;share&quot;", rendered)
        self.assertIn("Rust &lt;client&gt; &amp; console", rendered)
        self.assertNotIn("<sample>", rendered)
