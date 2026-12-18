"""Build the dasBlog feedback (comments) report from AllComments.xml.

* Emails and IP addresses are deliberately NOT written anywhere (the site is public / GDPR).
* Probable spam (gold farming, pills, casino, SEO links ...) is detected with simple rules, kept OUT of the main list and
  listed separately at the end so you can review it.

Usage:  python _maintenance\\scripts\\build_feedback_report.py
Output: _maintenance\\feedback-report.md  and  _maintenance\\feedback.json (used by append_old_comments.py)
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from urllib.parse import urlparse

import requests

from dasblog_common import LOCAL_SITE, NS, OLD_BLOG, REPO, comment_plain, load_current_posts, load_old_entries

OUT_MD = REPO / "_maintenance" / "feedback-report.md"
OUT_JSON = REPO / "_maintenance" / "feedback.json"

SPAM_WORDS = re.compile(
    r"wow[\s-]*gold|wowgold|\bffxi\b|\bff11\b|cdkey|\bwow\d?\b|poker|casino|viagra|cialis|hydrocodone|tramadol|phentermine|xanax|valium|pharmacy|"
    r"prescription|mortgage|payday|\bloans?\b|insurance|recombinant|replica|rolex|\bporn|\bsex\b|\bslots?\b|blackjack|diet pill|weight loss|"
    r"buy cheap|order online|great resources related|power4game|enlarge|penis|escort|bingo|roulette|ringtone|texas hold", re.I)
SPAM_DOMAIN = re.compile(r"gold|poker|casino|cheap|pills|viagra|hydrocodone|loan|pharm|power4game|mortgage|insur", re.I)


def classify_spam(comments_by_post):
    """Mark probable spam. Kris' own comments are never spam."""
    seen = defaultdict(set)
    for guid, items in comments_by_post.items():
        for c in items:
            seen[re.sub(r"\W+", "", c["content"].lower())[:120]].add(guid)
    for items in comments_by_post.values():
        for c in items:
            reason = ""
            host = urlparse(c["homepage"].split()[-1]).netloc if c["homepage"].strip() else ""
            if c["author"].lower().startswith("kris van der mast") or "krisvandermast.com" in host:
                pass
            elif SPAM_WORDS.search(c["author"] + " " + c["content"]):
                reason = "spam keywords"
            elif SPAM_DOMAIN.search(host):
                reason = "spammy domain"
            elif len(seen[re.sub(r"\W+", "", c["content"].lower())[:120]]) >= 3 and len(c["content"]) > 20:
                reason = "same text on 3+ posts"
            elif re.fullmatch(r"[a-z]{3,8}", c["author"].lower()) and len(c["content"]) < 25 and not host:
                reason = "test/gibberish"
            c["spam"] = bool(reason)
            c["spam_reason"] = reason


def sitemap_by_slug():
    xml = requests.get(f"{LOCAL_SITE}/sitemap.xml", timeout=30).text
    out = {}
    for u in re.findall(r"<loc>https?://[^/]+(/[^<]+)</loc>", xml):
        m = re.match(r"^(?:/[a-z]+)?/\d{4}/\d\d/\d\d/(.+)\.html$", u.replace("&amp;", "&"))
        if m:
            out[m.group(1)] = u.replace("&amp;", "&")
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

    current, entries, urls = load_current_posts(), load_old_entries(), sitemap_by_slug()
    by_post = defaultdict(list)
    for c in comments:
        by_post[c["target_guid"]].append(c)
    classify_spam(by_post)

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

    spam = [(p, c) for p in posts + orphans for c in p["comments"] if c["spam"]]
    kept = len(comments) - len(spam)
    kept_posts = [p for p in posts if any(not c["spam"] for c in p["comments"])]

    def fmt(c, link_name=True):
        when = datetime.fromisoformat(c["created"]).strftime("%Y-%m-%d %H:%M")
        who = f"[{c['author']}]({c['homepage']})" if link_name and c["homepage"].startswith("http") else c["author"]
        return f"**{who}** - {when}", md_quote(comment_plain(c["content"]))

    L = [
        "# dasBlog feedback (comments) report", "",
        f"Source: `AllComments.xml` from the old dasBlog blog: **{len(comments)} comments** on **{len(by_post)} posts**.", "",
        f"* **{kept} genuine comments** on {len(kept_posts)} posts that still exist on the site (listed below).",
        f"* **{len(spam)} probable spam comments** (gold-farming, pills, poker, SEO links ...) are *excluded* - review them at the end of this file.",
        f"* {sum(1 for p in orphans if any(not c['spam'] for c in p['comments']))} commented posts no longer exist on the site.", "",
        "Email addresses and IP addresses are intentionally left out. Links open the locally running site (see `commands.md`).", "",
        "## Index", "", "| Post | Date | Comments |", "|---|---|---|",
    ]
    for p in kept_posts:
        n = sum(1 for c in p["comments"] if not c["spam"])
        L.append(f"| [{p['title']}]({LOCAL_SITE}{p['url']}) | {p['date']} | {n} |")
    L += ["", "## Genuine comments per post", ""]
    for p in kept_posts:
        L += [f"### [{p['title']}]({LOCAL_SITE}{p['url']})", "", f"Post date: {p['date']} - file: `_posts/{p['file']}`", ""]
        for c in p["comments"]:
            if not c["spam"]:
                head, body = fmt(c)
                L += [head, "", body, ""]
    orphan_kept = [p for p in orphans if any(not c["spam"] for c in p["comments"])]
    if orphan_kept:
        L += ["## Comments on posts that are not on the current site", ""]
        for p in orphan_kept:
            L += [f"### {p['title']}", "", f"dasBlog entry id: `{p['guid']}`", ""]
            for c in p["comments"]:
                if not c["spam"]:
                    head, body = fmt(c, link_name=False)
                    L += [head, "", body, ""]
    L += ["## Excluded as probable spam (please skim)", "",
          "If one of these is genuine, tell me and I will include it. Text is shortened.", "",
          "| Date | Author | Reason | Post | Text |", "|---|---|---|---|---|"]
    for p, c in sorted(spam, key=lambda pc: pc[1]["created"]):
        text = comment_plain(c["content"]).replace("\n", " ").replace("|", "/")[:90]
        L.append(f"| {c['created'][:10]} | {c['author'][:28].replace('|', '/')} | {c['spam_reason']} | {p['title'][:40].replace('|', '/')} | {text} |")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"posts": posts, "orphans": orphans}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"comments={len(comments)} genuine={kept} spam={len(spam)} posts-with-genuine={len(kept_posts)}")


if __name__ == "__main__":
    sys.exit(main())
