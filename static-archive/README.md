# Static archive

inkybot.me was shut down in 2026. Its homepage lives on as a static page at
**https://inkybot.kpolicar.com**: no backend, no accounts, no downloads.

- `site/` holds the rendered homepage: `index.html` (English) and `fr/index.html` (French).
- The CSS, JS, images and videos come straight from `../public/`.
- `inky_archive.py` turns a rendered page into the archive version. It adds a
  "discontinued" banner, removes login, sign-up and release-notes links,
  disables the download and sign-up buttons, links Discord directly and drops
  OneSignal push.

## Hosting

The site is a Cloudflare R2 bucket named `inkybot`, on R2's free tier. The
bucket is attached as a custom domain, `inkybot.kpolicar.com`, in the
kpolicar.com zone.

R2 serves files only, so two URL rewrite rules in the zone map page paths to
pages. Both are under Rules → Transform Rules → URL Rewrite:

| Rule | When | Rewrite path to |
|---|---|---|
| inkybot French homepage | `http.host eq "inkybot.kpolicar.com" and (http.request.uri.path eq "/fr" or starts_with(http.request.uri.path, "/fr/")) and not http.request.uri.path contains "."` | `/fr/index.html` |
| inkybot English homepage | `http.host eq "inkybot.kpolicar.com" and not (http.request.uri.path eq "/fr" or starts_with(http.request.uri.path, "/fr/")) and not http.request.uri.path contains "."` | `/index.html` |

## Redeploy

```sh
npx wrangler login            # or: export CLOUDFLARE_API_TOKEN=... (R2 edit rights)
./static-archive/deploy.sh    # uploads public/ + site/ to the bucket, removes stale files
```

## Re-render

Run this only if the Blade templates change:

```sh
./static-archive/render.sh    # needs php + composer; writes site/
```
