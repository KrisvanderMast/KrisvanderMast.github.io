"""Re-convert the old dasBlog posts to Markdown with correct links and images.

Why: the first conversion (convert_dayentry.py) rewrote EVERY url and every
parenthesised text to '/images/<last path segment>', which broke ~1500 links and
damaged some prose. This script goes back to the original HTML in the dasBlog
XML export, repairs the urls at HTML level, converts with pandoc and replaces
only the body of each existing post. Front matter is left untouched.

Usage:
    python _maintenance\\scripts\\reconvert_posts.py --dry-run     # report only
    python _maintenance\\scripts\\reconvert_posts.py               # write posts + copy missing images
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md_convert

from code_blocks import extract_code_blocks, restore_code_blocks

from dasblog_common import IMAGES, LOCAL_SITE, OLD_BLOG, POSTS, REPO, load_current_posts, load_old_entries, split_post

OWN_HOSTS = {"blog.krisvandermast.com", "www.krisvandermast.com", "krisvandermast.com", "vaha.be", "www.vaha.be", "blog.vaha.be"}
STATIC_PAGES = {"about.aspx": "/about-me.html", "default.aspx": "/", "": "/"}
REPORT = REPO / "_maintenance" / "reconvert_report.json"


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def dasblog_slug(title: str) -> str:
    """dasBlog permalink title: split on whitespace, drop every non-alphanumeric character, capitalise the first letter of each word."""
    words = [w for w in ("".join(ch for ch in w if ch.isalnum() and ch.isascii()) for w in title.split()) if w]
    return "".join(w if i == 0 else w[:1].upper() + w[1:] for i, w in enumerate(words))


def load_sitemap_urls():
    """Map post filename slug -> site path using the running local site's sitemap."""
    xml = requests.get(f"{LOCAL_SITE}/sitemap.xml", timeout=30).text
    urls = re.findall(r"<loc>https?://[^/]+(/[^<]+)</loc>", xml)
    by_slug = {}
    for u in urls:
        m = re.match(r"^(?:/[a-z]+)?/\d{4}/\d\d/\d\d/(.+)\.html$", u)
        if m:
            by_slug[m.group(1)] = u
    return by_slug


class ImageMapper:
    """Maps old dasBlog binary urls to files in images/, copying missing ones."""

    def __init__(self, apply):
        self.apply = apply
        self.copied = []
        self.collision_names = {}
        self.cur_hash = {p.name: md5(p) for p in IMAGES.iterdir() if p.is_file()}

    @staticmethod
    def safe_name(name: str) -> str:
        return re.sub(r"\[(\d+)\]", r"-\1", name).replace(" ", "_")

    def map(self, url: str):
        rel = unquote(re.split(r"binary/", url, flags=re.I, maxsplit=1)[1].split("?")[0].split("#")[0])
        src = OLD_BLOG / "binary" / rel.replace("/", "\\")
        if not src.is_file():
            return None
        name = self.safe_name(src.name)
        h = md5(src)
        if name in self.cur_hash and self.cur_hash[name] != h:
            stem, dot, ext = name.rpartition(".")
            name = f"{stem}-{h[:8]}.{ext}"
        if name not in self.cur_hash:
            self.cur_hash[name] = h
            self.copied.append((str(src.relative_to(OLD_BLOG / "binary")), name))
            if self.apply:
                shutil.copy2(src, IMAGES / name)
        return "/images/" + name


def build_lookups(entries, current, sitemap):
    """guid -> site path, title-slug -> guid."""
    guid_to_url, slug_to_guid = {}, defaultdict(list)
    for guid, path in current.items():
        slug = path.stem[11:]
        if slug in sitemap:
            guid_to_url[guid] = sitemap[slug]
    for guid, e in entries.items():
        slug_to_guid[dasblog_slug(e["title"]).lower()].append(guid)
    return guid_to_url, slug_to_guid


def resolve_internal(url, guid_to_url, slug_to_guid):
    """Return (new_url, reason). new_url None means: could not resolve."""
    p = urlparse(url if "//" in url else "http://x/" + url.lstrip("/"))
    path = p.path.lstrip("/")
    fragment = p.fragment
    if path.lower() in STATIC_PAGES and not fragment:
        return STATIC_PAGES[path.lower()], "static page"
    m = re.search(r"guid[,=]\s*([0-9a-f-]{36})", path, re.I) or re.match(r"^a?([0-9a-f-]{36})$", fragment, re.I)
    if m:
        g = m.group(1).lower()
        return guid_to_url.get(g), f"guid {g}"
    last = path.rsplit("/", 1)[-1]
    if last.lower().endswith(".aspx"):
        key = last[:-5].lower()
        guids = slug_to_guid.get(key)
        if guids:
            return guid_to_url.get(guids[0]), "title slug"
    return None, "unresolved"


