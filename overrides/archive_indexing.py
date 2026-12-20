"""Keep archive pages and redirect stubs out of search."""

from pathlib import Path

from mkdocs.plugins import event_priority
from mkdocs_redirects.plugin import get_html_path


def on_page_markdown(markdown, *, page, **kwargs):
    """Apply the same indexing policy to archive and legacy product pages."""
    if page.file.src_uri.startswith(("history/", "products/emulebb-mfc/")):
        page.meta["noindex"] = True
        page.meta.setdefault("search", {})["exclude"] = True


@event_priority(-50)
def on_post_build(*, config):
    """Mark the redirect plugin's generated pages after it writes them."""
    redirects = config.plugins["redirects"].config["redirect_maps"]
    for source in redirects:
        relative_path = get_html_path(source, config.use_directory_urls)
        path = Path(config.site_dir) / relative_path
        html = path.read_text(encoding="utf-8")
        marker = '<meta name="robots" content="noindex,follow">'
        path.write_text(html.replace("</head>", f"    {marker}\n</head>", 1), encoding="utf-8")
