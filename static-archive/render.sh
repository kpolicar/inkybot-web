#!/usr/bin/env bash
# Re-render static-archive/site/ from the Laravel app. Needs php, composer,
# curl and python3. Runs in a throwaway copy of the repo; nothing is written
# outside static-archive/site/.
#
# The app is Laravel 8 (PHP 7.4 era). On PHP 8.x it needs a newer Carbon and
# must not turn PHP's deprecation notices into exceptions; both are patched in
# the throwaway copy only.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
port=8765
pid=""
cleanup() {
  if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; fi
  rm -rf "$work" || true
}
trap cleanup EXIT

rsync -a --exclude .git --exclude vendor --exclude node_modules --exclude static-archive "$here/../" "$work/app/"
cd "$work/app"

export COMPOSER_NO_INTERACTION=1
composer config policy.advisories.block false || true   # local render only, never served
composer install --no-dev --no-scripts --ignore-platform-reqs --no-progress
composer update nesbot/carbon --no-dev --no-scripts --ignore-platform-reqs --no-progress
perl -0pi -e 's/(public function handleError\(\$level, \$message, \$file = .., \$line = 0, \$context = \[\]\)\s*\{)/$1\n        if (in_array(\$level, [E_DEPRECATED, E_USER_DEPRECATED]) || strpos(\$message, "PHP 9.0") !== false) { return true; }/' \
  vendor/laravel/framework/src/Illuminate/Foundation/Bootstrap/HandleExceptions.php

touch database/database.sqlite
cat > .env <<EOF
APP_NAME=Inkybot
APP_ENV=production
APP_KEY=
APP_DEBUG=false
APP_URL=https://inkybot.kpolicar.com
LOG_CHANNEL=stderr
DB_CONNECTION=sqlite
DB_DATABASE=$PWD/database/database.sqlite
CACHE_DRIVER=file
SESSION_DRIVER=array
QUEUE_CONNECTION=sync
MAIL_MAILER=log
EOF
php artisan key:generate --force
# The homepage shows the current Dofus version, normally fetched from Ankama's
# CDN. Pin the last version the bot supported instead.
php artisan tinker --execute "Cache::forever('game_version', '3.4.15.16');"

php -S 127.0.0.1:$port -t public server.php >/dev/null 2>&1 &
pid=$!
sleep 2
curl -sf "http://127.0.0.1:$port/" -o en.html
curl -sf "http://127.0.0.1:$port/fr" -o fr.html

mkdir -p "$here/site/fr"
python3 "$here/inky_archive.py" en.html "$here/site/index.html" en "http://127.0.0.1:$port"
python3 "$here/inky_archive.py" fr.html "$here/site/fr/index.html" fr "http://127.0.0.1:$port"
python3 "$here/seo_patch.py" "$here/site" inkybot
