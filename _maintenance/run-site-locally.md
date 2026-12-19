# Run the site locally (Podman + Jekyll)

Run everything in PowerShell from the repo root (`C:\git\KrisvanderMast.github.io`).
More background and extra commands: [commands.md](commands.md).

## First time, or after a reboot

```powershell
cd C:\git\KrisvanderMast.github.io
podman machine start                      # starts the Linux VM podman needs on Windows
podman pull docker.io/library/ruby:3.3    # once: the Ruby image
podman volume create jekyll-gems33        # once: gem cache, makes restarts fast
```

## Build and serve

This compiles the site and serves it with auto-rebuild.

```powershell
$repo = (Get-Location).Path
podman run -d --name jekyll-site -p 4000:4000 `
  -v "${repo}:/srv/jekyll" -v jekyll-gems33:/usr/local/bundle -w /srv/jekyll `
  docker.io/library/ruby:3.3 `
  bash -c "echo 'url: http://127.0.0.1:4000' > /tmp/local.yml && bundle install && bundle exec jekyll serve --config _config.yml,/tmp/local.yml --host 0.0.0.0 --port 4000 --force_polling"
```

The `local.yml` override makes the site use `http://127.0.0.1:4000` instead of the production URL, and `--force_polling`
is needed because file watching doesn't work through the Windows to VM mount.

## Follow progress

```powershell
podman logs jekyll-site 2>&1 | Select -Last 5
```

The first build takes about 4-5 minutes. It is ready when you see `done in ... seconds` followed by `Server running...`.
Messages like `fatal: not a git repository` are harmless (the last-modified hook can't see the git folder of a worktree).

## View it

Open <http://127.0.0.1:4000/> in the browser. Use `127.0.0.1`, not `localhost` (resolves to IPv6 here and fails).

## Day to day

```powershell
podman ps -a                 # list containers
podman stop jekyll-site      # stop
podman start jekyll-site     # start again (rebuilds the site)
podman rm -f jekyll-site     # remove the container (required before re-running the `podman run` above)
```

While it runs, edits are picked up automatically; a full rebuild takes about 3-4 minutes.
