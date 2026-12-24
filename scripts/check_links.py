"""Check local links in the built site without making internet requests."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

ROOT = Path(__file__).resolve().parent.parent


class Links(HTMLParser):
    """Collect ordinary page and asset references from rendered HTML."""

    def __init__(self) -> None:
        """Start with an empty list of references."""
        super().__init__(convert_charrefs=True)
        self.references = []

    def handle_starttag(self, tag, attrs) -> None:
        """Record each href and src for filesystem resolution."""
        for key, value in attrs:
            if key in {'href', 'src'} and value:
                self.references.append(value)


def check_links(site: Path) -> list[str]:
    """Return broken local links; external sites and fragment targets are excluded."""
    broken = []
    for page in site.rglob('*.html'):
        parser = Links()
        parser.feed(page.read_text(encoding='utf-8'))
        base = 'https://local.test/' + page.relative_to(site).as_posix()
        for reference in parser.references:
            parsed = urlparse(urljoin(base, reference))
            if parsed.netloc != 'local.test' or parsed.scheme != 'https':
                continue
            path = site / unquote(parsed.path).lstrip('/')
            if parsed.path.endswith('/'):
                path = path / 'index.html'
            if not path.exists():
                broken.append(f'{page.relative_to(site)}: {reference}')
    return broken


def main() -> int:
    """Check the built output and print a brief result."""
    site = ROOT / 'site'
    if not (site / 'index.html').exists():
        print('Build the site first: uv run python scripts/site.py build')
        return 1
    broken = check_links(site)
    if broken:
        print('\n'.join(broken))
        return 1
    print('All local page and asset links resolve in the built site.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
