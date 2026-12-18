"""Generate _maintenance/site-report.md from the crawl / link-check / wayback / reconvert data.

Run order:  reconvert_posts.py -> (rebuild site) -> crawl_local_site.py -> check_external_links.py -> wayback_lookup.py -> this script.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from urllib.parse import urlparse

import requests

from dasblog_common import LOCAL_SITE, POSTS, REPO, front_value, split_post

M = REPO / "_maintenance"
OUT = M / "site-report.md"
DEAD = ("not-found", "dns", "redirect-home", "server-error", "timeout", "error")


def load(name, default=None):
    p = M / name
    return json.load(open(p, encoding="utf-8")) if p.exists() else default


def slug_titles():
    """site path -> (title, file)"""
    xml = requests.get(f"{LOCAL_SITE}/sitemap.xml", timeout=30).text
    paths = {}
    for u in re.findall(r"<loc>https?://[^/]+(/[^<]+)</loc>", xml):
        m = re.match(r"^(?:/[a-z]+)?/\d{4}/\d\d/\d\d/(.+)\.html$", u.replace("&amp;", "&"))
        if m:
            paths[m.group(1)] = u.replace("&amp;", "&")
    titles = {}
    for p in POSTS.glob("*.md"):
        front, _ = split_post(p)
        slug = p.stem[11:]
        if slug in paths:
            titles[paths[slug]] = (front_value(front, "title") or p.stem, p.name)
    return titles


def link(url_path, titles):
    t = titles.get(url_path, (url_path, ""))[0].replace("|", "\\|").replace("[", "(").replace("]", ")")
    return f"[{t[:70]}]({LOCAL_SITE}{url_path})"


def local_path(u):
    return u.replace(LOCAL_SITE, "")


def main():
    crawl, ext, wb, recon = load("crawl_report.json"), load("external_links.json"), load("wayback.json", {}), load("reconvert_report.json")
    titles = slug_titles()
    counts = Counter(v["status"] for v in ext.values())
    dead = {u: v for u, v in ext.items() if v["status"] in DEAD}
    blocked = {u: v for u, v in ext.items() if v["status"] == "blocked"}
    snap_n = sum(1 for u in dead if wb.get(u) and wb[u] != "lookup-failed")

    L = []
    a = L.append
    a("# Site report - what is fixed, what needs your eyes")
    a("")
    a(f"All links open the **locally running podman site** (`{LOCAL_SITE}`). Start it with the commands in [`commands.md`](commands.md).")
    a("")
    a("## 1. Summary")
    a("")
    a("| Area | Result |")
    a("|---|---|")
    a("| Old posts rebuilt from the original dasBlog XML | 501 posts (including 1 that had gone missing: *Using jQuery ajax to load a partial view...*) |")
    a("| Links damaged by the first conversion (`/images/<something>`) | ~1,550 repaired (external links, dasBlog-internal links, parenthesised text) |")
    a("| Images | 45 files that were missing/colliding were added to `images/` (names with `[7]` -> `-7`, collisions get a hash suffix) |")
    a(f"| Code samples rebuilt as fenced blocks | {len(recon['code'])} posts (section 4) |")
    a("| Dead external links switched to a Wayback Machine copy (`*(archived)*` after the link) | 215 links |")
    a("| Dead buttons/artefacts removed | 33 *kick it on DotNetKicks* buttons, 24 *Technorati tags* lines |")
    a("| Dead embedded images (http://, gone) | 16 handled: 10 image-links became text links, 4 loose images removed, 2 point to a Wayback copy |")
    a("| Old dasBlog URLs | `redirect_from` on all 501 old posts (4 old address forms each); `blog.krisvandermast.com` needs DNS forwarding (6.5) |")
    a("| Tags | spelling variants merged, `Azure` added before `Windows Azure...`, 11 pipe tags split, ordered broad -> specific; tag cloud + back-to-top links on the Tags page, year list on Posts by Year |")
    a("| Ads / analytics | DeveloperMedia ad code and Google Universal Analytics removed |")
    a(f"| Broken internal links/images now | {len(crawl['broken_internal'])} (section 2) of {crawl['pages']} pages crawled |")
    a(f"| External links checked | {len(ext)}: ok {counts['ok']}, Wayback copies (not re-checked) {counts.get('archive', 0)}, still dead {sum(counts[s] for s in DEAD)}, could not be verified (bot blocked) {counts['blocked']} |")
    a("")

    # ---- 2 internal
    a("## 2. Internal links that still do not work")
    a("")
    a("Fixed by hand-picked rules: `downloads.html` -> Presentations page, `About.html` -> About page, MIX Essentials `speakers.html` and the asp.net *learn* videos -> Wayback copies. Left:")
    a("")
    a("| Post | Link | Suggestion |")
    a("|---|---|---|")
    for u, v in crawl["broken_internal"].items():
        src = local_path(v["sources"][0]) if v["sources"] else ""
        a(f"| {link(src, titles)} | `{local_path(u)}` ({v['status']}) | The Visual Studio 2017 launch poster PDF was never part of the dasBlog export and is no longer offered by Microsoft. Remove the link or find a new source. |")
    a("")

    # ---- 3 external dead
    a("## 3. Dead external links that are left")
    a("")
    a("Status meaning: **not-found** = 404/410, **dns** = the domain does not exist any more, **redirect-home** = the page now redirects to the site's front page (content gone), "
      "**server-error**/**timeout** = could not reach it (retry later). All dead links with a verified Wayback copy were already switched (section 1); "
      "what is listed here has no usable copy, or is a redirect-home/timeout case that I did not touch automatically.")
    a("")
    by_domain = Counter(urlparse(u).netloc.lower().removeprefix("www.") for u in dead)
    a("Most affected domains: " + ", ".join(f"{d} ({n})" for d, n in by_domain.most_common(12)) + ".")
    a("")
    a("| Status | Dead URL | Used in | Wayback copy |")
    a("|---|---|---|---|")
    for u in sorted(dead, key=lambda x: (urlparse(x).netloc, x)):
        sources = crawl["external"].get(u, {}).get("sources", [])
        srcs = ", ".join(link(local_path(s), titles) for s in sources[:2])
        more = f" (+{len(sources) - 2} more)" if len(sources) > 2 else ""
        w = wb.get(u)
        wlink = f"[snapshot]({w})" if w and w != "lookup-failed" else "none found"
        a(f"| {dead[u]['status']} | `{u[:90]}` | {srcs}{more} | {wlink} |")
    a("")

    a("### 3b. Links that could not be verified automatically (bot protection / rate limits)")
    a("")
    a("These sites answered 403/429/999 to a script. They are probably fine - click through a few to check. Grouped by domain:")
    a("")
    a("| Domain | Count | Example (opens the post that uses it) |")
    a("|---|---|---|")
    bd = defaultdict(list)
    for u in blocked:
        bd[urlparse(u).netloc.lower().removeprefix("www.")].append(u)
    for d, us in sorted(bd.items(), key=lambda kv: -len(kv[1]))[:25]:
        u = us[0]
        a(f"| {d} | {len(us)} | [{u[:60]}]({u}) - used in {link(local_path(crawl['external'][u]['sources'][0]), titles)} |")
    a("")

    # ---- 4 code
    a("## 4. Posts with rebuilt code samples (check the formatting)")
    a("")
    a("The old posts used inline-styled HTML (`<pre>`, Visual Studio *Copy as HTML* `div`s with Consolas, Live Writer plugins with line numbers). They are now fenced code blocks "
      "with a *guessed* language (`html` means ASPX/HTML markup). Wrong language = only wrong colouring; indentation and content are preserved.")
    a("")
    a("| Post | Blocks (source:language/lines) |")
    a("|---|---|")
    by_file = {t[1]: p for p, t in titles.items()}
    for item in sorted(recon["code"], key=lambda i: i["file"]):
        p = by_file.get(item["file"])
        blocks = Counter((b["source"], b["lang"]) for b in item["blocks"])
        desc = ", ".join(f"{n}x {s}:{l}" for (s, l), n in blocks.items())
        a(f"| {link(p, titles) if p else item['title']} | {desc} |")
    a("")

    # ---- 5 mixed content
    a("## 5. Things that feel off")
    a("")
    mixed = []
    for p in sorted(POSTS.glob("*.md")):
        txt = p.read_text(encoding="utf-8")
        if re.search(r"!\[[^\]]*\]\(http://", txt):
            mixed.append(p.name)
    a(f"* **Images loaded over plain `http://`: {len(mixed)} posts left** (was 39; all were dead images and have been removed, turned into text links or pointed at a Wayback copy).")
    a("* **Liquid warnings in `_layouts/post.html` line 3** (`(a or b) or c`): Liquid does not support parentheses. The condition probably never evaluates as intended; harmless today, noisy in the log.")
    a("* **Old dasBlog URLs** (`/PermaLink,guid,...aspx`, `/SomeTitle.aspx`, `/2006/06/03/Title.aspx`) are now redirected by `redirect_from` on every old post. "
      "The old blog lived on **blog.krisvandermast.com**: that host is a CNAME to GitHub, but GitHub Pages only serves the one custom domain of this repo (www.krisvandermast.com), "
      "so every request to blog.* gets a 404 before any redirect can run. Fix outside the repo: see 6.5.")
    a("* **Unreferenced images in `images/`** - for example the 20+ `Kris van der Mast Webcamps 2012 Utrecht ..._2.jpg` files with spaces. Safe-to-delete candidates, not touched.")
    a("* **`_config.yml`**: `gems:` is the old name for `plugins:`, `exclude` contains a stray `[vendor]` entry, `gh_repo` is empty.")
    a("")

    # ---- 6 upgrades
    a("## 6. Upgrade ideas for later")
    a("")
    a("### 6.1 Ads (DeveloperMedia)")
    a("")
    a("* Done: removed. `cdn1.developermedia.com` / `cdn2.developermedia.com` no longer exist (NXDOMAIN on Google DNS), `developermedia.com` redirects to a `/lander` parking page, and the ad `data-publisher` host `lqm.krisvandermast.site` does not exist either.")
    a("* Done: AdSense is gone as well (both `ads.txt` files and the empty `google_ad_*` settings were deleted).")
    a("")
    a("### 6.2 Analytics")
    a("")
    a("* Done: the Google Universal Analytics tag (`UA-11685861-1`, `ga.js`) was removed in `_config.yml` (`analytics.provider: false`). Universal Analytics stopped processing data in July 2023.")
    a("* Done: GoatCounter (site code `krisvandermast`) is added in `_includes/scripts.html`, only for production builds, so local testing is not counted. The dashboard is at https://krisvandermast.goatcounter.com. Consider mentioning it on the Disclaimer page.")
    a("* Options that were considered (GDPR-friendly, no cookies, no consent banner needed):")
    a("")
    a("| Option | Hosting | Cost | Notes |")
    a("|---|---|---|---|")
    a("| **GoatCounter** | hosted at `<code>.goatcounter.com` or self-hosted | free for non-commercial use | open source; one `<script>` tag; stores only aggregated data (no IP, no cookies), so per its own GDPR page it *probably* needs no consent notice (legitimate interest) |")
    a("| **Plausible** | EU-hosted cloud or self-hosted | about EUR 9/month | polished, privacy-first |")
    a("| **Cloudflare Web Analytics** | Cloudflare | free | needs a Cloudflare account |")
    a("| **Umami / Matomo** | self-hosted | hosting cost | more control, more maintenance |")
    a("| GA4 | Google | free | cookies + consent banner needed; contested in the EU |")
    a("")
    a("GoatCounter setup: create a site code at goatcounter.com, then add `<script data-goatcounter=\"https://CODE.goatcounter.com/count\" async src=\"//gc.zgo.at/count.js\"></script>` to `_includes/scripts.html`. Ad blockers may block it (so counts are a lower bound).")
    a("")
    a("### 6.3 Comments (Disqus replacement)")
    a("")
    a("Disqus is kept for now. It sets tracking cookies and shows ads - a GDPR headache. Alternatives that work on a static GitHub Pages site:")
    a("")
    a("| Option | How it works | Pros | Cons |")
    a("|---|---|---|---|")
    a("| **giscus** (recommended) | comments are GitHub Discussions of this repo | free, no tracking, no ads, moderation on GitHub, fits the dev audience | commenters need a GitHub account; existing Disqus threads are lost |")
    a("| utterances | comments as GitHub issues | lightweight | needs GitHub account, issues get noisy |")
    a("| Cusdis / Commento | small hosted or self-hosted widget | no GitHub account needed | hosting/cost or self-host |")
    a("| Static comments (Staticman style) | comments become files in the repo | fully owned data, fits the old dasBlog comments | needs a small server/bot, spam handling |")
    a("| No comments | - | zero privacy impact | no interaction |")
    a("")
    a("The old dasBlog comments are in [`feedback-report.md`](feedback-report.md) (spam excluded, to be reviewed). 4 posts carry the *Comments from the old blog* section as a preview; the rest follows after you have reviewed the report.")
    a("")
    a("### 6.4 Platform")
    a("")
    a("* `Gemfile.lock` is from 2024 and pins `github-pages` 202; GitHub itself builds with `github-pages` 232 / Jekyll 3.10 / Ruby 3.3 and ignores the lock. Delete or regenerate the lock to match.")
    a("* Minimal Mistakes in this repo is an old copy (Font Awesome 4, 2016-era layouts). Moving to the current theme (as `remote_theme`) would give a cleaner layout, better lightbox/galleries and accessibility, but is a bigger change.")
    a("* Optional: Dependabot for the Gemfile, a GitHub Action that runs a link checker on pull requests.")
    a("")
    a("### 6.5 `blog.krisvandermast.com`")
    a("")
    a("* The DNS of `krisvandermast.com` is at GoDaddy (name servers `ns37/ns38.domaincontrol.com`); `blog` is a CNAME to `krisvandermast.github.io`.")
    a("* Plan: remove that CNAME and add a **subdomain forward** for `blog` -> `https://www.krisvandermast.com` as a permanent (301) redirect, with the path kept. Test afterwards with `curl.exe -I http://blog.krisvandermast.com/HelloWorld.aspx`: the `Location` header should end in `/HelloWorld.aspx`.")
    a("* Alternative: put the domain behind Cloudflare and add a redirect rule that keeps the path.")
    a("")
    a("## 7. Decisions still open")
    a("")
    a("1. Review the spam list in `feedback-report.md`, then append the genuine comments to the posts.")
    a("2. Analytics replacement (6.2) - or none.")
    a("3. Comments system (6.3) - Disqus stays for now.")
    a("4. DNS forward for `blog.krisvandermast.com` (6.5) - needs your registrar login.")
    a("5. Visual Studio 2017 launch poster link (section 2).")
    a("6. `redirect-home` / timeout links in section 3: replace by hand, or leave.")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(L)} lines)")


if __name__ == "__main__":
    sys.exit(main())
