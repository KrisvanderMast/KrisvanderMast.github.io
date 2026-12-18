# Commands cheat sheet (for future reference)

Everything used to restore the site, grouped by tool. Paths assume the repo root
(`C:\git\KrisvanderMast.github.io` or the worktree used for this session). Run everything in PowerShell.

## Git

```powershell
# Show where a setting comes from (global vs this repo)
git config --show-origin --get-all user.email
git config --show-origin --get-all user.name

# Identity for THIS repository only (writes to .git/config, overrides ~/.gitconfig)
git config --local user.email "kris.vandermast@gmail.com"
git config --local user.name  "Kris van der Mast"

git status -sb                         # short status + branch
git --no-pager log --oneline -10       # last commits, no pager
git --no-pager diff --stat             # what changed, summarised
git --no-pager diff -U0 -- _posts/<file>.md   # diff of one file without context lines
git fetch origin                       # update remote info without merging
git ls-files --others --exclude-standard images   # new (untracked) files in images/
```

> Worktrees share one `.git/config`, so the local identity above applies to every worktree of this repo.

## Podman (run the Jekyll site locally)

Why Ruby 3.3: the live GitHub Pages build uses `github-pages` 232 / Jekyll 3.10 / Ruby 3.3
(<https://pages.github.com/versions.json>). The repo's `Gemfile.lock` is old (`github-pages` 202) and is ignored by GitHub, so the
container uses a copy of the Gemfile and resolves current gems without touching the repo's lock file.

```powershell
podman machine start                              # start the Linux VM podman uses on Windows
podman pull docker.io/library/ruby:3.3            # base image
podman volume create jekyll-gems33                # cache for installed gems (makes restarts fast)

$repo = (Get-Location).Path
podman run -d --name jekyll-site -p 4000:4000 `
  -v "${repo}:/srv/jekyll" -v jekyll-gems33:/usr/local/bundle -w /srv/jekyll `
  -e BUNDLE_GEMFILE=/tmp/gems/Gemfile -e JEKYLL_ENV=local `
  docker.io/library/ruby:3.3 `
  bash -c "mkdir -p /tmp/gems && cp Gemfile /tmp/gems/Gemfile && echo 'url: http://127.0.0.1:4000' > /tmp/local.yml && bundle install && bundle exec jekyll serve --config _config.yml,/tmp/local.yml --host 0.0.0.0 --port 4000 --force_polling"
```

Why those flags:

* `BUNDLE_GEMFILE=/tmp/gems/Gemfile` - bundler works on a copy, so the repo's `Gemfile.lock` stays untouched.
* `JEKYLL_ENV=local` + `/tmp/local.yml` - in `development` Jekyll forces `url` to `http://0.0.0.0:4000`, which Windows cannot open (site shows without CSS). The override makes every link `http://127.0.0.1:4000`.
* `--force_polling` - file watching does not work through the Windows -> VM mount, polling does (a rebuild of all ~630 pages takes about 3-4 minutes).
* Use `http://127.0.0.1:4000/` in the browser, not `localhost` (resolves to IPv6 here and fails).

```powershell
podman ps -a                                      # list containers
podman logs --tail 20 jekyll-site                 # follow progress ("Server running", "...done in ... seconds")
podman logs jekyll-site 2>&1 | Select-String -NotMatch 'Liquid Warning'   # hide the very noisy layout warnings
podman stop jekyll-site                           # stop
podman start jekyll-site                          # start again (keeps the container)
podman rm -f jekyll-site                          # remove the container (gems volume is kept)
podman volume ls ; podman volume rm jekyll-gems33 # remove the gem cache
podman images                                     # list images
```

## Checking the site from PowerShell

```powershell
curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:4000/               # HTTP status of a page
curl.exe -s --ssl-no-revoke https://www.krisvandermast.com/ -o live.html    # fetch the live site (--ssl-no-revoke: Windows revocation quirk)
gh api repos/KrisvanderMast/KrisvanderMast.github.io/pages --jq '{build_type,source,cname,status}'   # GitHub Pages settings
gh api repos/KrisvanderMast/KrisvanderMast.github.io/pages/builds/latest --jq '{status,commit}'      # latest Pages build
(Invoke-RestMethod https://pages.github.com/versions.json) | Format-List ruby,jekyll,github-pages   # versions GitHub Pages uses
```

## Python scripts (`_maintenance\scripts`)

Dependencies: `pip install beautifulsoup4 markdownify requests pyyaml`. Set `$env:PYTHONDONTWRITEBYTECODE=1`
first so no `__pycache__` files appear inside the watched folder (they trigger Jekyll rebuilds).

Order in which they were used:

| Script | What it does |
|---|---|
| `dasblog_common.py` | Helper module: reads the old dasBlog XML export and the current posts. Not run directly. |
| `survey_old_urls.py` | Counts and classifies every link/image in the old posts (external, binary, dasBlog-internal, ...). |
| `audit_images.py` | Compares the old `binary\` folder with `images\` (missing, name collisions). |
| `survey_code_blocks.py`, `scan_code_candidates.py`, `show_codey_text.py` | Find code samples in the old HTML (pre, Consolas divs, Live Writer markup). |
| `code_blocks.py` | Helper module: turns old code markup into clean fenced code blocks with a guessed language. |
| `reconvert_posts.py` | **Main fix.** Rebuilds all post bodies from the original dasBlog XML (links, images, code). Use `--dry-run` first. Idempotent. |
| `crawl_local_site.py` | Crawls the running local site: broken internal links/images + list of external links. |
| `check_external_links.py` | Checks every external link (ok / not-found / dns / blocked / ...). |
| `wayback_lookup.py` | Looks up Wayback Machine snapshots for dead links. |
| `build_feedback_report.py` | Builds `feedback-report.md` + `feedback.json` from `AllComments.xml` (no emails/IPs, probable spam separated). |
| `append_old_comments.py` | Appends the genuine old comments as a static section to the posts (`--only name1,name2` to preview, `--all`, `--remove`). Re-run after `reconvert_posts.py`. |
| `build_site_report.py` | Builds `site-report.md` from all the JSON data above. |
| `add_redirects.py` | Adds `redirect_from:` (old dasBlog URLs -> new posts) to the old posts. `--dry-run`, `--only`, `--all`, `--remove`. |
| `verify_permalink_rule.py` | Checks the dasBlog title-to-URL rule against the real links found in the old posts. |
| `analyze_tags.py` | Writes `tags-report.md` (variants, typos, families, pipe tags). |
| `normalize_tags.py` | Merges tag spelling variants and adds `Azure` before `Windows Azure...` tags. |
| `order_tags.py` | Orders tags broad -> specific in every post. |
| `verify_wayback.py` | (Not usable behind the corporate proxy - it blocks web.archive.org pages.) Checks that snapshots return 200. |
| `audit_http_images.py` | Finds `http://` images in posts (mixed content) and whether they still exist. |
| `fix_content.py` | Removes dead DotNetKicks/Technorati artefacts, fixes dead images, `$blank()` macros, hand-picked links and swaps dead links for Wayback copies. Idempotent. |

**Order when rebuilding all posts from scratch:** `reconvert_posts.py` -> `fix_content.py` -> `normalize_tags.py` -> `order_tags.py` -> `add_redirects.py --all` -> `append_old_comments.py --all`.
`reconvert_posts.py` rewrites the post bodies from the dasBlog export, so everything after it has to be re-applied.

```powershell
$env:PYTHONDONTWRITEBYTECODE = 1
python _maintenance\scripts\reconvert_posts.py --dry-run     # report only
python _maintenance\scripts\reconvert_posts.py               # rewrite post bodies + copy missing images
python _maintenance\scripts\crawl_local_site.py              # needs the podman site running
python _maintenance\scripts\check_external_links.py
python _maintenance\scripts\wayback_lookup.py
python _maintenance\scripts\build_feedback_report.py
```

## PowerShell one-liners that were handy

```powershell
(Get-ChildItem _posts -File).Count                                        # number of posts
Get-ChildItem images -File | Where-Object Name -match ' '                 # images with spaces in the name
Select-String -Path "_posts\*.md" -Pattern '<font|<span style' -List      # posts that still contain raw html
Get-FileHash images\x.png -Algorithm MD5                                  # compare two files by content
```
