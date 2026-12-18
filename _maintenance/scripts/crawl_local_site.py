"""Crawl the locally running Jekyll site (podman) and collect broken internal links/images and all external links.

Usage:  python _maintenance\\scripts\\crawl_local_site.py
Output: _maintenance\\crawl_report.json
"""
import html
import json
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from dasblog_common import LOCAL_SITE, REPO

OUT = REPO / "_maintenance" / "crawl_report.json"
session = requests.Session()


def fetch_page(url):
    try:
        r = session.get(url, timeout=60)
        return url, r.status_code, r.text if "html" in r.headers.get("content-type", "") else ""
    except Exception as ex:
        return url, 0, str(ex)


def check_internal(url):
    try:
        r = session.head(url, timeout=60, allow_redirects=True)
        if r.status_code in (405, 501):
            r = session.get(url, timeout=60, stream=True)
        return url, r.status_code
    except Exception:
        return url, 0


def main():
    sitemap = session.get(f"{LOCAL_SITE}/sitemap.xml", timeout=60).text
    pages = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    pages = [html.unescape(p).replace("http://0.0.0.0:4000", LOCAL_SITE) for p in pages if p.endswith((".html", "/"))]
    pages.append(LOCAL_SITE + "/")
    print(f"pages to crawl: {len(pages)}", flush=True)

    internal_refs, external_refs, page_status = defaultdict(set), defaultdict(set), {}
    with ThreadPoolExecutor(8) as ex:
        for url, status, body in ex.map(fetch_page, pages):
            page_status[url] = status
            if status != 200:
                continue
            soup = BeautifulSoup(body, "html.parser")
            # only the content of the post/page: skip share buttons, sidebar, footer and pagination that repeat everywhere
            area = soup.select_one(".page__content") or soup.select_one("#main") or soup
            for tag, attr in (("a", "href"), ("img", "src"), ("source", "src"), ("iframe", "src"), ("script", "src"), ("link", "href")):
                for el in area.find_all(tag):
                    u = el.get(attr)
                    if not u or u.startswith(("mailto:", "javascript:", "#", "data:", "tel:")):
                        continue
                    full, _ = urldefrag(urljoin(url, u))
                    host = urlparse(full).netloc
                    if host in ("127.0.0.1:4000", "localhost:4000", "0.0.0.0:4000"):
                        internal_refs[full.replace("0.0.0.0", "127.0.0.1").replace("localhost", "127.0.0.1")].add((url, tag))
                    elif full.startswith(("http://", "https://", "ftp://")):
                        external_refs[full].add((url, tag))

    print(f"unique internal targets: {len(internal_refs)}; unique external urls: {len(external_refs)}", flush=True)
    broken = {}
    with ThreadPoolExecutor(16) as ex:
        for url, status in ex.map(check_internal, list(internal_refs)):
            if status != 200:
                broken[url] = status

    report = {
        "pages": len(pages),
        "pages_not_200": {u: s for u, s in page_status.items() if s != 200},
        "broken_internal": {u: {"status": s, "sources": sorted({src for src, _ in internal_refs[u]})[:10], "kinds": sorted({k for _, k in internal_refs[u]})} for u, s in broken.items()},
        "external": {u: {"sources": sorted({src for src, _ in refs})[:10], "kinds": sorted({k for _, k in refs})} for u, refs in external_refs.items()},
    }
    OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"pages not 200: {len(report['pages_not_200'])}; broken internal targets: {len(broken)}")
    print(f"written {OUT}")


if __name__ == "__main__":
    sys.exit(main())
