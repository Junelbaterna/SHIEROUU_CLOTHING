#!/usr/bin/env python3
"""Apply the real HTTPS production domain to SHIEROUU SEO files."""
from __future__ import annotations
import argparse
import html
from pathlib import Path
from urllib.parse import urlparse

PAGES = ["index.html", "shop.html", "product.html", "about.html", "contact.html", "faq.html"]
MARKER = "<!-- SEO: Production domain not supplied. Add canonical and og:url after replacing [DOMAIN] in deployment configuration. -->"


def normalize_domain(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("A domain is required.")
    parsed = urlparse(value if "://" in value else "https://" + value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Enter a public domain, such as https://example.com.")
    if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
        raise ValueError("Enter only the domain, without a path, query, or fragment.")
    if parsed.hostname in ("localhost", "127.0.0.1"):
        raise ValueError("A public production domain is required.")
    return "https://" + parsed.netloc.lower().rstrip("/")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", help="Production domain, e.g. https://shierouu.com")
    parser.add_argument("--directory", default=".", help="Website folder (default: current folder)")
    args = parser.parse_args()
    root = Path(args.directory).resolve()
    domain = normalize_domain(args.domain)
    changed = []

    for page in PAGES:
        path = root / page
        if not path.is_file():
            raise SystemExit(f"Missing required page: {path}")
        source = path.read_text(encoding="utf-8")
        canonical = f'<link rel="canonical" href="{html.escape(domain + "/" + page, quote=True)}">\n  <meta property="og:url" content="{html.escape(domain + "/" + page, quote=True)}">'
        if 'rel="canonical"' in source:
            raise SystemExit(f"Canonical tag already exists in {page}; review manually to avoid duplicates.")
        if MARKER not in source:
            raise SystemExit(f"Expected SEO marker not found in {page}; no changes made to this file.")
        path.write_text(source.replace(MARKER, canonical), encoding="utf-8")
        changed.append(page)

    sitemap = root / "sitemap.xml"
    entries = "\n".join(f"  <url><loc>{html.escape(domain + '/' + page)}</loc></url>" for page in PAGES)
    sitemap.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n</urlset>\n", encoding="utf-8")

    (root / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n" + f"Sitemap: {domain}/sitemap.xml\n",
        encoding="utf-8")
    print("Updated canonical and og:url tags:", ", ".join(changed))
    print("Updated sitemap.xml and robots.txt for", domain)
    print("Review the generated files, then run: python3 qa_check.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
