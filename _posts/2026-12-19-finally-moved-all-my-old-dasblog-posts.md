---
layout: post
title: "Finally moved all my old dasBlog posts"
date: 2026-12-19 12:00:00 +0100
comments: true
published: true
categories: ["post"]
tags: ["Personal"]
author: Kris van der Mast
banner: /images/dasblog-to-jekyll-banner.png
image:
  path: /images/dasblog-to-jekyll-card.png
  alt: The dasBlog logo on the left, with a Jekyll logo on the right
---

In my post about [20 years of blogging][1] I mentioned that one day I would take the time to move all the posts from my good old dasBlog over to Jekyll. Well, that day has come. It's done!

All the old posts, including the comments people left on them, came along, and I tried to keep old links working. It was quite the cleanup job, but it's great to see all those posts from two decades ago still live on the same site as my most recent ones.

## A new look: Chirpy

While I was at it, I also switched themes today. The blog ran for years on a heavily patched, ten-year-old version of [Minimal Mistakes][4]. It's now powered by [Chirpy][5], a modern Jekyll theme made for technical writing. It comes with a proper mobile layout, a table of contents on longer posts, search, line numbers and a copy button on code blocks. I kept my own wide beach banner at the top and my own favicon, so it still feels like my blog.

All existing URLs keep working, including the old dasBlog ones, so links to my posts from the past 20 years should still land in the right place.

## The hard part: Live Writer posts

All the old comments are now part of the posts themselves. The posts were either written in the dasBlog text editor or, for a good chunk of them, with [Windows Live Writer][2] from Microsoft. Those Live Writer posts needed the most love. Their HTML, and especially the code snippets, had to be converted to proper markdown so Jekyll could compile it and the posts would look decent in the blog pages.

## Help from Claude Sonnet 5.5

I didn't do this on my own. I used Claude Sonnet 5.5 to help me tremendously to get this effort done, from converting posts and fixing broken links and images to checking the end result. I also had it help me set up Podman locally so I could compile and test the whole site on my own machine before publishing anything.

## Run Jekyll locally yourself

Since that setup works really well, here are all the steps so you can run Jekyll locally like I did. You don't need to install Ruby: everything runs in a container with [Podman][3]. All commands are PowerShell on Windows.

### First time, or after a reboot

Open PowerShell in the folder with your Jekyll site and run:

```powershell
podman machine start                      # starts the Linux VM podman needs on Windows
podman pull docker.io/library/ruby:3.3    # once: the Ruby image
podman volume create jekyll-gems33        # once: gem cache, makes restarts fast
```

### Build and serve

This compiles the site and serves it with auto-rebuild:

```powershell
$repo = (Get-Location).Path
podman run -d --name jekyll-site -p 4000:4000 `
  -v "${repo}:/srv/jekyll" -v jekyll-gems33:/usr/local/bundle -w /srv/jekyll `
  docker.io/library/ruby:3.3 `
  bash -c "echo 'url: http://127.0.0.1:4000' > /tmp/local.yml && bundle install && bundle exec jekyll serve --config _config.yml,/tmp/local.yml --host 0.0.0.0 --port 4000 --force_polling"
```

A few notes on what this does:

* `bundle install` installs the gems from your `Gemfile` inside the container. The gems end up in the `jekyll-gems33` volume, so the next start is much faster.
* The small `local.yml` override makes all links use `http://127.0.0.1:4000` instead of your production URL.
* `--force_polling` is needed because file watching doesn't work through the Windows to VM mount. Polling does.

### Follow the progress

```powershell
podman logs jekyll-site 2>&1 | Select -Last 5
```

The first build can take about 4-5 minutes for a site with a lot of posts. It's ready when you see `done in ... seconds` followed by `Server running...`. Some `fatal: not a git repository` lines can show up when your folder is a git worktree; those are harmless.

### View it

Open <http://127.0.0.1:4000/> in your browser. Use `127.0.0.1` and not `localhost`, as `localhost` can resolve to IPv6 and fail.

### Day to day

```powershell
podman ps -a                 # list containers
podman stop jekyll-site      # stop
podman start jekyll-site     # start again (rebuilds the site)
podman rm -f jekyll-site     # remove the container (needed before re-running the podman run above)
```

While the container runs, edits to your files are picked up automatically. With a big site a full rebuild takes a few minutes.

I'm quite happy with how it all turned out. If you're still sitting on an old dasBlog, WordPress or other blog with content you'd like to preserve, this is a good time to move it!

Grz, Kris.

[1]: /post/2026/05/27/20-years-of-blogging.html "20 years of blogging"
[2]: https://en.wikipedia.org/wiki/Windows_Live_Writer "Windows Live Writer"
[3]: https://podman.io/ "Podman"
[4]: https://github.com/mmistakes/minimal-mistakes "Minimal Mistakes"
[5]: https://github.com/cotes2020/jekyll-theme-chirpy "Chirpy"
