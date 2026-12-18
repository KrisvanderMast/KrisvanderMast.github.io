"""Audit images embedded from http:// URLs in the posts (blocked as mixed content on the https site).

For each image: does the https variant work? does the http one still exist? Otherwise: is there a Wayback copy?
Output: _maintenance\\http_images.json   (list of {post, alt, url, https_ok, http_ok, wayback})
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import requests
import urllib3

from dasblog_common import POSTS, REPO

urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0"}
IMG_RE = re.compile(r"!\[([^\]]*)\]\((http://[^)\s]+)(?:\s+\"[^\"]*\")?\)")


def ok_image(url):
    try:
        r = requests.get(url, timeout=20, verify=False, headers=H, stream=True, allow_redirects=True)
        good = r.status_code == 200 and "image" in r.headers.get("content-type", "").lower()
        r.close()
        return good
    except Exception:
        return False


def wayback(url):
    try:
        r = requests.get("https://archive.org/wayback/available", params={"url": url}, timeout=30, verify=False)
        snap = r.json().get("archived_snapshots", {}).get("closest")
        if snap and snap.get("available") and str(snap.get("status")) == "200":
            # id_ returns the original bytes without the Wayback toolbar
            ts = snap["timestamp"]
            return f"https://web.archive.org/web/{ts}im_/{url}"
    except Exception:
        pass
    return None


def work(item):
    item["https_ok"] = ok_image("https://" + item["url"][len("http://"):])
    item["http_ok"] = item["https_ok"] or ok_image(item["url"])
    item["wayback"] = None if item["http_ok"] else wayback(item["url"])
    return item


def main():
    items = []
    for p in sorted(POSTS.glob("*.md")):
        for m in IMG_RE.finditer(p.read_text(encoding="utf-8")):
            items.append({"post": p.name, "alt": m.group(1), "url": m.group(2)})
    print(f"{len(items)} http images", flush=True)
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(work, items))
    (REPO / "_maintenance" / "http_images.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("https ok:", sum(r["https_ok"] for r in res), "http only:", sum(r["http_ok"] and not r["https_ok"] for r in res),
          "dead with wayback:", sum(1 for r in res if not r["http_ok"] and r["wayback"]), "dead no copy:", sum(1 for r in res if not r["http_ok"] and not r["wayback"]))


if __name__ == "__main__":
    sys.exit(main())
