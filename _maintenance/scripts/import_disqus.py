"""Read the Disqus export (XML, gzipped) and list the comments per post.

Emails are never read into the output. Deleted and spam comments are skipped (and counted).
Usage:  python _maintenance\\scripts\\import_disqus.py "<path to export .xml.gz>"
Output: _maintenance\\disqus-comments.md  and  _maintenance\\disqus.json
"""
import gzip
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from urllib.parse import urlparse

import requests

from dasblog_common import LOCAL_SITE, POSTS, REPO, comment_html, comment_plain, front_value, post_files, split_post

NS = {"d": "http://disqus.com", "dsq": "http://disqus.com/disqus-internals"}
DSQ = "{http://disqus.com/disqus-internals}id"
M = REPO / "_maintenance"


def slug_of(url):
    last = urlparse(url).path.rstrip("/").rsplit("/", 1)[-1]
    return re.sub(r"\.(html|aspx)$", "", last).lower()


def main():
    path = sys.argv[1]
    root = ET.fromstring(gzip.open(path, "rb").read())
    threads = {}
    for t in root.findall("d:thread", NS):
        threads[t.get(DSQ)] = {"link": t.findtext("d:link", namespaces=NS) or "", "title": t.findtext("d:title", namespaces=NS) or ""}

    # post slug -> (file, title, local url)
    xml = requests.get(f"{LOCAL_SITE}/sitemap.xml", timeout=30).text
    urls = {}
    for u in re.findall(r"<loc>https?://[^/]+(/[^<]+)</loc>", xml):
        m = re.match(r"^(?:/[a-z]+)?/\d{4}/\d\d/\d\d/(.+)\.html$", u.replace("&amp;", "&"))
        if m:
            urls[m.group(1).lower()] = u.replace("&amp;", "&")
    posts = {}
    for p in post_files():
        front, _ = split_post(p)
        posts[p.stem[11:].lower()] = {"file": p.name, "title": front_value(front, "title") or p.stem}

    comments, skipped = [], defaultdict(int)
    for c in root.findall("d:post", NS):
        t = threads.get(c.find("d:thread", NS).get(DSQ), {})
        if c.findtext("d:isDeleted", namespaces=NS) == "true":
            skipped["deleted"] += 1
            continue
        if c.findtext("d:isSpam", namespaces=NS) == "true":
            skipped["spam"] += 1
            continue
        parent = c.find("d:parent", NS)
        text = html.unescape(c.findtext("d:message", namespaces=NS) or "")
        author = c.findtext("d:author/d:name", namespaces=NS) or "(anonymous)"
        # reviewed by hand: a test comment and a promotional one
        if (author == "Kris van der Mast" and comment_plain(text).strip().lower() == "test") or "orienit.com" in text:
            skipped["removed by review"] += 1
            continue
        comments.append({
            "id": c.get(DSQ),
            "parent": parent.get(DSQ) if parent is not None else None,
            "author": author,
            "username": c.findtext("d:author/d:username", namespaces=NS) or "",
            "created": c.findtext("d:createdAt", namespaces=NS),
            "content": text,
            "thread_link": t.get("link", ""),
            "thread_title": t.get("title", ""),
        })

    by_post = defaultdict(list)
    unmatched = []
    for c in comments:
        slug = slug_of(c["thread_link"])
        p = posts.get(slug)
        if p:
            c["file"], c["post_title"], c["url"] = p["file"], p["title"], urls.get(slug)
            by_post[p["file"]].append(c)
        else:
            unmatched.append(c)

    L = ["# Disqus comments", "",
         f"{len(comments)} comments in the export ({dict(skipped)} skipped). {sum(len(v) for v in by_post.values())} match a post on the site, {len(unmatched)} do not.", ""]
    for f, items in sorted(by_post.items()):
        items.sort(key=lambda c: c["created"])
        c0 = items[0]
        L += [f"## [{c0['post_title']}]({LOCAL_SITE}{c0['url']})" if c0.get("url") else f"## {c0['post_title']}", ""]
        for c in items:
            when = datetime.fromisoformat(c["created"].replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M")
            reply = " _(reply)_" if c["parent"] else ""
            L += [f"**{c['author']}** - {when}{reply}", "", "\n".join("> " + ln for ln in comment_plain(c["content"]).splitlines()), ""]
    if unmatched:
        L += ["## Comments that do not match a post on the site", ""]
        for c in unmatched:
            L += [f"**{c['author']}** on <{c['thread_link']}> ({c['thread_title']})", "", "\n".join("> " + ln for ln in comment_plain(c["content"]).splitlines()), ""]
    (M / "disqus-comments.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (M / "disqus.json").write_text(json.dumps({"by_post": by_post, "unmatched": unmatched}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"comments={len(comments)} skipped={dict(skipped)} matched={sum(len(v) for v in by_post.values())} unmatched={len(unmatched)}")


if __name__ == "__main__":
    sys.exit(main())
