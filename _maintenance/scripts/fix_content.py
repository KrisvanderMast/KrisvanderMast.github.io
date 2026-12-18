"""Clean up old post content (run AFTER reconvert_posts.py / append_old_comments.py; idempotent).

1. Remove dead bookmark/social artefacts: 'kick it on DotNetKicks' buttons and 'Technorati tags:' lines.
2. Dead embedded images (http://, gone): image-only links become text links, loose images are removed, images with a Wayback
   copy point to that copy.
3. Manual link decisions (MANUAL_LINKS): old own-site pages, MIX Essentials, asp.net learn videos ...
4. Dead external links (404 / domain gone) that have a verified 200 Wayback snapshot: link is switched to the snapshot and
   ' *(archived)*' is appended.
Code blocks and the 'comments from the old blog' section are never touched.

Usage:  python _maintenance\\scripts\\fix_content.py [--dry-run]
"""
import argparse
import json
import re
import sys
from collections import Counter

from dasblog_common import POSTS, REPO

M = REPO / "_maintenance"
WB = "https://web.archive.org/web/"
MANUAL_LINKS = {
    "http://www.krisvandermast.com/downloads.html": "/talks-presentations.html",
    "http://www.krisvandermast.com/About.html": "/about-me.html",
    "/learn/videos_orcas.aspx": WB + "20080301133549/http://www.asp.net:80/learn/",
    "/learn/videos_linq.aspx": WB + "20080301133549/http://www.asp.net:80/learn/",
    "speakers.html#steveballmer": WB + "20080324232505/http://www.microsoft.com:80/belux/mix08/speakers.html#steveballmer",
    "$VisualStudio2017_ProductLaunchPoster.pdf": "/images/VisualStudio2017_ProductLaunchPoster.pdf",
}
KICK_RE = re.compile(r"^[ \t]*\[!\[kick it on DotNetKicks\.com\]\([^\n]*\n(?:[ \t]*\n)?", re.M | re.I)
TECHNORATI_RE = re.compile(r"^[ \t]*Technorati tags:[^\n]*technorati\.com[^\n]*\n(?:[ \t]*\n)?", re.M | re.I)
COMMENTS_RE = re.compile(r"<!-- (?:dasblog|disqus)-comments:start -->.*?<!-- (?:dasblog|disqus)-comments:end -->", re.S)
LINK_RE = re.compile(r"\]\(([^)\s]+)((?:\s+\"[^\"]*\")?)\)")


def split_code(text):
    """Yield (is_protected, chunk): fenced code blocks and the old-comments section are protected."""
    out, buf, fence, prot = [], [], None, False
    for line in text.splitlines(keepends=True):
        s = line.lstrip()
        if fence is None and s.startswith("```"):
            if buf:
                out.append((False, "".join(buf)))
                buf = []
            fence = re.match(r"`+", s).group(0)
            buf.append(line)
        elif fence is not None:
            buf.append(line)
            if s.startswith(fence) and s.strip(" \r\n") == fence:
                out.append((True, "".join(buf)))
                buf, fence = [], None
        else:
            buf.append(line)
    if buf:
        out.append((fence is not None, "".join(buf)))
    # protect the comments section too
    final = []
    for prot, chunk in out:
        if prot:
            final.append((True, chunk))
            continue
        pos = 0
        for m in COMMENTS_RE.finditer(chunk):
            final.append((False, chunk[pos:m.start()]))
            final.append((True, m.group(0)))
            pos = m.end()
        final.append((False, chunk[pos:]))
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    http_images = json.load(open(M / "http_images.json", encoding="utf-8")) if (M / "http_images.json").exists() else []
    dead_img = {i["url"]: i["wayback"] for i in http_images if not i["http_ok"]}
    ext = json.load(open(M / "external_links.json", encoding="utf-8"))
    wb = json.load(open(M / "wayback.json", encoding="utf-8"))
    st = json.load(open(M / "wayback_status.json", encoding="utf-8")) if (M / "wayback_status.json").exists() else {}
    archived = {u: wb[u] for u in wb if ext.get(u, {}).get("status") in ("not-found", "dns") and wb[u] and wb[u] != "lookup-failed" and st.get(u) == "200"}

    stats = Counter()
    for p in sorted(POSTS.glob("*.md")):
        raw = p.read_bytes().decode("utf-8")
        crlf = "\r\n" in raw
        text = raw.replace("\r\n", "\n")
        head_end = text.find("\n---\n", 4) + 5
        head, body = text[:head_end], text[head_end:]

        parts = []
        for protected, chunk in split_code(body):
            if protected:
                parts.append(chunk)
                continue
            # dasBlog link macro: $blank(url,text)
            def blank_macro(m):
                url, label = m.group(1).strip(), m.group(2).strip()
                stats["$blank() macros -> links"] += 1
                return f"[{label}]({url if re.match(r'https?://', url) else 'http://' + url})"

            chunk = re.sub(r"\$blank\(([^,)]+),([^)]+)\)", blank_macro, chunk)

            n = len(KICK_RE.findall(chunk))
            chunk = KICK_RE.sub("", chunk)
            stats["dotnetkicks buttons removed"] += n
            n = len(TECHNORATI_RE.findall(chunk))
            chunk = TECHNORATI_RE.sub("", chunk)
            stats["technorati lines removed"] += n

            # dead images
            for url, snap in dead_img.items():
                if url not in chunk:
                    continue
                if snap:
                    prefix = snap[: snap.index(url)] if url in snap else ""
                    while prefix and prefix + snap in chunk:  # repair double wrapping from earlier runs
                        chunk = chunk.replace(prefix + snap, snap)
                    if "(" + url in chunk:
                        chunk = chunk.replace("(" + url, "(" + snap)
                        stats["images -> wayback copy"] += 1
                    continue
                u = re.escape(url)
                chunk, n1 = re.subn(r"\[!\[([^\]]*)\]\(" + u + r"(?:\s+\"[^\"]*\")?\)\]\(", lambda m: "[" + (m.group(1) or "link") + "](", chunk)
                chunk, n2 = re.subn(r"!\[[^\]]*\]\(" + u + r"(?:\s+\"[^\"]*\")?\) ?", "", chunk)
                stats["dead image-links -> text links"] += n1
                stats["dead loose images removed"] += n2

            def swap(m):
                url, title = m.group(1), m.group(2)
                if url in MANUAL_LINKS:
                    stats["manual link fixes"] += 1
                    return f"]({MANUAL_LINKS[url]}{title})"
                if url in archived:
                    stats["links -> wayback"] += 1
                    return f"]({archived[url]}{title}) *(archived)*"
                return m.group(0)

            chunk = LINK_RE.sub(swap, chunk)
            parts.append(chunk)
        new_text = head + "".join(parts)
        if new_text != text:
            stats["posts changed"] += 1
            if not args.dry_run:
                p.write_bytes((new_text.replace("\n", "\r\n") if crlf else new_text).encode("utf-8"))
    for k, v in stats.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    sys.exit(main())
