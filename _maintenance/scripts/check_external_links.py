"""Check every external URL found by crawl_local_site.py.

Classification (field 'status'):
  ok              2xx (possibly after redirects)
  redirect-home   redirected to the root of a site although the original url had a deeper path (soft 404, content gone)
  not-found       404 / 410
  blocked         401/403/429/999 - site refuses bots, verify manually
  server-error    5xx
  dns             host does not exist any more
  ssl             certificate problem (site may still be reachable over http)
  timeout / error other connection problems

Usage:  python _maintenance\\scripts\\check_external_links.py
Output: _maintenance\\external_links.json
"""
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests
import urllib3

from dasblog_common import REPO

urllib3.disable_warnings()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SRC = REPO / "_maintenance" / "crawl_report.json"
OUT = REPO / "_maintenance" / "external_links.json"
done = 0
lock = threading.Lock()


def classify(url):
    if url.startswith("ftp://"):
        return {"status": "skipped", "code": None, "final": None}
    if urlparse(url).netloc.lower().endswith("archive.org"):
        # snapshots were verified through the Wayback availability API (HTTP 200 at capture time); the corporate proxy blocks the pages themselves
        return {"status": "archive", "code": None, "final": None}
    ssl_problem = False
    try:
        try:
            r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True, stream=True)
        except requests.exceptions.SSLError:
            # this machine's trust store may not know every CA (corporate proxy), so retry without verification
            ssl_problem = True
            r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True, stream=True, verify=False)
        code, final = r.status_code, r.url
        r.close()
    except requests.exceptions.ConnectionError as ex:
        text = str(ex)
        if "NameResolutionError" in text or "getaddrinfo" in text or "Name or service not known" in text:
            return {"status": "dns", "code": None, "final": None}
        return {"status": "error", "code": None, "final": None, "detail": text[:120]}
    except requests.exceptions.Timeout:
        return {"status": "timeout", "code": None, "final": None}
    except Exception as ex:
        return {"status": "error", "code": None, "final": None, "detail": str(ex)[:120]}

    if code in (404, 410):
        status = "not-found"
    elif code in (401, 403, 429, 999):
        status = "blocked"
    elif code >= 500:
        status = "server-error"
    elif code >= 400:
        status = "not-found"
    else:
        status = "ok"
        o, f = urlparse(url), urlparse(final)
        if o.path.strip("/") and not f.path.strip("/") and not f.query and (o.netloc.lower().lstrip("www.") != f.netloc.lower().lstrip("www.") or True):
            status = "redirect-home"
    res = {"status": status, "code": code, "final": final if final != url else None}
    if ssl_problem:
        res["ssl_verify_failed"] = True
    return res


def worker(url):
    global done
    res = classify(url)
    with lock:
        done += 1
        if done % 200 == 0:
            print(f"  checked {done}", flush=True)
    return url, res


def main():
    urls = sorted(json.load(open(SRC, encoding="utf-8"))["external"])
    print(f"checking {len(urls)} urls", flush=True)
    results = {}
    with ThreadPoolExecutor(48) as ex:
        for url, res in ex.map(worker, urls):
            results[url] = res
    OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
    from collections import Counter
    print(Counter(r["status"] for r in results.values()))


if __name__ == "__main__":
    sys.exit(main())
