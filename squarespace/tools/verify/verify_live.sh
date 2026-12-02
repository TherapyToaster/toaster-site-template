#!/usr/bin/env bash
# Therapy Toaster speed v1: check that every change is live. Read-only (curl GETs only).
# Usage: bash /workspace/site-optimize/verify_live.sh     Exit code 0 = all PASS.
set -u
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT; TMP="$WORK"
# Self-test: VERIFY_DIR=/path/with/<page>.html files skips the fetch.
BASE=https://www.therapytoaster.com
if [ -n "${VERIFY_DIR:-}" ]; then TMP="$VERIFY_DIR"; else
for p in home shop arcade skullz mr-toastys-nft-wall toaster-tanks my-one-of-a-kind privacy cookies terms shipping-returns nfts-to-tees-collab toasted-art insider-threat; do
  u="$BASE/$p"; [ "$p" = home ] && u="$BASE/"
  curl -s -A 'Mozilla/5.0' -H 'Cache-Control: no-cache' "$u?ttv=$(date +%s%N)" -o "$TMP/$p.html" || echo "FETCH FAIL $p"
done; fi
python3 - "$TMP" <<'PY'
import sys, re, html
T = sys.argv[1]
def page(p): return open(f'{T}/{p}.html', encoding='utf-8', errors='replace').read()
fails = 0
def chk(name, ok, detail=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + name + ((' :: ' + detail) if (detail and not ok) else ''))
    if not ok: fails += 1
def has(p, s, n=None):
    c = page(p).count(s); return (c == n) if n is not None else c >= 1, c
SITE = ['home','shop','arcade','skullz','mr-toastys-nft-wall','toaster-tanks','my-one-of-a-kind','privacy','cookies','toasted-art']
HB = 'header-bg.js?c=de4ebbc&neon=A&sparks=1&nav=D&tv=1&bio=1'
for p in SITE:
    h = page(p)
    chk(f'{p}: header injection v1 (tt-early-v1)', h.count('id="tt-early-v1"') == 1, str(h.count('id="tt-early-v1"')))
    chk(f'{p}: footer loader (tt-pages @23df0fb)', h.count('tt-live@23df0fba63429d07b64a6d1d101146819de69825/site-pages/') == 1)
    m = re.findall(r'<script src="https://therapytoaster\.github\.io/tt-live/site-header/header-bg\.js\?[^"]*"[^>]*>', h)
    chk(f'{p}: header-bg line intact (291f85a + 5 flags, defer, no crt2)', len(m) == 1 and HB in m[0] and 'crt2' not in m[0] and ' defer' in m[0], repr(m))
    chk(f'{p}: FOOD RAIN v2 x2, v1 gone', h.count('FOOD RAIN v2') == 2 and h.count('FOOD RAIN v1') == 0, f"v2={h.count('FOOD RAIN v2')} v1={h.count('FOOD RAIN v1')}")
    chk(f'{p}: ART BG v1 gone', 'TT_ART_BG' not in h)
