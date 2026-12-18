"""Build the dasBlog feedback (comments) report from AllComments.xml.

Emails and IP addresses are deliberately NOT written to the report (the site is public / GDPR).
Usage:  python _maintenance\\scripts\\build_feedback_report.py
Output: _maintenance\\feedback-report.md  and  _maintenance\\feedback.json
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime

import requests

from dasblog_common import LOCAL_SITE, NS, OLD_BLOG, REPO, load_current_posts, load_old_entries

OUT_MD = REPO / "_maintenance" / "feedback-report.md"
OUT_JSON = REPO / "_maintenance" / "feedback.json"


def sitemap_by_slug():
    xml = requests.get(f"{LOCAL_SITE}/sitemap.xml", timeout=30).text
    out = {}
    for u in re.findall(r"<loc>https?://[^/]+(/[^<]+)</loc>", xml):
        m = re.match(r"^(?:/[a-z]+)?/\d{4}/\d\d/\d\d/(.+)\.html$", u)
        if m:
            out[m.group(1)] = u
    return out


def md_quote(text: str) -> str:
    return "\n".join("> " + ln if ln.strip() else ">" for ln in text.strip().splitlines())


def main():
    root = ET.parse(OLD_BLOG / "AllComments.xml").getroot()
    comments = []
    for c in root.findall("d:Comment", NS):
        t = lambda tag: (c.findtext(f"d:{tag}", namespaces=NS) or "").strip()
        comments.append({
            "author": t("Author") or "(anonymous)",
            "homepage": t("AuthorHomepage"),
            "created": t("Created"),
            "target_guid": t("TargetEntryId").lower(),
            "target_title": t("TargetTitle"),
            "public": t("IsPublic").lower() == "true",
            "content": (c.findtext("d:Content", namespaces=NS) or "").strip(),
        })

    current = load_current_posts()
    entries = load_old_entries()
    urls = sitemap_by_slug()
    by_post = defaultdict(list)
    for c in comments:
        by_post[c["target_guid"]].append(c)

    posts, orphans = [], []
    for guid, items in by_post.items():
        items.sort(key=lambda c: c["created"])
        path = current.get(guid)
        url = urls.get(path.stem[11:]) if path else None
        entry = entries.get(guid)
        rec = {"guid": guid, "title": entry["title"] if entry else items[0]["target_title"],
               "date": str(entry["created"].date()) if entry else "", "file": path.name if path else None,
               "url": url, "comments": items}
        (posts if url else orphans).append(rec)
    posts.sort(key=lambda p: p["date"])
    orphans.sort(key=lambda p: p["title"])

    pub = sum(1 for c in comments if c["public"])
    lines = [
        "# dasBlog feedback (comments) report", "",
        f"Source: `AllComments.xml` from the old dasBlog blog. **{len(comments)} comments** on **{len(by_post)} posts** "
        f"({pub} marked public, {len(comments) - pub} not public/moderated).", "",
        "Email addresses and IP addresses are intentionally left out.", "",
        f"* {len(posts)} posts with comments still exist on the current site (links below open the local podman site).",
        f"* {len(orphans)} commented posts no longer exist on the current site (see the end of this file).", "",
        "Links open the locally running site: start it first with the podman command from `_maintenance/commands.md`.", "",
        "## Index", "",
        "| Post | Date | Comments |", "|---|---|---|",
    ]
    for p in posts:
        lines.append(f"| [{p['title']}]({LOCAL_SITE}{p['url']}) | {p['date']} | {len(p['comments'])} |")
    lines += ["", "## Comments per post", ""]
    for p in posts:
        lines += [f"### [{p['title']}]({LOCAL_SITE}{p['url']})", "", f"Post date: {p['date']} - file: `_posts/{p['file']}`", ""]
        for c in p["comments"]:
            when = datetime.fromisoformat(c["created"]).strftime("%Y-%m-%d %H:%M")
            who = f"[{c['author']}]({c['homepage']})" if c["homepage"].startswith("http") else c["author"]
            flag = "" if c["public"] else " _(not public)_"
            lines += [f"**{who}** - {when}{flag}", "", md_quote(c["content"]), ""]
    if orphans:
        lines += ["## Comments on posts that are not on the current site", ""]
        for p in orphans:
            lines += [f"### {p['title']}", "", f"dasBlog entry id: `{p['guid']}`", ""]
            for c in p["comments"]:
                when = datetime.fromisoformat(c["created"]).strftime("%Y-%m-%d %H:%M")
                flag = "" if c["public"] else " _(not public)_"
                lines += [f"**{c['author']}** - {when}{flag}", "", md_quote(c["content"]), ""]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"posts": posts, "orphans": orphans}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"comments={len(comments)} posts={len(by_post)} on-current-site={len(posts)} orphan={len(orphans)} public={pub}")


if __name__ == "__main__":
    sys.exit(main())
