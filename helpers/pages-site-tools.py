#!/usr/bin/env python3
"""Production helpers for the static eMuleBB pages site."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import os
import posixpath
import re
import runpy
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse


SITE_BASE_URL = "https://emulebb.org"
PICO_CDN = "https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.classless.min.css"
PROHIBITED_ASSET_PATTERN = re.compile(
    r"emule-logo|Logo\.jpg|screenshot",
    re.IGNORECASE,
)
ARCHIVAL_RUST_PROMOTION_PATTERN = re.compile(
    r"0\.1\.0-beta\.2|rust-v0\.1\.0-beta\.2|formal\s+Beta\s*2|public\s+Beta\s*2|fixed\s+baseline",
    re.IGNORECASE,
)
LOCALIZED_RELEASE_STATUS_PATTERN = re.compile(
    r"\bBeta\s*[23]\b|\b\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?\b|nightl",
    re.IGNORECASE,
)
PRODUCT_CAPABILITY_TERMS = (
    "the universal emule daemon",
    "ed2k and kad client",
    "search",
    "downloads",
    "uploads",
    "sharing",
    "seeding",
    "embedded browser operations console",
    "rest api",
)


@dataclass(frozen=True)
class PageSpec:
    """Describes one canonical static page emitted by the pages site."""

    hreflang: str
    html_lang: str
    directory: str
    priority: str

    @property
    def relative_file(self) -> Path:
        """Return the site-relative index file for the page."""

        if self.directory:
            return Path(self.directory) / "index.html"
        return Path("index.html")

    @property
    def url(self) -> str:
        """Return the canonical public URL for the page."""

        if self.directory:
            return f"{SITE_BASE_URL}/{self.directory}/"
        return f"{SITE_BASE_URL}/"

    @property
    def stylesheet_href(self) -> str:
        """Return the expected relative stylesheet href for the page."""

        return f"{relative_prefix(self)}styles.css"

    @property
    def favicon_href(self) -> str:
        """Return the expected relative favicon href for the page."""

        return f"{relative_prefix(self)}assets/brand/emulebb-favicon.ico"


CANONICAL_PAGES = (
    PageSpec("en", "en", "", "1.0"),
    PageSpec("ar-AE", "ar-AE", "ar-ae", "0.8"),
    PageSpec("eu", "eu", "eu", "0.8"),
    PageSpec("bg", "bg", "bg", "0.8"),
    PageSpec("ca", "ca", "ca", "0.8"),
    PageSpec("cs", "cs", "cs", "0.8"),
    PageSpec("da", "da", "da", "0.8"),
    PageSpec("el", "el", "el", "0.8"),
    PageSpec("es", "es", "es", "0.8"),
    PageSpec("ast", "ast", "ast", "0.8"),
    PageSpec("et", "et", "et", "0.8"),
    PageSpec("fa", "fa", "fa", "0.8"),
    PageSpec("fi", "fi", "fi", "0.8"),
    PageSpec("br", "br", "br", "0.8"),
    PageSpec("pt-BR", "pt-BR", "pt-br", "0.8"),
    PageSpec("pt-PT", "pt-PT", "pt-pt", "0.8"),
    PageSpec("gl", "gl", "gl", "0.8"),
    PageSpec("he", "he", "he", "0.8"),
    PageSpec("hu", "hu", "hu", "0.8"),
    PageSpec("it", "it", "it", "0.8"),
    PageSpec("ja", "ja", "ja", "0.8"),
    PageSpec("ko", "ko", "ko", "0.8"),
    PageSpec("lt", "lt", "lt", "0.8"),
    PageSpec("lv", "lv", "lv", "0.8"),
    PageSpec("mt", "mt", "mt", "0.8"),
    PageSpec("nb", "nb", "nb", "0.8"),
    PageSpec("ru", "ru", "ru", "0.8"),
    PageSpec("de", "de", "de", "0.8"),
    PageSpec("fr", "fr", "fr", "0.8"),
    PageSpec("pl", "pl", "pl", "0.8"),
    PageSpec("nl", "nl", "nl", "0.8"),
    PageSpec("nn", "nn", "nn", "0.8"),
    PageSpec("ro", "ro", "ro", "0.8"),
    PageSpec("sl", "sl", "sl", "0.8"),
    PageSpec("sq", "sq", "sq", "0.8"),
    PageSpec("sv", "sv", "sv", "0.8"),
    PageSpec("tr", "tr", "tr", "0.8"),
    PageSpec("uk", "uk", "uk", "0.8"),
    PageSpec("ug-CN", "ug-CN", "ug-cn", "0.8"),
    PageSpec("ca-ES-valencia", "ca-ES-valencia", "ca-valencia", "0.8"),
    PageSpec("ca-ES-valencia-x-racv", "ca-ES-valencia-x-racv", "ca-valencia-racv", "0.8"),
    PageSpec("vi", "vi", "vi", "0.8"),
    PageSpec("zh-CN", "zh-CN", "zh-cn", "0.8"),
    PageSpec("zh-TW", "zh-TW", "zh-tw", "0.8"),
)
LANGUAGE_PAGE = PageSpec("en", "en", "languages", "0.7")
DOWNLOADS_PAGE = PageSpec("en", "en", "downloads", "0.9")
ANDROID_PAGE = PageSpec("en", "en", "android", "0.9")
PLATFORM_PAGES = (ANDROID_PAGE, *(PageSpec("en", "en", slug, "0.9") for slug in (
    "android-tv", "nvidia-shield", "fire-tv", "windows", "windows-32-bit", "macos",
    "linux", "raspberry-pi", "linux-on-ibm-z", "loongarch", "openwrt", "docker", "nas",
)))
RUST_REDIRECT_FILE = Path("rust") / "index.html"
FAQ_LOCALE_DIRECTORIES = (
    ("en", "en", "faq"),
    ("it", "it", "it/faq"),
    ("es", "es", "es/faq"),
    ("pt-BR", "pt-BR", "pt-br/faq"),
    ("pt-PT", "pt-PT", "pt-pt/faq"),
    ("fr", "fr", "fr/faq"),
    ("de", "de", "de/faq"),
    ("pl", "pl", "pl/faq"),
    ("nl", "nl", "nl/faq"),
    ("ru", "ru", "ru/faq"),
    ("tr", "tr", "tr/faq"),
    ("uk", "uk", "uk/faq"),
    ("ko", "ko", "ko/faq"),
    ("ar-AE", "ar-AE", "ar-ae/faq"),
    ("zh-CN", "zh-CN", "zh-cn/faq"),
    ("ja", "ja", "ja/faq"),
)
FAQ_PAGES = tuple(
    PageSpec(hreflang, html_lang, directory, "0.8")
    for hreflang, html_lang, directory in FAQ_LOCALE_DIRECTORIES
)
ENGLISH_FAQ_PAGE = FAQ_PAGES[0]
EXPECTED_HREFLANGS = {page.hreflang for page in CANONICAL_PAGES} | {"x-default"}
EXPECTED_FAQ_HREFLANGS = {page.hreflang for page in FAQ_PAGES} | {"x-default"}


class ParsedPage(HTMLParser):
    """Collect the small set of HTML fields required by the pages checks."""

    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.ids: set[str] = set()
        self.hrefs: list[str] = []
        self.robots: list[str] = []
        self.canonicals: list[str] = []
        self.sitemaps: list[str] = []
        self.stylesheets: list[str] = []
        self.icons: list[str] = []
        self.alternates: dict[str, str] = {}
        self.og_urls: list[str] = []
        self.images: list[dict[str, str]] = []
        self.meta_values: dict[str, list[str]] = {}
        self.visible_text: list[str] = []
        self._ignored_text_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self._ignored_text_depth += 1
        attrs_by_name = {name.lower(): value or "" for name, value in attrs}
        if tag == "html":
            self.html_lang = attrs_by_name.get("lang")
        if "id" in attrs_by_name:
            self.ids.add(attrs_by_name["id"])
        if tag == "a" and "href" in attrs_by_name:
            self.hrefs.append(attrs_by_name["href"])
        if tag == "img":
            self.images.append(attrs_by_name)
        if tag == "meta":
            key = attrs_by_name.get("property") or attrs_by_name.get("name")
            if key:
                self.meta_values.setdefault(key, []).append(attrs_by_name.get("content", ""))
            if attrs_by_name.get("name") == "robots":
                self.robots.append(attrs_by_name.get("content", ""))
            if attrs_by_name.get("property") == "og:url":
                self.og_urls.append(attrs_by_name.get("content", ""))
        if tag != "link":
            return

        rel_tokens = set(attrs_by_name.get("rel", "").split())
        href = attrs_by_name.get("href", "")
        if "canonical" in rel_tokens:
            self.canonicals.append(href)
        if "sitemap" in rel_tokens:
            self.sitemaps.append(href)
        if "stylesheet" in rel_tokens:
            self.stylesheets.append(href)
        if "icon" in rel_tokens:
            self.icons.append(href)
        if "alternate" in rel_tokens and "hreflang" in attrs_by_name:
            self.alternates[attrs_by_name["hreflang"]] = href

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._ignored_text_depth:
            self._ignored_text_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self._ignored_text_depth and data.strip():
            self.visible_text.append(data.strip())


def parse_args() -> argparse.Namespace:
    """Parse the command line for static page production helpers."""

    parser = argparse.ArgumentParser(
        description="Validate and produce shared files for eMuleBB static pages."
    )
    parser.add_argument(
        "--pages-root",
        type=Path,
        default=None,
        help=(
            "Path to the emulebb-pages checkout. Defaults to EMULEBB_PAGES_ROOT, "
            "then common EMULEBB_WORKSPACE_ROOT-relative layouts."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("validate", help="Validate static HTML, sitemap, and assets.")

    sitemap = subparsers.add_parser(
        "write-sitemap",
        help="Render sitemap.xml from the canonical page list.",
    )
    sitemap.add_argument(
        "--lastmod",
        default=None,
        help="Legacy option to emit a known ISO lastmod date.",
    )
    sitemap.add_argument(
        "--check",
        action="store_true",
        help="Fail if sitemap.xml differs instead of rewriting it.",
    )

    subparsers.add_parser("list-locales", help="Print the canonical page locale map.")
    return parser.parse_args()


def candidate_pages_roots(explicit: Path | None) -> list[Path]:
    """Return candidate emulebb-pages roots without hardcoding machine paths."""

    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(explicit)
    if os.environ.get("EMULEBB_PAGES_ROOT"):
        candidates.append(Path(os.environ["EMULEBB_PAGES_ROOT"]))
    if os.environ.get("EMULEBB_WORKSPACE_ROOT"):
        workspace_root = Path(os.environ["EMULEBB_WORKSPACE_ROOT"])
        candidates.extend(
            [
                workspace_root / "repos" / "emulebb-pages",
                workspace_root.parent / "emulebb-pages",
            ]
        )

    cwd = Path.cwd()
    candidates.extend([cwd, cwd / "emulebb-pages", cwd.parent / "emulebb-pages"])
    for parent in Path(__file__).resolve().parents:
        candidates.append(parent / "emulebb-pages")
        if parent.name == "emulebb-pages":
            candidates.append(parent)

    unique: list[Path] = []
    seen: set[Path] = set()
    for candidate in candidates:
        resolved = candidate.expanduser().resolve()
        if resolved not in seen:
            unique.append(resolved)
            seen.add(resolved)
    return unique


def resolve_pages_root(explicit: Path | None) -> Path:
    """Find an emulebb-pages checkout and fail with actionable guidance."""

    for candidate in candidate_pages_roots(explicit):
        if (candidate / "index.html").is_file() and (candidate / "styles.css").is_file():
            return candidate
    raise SystemExit(
        "Could not find emulebb-pages. Pass --pages-root or set EMULEBB_PAGES_ROOT."
    )


def read_text(path: Path) -> str:
    """Read a UTF-8 text file with a path-focused error message."""

    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path}: not valid UTF-8") from exc


def parse_page(path: Path) -> ParsedPage:
    """Parse one HTML page into validation metadata."""

    parser = ParsedPage()
    parser.feed(read_text(path))
    return parser


def expect(errors: list[str], condition: bool, message: str) -> None:
    """Append a validation error when a condition fails."""

    if not condition:
        errors.append(message)


def relative_prefix(page: PageSpec) -> str:
    """Return the relative prefix from a generated page to the site root."""

    if not page.directory:
        return ""
    return "../" * len(page.directory.split("/"))


def validate_page(pages_root: Path, page: PageSpec, errors: list[str], branding: dict | None = None,
                  *, stable_version: str | None = None) -> None:
    """Validate one canonical localized HTML page."""

    path = pages_root / page.relative_file
    expect(errors, path.is_file(), f"{page.relative_file}: missing page")
    if not path.is_file():
        return

    text = read_text(path)
    parsed = parse_page(path)
    expect(errors, text.lower().count("<!doctype html>") == 1, f"{page.relative_file}: expected one doctype")
    expect(errors, parsed.html_lang == page.html_lang, f"{page.relative_file}: html lang should be {page.html_lang}")
    expect(errors, parsed.robots == ["index,follow"], f"{page.relative_file}: robots should be index,follow")
    expect(errors, parsed.canonicals == [page.url], f"{page.relative_file}: canonical should be {page.url}")
    expect(errors, parsed.og_urls == [page.url], f"{page.relative_file}: og:url should be {page.url}")
    expect(errors, parsed.sitemaps == [f"{SITE_BASE_URL}/sitemap.xml"], f"{page.relative_file}: sitemap link mismatch")
    expect(errors, PICO_CDN in parsed.stylesheets, f"{page.relative_file}: missing Pico CSS CDN")
    expect(errors, page.stylesheet_href in parsed.stylesheets, f"{page.relative_file}: missing {page.stylesheet_href}")
    expect(errors, parsed.icons == [page.favicon_href], f"{page.relative_file}: favicon link mismatch")
    expect(
        errors,
        set(parsed.alternates) == EXPECTED_HREFLANGS,
        f"{page.relative_file}: hreflang set mismatch",
    )
    for alt in CANONICAL_PAGES:
        expect(
            errors,
            parsed.alternates.get(alt.hreflang) == alt.url,
            f"{page.relative_file}: alternate {alt.hreflang} URL mismatch",
        )
    expect(
        errors,
        parsed.alternates.get("x-default") == SITE_BASE_URL + "/",
        f"{page.relative_file}: x-default alternate URL mismatch",
    )
    for href in parsed.hrefs:
        if href.startswith("#"):
            expect(errors, href[1:] in parsed.ids, f"{page.relative_file}: missing anchor target {href}")
    validate_images(page.relative_file, parsed, errors, branding)

    if not page.directory:
        visible_text = " ".join(parsed.visible_text).lower()
        missing_capabilities = [
            term for term in PRODUCT_CAPABILITY_TERMS if term not in visible_text
        ]
        expect(
            errors,
            not missing_capabilities,
            f"index.html: missing product definition terms: {missing_capabilities}",
        )
        expect(errors, '"@type": "Organization"' in text, "index.html: missing Organization structured data")
        expect(errors, '"@type": "WebSite"' in text, "index.html: missing WebSite structured data")
        expect(errors, '"@type": "SoftwareApplication"' in text, "index.html: missing SoftwareApplication structured data")
        expect(
            errors,
            '"downloadUrl": "https://github.com/emulebb/emulebb-rust/releases"' in text,
            "index.html: downloadUrl must use the Rust releases page",
        )
        if stable_version is None:
            expect(errors, '"softwareVersion"' not in text, "index.html: softwareVersion must not advertise an archived release")
        else:
            version_pattern = r'"softwareVersion"\s*:\s*"' + re.escape(stable_version) + '"'
            expect(errors, re.search(version_pattern, text) is not None,
                   "index.html: softwareVersion must match the public Stable contract")
        expect(errors, '"releaseNotes"' not in text, "index.html: releaseNotes must not advertise an archived release")
        for section_id in ("top", "proof", "docs", "repos"):
            expect(errors, section_id in parsed.ids, f"index.html: missing focused section #{section_id}")
        for section_id in ("install", "why", "features", "team", "release"):
            expect(errors, section_id not in parsed.ids, f"index.html: obsolete section #{section_id} must not exist")


def validate_images(relative_file: Path, parsed: ParsedPage, errors: list[str], branding: dict | None = None) -> None:
    """@brief Admit only the approved local identity and exact social metadata.
    @param relative_file Site-relative page location used for safe URL resolution.
    @param parsed Parsed HTML metadata; image attributes remain untrusted.
    @param errors Validation failures to extend.
    @param branding Validated optional public-presence brand authority.
    """
    assets = {asset["path"]: asset for asset in branding["assets"]} if branding else {}
    if branding:
        expect(errors, len(parsed.images) == 1, f"{relative_file}: expected one approved identity image")
    for attrs in parsed.images:
        source = attrs.get("src", "")
        uri = urlparse(source)
        resolved = urlparse(urljoin(SITE_BASE_URL + "/" + relative_file.as_posix(), source))
        asset = assets.get(resolved.path.lstrip("/"))
        allowed = (bool(source) and not any((uri.scheme, uri.netloc, uri.query, uri.fragment, uri.params))
                   and asset is not None and asset["role"] == "logo"
                   and source in {posixpath.relpath(asset["path"], relative_file.parent.as_posix()), "/" + asset["path"]})
        expect(errors, allowed, f"{relative_file}: image must use an approved local logo: {source}")
        if not allowed:
            continue
        expect(errors, "alt" in attrs, f"{relative_file}: image requires explicit alt text")
        expect(errors, attrs.get("width") == str(asset["width"]) and attrs.get("height") == str(asset["height"]),
               f"{relative_file}: image intrinsic dimensions differ from the approved asset")
    english_social = relative_file in {
        Path("index.html"), Path("faq/index.html"), LANGUAGE_PAGE.relative_file, DOWNLOADS_PAGE.relative_file,
        *(page.relative_file for page in PLATFORM_PAGES),
    }
    if branding and english_social:
        social = SITE_BASE_URL + "/" + branding["social_path"]
        expected = {"og:image": social, "og:image:width": "1280", "og:image:height": "640",
                    "og:image:type": "image/png", "og:image:alt": branding["social_alt"],
                    "twitter:card": "summary_large_image", "twitter:image": social,
                    "twitter:image:alt": branding["social_alt"]}
        for key, value in expected.items():
            expect(errors, parsed.meta_values.get(key) == [value], f"{relative_file}: approved {key} metadata mismatch")
    elif branding:
        expect(errors, parsed.meta_values.get("twitter:card") == ["summary"], f"{relative_file}: localized metadata must remain evergreen")
        expect(errors, not any(key in parsed.meta_values for key in ("og:image", "twitter:image")),
               f"{relative_file}: localized metadata must not inherit the release-status social card")


def validate_language_page(pages_root: Path, errors: list[str], branding: dict | None = None,
                           *, stable: bool = False) -> None:
    """Validate the indexable language selector page."""

    path = pages_root / LANGUAGE_PAGE.relative_file
    expect(errors, path.is_file(), f"{LANGUAGE_PAGE.relative_file}: missing language page")
    if not path.is_file():
        return

    text = read_text(path)
    parsed = parse_page(path)
    expect(errors, text.lower().count("<!doctype html>") == 1, f"{LANGUAGE_PAGE.relative_file}: expected one doctype")
    expect(errors, parsed.html_lang == "en", f"{LANGUAGE_PAGE.relative_file}: html lang should be en")
    expect(errors, parsed.robots == ["index,follow"], f"{LANGUAGE_PAGE.relative_file}: robots should be index,follow")
    expect(errors, parsed.canonicals == [LANGUAGE_PAGE.url], f"{LANGUAGE_PAGE.relative_file}: canonical mismatch")
    expect(errors, parsed.og_urls == [LANGUAGE_PAGE.url], f"{LANGUAGE_PAGE.relative_file}: og:url should be {LANGUAGE_PAGE.url}")
    expect(errors, set(parsed.alternates) == (set() if stable else EXPECTED_HREFLANGS),
           f"{LANGUAGE_PAGE.relative_file}: hreflang set mismatch")
    expect(errors, PICO_CDN in parsed.stylesheets, f"{LANGUAGE_PAGE.relative_file}: missing Pico CSS CDN")
    expect(errors, LANGUAGE_PAGE.stylesheet_href in parsed.stylesheets, f"{LANGUAGE_PAGE.relative_file}: missing {LANGUAGE_PAGE.stylesheet_href}")
    expect(errors, parsed.icons == [LANGUAGE_PAGE.favicon_href], f"{LANGUAGE_PAGE.relative_file}: favicon link mismatch")
    for page in CANONICAL_PAGES:
        expected_href = f"../{page.directory}/" if page.directory else "../"
        expect(errors, expected_href in parsed.hrefs, f"{LANGUAGE_PAGE.relative_file}: missing link to {page.url}")
    expect(errors, not (pages_root / "pt" / "index.html").exists(), "pt/index.html: generic chooser should not exist")
    validate_images(LANGUAGE_PAGE.relative_file, parsed, errors, branding)


def validate_faq_page(pages_root: Path, page: PageSpec, errors: list[str], branding: dict | None = None) -> None:
    """Validate one indexable FAQ page."""

    path = pages_root / page.relative_file
    expect(errors, path.is_file(), f"{page.relative_file}: missing FAQ page")
    if not path.is_file():
        return

    text = read_text(path)
    parsed = parse_page(path)
    expect(errors, text.lower().count("<!doctype html>") == 1, f"{page.relative_file}: expected one doctype")
    expect(errors, '"@type": "FAQPage"' in text, f"{page.relative_file}: missing FAQPage structured data")
    expect(errors, text.count("<article>") == 9, f"{page.relative_file}: expected 9 FAQ entries")
    expect(errors, parsed.html_lang == page.html_lang, f"{page.relative_file}: html lang should be {page.html_lang}")
    expect(errors, parsed.robots == ["index,follow"], f"{page.relative_file}: robots should be index,follow")
    expect(errors, parsed.canonicals == [page.url], f"{page.relative_file}: canonical should be {page.url}")
    expect(errors, parsed.og_urls == [page.url], f"{page.relative_file}: og:url should be {page.url}")
    expect(errors, parsed.sitemaps == [f"{SITE_BASE_URL}/sitemap.xml"], f"{page.relative_file}: sitemap link mismatch")
    expect(errors, PICO_CDN in parsed.stylesheets, f"{page.relative_file}: missing Pico CSS CDN")
    expect(errors, page.stylesheet_href in parsed.stylesheets, f"{page.relative_file}: missing {page.stylesheet_href}")
    expect(errors, parsed.icons == [page.favicon_href], f"{page.relative_file}: favicon link mismatch")
    expect(
        errors,
        set(parsed.alternates) == EXPECTED_FAQ_HREFLANGS,
        f"{page.relative_file}: FAQ hreflang set mismatch",
    )
    for alt in FAQ_PAGES:
        expect(
            errors,
            parsed.alternates.get(alt.hreflang) == alt.url,
            f"{page.relative_file}: FAQ alternate {alt.hreflang} URL mismatch",
        )
    expect(
        errors,
        parsed.alternates.get("x-default") == ENGLISH_FAQ_PAGE.url,
        f"{page.relative_file}: FAQ x-default alternate URL mismatch",
    )
    validate_images(page.relative_file, parsed, errors, branding)


def validate_platform_page(pages_root: Path, page: PageSpec, errors: list[str], branding: dict | None = None) -> None:
    """Validate the English platform download page when published."""
    relative = page.relative_file
    path = pages_root / relative
    if not path.is_file():
        return

    parsed = parse_page(path)
    expect(errors, parsed.html_lang == page.html_lang, f"{relative}: html lang should be en")
    expect(errors, parsed.robots == ["index,follow"], f"{relative}: robots should be index,follow")
    expect(errors, parsed.canonicals == [page.url], f"{relative}: canonical should be {page.url}")
    expect(errors, parsed.og_urls == [page.url], f"{relative}: og:url should be {page.url}")
    expect(errors, parsed.sitemaps == [f"{SITE_BASE_URL}/sitemap.xml"], f"{relative}: sitemap link mismatch")
    expect(errors, parsed.alternates == {"en": page.url, "x-default": page.url},
           f"{relative}: English alternates must be self-referencing")
    expect(errors, "https://github.com/emulebb/emulebb-rust/releases" in parsed.hrefs,
           f"{relative}: missing stable releases link")
    for href in parsed.hrefs:
        if href.startswith("#"):
            expect(errors, href[1:] in parsed.ids, f"{relative}: missing anchor target {href}")
    validate_images(relative, parsed, errors, branding)


def validate_rust_redirect(pages_root: Path, errors: list[str]) -> None:
    """Validate the compatibility redirect left at the retired Rust page URL."""

    path = pages_root / RUST_REDIRECT_FILE
    expect(errors, path.is_file(), f"{RUST_REDIRECT_FILE}: missing compatibility redirect")
    if not path.is_file():
        return

    text = read_text(path)
    parsed = parse_page(path)
    expect(errors, text.lower().count("<!doctype html>") == 1, f"{RUST_REDIRECT_FILE}: expected one doctype")
    expect(errors, parsed.html_lang == "en", f"{RUST_REDIRECT_FILE}: html lang should be en")
    expect(errors, parsed.robots == ["noindex,follow"], f"{RUST_REDIRECT_FILE}: robots should be noindex,follow")
    expect(errors, parsed.canonicals == [f"{SITE_BASE_URL}/"], f"{RUST_REDIRECT_FILE}: canonical should be the homepage")
    expect(errors, not parsed.alternates, f"{RUST_REDIRECT_FILE}: redirect must not publish hreflang alternates")
    expect(errors, not parsed.images, f"{RUST_REDIRECT_FILE}: redirect must remain text-only")
    expect(errors, 'http-equiv="refresh"' in text, f"{RUST_REDIRECT_FILE}: missing meta refresh")
    expect(errors, "url=../" in text, f"{RUST_REDIRECT_FILE}: redirect must point to the homepage")
    expect(errors, '"@type": "SoftwareApplication"' not in text, f"{RUST_REDIRECT_FILE}: redirect must not duplicate product content")
    localized_rust_pages = sorted(
        candidate.relative_to(pages_root)
        for candidate in pages_root.glob("*/rust/index.html")
    )
    expect(errors, not localized_rust_pages, "localized Rust product page must not exist")


def validate_release_positioning(pages_root: Path, errors: list[str], *, stable: bool = False) -> None:
    """Keep release discovery evergreen on current public surfaces."""

    for relative in (Path("index.html"), ENGLISH_FAQ_PAGE.relative_file):
        path = pages_root / relative
        if not path.is_file():
            continue
        expect(
            errors,
            not ARCHIVAL_RUST_PROMOTION_PATTERN.search(read_text(path)),
            f"{relative}: archived Beta 2 release must not be promoted",
        )

    if stable:
        pages = (*CANONICAL_PAGES, *FAQ_PAGES, *published_platform_pages(pages_root))
        for page in pages:
            path = pages_root / page.relative_file
            if path.is_file() and any(
                    re.match(r"https://github\.com/emulebb/(emulebb-rust|emulebb)/releases/", href)
                    for href in parse_page(path).hrefs):
                errors.append(f"{page.relative_file}: use the generic GitHub releases link")

    localized_pages = [page for page in CANONICAL_PAGES if page.html_lang != "en"]
    localized_pages.extend(page for page in FAQ_PAGES if page.html_lang != "en")
    for page in localized_pages:
        path = pages_root / page.relative_file
        if not path.is_file():
            continue
        expect(
            errors,
            not LOCALIZED_RELEASE_STATUS_PATTERN.search(read_text(path)),
            f"{page.relative_file}: localized copy must remain evergreen without versions or beta targets",
        )


def sitemap_pages(include_android: bool, platforms: tuple[PageSpec, ...] = (),
                  *, include_downloads: bool = False) -> tuple[PageSpec, ...]:
    """Return the expected indexable routes in their sitemap order."""
    downloads = (DOWNLOADS_PAGE,) if include_downloads else ()
    pages = (*CANONICAL_PAGES, LANGUAGE_PAGE, *downloads, *FAQ_PAGES)
    return (*pages, *(platforms or ((ANDROID_PAGE,) if include_android else ())))


def published_platform_pages(pages_root: Path) -> tuple[PageSpec, ...]:
    """Find platform pages in the supported sitemap order."""
    return tuple(page for page in PLATFORM_PAGES if (pages_root / page.relative_file).is_file())


def validate_sitemap(pages_root: Path, errors: list[str], *, stable: bool = False) -> None:
    """Validate sitemap.xml against the canonical page list."""

    path = pages_root / "sitemap.xml"
    expect(errors, path.is_file(), "sitemap.xml: missing file")
    if not path.is_file():
        return

    try:
        root = ET.fromstring(read_text(path))
    except ET.ParseError as exc:
        errors.append(f"sitemap.xml: XML parse error: {exc}")
        return

    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [node.text or "" for node in root.findall(".//sm:loc", namespace)]
    if stable:
        expect(errors, not root.findall(".//sm:lastmod", namespace),
               "sitemap.xml: omit unsupported lastmod dates")
    pages = sitemap_pages(
        False, published_platform_pages(pages_root),
        include_downloads=(pages_root / DOWNLOADS_PAGE.relative_file).is_file(),
    )
    expected_locs = [page.url for page in pages]
    expect(errors, locs == expected_locs, "sitemap.xml: loc list does not match canonical locale order")
    priorities = [node.text or "" for node in root.findall(".//sm:priority", namespace)]
    expect(
        errors,
        priorities == [page.priority for page in pages],
        "sitemap.xml: priority list does not match canonical locale order",
    )


def validate_prohibited_assets(pages_root: Path, errors: list[str], branding: dict | None = None) -> None:
    """Validate the exact approved derivatives and reject other raster/art files."""

    favicon = pages_root / "assets" / "brand" / "emulebb-favicon.ico"
    expect(errors, favicon.is_file(), "assets/brand/emulebb-favicon.ico: missing favicon")
    assets = {asset["path"]: asset for asset in branding["assets"]} if branding else {}
    image_suffixes = {".gif", ".jpeg", ".jpg", ".png", ".webp", ".svg", ".avif", ".ico"}
    allowed = set(assets) if branding else {"assets/brand/emulebb-favicon.ico"}
    unexpected_images = sorted(
        path.relative_to(pages_root)
        for path in (pages_root / "assets").rglob("*")
        if path.is_file() and path.suffix.lower() in image_suffixes and path.relative_to(pages_root).as_posix() not in allowed
    )
    expect(errors, not unexpected_images, f"assets: unexpected raster images: {unexpected_images}")
    for relative, asset in assets.items():
        path = pages_root / relative
        regular = path.is_file() and not path.is_symlink() and not path.is_junction()
        expect(errors, regular, f"{relative}: missing regular approved asset")
        if regular:
            expect(errors, path.stat().st_size == asset["bytes"], f"{relative}: approved byte count differs")
            if path.stat().st_size == asset["bytes"]:
                expect(errors, hashlib.sha256(path.read_bytes()).hexdigest() == asset["sha256"], f"{relative}: approved SHA-256 differs")
    paths = [pages_root / "styles.css", pages_root / "index.html",
             pages_root / LANGUAGE_PAGE.relative_file, pages_root / DOWNLOADS_PAGE.relative_file]
    paths.extend(pages_root / page.relative_file for page in CANONICAL_PAGES if page.directory)
    paths.extend(pages_root / page.relative_file for page in FAQ_PAGES)
    paths.extend(pages_root / page.relative_file for page in PLATFORM_PAGES)
    for path in paths:
        if not path.is_file():
            continue
        for line_number, line in enumerate(read_text(path).splitlines(), start=1):
            if PROHIBITED_ASSET_PATTERN.search(line):
                relative = path.relative_to(pages_root)
                errors.append(f"{relative}:{line_number}: prohibited asset reference")


def load_public_contract(contract_path: Path) -> dict:
    """@brief Load and validate the public-presence contract."""
    authority = runpy.run_path(str(Path(__file__).with_name("public-presence.py")))
    payload = authority["load_contract"](contract_path)
    errors = authority["validate_contract"](payload)
    if errors:
        raise ValueError("Invalid public-presence contract: " + "; ".join(errors))
    return payload


def validate_site(pages_root: Path, contract_path: Path | None = None) -> int:
    """Run the static site validation suite."""

    errors: list[str] = []
    try:
        contract = load_public_contract(contract_path or Path(__file__).resolve().parents[1] / "manifests/public-presence.v1.json")
    except (OSError, ValueError) as error:
        print(f"public-presence contract error: {error}", file=sys.stderr)
        return 1
    branding = contract.get("branding")
    stable = any(channel["key"] == "rust-stable" for channel in contract["release_channels"])
    version = next(product["published_version"] for product in contract["products"]
                   if product["key"] == "emulebb-rust") if stable else None
    for page in CANONICAL_PAGES:
        validate_page(pages_root, page, errors, branding, stable_version=version)
    validate_language_page(pages_root, errors, branding, stable=stable)
    for page in FAQ_PAGES:
        validate_faq_page(pages_root, page, errors, branding)
    for page in published_platform_pages(pages_root):
        validate_platform_page(pages_root, page, errors, branding)
    downloads_path = pages_root / DOWNLOADS_PAGE.relative_file
    if downloads_path.is_file():
        validate_platform_page(pages_root, DOWNLOADS_PAGE, errors, branding)
        source = read_text(downloads_path)
        page = parse_page(downloads_path)
        releases = "https://github.com/emulebb/emulebb-rust/releases"
        if version:
            expect(errors, f"{releases}/tag/rust-v{version}" in page.hrefs,
                   "downloads/index.html: missing exact published Stable release link")
        expect(errors, not re.search(r"<(?:select|details|dialog)\b", source, re.IGNORECASE),
               "downloads/index.html: downloads should stay visible as links")
    validate_rust_redirect(pages_root, errors)
    validate_release_positioning(pages_root, errors, stable=stable)
    validate_sitemap(pages_root, errors, stable=stable)
    validate_prohibited_assets(pages_root, errors, branding)

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"Validated static pages in {pages_root}")
    return 0


def render_sitemap(lastmod: str | None = None, *, include_android: bool = False,
                   platforms: tuple[PageSpec, ...] = (), include_downloads: bool = False) -> str:
    """Render sitemap.xml from the canonical page table."""

    lines = ['<?xml version="1.0" encoding="UTF-8"?>']
    lines.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    for page in sitemap_pages(include_android, platforms, include_downloads=include_downloads):
        lines.extend(
            [
                "  <url>",
                f"    <loc>{page.url}</loc>",
                *([f"    <lastmod>{lastmod}</lastmod>"] if lastmod else []),
                "    <changefreq>weekly</changefreq>",
                f"    <priority>{page.priority}</priority>",
                "  </url>",
            ]
        )
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def write_sitemap(pages_root: Path, lastmod: str | None, check: bool) -> int:
    """Write or check sitemap.xml for the static pages site."""

    try:
        if lastmod is not None:
            dt.date.fromisoformat(lastmod)
    except ValueError as exc:
        raise SystemExit(f"--lastmod must be an ISO date, got {lastmod!r}") from exc

    path = pages_root / "sitemap.xml"
    rendered = render_sitemap(
        lastmod, platforms=published_platform_pages(pages_root),
        include_downloads=(pages_root / DOWNLOADS_PAGE.relative_file).is_file(),
    )
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    if check:
        if existing != rendered:
            print("sitemap.xml is out of date", file=sys.stderr)
            return 1
        print("sitemap.xml is current")
        return 0
    path.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"Wrote {path}")
    return 0


def list_locales() -> int:
    """Print the canonical locale routing table."""

    for page in CANONICAL_PAGES:
        directory = page.directory or "."
        print(f"{page.hreflang}\t{page.html_lang}\t{directory}\t{page.url}")
    print(f"x-default\ten\t.\t{SITE_BASE_URL}/")
    return 0


def main() -> int:
    """Dispatch the selected helper command."""

    args = parse_args()
    if args.command == "list-locales":
        return list_locales()

    pages_root = resolve_pages_root(args.pages_root)
    if args.command == "validate":
        return validate_site(pages_root)
    if args.command == "write-sitemap":
        return write_sitemap(pages_root, args.lastmod, args.check)
    raise AssertionError(f"Unhandled command {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
