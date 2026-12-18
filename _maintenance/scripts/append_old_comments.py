"""Append the old dasBlog comments to the end of the matching posts as static text.

Reads _maintenance\\feedback.json (made by build_feedback_report.py: no emails / IPs in it).
The block is wrapped in marker comments, so re-running replaces it instead of duplicating it.
reconvert_posts.py rewrites post bodies, so run this script again after that one.

Usage:
    python _maintenance\\scripts\\append_old_comments.py --only hello-world,autonumbering   # preview on a few posts
    python _maintenance\\scripts\\append_old_comments.py --all
    python _maintenance\\scripts\\append_old_comments.py --remove                           # take every block out again
"""
import argparse
import html
import json
import re
import sys
from datetime import datetime

from dasblog_common import POSTS, REPO, comment_html

START, END = "<!-- dasblog-comments:start -->", "<!-- dasblog-comments:end -->"
BLOCK_RE = re.compile(r"\n*" + re.escape(START) + r".*?" + re.escape(END) + r"\n*", re.S)


def render(comments) -> str:
    n = len(comments)
    out = [START, "", "---", "", f"## Comments from the old blog ({n})", "",
           "{% raw %}",
           '<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>', ""]
    for c in comments:
        when = datetime.fromisoformat(c["created"]).strftime("%B %d, %Y")
        name = html.escape(c["author"])
        hp = c.get("homepage", "")
        if hp.startswith(("http://", "https://")):
            name = f'<a href="{html.escape(hp.split()[-1], quote=True)}" rel="nofollow ugc noopener">{name}</a>'
        body = comment_html(c["content"])
        out += [f"<blockquote>", f"<p><strong>{name}</strong> &middot; <time>{when}</time></p>", f"<p>{body}</p>", "</blockquote>", ""]
    out += ["{% endraw %}", END]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--only", help="comma separated substrings of post file names")
    ap.add_argument("--remove", action="store_true")
    args = ap.parse_args()
    data = json.load(open(REPO / "_maintenance" / "feedback.json", encoding="utf-8"))
    wanted = [s.strip() for s in args.only.split(",")] if args.only else None
    done = 0
    for p in data["posts"]:
        if not p["file"] or (wanted and not any(w in p["file"] for w in wanted)):
            continue
        if not (args.all or wanted or args.remove):
            continue
        path = POSTS / p["file"]
        genuine = [c for c in p["comments"] if c["public"] and not c.get("spam")]
        raw = path.read_bytes().decode("utf-8")
        crlf = "\r\n" in raw
        text = BLOCK_RE.sub("\n", raw.replace("\r\n", "\n")).rstrip("\n") + "\n"
        if not args.remove and genuine:
            text += "\n" + render(genuine) + "\n"
        path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
        done += 1
    print(f"{'removed from' if args.remove else 'updated'} {done} posts")


if __name__ == "__main__":
    sys.exit(main())
