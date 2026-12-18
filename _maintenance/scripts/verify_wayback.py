"""Verify that the Wayback snapshots found by wayback_lookup.py really serve a page (HTTP 200).

Usage:  python _maintenance\\scripts\\verify_wayback.py
Input:  _maintenance\\wayback.json, external_links.json
Output: _maintenance\\wayback_verified.json  (original url -> snapshot url, only verified ones)
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import requests
import urllib3

from dasblog_common import REPO

urllib3.disable_warnings()
M = REPO / "_maintenance"


def check(item):
    url, snap = item
    for _ in range(3):
        try:
            r = requests.get(snap, timeout=40, verify=False, allow_redirects=True, stream=True,
                             headers={"User-Agent": "Mozilla/5.0"})
            code = r.status_code
            r.close()
            if code == 200:
                return url, snap
            if code in (404, 410):
                return url, None
        except Exception:
            pass
    return url, None


def main():
    wb = json.load(open(M / "wayback.json", encoding="utf-8"))
    links = json.load(open(M / "external_links.json", encoding="utf-8"))
    todo = [(u, s) for u, s in wb.items() if s and s != "lookup-failed" and links.get(u, {}).get("status") in ("not-found", "dns")]
    print(f"verifying {len(todo)} snapshots", flush=True)
    ok = {}
    with ThreadPoolExecutor(4) as ex:
        for u, s in ex.map(check, todo):
            if s:
                ok[u] = s
    (M / "wayback_verified.json").write_text(json.dumps(ok, indent=1), encoding="utf-8")
    print(f"verified {len(ok)} of {len(todo)}")


if __name__ == "__main__":
    sys.exit(main())