def fix_html(entry, mapper, guid_to_url, slug_to_guid, flags, blocks):
    soup = BeautifulSoup(entry["html"], "html.parser")
    extract_code_blocks(soup, blocks)
    for tag in soup.find_all(True):
        for attr in ("href", "src", "data"):
            if not tag.has_attr(attr):
                continue
            url = tag[attr].strip()
            low = url.lower()
            if not url or low.startswith(("mailto:", "javascript:", "#", "data:", "file:", "ftp:")):
                continue
            if low.startswith("www."):
                url = tag[attr] = "http://" + url
                low = url.lower()
            host = urlparse(url).netloc.lower() if "//" in url else ""
            if "binary/" in low and (not host or host in OWN_HOSTS):
                new = mapper.map(url)
                if new:
                    tag[attr] = new
                else:
                    flags.append(("image-not-found", entry["title"], url))
                continue
            if host in OWN_HOSTS or (not host and not low.startswith(("http", "//", "www."))):
                new, why = resolve_internal(url, guid_to_url, slug_to_guid)
                if new:
                    tag[attr] = new
                else:
                    flags.append((f"internal-link-{why}", entry["title"], url))
    return str(soup)


def to_markdown(html: str) -> str:
    # The original conversion fell back to markdownify (its pandoc call failed), so use it again for a consistent style.
    out = md_convert(html, heading_style="ATX", strip=None)
    for ch in ("\u00a0", "\u2000", "\u2001", "\u2002", "\u2003", "\u2009", "\u200a"):
        out = out.replace(ch, " ")
    return re.sub(r" +", " ", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    entries, current = load_old_entries(), load_current_posts()
    sitemap = load_sitemap_urls()
    guid_to_url, slug_to_guid = build_lookups(entries, current, sitemap)
    mapper = ImageMapper(apply=not args.dry_run)
    flags, changed, unchanged, no_post, code_report, restored = [], 0, 0, [], [], []

    for guid, e in entries.items():
        path = current.get(guid)
        if not path:
            no_post.append((e["title"], str(e["created"].date())))
            if not args.dry_run:
                blocks = []
                html = fix_html(e, mapper, guid_to_url, slug_to_guid, flags, blocks)
                body = restore_code_blocks(to_markdown(html), blocks).rstrip() + "\n"
                slug = re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", e["title"].lower())).strip("-")[:60].rstrip("-")
                tags = [c.replace("_", " ") for c in e["categories"].split(";") if c]
                front = ["---", "layout: post", f"title: {json.dumps(e['title'], ensure_ascii=False)}",
                         f"date: {e['created'].isoformat()}", f"tags: {json.dumps(tags, ensure_ascii=False)}",
                         'author: "adminKris"', f'guid: "{guid}"', "published: true", "comments: true",
                         "show_on_front: true", "---"]
                target = POSTS / f"{e['created'].date()}-{slug}.md"
                target.write_text("\n".join(front) + "\n\n" + body, encoding="utf-8", newline="\n")
                restored.append(target.name)
            continue
        blocks = []
        html = fix_html(e, mapper, guid_to_url, slug_to_guid, flags, blocks)
        body = restore_code_blocks(to_markdown(html), blocks).rstrip() + "\n"
        if blocks:
            code_report.append({"title": e["title"], "file": path.name, "blocks": [{"lang": b["lang"], "source": b["source"], "lines": b["code"].count("\n") + 1} for b in blocks]})
        front_text = path.read_text(encoding="utf-8")
        crlf = "\r\n" in front_text
        m = re.match(r"\A---\r?\n.*?\r?\n---\r?\n", front_text, re.S)
        new_text = front_text[: m.end()] + "\n" + body.replace("\n", "\r\n" if crlf else "\n")
        if new_text.replace("\r\n", "\n") == front_text.replace("\r\n", "\n"):
            unchanged += 1
            continue
        changed += 1
        if not args.dry_run:
            path.write_bytes(new_text.encode("utf-8"))

    summary = Counter(f[0] for f in flags)
    print(f"entries={len(entries)} changed={changed} unchanged={unchanged} not-in-current-site={len(no_post)}")
    print(f"images copied (new files in images/): {len(mapper.copied)}; posts restored: {restored}")
    print("flags:", dict(summary))
    REPORT.write_text(json.dumps({"flags": flags, "no_post": no_post, "copied": mapper.copied, "code": code_report}, indent=1), encoding="utf-8")
    print(f"details written to {REPORT}")


if __name__ == "__main__":
    sys.exit(main())
