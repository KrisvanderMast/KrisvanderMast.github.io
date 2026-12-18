# To do (things only you can do, or decisions that are still open)

Last updated: 2026-12-18. The full picture is in [`site-report.md`](site-report.md); all commands are in [`commands.md`](commands.md).

## 1. Forward `blog.krisvandermast.com` at GoDaddy

**Why:** the old dasBlog lived at `blog.krisvandermast.com`. That name is a CNAME to GitHub, but GitHub Pages only serves
`www.krisvandermast.com`, so every old link to `blog.` currently returns a 404 and never reaches the `redirect_from` redirects.
The DNS of `krisvandermast.com` is at GoDaddy (name servers `ns37/ns38.domaincontrol.com`).

**Steps (GoDaddy, web UI):**
1. Sign in at <https://dcc.godaddy.com/> and open the domain `krisvandermast.com` > **DNS**.
2. In the DNS records, **delete** the `CNAME` record for host `blog` (value `krisvandermast.github.io`). A forward cannot be created while that record exists.
3. Go to the domain's **Forwarding** section (Domain settings > *Forwarding* > **Add Forwarding**) and choose **Subdomain**.
4. Subdomain: `blog`. Destination URL: `https://www.krisvandermast.com`.
5. Redirect type: **Permanent (301)**. Forward settings: choose **Forward only** (keeps the address bar on the destination). If GoDaddy offers a
   setting like *"Update my nameservers / keep the path"* choose the option that **keeps the path** ("forward with masking" is *not* what you want).
   If your plan cannot keep the path, a plain forward to the home page is still better than a 404, but old deep links then land on the home page.
6. Save and wait up to an hour for DNS to settle.

**Test (PowerShell):**
```powershell
curl.exe -I http://blog.krisvandermast.com/HelloWorld.aspx
# expect: HTTP/1.1 301 ... and a Location header that ends in /HelloWorld.aspx (on www.krisvandermast.com)
curl.exe -IL http://blog.krisvandermast.com/HelloWorld.aspx
# expect the chain to end in 200 on https://www.krisvandermast.com/2006/05/27/hello-world.html
```
If GoDaddy cannot keep the path: alternative is to move the DNS to Cloudflare (free) and use a *Redirect Rule* that rewrites
`blog.krisvandermast.com/*` to `https://www.krisvandermast.com/${1}` with status 301.

## 2. Set up giscus (comments) - after that, Disqus is fully gone

The site already contains the giscus code (`_includes/comments-providers/giscus.html`) but it is switched **off**
(`comments.provider: false` in `_config.yml`) until the IDs below are filled in. Do this logged in to GitHub as **KrisvanderMast**:

1. Repo *KrisvanderMast.github.io* > **Settings > General > Features** > tick **Discussions**.
2. In the repo's **Discussions** tab > pencil icon next to *Categories* > create a category (e.g. `Announcements` is the default) of type **Announcement**
   (only maintainers can start threads; giscus creates one per page; readers reply).
3. Install the giscus GitHub app: <https://github.com/apps/giscus> > *Install* > only select *KrisvanderMast.github.io*.
4. Open <https://giscus.app>, enter `KrisvanderMast/KrisvanderMast.github.io`, choose *Page <-> discussion mapping*: **pathname**, category: the one from step 2.
   At the bottom the page shows a `<script>` snippet with **`data-repo-id`** and **`data-category-id`**.
5. Put those two values in `_config.yml`:
   ```yaml
   comments:
     provider: "giscus"
     giscus:
       repo: "KrisvanderMast/KrisvanderMast.github.io"
       repo_id: "<data-repo-id>"
       category: "Announcements"
       category_id: "<data-category-id>"
   ```
6. Build locally, open any post: the giscus box should appear below the post. (Locally giscus reads the *live* repo discussions; threads are keyed on the path.)
7. Optionally update the Disclaimer page: comments now go through GitHub (needs a GitHub account), and the site uses cookie-free GoatCounter statistics.

## 3. Push the branch / pull request (needs the right GitHub account)

The CLI on this machine is logged in as **KrisAtSD**, which has **no write access** to `KrisvanderMast/KrisvanderMast.github.io`.
Commits are authored as `Kris van der Mast <kris.vandermast@gmail.com>` (repo-local git config), but pushing needs credentials of the **KrisvanderMast** account.

`gh` is a private copy that ships with the Copilot app and is **not on your PATH**, so call it by its full path. Run in the terminal in the worktree:
```powershell
$gh = 'C:\Users\SD883979\AppData\Local\copilot-desktop-gh-2.103.3\gh.exe'
Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue      # a GH_TOKEN would override the login below
& $gh auth login -h github.com -p https -w                  # browser/device code: sign in as KrisvanderMast
& $gh auth status                                            # KrisvanderMast must be the active account

# let git use that login for THIS repository only (does not touch your SD Worx setup)
git config --local credential.helper ""
git config --local --add credential.helper ("!'" + $gh.Replace('\','/') + "' auth git-credential")

git push -u origin us_restore-jekyll-site
```
Then open a pull request from `us_restore-jekyll-site` to `master` (<https://github.com/KrisvanderMast/KrisvanderMast.github.io/pulls>), or tell me and I do it.
After merging, GitHub Pages rebuilds the live site (a few minutes). Check <https://krisvandermast.goatcounter.com> for the first visits.
To undo the repo-local credential setting later: `git config --local --unset-all credential.helper`.

## 4. Decide / check

- [ ] **Visual Studio 2017 launch poster**: done (PDF restored in `images/`).
- [x] **AdSense / `ads.txt`**: removed (both `ads.txt` copies and the empty `google_ad_*` settings).
- [ ] **Unreferenced images** (63 unique files, ~7 MB; list in `unused-images.tsv`): delete what you do not want to keep.
- [ ] **Disclaimer page**: reword the *Blog comments* section (no more registration) and mention GoatCounter.
- [ ] Skim the **dead external links** (section 3 in `site-report.md`) for ones you want to fix by hand.
