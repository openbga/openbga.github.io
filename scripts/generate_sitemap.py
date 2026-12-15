#!/usr/bin/env python3
"""Regenerate sitemap.xml for https://openbga.github.io/.

Crawls the live site of each OpenBGA project (same host, so one sitemap covers
them all), follows internal links that stay inside the project's path, and
writes every public HTML page that returns 200 and is not marked noindex.
Standard library only.

Usage: python3 scripts/generate_sitemap.py [--check]
  --check  print the URLs and exit without writing sitemap.xml
"""
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape

HOST = "https://openbga.github.io"
PROJECTS = [
    "environmental-lims",
    "qm-lims",
    "toxicology-lims",
    "biorepository",
    "interface-engine",
    "lab-ops",
    "veterinary-lims",
    "pathology-lims",
    "clinical-research-lims",
]
USER_AGENT = "openbga-sitemap-generator/1.0 (+https://github.com/openbga/openbga.github.io)"
MAX_PAGES_PER_PROJECT = 500
ROOT = Path(__file__).resolve().parent.parent


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.canonical = None
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonical = a.get("href")
        elif tag == "meta" and (a.get("name") or "").lower() in ("robots", "googlebot"):
            if "noindex" in (a.get("content") or "").lower():
                self.noindex = True


def fetch(url):
    """Return (status, content_type, body) without following off-host redirects."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read() if "html" in ctype else b""
            return resp.status, ctype, body, resp.geturl()
    except urllib.error.HTTPError as err:
        return err.code, "", b"", url


def normalize(href, base):
    absolute, _ = urllib.parse.urldefrag(urllib.parse.urljoin(base, href))
    parts = urllib.parse.urlsplit(absolute)
    if parts.scheme != "https" or parts.netloc != urllib.parse.urlsplit(HOST).netloc:
        return None
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def crawl(project):
    prefix = f"{HOST}/{project}/"
    queue, seen, found = [prefix], {prefix}, set()
    while queue and len(seen) <= MAX_PAGES_PER_PROJECT:
        url = queue.pop(0)
        status, ctype, body, final = fetch(url)
        time.sleep(0.1)
        if status != 200 or "html" not in ctype:
            if url == prefix:
                sys.exit(f"error: {prefix} returned {status}; refusing to write a partial sitemap")
            continue
        parser = PageParser()
        parser.feed(body.decode("utf-8", errors="replace"))
        canonical = normalize(parser.canonical, url) if parser.canonical else None
        if not parser.noindex:
            page = canonical if canonical and canonical.startswith(prefix) else final
            if page.startswith(prefix):
                found.add(page)
        for href in parser.links:
            target = normalize(href, url)
            if target and target.startswith(prefix) and target not in seen:
                path = urllib.parse.urlsplit(target).path
                last = path.rsplit("/", 1)[-1]
                if "." in last and not last.endswith((".html", ".htm")):
                    continue  # assets, images, PDFs and so on
                seen.add(target)
                queue.append(target)
    return sorted(found)


def main():
    urls = [f"{HOST}/"]
    for project in PROJECTS:
        pages = crawl(project)
        print(f"{project}: {len(pages)} pages", file=sys.stderr)
        urls.extend(pages)
    urls = list(dict.fromkeys(urls))
    if "--check" in sys.argv:
        print("\n".join(urls))
        return
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lines += [f"  <url><loc>{escape(u)}</loc></url>" for u in urls]
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote sitemap.xml with {len(urls)} URLs", file=sys.stderr)


if __name__ == "__main__":
    main()
