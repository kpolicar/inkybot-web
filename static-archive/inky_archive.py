#!/usr/bin/env python3
"""Turn a rendered inkybot.me homepage into a static archive page.

usage: inky_archive.py <rendered.html> <out.html> <lang: en|fr> <local origin, e.g. http://127.0.0.1:8765>

The page is kept as it was. The only visible addition is a "discontinued" banner
with a link to the source code. Changes the visitor can't see:
  - language links point at the static pages / and /fr/
  - the Discord link goes straight to the invite (/discord was only a redirect)
  - no third-party services: Google Analytics and OneSignal push are removed and
    Google Fonts is self-hosted (/css/google-fonts.css, made with selfhost_fonts.py)
Links to pages that needed the backend (login, download, ...) are left alone; on
the static site they lead back to the homepage.
"""
import re
import sys

src, out, lang, origin = sys.argv[1:5]
SITE = 'https://inkybot.kpolicar.com'
DISCORD = 'https://discord.gg/Fkg37XTtq2'
GITHUB = 'https://github.com/kpolicar/inkybot'
s = open(src, encoding='utf-8').read()

TEXT = {
    'en': 'Inkybot has been discontinued. This is an archived copy of the homepage: '
          'downloads, accounts and subscriptions are no longer available. '
          f'<a href="{GITHUB}" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline">Source code on GitHub</a>',
    'fr': "Inkybot n'est plus disponible. Ceci est une copie archivée de la page d'accueil : "
          'les téléchargements, comptes et abonnements ne sont plus disponibles. '
          f'<a href="{GITHUB}" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline">Code source sur GitHub</a>',
}[lang]
STYLE = ('left:0;right:0;bottom:0;z-index:2147483000;background:#111827;color:#f9fafb;'
         'text-align:center;font:600 14px/1.4 system-ui,sans-serif;padding:10px 16px')

# Language links / hreflang alternates -> static paths.
s = s.replace(f'{origin}/en', SITE + '/').replace(f'{origin}/fr', SITE + '/fr/')

# Discord: link the invite directly.
s = s.replace(f'{SITE}/discord', DISCORD)

# Third-party services.
s = re.sub(r'<script[^>]*cdn\.onesignal\.com[^>]*>\s*</script>', '', s)
s = re.sub(r'<script>\s*var OneSignal = window\.OneSignal.*?</script>', '', s, flags=re.S)
s = re.sub(r'[ \t]*<!--[^>]*Google Analytics[^>]*-->\s*', '', s)
s = re.sub(r'<script[^>]*googletagmanager\.com[^>]*>\s*</script>\s*', '', s)
s = re.sub(r'<script>\s*window\.dataLayer.*?</script>\s*', '', s, flags=re.S)
s = re.sub(r'href="https://fonts\.googleapis\.com/[^"]+"', 'href="/css/google-fonts.css"', s)
# The per-session CSRF token means nothing on a static page.
s = re.sub(r'<meta name="csrf-token"[^>]*>', '', s)

# Banner pinned to the bottom (the nav bar is fixed to the top), plus an invisible
# copy at the end of the page so it never covers the footer.
s = re.sub(r'(<body\b[^>]*>)', lambda m: m.group(1) + f'<div id="archive-banner" style="position:fixed;{STYLE}">{TEXT}</div>', s, count=1)
s = s.replace('</body>', f'<div id="archive-banner-spacer" aria-hidden="true" style="position:static;visibility:hidden;{STYLE}">{TEXT}</div></body>', 1)

leftover = re.findall(re.escape(origin) + r'|googletagmanager|onesignal\.com|fonts\.googleapis', s)
if leftover:
    sys.exit(f'leftover: {sorted(set(leftover))}')
open(out, 'w', encoding='utf-8').write(s)
print(f'{out}: {len(s)} bytes')