# Home
chk('home 6140: lazy Twitter (ttx-lazy)', *has('home', 'id="ttx-lazy"', 1))
chk('home 6140: widgets.js not loaded eagerly', 'async src="https://platform.twitter.com/widgets.js"' not in page('home'))
chk('home 6140: "My Twitter Spaces"', 'My Twitter Spaces' in page('home') and 'My X Spaces' not in page('home'))
chk('home 6140: ts.la is https', 'http://ts.la' not in page('home'))
chk('home 6140: tee photos swapped', page('home').count('6af99e778f48f') >= 2 and 'hive-mind-skull-tee-mockup' not in page('home'))
chk('home 6140: exactly one status link', page('home').count('TherapyToaster/status/') == 1, str(page('home').count('TherapyToaster/status/')))
chk('home 3118: NFT wall v16', *has('home', 'TT NFT WALL v16 START', 1))
chk('home 2458: small Suno cover', *has('home', 'suno-cover-4e7f4242-160.webp'))
chk('home 2464: CYBERBOY block deleted', '1792384980952_2464' not in page('home') and 'TT CYBERBOY REMOVED' not in page('home'))
chk('home: Don\'t Click / DONT ROW bundle wired', 'home-v1.js' in page('home') or 'site-pages/' in page('home'))
# Other blocks
chk('shop 448: shop-promo-v3', *has('shop', 'speed/media/shop-promo-v3.mp4'))
chk('shop 448: old promo gone', 'shop-promo.mp4?v=2' not in page('shop'))
chk('arcade 452: a11y contrast style', *has('arcade', 'tt-a11y-arc-v1', 1))
chk('arcade 452: arcade-card-v2.js', *has('arcade', 'arcade-card-v2.js'))
chk('skullz 441: Follow on Twitter', 'Follow on Twitter' in page('skullz') and 'Follow on X' not in page('skullz'))
chk('skullz 853: NFT wall v16', *has('skullz', 'TT NFT WALL v16 START', 1))
chk('nft-wall 456: h1 heading', *has('mr-toastys-nft-wall', '<h1 class="tw-h" id="ttwall-h">', 1))
chk('tanks 441: h1 + pinned style', page('toaster-tanks').count('id="tt-h1-tanks"') == 1 and '<h1 class="tt-title">' in page('toaster-tanks'))
chk('ook 463: Ashley avatar', *has('my-one-of-a-kind', 'ashley-avatar-T8DaKmsx-400.jpg'))
for p in ('privacy', 'cookies'):
    h = page(p)
    chk(f'{p}: new wording', 'Home, Insider Threat and Ashley Savvie' in h)
    chk(f'{p}: no Coty\'s Space / Sociablekit', not re.search(r"Coty(?:'|&#39;|&rsquo;|\u2019)s Space|Sociablekit", h, re.I))
# SEO (Squarespace appends " | Mr. Toasty's Therapy Toaster" to titles)
SEO = {
 'cookies': (None, 'How cookies and embeds work on Therapy Toaster: what Squarespace, Twitter, YouTube and the ARTCADE chat may set, and how to turn them off.'),
 'privacy': (None, "Plain-language privacy for Therapy Toaster: what's collected when you browse, play the ARTCADE games or shop, and how to reach us with questions."),
 'terms': (None, "The ground rules for therapytoaster.com: free games and art provided as-is, merch sold through Mr. Toasty's Shop on Shopify, and how to reach us."),
 'shipping-returns': (None, "Shipping and returns for Mr. Toasty's Shop in plain English: print-on-demand by Printful, 2-7 business day production, refunds and order help."),
 'mr-toastys-nft-wall': (None, 'Every NFT I own on one giant wall. Drag to look around, pinch or scroll to zoom, and tap any tile to see where it came from.'),
 'nfts-to-tees-collab': (None, "20 Messed and Mixed NFTs by Shahr crew, pulled off the wall and onto black tees. Mr. Toasty's NFTs to TEEs Collab, S to 2XL."),
 'toasted-art': ('Toasted Art by Mr. Toasty | Original Glitch Art Gallery', None),
 'insider-threat': ('Insider Threat Clothing | Hoodies, Tees & Caps', None),
}
for p, (t, d) in SEO.items():
    h = page(p)
    tm = re.search(r'<title>(.*?)</title>', h, re.S); title = html.unescape(tm.group(1)) if tm else ''
    dm = re.search(r'<meta name="description" content="([^"]*)"', h); desc = html.unescape(dm.group(1)) if dm else ''
    if t: chk(f'{p}: SEO title', title.startswith(t), title)
    if d: chk(f'{p}: meta description', desc == d, desc)
print('\nRESULT:', 'ALL PASS' if fails == 0 else f'{fails} FAIL')
sys.exit(1 if fails else 0)
PY
