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
    a("| Old posts rebuilt from the original dasBlog XML | 500 of 501 posts (+1 restored that was missing: *Using jQuery ajax to load a partial view...*) |")
    a("| Links damaged by the first conversion (`/images/<something>`) | ~1,550 repaired (external links, dasBlog-internal links, parenthesised text) |")
    a("| Images | 45 files that were missing/colliding were added to `images/` (names with `[7]` -> `-7`, collisions get a hash suffix) |")
    a(f"| Code samples rebuilt as fenced blocks | {len(recon['code'])} posts (section 4) |")
    a(f"| Broken internal links/images after the fix | {len(crawl['broken_internal'])} (section 2) of {crawl['pages']} pages crawled |")
    a(f"| External links checked | {len(ext)}: ok {counts['ok']}, dead/gone {sum(counts[s] for s in DEAD)}, could not be verified (bot blocked) {counts['blocked']} |")
    a(f"| Dead external links with a Wayback Machine snapshot | {snap_n} of {len(dead)} |")
    a("")

    # ---- 2 internal
    a("## 2. Internal links that still do not work (fix by hand)")
    a("")
    a("| Post | Link | Why / suggestion |")
    a("|---|---|---|")
    notes = {
        "/learn/videos_": "Relative link copied from a Microsoft page (`/learn/...`). Original target unknown - check Wayback for `msdn2.microsoft.com/learn/videos_orcas.aspx`.",
        "speakers.html": "Relative link to a page of the MIX Essentials Belgium site that is gone.",
        "$VisualStudio2017": "The PDF was never in the dasBlog binary folder. Download it again from Microsoft or remove the link.",
        "downloads.html": "Old page of krisvandermast.com that no longer exists. Point to the presentations page or remove.",
        "About.html": "Old page of krisvandermast.com -> `/about-me.html`.",
        "jquery-1.3.2.js": "Relative script reference in the post text - harmless, remove.",
        "@Href(": "Part of a Razor code sample, not a real link.",
        "order/@featured": "Part of a Razor code sample, not a real link.",
    }
    seen = set()
    for kind, title, url in recon["flags"]:
        if (title, url) in seen or "SPAN" in url:
            continue
        seen.add((title, url))
        why = next((v for k, v in notes.items() if k in url), "Needs a manual decision.")
        post = next((p for p, (t, f) in titles.items() if t == title), None)
        a(f"| {link(post, titles) if post else title} | `{url[:80]}` | {why} |")
    for u, v in crawl["broken_internal"].items():
        src = local_path(v["sources"][0]) if v["sources"] else ""
        a(f"| {link(src, titles)} | `{local_path(u)}` ({v['status']}) | Result of the unresolved link above. |")
    a("")

    # ---- 3 external dead
    a("## 3. Dead external links")
    a("")
    a("Status meaning: **not-found** = 404/410, **dns** = the domain does not exist any more, **redirect-home** = the page now redirects to the site's front page (content gone), "
      "**server-error**/**timeout** = could not reach it (retry later). The Wayback column links to the closest archived copy, if any. "
      "Decision for you: replace the dead URL with the Wayback link (keeps the context of the old post) or leave as is.")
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
    a(f"* **Images loaded over plain `http://` ({len(mixed)} posts).** The site is served over https, so browsers block these images (mixed content). "
      "Fix: change to `https://` where the host supports it, otherwise download the image into `images/`. Posts: "
      + ", ".join(link(by_file[m] if m in by_file else '', titles) for m in mixed[:15] if m in by_file) + (" ..." if len(mixed) > 15 else ""))
    a("* **Liquid warnings in `_layouts/post.html` line 3** (`(a or b) or c`): Liquid does not support parentheses. The condition probably never evaluates as intended; harmless today, noisy in the log.")
    a("* **34 posts have tags with a pipe** (e.g. `ASP.NET|Grid controls`) - the dasBlog category hierarchy. They show up as one odd tag on the tags page. Proposal: split on `|`.")
    a("* **Social/bookmark buttons inside old posts** (technorati, dotnetkicks, del.icio.us, digg) - services that no longer exist. Proposal: remove them from the posts.")
    a("* **Old dasBlog URLs** (`/PermaLink,guid,...aspx`, `/SomeTitle.aspx`, `/2006/06/03/Title.aspx`) return 404 on this site. Any outside link to them is broken. "
      "`jekyll-redirect-from` is already enabled, so each post can get a `redirect_from:` entry (`_maintenance/scripts/add_redirects.py`, tested on 3 posts). "
      "The old blog lived on **blog.krisvandermast.com**: that host is a CNAME to GitHub, but GitHub Pages only serves the one custom domain of this repo (www.krisvandermast.com), "
      "so every request to blog.* gets a 404 before any redirect can run. Fix outside the repo: forward `blog.krisvandermast.com` to `www.krisvandermast.com` **keeping the path** "
      "(301) at your DNS provider/registrar, or with a free Cloudflare redirect rule. After that the redirects in the posts take over.")
    a("* **Unreferenced images in `images/`** - for example the 20+ `Kris van der Mast Webcamps 2012 Utrecht ..._2.jpg` files with spaces. Safe-to-delete candidates, not touched.")
    a("* **`_config.yml`**: `gems:` is the old name for `plugins:`, `exclude` contains a stray `[vendor]` entry, `gh_repo` is empty.")
    a("")

    # ---- 6 upgrades
    a("## 6. Upgrade ideas for later")
    a("")
    a("### 6.1 Ads (DeveloperMedia)")
    a("")
    a("* `cdn1.developermedia.com` / `cdn2.developermedia.com` no longer exist (NXDOMAIN on Google DNS) and `developermedia.com` itself redirects to a `/lander` parking page.")
    a("* `lqm.krisvandermast.site` (the ad `data-publisher`) does not exist either. All the ad markup is dead weight.")
    a("* To remove: the `<script>` in `_includes/footer/custom.html`, and the `<div class=\"ad\" ...>` lines in `_includes/sidebar.html`, `_layouts/archive.html`, `_layouts/post.html`, `_layouts/single.html`.")
    a("* `ads.txt` lists an AdSense publisher id - keep it only if you intend to use AdSense again.")
    a("")
    a("### 6.2 Analytics")
    a("")
    a("* Done: the Google Universal Analytics tag (`UA-11685861-1`, `ga.js`) was removed in `_config.yml` (`analytics.provider: false`). Universal Analytics stopped processing data in July 2023.")
    a("* GDPR-friendly options (no cookies, no consent banner needed):")
    a("")
    a("| Option | Hosting | Cost | Notes |")
    a("|---|---|---|---|")
    a("| **GoatCounter** | hosted or self-hosted | free for non-commercial | open source, one script tag, simplest fit for a personal blog |")
    a("| **Plausible** | EU-hosted cloud or self-hosted | about EUR 9/month | polished, privacy-first |")
    a("| **Cloudflare Web Analytics** | Cloudflare | free | needs a Cloudflare account |")
    a("| **Umami / Matomo** | self-hosted | hosting cost | more control, more maintenance |")
    a("| GA4 | Google | free | cookies + consent banner needed; contested in the EU |")
    a("")
    a("### 6.3 Comments (Disqus replacement)")
    a("")
    a("Disqus sets tracking cookies and shows ads - a GDPR headache. Alternatives that work on a static GitHub Pages site:")
    a("")
    a("| Option | How it works | Pros | Cons |")
    a("|---|---|---|---|")
    a("| **giscus** (recommended) | comments are GitHub Discussions of this repo | free, no tracking, no ads, moderation on GitHub, fits the dev audience | commenters need a GitHub account |")
    a("| utterances | comments as GitHub issues | lightweight | needs GitHub account, issues get noisy |")
    a("| Cusdis / Commento | small hosted or self-hosted widget | no GitHub account needed | hosting/cost or self-host |")
    a("| Static comments (Staticman style) | comments become files in the repo | fully owned data, fits the old dasBlog comments | needs a small server/bot, spam handling |")
    a("| No comments | - | zero privacy impact | no interaction |")
    a("")
    a("The 265 old dasBlog comments are in [`feedback-report.md`](feedback-report.md). Proposal: append them (author name, date, text; **no emails/IPs**) to the end of the relevant posts as a static *Comments from the old blog* section, independent of whichever new system you choose.")
    a("")
    a("### 6.4 Platform")
    a("")
    a("* `Gemfile.lock` is from 2024 and pins `github-pages` 202; GitHub itself builds with `github-pages` 232 / Jekyll 3.10 / Ruby 3.3 and ignores the lock. Delete or regenerate the lock to match.")
    a("* Minimal Mistakes in this repo is an old copy (Font Awesome 4, 2016-era layouts). Moving to the current theme (as `remote_theme`) would give a cleaner layout, better lightbox/galleries and accessibility, but is a bigger change.")
    a("* Optional: Dependabot for the Gemfile, a GitHub Action that runs a link checker on pull requests.")
    a("")
    a("## 7. Decisions needed from you")
    a("")
    a("1. Replace dead external links by their Wayback Machine copy where one exists? (section 3)")
    a("2. Remove the DeveloperMedia ad markup (6.1)?")
    a("3. Analytics: which replacement (6.2)?")
    a("4. Comments: giscus or something else (6.3), and append the old dasBlog comments to the posts?")
    a("5. Add `redirect_from` entries for the old dasBlog URLs?")
    a("6. Split the pipe-tags and remove technorati/dotnetkicks buttons from old posts?")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(L)} lines)")


if __name__ == "__main__":
    sys.exit(main())
