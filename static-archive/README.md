# Static archive

inkybot.me was shut down in 2026. Its homepage is archived as a static page at
**https://inkybot.kpolicar.com**, with no backend.

- `site/` holds the rendered homepage: `index.html` (English) and
  `fr/index.html` (French), plus the self-hosted Google Fonts in
  `css/google-fonts.css` and `fonts/google/`.
- The other CSS, JS, images and videos come straight from `../public/`.
- `inky_archive.py` turns a rendered page into the archive version. The page
  is kept as it was. The only visible addition is a "discontinued" banner with
  a link to https://github.com/kpolicar/inkybot. Changes you can't see:
  - The language links point to `/` and `/fr/`.
  - Discord links straight to the invite.
  - No third-party services: Google Analytics and OneSignal push are removed,
    and Google Fonts is self-hosted.
  - Links to pages that needed the backend (login, download, ...) are
    unchanged and lead back to the homepage.
- `selfhost_fonts.py` downloaded the font files once.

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

Cloudflare caches `.js` and `.css` at the edge, so after replacing a file
under the same name, purge the zone's cache: Caching → Configuration → Purge
Everything.

## Redeploy

```sh
npx wrangler login            # or: export CLOUDFLARE_API_TOKEN=... (R2 edit rights)
./static-archive/deploy.sh    # uploads public/ + site/ to the bucket, removes stale files
```

## Re-render

Run this only if the Blade templates change:

```sh
./static-archive/render.sh    # needs php + composer; writes site/index.html and site/fr/index.html
```

## Discoverability

`robots.txt` welcomes all crawlers (`Content-Signal: search=yes, ai-input=yes`) and points to `sitemap.xml`. `llms.txt` is a Markdown summary for AI agents. `index.html` also carries a canonical URL, Open Graph tags and JSON-LD structured data. All of this is added by `seo_patch.py`.
