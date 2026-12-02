#!/usr/bin/env python3
"""Ready-to-paste Code block replacements for TT SPEED v1 (sources = live blocks captured 2026-11-22)."""
import os, sys, hashlib, json, re
A = sys.argv[1]
JD = 'https://cdn.jsdelivr.net/gh/TherapyToaster/tt-live@%s/' % A
BK = '/workspace/site-optimize/backup/blocks/'
OUT = '/workspace/site-optimize/blocks/'
def rd(p): return open(BK+p, encoding='utf-8').read().strip()
def must(s, old, new, n=1):
    assert s.count(old) == n, (old[:80], s.count(old)); return s.replace(old, new)
res = {}
# Home: Toasted Art teaser + Toaster Radio mini player (block 2458) - 52px thumbs use a 160px webp instead of the 1408px jpeg
t = rd('root/yui_3_17_2_1_1792262411134_2458.html')
t = must(t, 'https://cdn2.suno.ai/4e7f4242-6e8c-4733-b034-33017205d356.jpeg', JD+'speed/media/suno-cover-4e7f4242-160.webp', 2)
res['home__block-yui_3_17_2_1_1792262411134_2458__teaser-player.html'] = t
# Home NFT wall (3118) + /skullz wall (853) = v6; /mr-toastys-nft-wall (456) = v6 with H1
v6 = open('/workspace/site-optimize/nftwall/nft-wall-v6.html').read().strip()
v6h = open('/workspace/site-optimize/nftwall/nft-wall-v6-page-h1.html').read().strip()
for p in ['root/yui_3_17_2_1_1792385490930_3118.html','skullz/yui_3_17_2_1_1794560432673_853.html','mr-toastys-nft-wall/yui_3_17_2_1_1794559913087_456.html']:
    assert rd(p) == open('/workspace/toaster-wall-nfts/nft-wall-v5-live.html').read().strip(), p
res['home__block-yui_3_17_2_1_1792385490930_3118__nft-wall-v6.html'] = v6
res['skullz__block-yui_3_17_2_1_1794560432673_853__nft-wall-v6.html'] = v6
res['mr-toastys-nft-wall__block-yui_3_17_2_1_1794559913087_456__nft-wall-v6-h1.html'] = v6h
# /shop (448): smaller promo video
t = rd('shop/yui_3_17_2_1_1792729806947_448.html')
t = must(t, 'https://therapytoaster.github.io/tt-live/promo/shop-promo.mp4?v=2', JD+'speed/media/shop-promo-v3.mp4')
res['shop__block-yui_3_17_2_1_1792729806947_448__shop.html'] = t
# /arcade (452): skullz card preview re-encode + contrast fixes
t = rd('arcade/yui_3_17_2_1_1792390804861_452.html')
t = must(t, '<script src="https://therapytoaster.github.io/tt-live/skullz/arcade-card.js"></script>', '<script src="https://therapytoaster.github.io/tt-live/skullz/arcade-card-v2.js"></script>')
t += ('\n<style id="tt-a11y-arc-v1">#tt-arc .ta-kick{color:#9ff8ff}#tt-tsa .tsa-gone .tsa-b{background:#a8001a;color:#fff}</style>')
res['arcade__block-yui_3_17_2_1_1792390804861_452__arcade.html'] = t
# /skullz (441): Twitter wording
t = rd('skullz/yui_3_17_2_1_1792212751599_441.html')
t = must(t, '<small>Follow on X', '<small>Follow on Twitter')
res['skullz__block-yui_3_17_2_1_1792212751599_441__skullz.html'] = t
# /toaster-tanks (441): page H1 (same look as the old h2)
t = rd('toaster-tanks/yui_3_17_2_1_1792208928048_441.html')
m = re.search(r'<h2 class="tt-title">(.*?)</h2>', t, re.S); assert m and t.count('<h2 class="tt-title">') == 1
t = t.replace(m.group(0), '<h1 class="tt-title">%s</h1>' % m.group(1))
t += '\n<style id="tt-h1-tanks">#toaster-tanks h1.tt-title{font-family:Anton;line-height:1.1136em;text-transform:uppercase}</style>'
res['toaster-tanks__block-yui_3_17_2_1_1792208928048_441__tanks.html'] = t
# /my-one-of-a-kind (463): Ashley avatar (old pbs.twimg file is gone) + Twitter wording
t = rd('my-one-of-a-kind/yui_3_17_2_1_1792298714098_463.html')
t = must(t, 'https://pbs.twimg.com/profile_images/2106893700378869760/Whl3aBlU_400x400.jpg', JD+'speed/media/ashley-avatar-T8DaKmsx-400.jpg')
t = must(t, 'Ashley has shared on X,', 'Ashley has shared on Twitter,')
t = must(t, 'Follow her on X: @AshleySavvie', 'Follow her on Twitter: @AshleySavvie')
t = must(t, 'View post on X &#8599;', 'View post on Twitter &#8599;')
res['my-one-of-a-kind__block-yui_3_17_2_1_1792298714098_463__ook.html'] = t
# /privacy (470) and /cookies (481): Coty's Space is retired
t = rd('privacy/yui_3_17_2_1_1794723474965_470.html')
t = must(t, "Embedded posts and Twitter's widget script load on Home and Coty's Space. Twitter may set cookies (we saw Cloudflare cookies from Twitter's domains). Coty's Space also uses a Sociablekit Twitter feed widget, which loads fonts and tracks that the widget was viewed.",
            "Embedded posts and Twitter's widget script load on Home, Insider Threat and Ashley Savvie's page. Twitter may set cookies (we saw Cloudflare cookies from Twitter's domains).")
t = must(t, "Chat embeds appear on ARTCADE and Coty's Space.", "Chat embeds appear on ARTCADE.")
res['privacy__block-yui_3_17_2_1_1794723474965_470__privacy.html'] = t
t = rd('cookies/yui_3_17_2_1_1794724146705_481.html')
t = must(t, "<li><strong>Twitter</strong> embeds and widgets, on Home and Coty's Space.</li>", "<li><strong>Twitter</strong> embeds and widgets, on Home, Insider Threat and Ashley Savvie's page.</li>")
t = must(t, "<li><strong>Chatango</strong> chat, on ARTCADE and Coty's Space.", "<li><strong>Chatango</strong> chat, on ARTCADE.")
t = must(t, "\n<li><strong>Sociablekit</strong>, which powers a Twitter feed on Coty's Space.</li>", "")
res['cookies__block-yui_3_17_2_1_1794724146705_481__cookies.html'] = t
os.makedirs(OUT+'new', exist_ok=True)
man = {}
for k, v in res.items():
    v = v + '\n'
    open(OUT+'new/'+k, 'w', encoding='utf-8').write(v)
    man[k] = {'chars': len(v), 'utf16': len(v.encode('utf-16-le'))//2, 'lines': v.count('\n'), 'sha256': hashlib.sha256(v.encode()).hexdigest(),
              'line1': v.split('\n')[0][:100]}
json.dump(man, open(OUT+'new/MANIFEST.json','w'), indent=1, ensure_ascii=False)
for k, v in man.items(): print(k, v['chars'], v['sha256'][:12])
