"""Look up Wayback Machine snapshots for external links that are dead.

Usage:  python _maintenance\\scripts\\wayback_lookup.py
Input:  _maintenance\\external_links.json
Output: _maintenance\\wayback.json   (url -> closest snapshot url or null)
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests
import urllib3

from dasblog_common import REPO

# This machine sits behind a TLS-inspecting proxy; Python does not trust its CA. Only public lookups are done here.
urllib3.disable_warnings()
SRC = REPO / "_maintenance" / "external_links.json"
OUT = REPO / "_maintenance" / "wayback.json"
DEAD = {"not-found", "dns", "redirect-home", "server-error", "timeout", "error"}


def lookup(url):
    for attempt in range(3):
        try:
            r = requests.get("https://archive.org/wayback/available", params={"url": url}, timeout=30, verify=False)
            if r.status_code == 200:
                snap = r.json().get("archived_snapshots", {}).get("closest")
                if snap and snap.get("available"):
                    return url, snap["url"].replace("http://", "https://", 1), str(snap.get("status"))
                return url, None, None
        except Exception:
            pass
        time.sleep(2 * (attempt + 1))
    return url, "lookup-failed", None


def main():
    links = json.load(open(SRC, encoding="utf-8"))
    dead = sorted(u for u, v in links.items() if v["status"] in DEAD)
    out = json.load(open(OUT, encoding="utf-8")) if OUT.exists() else {}
    stat_file = OUT.with_name("wayback_status.json")
    statuses = json.load(open(stat_file, encoding="utf-8")) if stat_file.exists() else {}
    # resume: only (re)try what has no answer yet; the archived HTTP status is needed to skip snapshots of error pages
    todo = [u for u in dead if out.get(u, "lookup-failed") == "lookup-failed" or (out.get(u) and u not in statuses)]
    print(f"looking up {len(todo)} of {len(dead)} dead urls", flush=True)
    with ThreadPoolExecutor(3) as ex:
        for i, (u, snap, st) in enumerate(ex.map(lookup, todo), 1):
            out[u] = snap
            statuses[u] = st
            if i % 50 == 0:
                print(f"  {i}", flush=True)
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    stat_file.write_text(json.dumps(statuses, indent=1), encoding="utf-8")
    print("with snapshot:", sum(1 for v in out.values() if v and v != "lookup-failed"), "none:", sum(1 for v in out.values() if v is None), "failed:", sum(1 for v in out.values() if v == "lookup-failed"))


if __name__ == "__main__":
    sys.exit(main())
