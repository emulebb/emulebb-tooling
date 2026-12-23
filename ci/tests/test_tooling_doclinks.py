"""Checks for cross-repository links to exact rendered documentation."""

import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("tooling_doclinks", ROOT / "helpers/check-tooling-doclinks.py")
doclinks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(doclinks)


class ToolingDoclinksTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.docs = self.root / "docs"
        self.docs.mkdir()
        self.rendered = self.root / "site"
        self.page = self.rendered / "guide" / "index.html"
        self.page.parent.mkdir(parents=True)
        (self.docs / "guide.md").write_text("# Guide\n", encoding="utf-8")
        self.readme = self.root / "README.md"

    def write_link(self, suffix):
        self.readme.write_text(
            f"[Downloads]({doclinks.SITE_DOCS_BASE}guide/{suffix})\n", encoding="utf-8"
        )

    def test_existing_rendered_page_without_chromebook_anchor_fails(self):
        self.write_link("#chromebook")
        self.page.write_text('<h2 id="downloads">Downloads</h2>', encoding="utf-8")

        self.assertEqual(doclinks.check_file(self.readme, self.docs), [])
        errors = doclinks.check_file(self.readme, self.docs, self.rendered)
        self.assertEqual(len(errors), 1)
        self.assertIn("guide/#chromebook -> missing rendered fragment", errors[0])

    def test_encoded_fragment_uses_percent_and_html_decoding(self):
        self.write_link("?ref=setup#Caf%C3%A9%20%26%20storage+setup")
        self.page.write_text('<h2 id="Café &amp; storage+setup">Storage</h2>', encoding="utf-8")

        self.assertEqual(doclinks.check_file(self.readme, self.docs, self.rendered), [])

    def test_links_without_a_fragment_keep_source_only_behavior(self):
        self.write_link("")

        self.assertEqual(doclinks.check_file(self.readme, self.docs, self.rendered), [])
        self.write_link("#chromebook")
        self.assertIn(
            "missing rendered page", doclinks.check_file(self.readme, self.docs, self.rendered)[0]
        )
        self.assertEqual(doclinks.check_file(self.readme, self.docs), [])
        self.write_link("")
        (self.docs / "guide.md").unlink()
        self.assertIn("missing source", doclinks.check_file(self.readme, self.docs, self.rendered)[0])

    def test_alternate_root_spelling_resolves_before_the_containment_check(self):
        self.write_link("#downloads")
        alias = self.rendered / "guide" / ".."
        missing = doclinks.check_file(self.readme, self.docs, alias)
        self.assertIn("missing rendered page", missing[0])
        self.page.write_text('<h2 id="downloads">Downloads</h2>', encoding="utf-8")
        self.assertEqual(doclinks.check_file(self.readme, self.docs, alias), [])

    def test_rendered_fragment_cannot_escape_the_rendered_root(self):
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "index.html").write_text('<h2 id="chromebook">Chromebook</h2>', encoding="utf-8")
        (self.root / "outside.md").write_text("# Outside\n", encoding="utf-8")
        self.readme.write_text(
            f"[Downloads]({doclinks.SITE_DOCS_BASE}../outside/#chromebook)\n", encoding="utf-8"
        )

        errors = doclinks.check_file(self.readme, self.docs, self.rendered)
        self.assertEqual(len(errors), 1)
        self.assertIn("escapes rendered root", errors[0])


if __name__ == "__main__":
    unittest.main()
