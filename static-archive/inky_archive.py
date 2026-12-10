#!/usr/bin/env python3
"""Turn a rendered inkybot.me homepage into a static archive page.

usage: inky_archive.py <rendered.html> <out.html> <lang: en|fr> <local origin, e.g. http://127.0.0.1:8765>

- removes everything that needed the Laravel backend (login, sign up, downloads,
  release notes, terms, push notifications)
- adds a "discontinued" banner
- makes the language switcher point at / and /fr/
"""
import re
import sys

src, out, lang, origin = sys.argv[1:5]
SITE = 'https://inkybot.kpolicar.com'
DISCORD = 'https://discord.gg/Fkg37XTtq2'
s = open(src, encoding='utf-8').read()

BANNER = {
    'en': 'Inkybot has been discontinued. This is an archived copy of the homepage: '
          'downloads, accounts and subscriptions are no longer available.',
    'fr': "Inkybot n'est plus disponible. Ceci est une copie archivée de la page d'accueil : "
          'les téléchargements, comptes et abonnements ne sont plus disponibles.',
}[lang]
LATEST = {'en': ('latest version', 'last supported version'),
          'fr': ('dernière version', 'dernière version prise en charge')}[lang]

# Language links / hreflang alternates -> static paths.
s = s.replace(f'{origin}/en', SITE + '/').replace(f'{origin}/fr', SITE + '/fr/')
s = s.replace(f'href="{SITE}/fr"', f'href="{SITE}/fr/"')
s = s.replace(f'href="{SITE}"', f'href="{SITE}/"')

# Discord: link the invite directly (the /discord route was a redirect).
s = s.replace(f'{SITE}/discord', DISCORD)

# Backend pages that no longer exist.
backend = r'(?:fr/)?(?:login|connexion|register|inscription|download|telecharger|release/latest|terms)'
link = re.compile(r'<a\b[^>]*href="' + re.escape(SITE) + '/' + backend + r'"[^>]*>.*?</a>', re.S)

# Nav menu entries (Release notes, Login, Sign up): drop the whole <li>.
s = re.sub(r'<li\b[^>]*>\s*' + link.pattern + r'\s*</li>', '', s, flags=re.S)

# Footer "Terms of Service" link (+ its <br>).
s = re.sub(r'<a\b[^>]*href="' + re.escape(SITE) + r'/(?:fr/)?terms"[^>]*>.*?</a>\s*(<br\s*/?>)?', '', s, flags=re.S)

# Remaining call-to-action buttons (download / sign up): keep the look, disable them.
def disable(m):
    a = m.group(0)
    a = re.sub(r'\shref="[^"]*"', '', a, count=1)
    a = re.sub(r'\sdata-download\b', '', a)
    return a.replace('<a', '<a aria-disabled="true" title="No longer available" '
                           'style="pointer-events:none;opacity:.45;cursor:default"', 1)
s = link.sub(disable, s)

# Web push (OneSignal) and the per-session CSRF token are backend-only.
s = re.sub(r'<script[^>]*cdn\.onesignal\.com[^>]*>\s*</script>', '', s)
s = re.sub(r'<script>\s*var OneSignal = window\.OneSignal.*?</script>', '', s, flags=re.S)
s = re.sub(r'<meta name="csrf-token"[^>]*>', '', s)

s = s.replace(f'({LATEST[0]})', f'({LATEST[1]})')

# Archive banner, pinned to the bottom of the viewport (the nav bar is fixed to the top).
banner = ('<div style="position:fixed;left:0;right:0;bottom:0;z-index:60;background:#111827;color:#f9fafb;'
          'text-align:center;font:600 14px/1.4 system-ui,sans-serif;padding:10px 16px">'
          + BANNER + '</div>')
s = re.sub(r'(<body\b[^>]*>)', r'\1' + banner, s, count=1)

leftover = re.findall(r'href="' + re.escape(SITE) + '/' + backend + '"', s) + re.findall(re.escape(origin), s)
if leftover:
    sys.exit(f'leftover backend links: {leftover}')
open(out, 'w', encoding='utf-8').write(s)
print(f'{out}: {len(s)} bytes')
