#!/usr/bin/env bash
# Publish the static archive of the inkybot.me homepage to the R2 bucket
# "inkybot", served at https://inkybot.kpolicar.com.
#
#   npx wrangler login      # once (or export CLOUDFLARE_API_TOKEN with R2 edit rights)
#   ./static-archive/deploy.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT

# Static assets from public/, without the PHP entry point, IIS config, push
# workers or the storage link (which held the bot downloads).
rsync -a \
  --exclude index.php --exclude web.config --exclude .htaccess \
  --exclude mix-manifest.json --exclude 'OneSignalSDK*' --exclude storage --exclude .DS_Store \
  "$here/../public/" "$out/"
# The rendered pages: / and /fr/.
cp -R "$here/site/." "$out/"

node "$here/deploy-r2.mjs" upload inkybot "$out" --delete
