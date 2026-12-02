#!/usr/bin/env python3
"""Build TT SPEED v1 header + footer Code Injection and the page bundles.
Inputs: the live header/footer injection text captured 2026-11-22 (backup/).
Outputs (this folder): header-injection-v-speed1.html, footer-injection-v-speed1.html,
and tt-live site-pages/home-v1.js, shop-v1.js (written to OUTDIR/site-pages/)."""
import re, sys, json, os, hashlib
ASSET = sys.argv[1]            # tt-live commit with the media (jsDelivr pinned)
PAGES = sys.argv[2]            # tt-live commit that will hold site-pages/*.js ('PENDING' on first pass)
OUT = os.path.dirname(os.path.abspath(__file__))
BK = '/workspace/site-optimize/backup/'
H = open(BK+'header-injection-live-20261122.html', encoding='utf-8').read().split('\n')
F = open(BK+'footer-injection-live-20261122.html', encoding='utf-8').read().split('\n')
JD = 'https://cdn.jsdelivr.net/gh/TherapyToaster/tt-live@%s/' % ASSET

def rng(L, start_marker, end_marker, end_inclusive=True):
    a = [i for i, l in enumerate(L) if start_marker in l]
    assert len(a) == 1, (start_marker, a)
    a = a[0]
    b = [i for i, l in enumerate(L) if i >= a and end_marker in l]
    assert b, end_marker
    return a, b[0]

def seg(L, a, b):
    return '\n'.join(L[a:b+1])

def must(s, old, new, n=1):
    assert s.count(old) == n, (old[:70], s.count(old)); return s.replace(old, new)

TOKEN = re.compile(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->)', re.S)
def strip_comments(t):
    """Drop long descriptive HTML comments (outside script/style). Keep short markers (<=90 chars)."""
    out = []
    for p in TOKEN.split(t):
        if p.startswith('<!--') and p.endswith('-->'):
            if len(p) > 90 or '\n' in p:
                continue
        out.append(p)
    r = ''.join(out)
    return re.sub(r'\n{3,}', '\n\n', r)

def parts_of(t):
    """split a block into ordered parts for the bundle: style / script / html"""
    res = []
    for p in TOKEN.split(t):
        if not p.strip(): continue
        if p.startswith('<!--'): continue
        m = re.match(r'<(script|style)\b([^>]*)>(.*)</\1>$', p, re.S)
        if m:
            attrs = dict(re.findall(r'([a-zA-Z_:-]+)="([^"]*)"', m.group(2)))
            assert 'src' not in attrs, 'external script inside moved block'
            res.append({'t': m.group(1), 'a': attrs, 'c': m.group(3)})
        else:
            res.append({'t': 'html', 'c': p.strip()})
    return res

# ---------------- footer ----------------
fa = {}
def F_r(k, s, e): fa[k] = rng(F, s, e)
F_r('vc', 'Therapy Toaster view counter v5', '/Therapy Toaster view counter')
F_r('t404', 'TT404 v1: homepage', '<!-- TT DONT ROW v2'); fa['t404'] = (fa['t404'][0], fa['t404'][1]-1)
F_r('dontrow', '<!-- TT DONT ROW v2', '<!-- TT header video v2'); fa['dontrow'] = (fa['dontrow'][0], fa['dontrow'][1]-1)
F_r('hvid', '<!-- TT header video v2', '<!-- /TT header video v2 -->')
F_r('dont', "<!-- TT DON'T CLICK v3", "<!-- /TT DON'T CLICK v3 -->")
F_r('title3', '<!-- TT TITLE 3-LINE v1', '<!-- /TT TITLE 3-LINE v1 -->')
F_r('pa', '<!-- TT PERSIST AUDIO v1', '<!-- /TT PERSIST AUDIO v1 -->')
F_r('blackr', '<!-- TT BLACK R v1', '<!-- /TT BLACK R v1 -->')
F_r('theme', '<!-- TT FOOTER THEME START -->', '<!-- TT FOOTER THEME END -->')
F_r('unhide', '<!-- TT EDITOR UNHIDE v1 START -->', '<!-- TT EDITOR UNHIDE v1 END -->')
F_r('prank', '<!-- TT PRANK404 v1 START -->', '<!-- TT PRANK404 v1 END -->')
F_r('arcintro', '<!-- TT ARCADE INTRO (v3', '<!-- TT FOOD RAIN v1 -->'); fa['arcintro'] = (fa['arcintro'][0], fa['arcintro'][1]-1)
F_r('rain1', '<!-- TT FOOD RAIN v1 -->', '<!-- /TT FOOD RAIN v1 -->')
F_r('band', '<!-- TT SHOP BAND vB graffiti', '<!-- /TT SHOP BAND vB graffiti -->')
F_r('blend', '<!-- TT SHOP BLEND IMGS v1 -->', '<!-- /TT SHOP BLEND IMGS v1 -->')
F_r('rain2', '<!-- TT FOOD RAIN v2', '<!-- /TT FOOD RAIN v2 -->')
hb = [i for i, l in enumerate(F) if 'site-header/header-bg.js?c=6e254d3&neon=A&sparks=1&nav=D&tv=1&bio=1' in l]
assert hb == [fa['rain2'][1]+1], hb
order = ['vc','t404','dontrow','hvid','dont','title3','pa','blackr','theme','unhide','prank','arcintro','rain1','band','blend','rain2']
# every line between line 1 (nav hide) and header-bg must belong to a block or be blank
cover = set()
for k in order:
    a, b = fa[k]; cover |= set(range(a, b+1))
for i in range(1, hb[0]):
    assert i in cover or not F[i].strip(), ('uncovered footer line', i+1, F[i][:80])

B = {k: seg(F, *fa[k]) for k in order}

# HVID: start on the long clip directly (TT FIXES used to swap 480-nozoom -> long after insert)
LV = 'https://therapytoaster.github.io/tt-live/header/therapytoaster-header-long.mp4'
LP = 'https://therapytoaster.github.io/tt-live/header/poster-long.jpg'
B['hvid'] = must(B['hvid'], 'var SRC="https://therapytoaster.github.io/tt-live/header/therapytoaster-header-480-nozoom.mp4";', 'var SRC="%s";' % LV)
B['hvid'] = must(B['hvid'], "fv.preload='none';fv.setAttribute('poster',POSTER);", "fv.preload='none';fv.setAttribute('poster','%s');" % LP)
B['hvid'] = must(B['hvid'], "    v.setAttribute('poster',POSTER);", "    v.setAttribute('poster','%s');" % LP)

# PERSIST AUDIO soft-nav list: /glitch-art is now /toasted-art; /cotys-space is retired
B['pa'] = must(B['pa'], "var NAV=['/','/about','/glitch-art','/my-one-of-a-kind','/music','/cotys-space','/stickdeath','/toaster-tanks','/skullz','/food-reviews','/insider-threat','/arcade'];",
                        "var NAV=['/','/about','/toasted-art','/my-one-of-a-kind','/music','/stickdeath','/toaster-tanks','/skullz','/food-reviews','/insider-threat','/arcade'];")

# PRANK404: smaller hosted photo, preloaded after the page has loaded (not during first paint)
B['prank'] = must(B['prank'], "var IMG_B='https://images.squarespace-cdn.com/content/6a9884b7f61a583fee1371eb/f3d00d68-10b1-48c6-8e38-dae30a4a7e84/tt-prank-b-upload.jpg';",
                              "var IMG_B='%sspeed/media/tt-prank-b-v2.jpg';" % JD)
B['prank'] = must(B['prank'], "if(IMG_B){var pre=new Image();pre.onerror=function(){IMG_B='';};pre.src=IMG_B;}",
                  "if(IMG_B){var ttpl=function(){setTimeout(function(){var pre=new Image();pre.onerror=function(){IMG_B='';};pre.src=IMG_B;},1500);};if(document.readyState==='complete')ttpl();else window.addEventListener('load',ttpl);}")

HOME_F = ['t404','dontrow','hvid','dont']
SHOP_F = ['band','blend']
DROP_F = ['rain1']

LOADER = ('<!-- TT PAGES v1: Home-only and Shop-only code lives in cached tt-live files -->\n'
 '<script id="tt-pages">(function(){var B="https://cdn.jsdelivr.net/gh/TherapyToaster/tt-live@%s/site-pages/",me=document.currentScript;'
 'window.__ttPagesAnchor=me;function p(){var x=(location.pathname||"/").toLowerCase().replace(/\\/+$/,"");return x===""||x==="/home"?"/":x;}'
 'function load(n){if(window["__ttp_"+n])return;window["__ttp_"+n]=1;var s=document.createElement("script");s.src=B+n+"-v1.js";s.async=false;'
 's.onerror=function(){window["__ttp_"+n]=0;};(me&&me.parentNode?me.parentNode:document.body).insertBefore(s,me&&me.parentNode?me:null);}'
 'var q=p(),b=document.body;if(q==="/"||(b&&b.classList.contains("homepage")))load("home");else if(q==="/shop")load("shop");'
 'document.addEventListener("ttpa:navigated",function(e){if(e&&e.detail&&e.detail.path==="/")load("home");});})();</script>') % PAGES

newF = [F[0]]
newF.append(strip_comments(B['vc']))
newF.append(LOADER)
for k in ['title3','pa','blackr','theme','unhide','prank','arcintro','rain2']:
    newF.append(strip_comments(B[k]))
newF += F[hb[0]:]
footer = '\n'.join(newF)

# ---------------- header ----------------
ha = {}
def H_r(k, s, e): ha[k] = rng(H, s, e)
H_r('share', '<!-- TT SHARE CARD v1', '<!-- /TT SHARE CARD v1 -->')
H_r('fixes', '<!-- TT FIXES v1', '<!-- /TT FIXES v1 -->')
H_r('guard', '<!-- TT ARCADE INTRO GUARD v1 -->', '<!-- /TT ARCADE INTRO GUARD v1 -->')
H_r('navfix', '<!-- TT NAV FOLDER FIX v1 -->', '<!-- /TT NAV FOLDER FIX v1 -->')
H_r('hat', '<!-- TT SHOP HIDE HAT v1 -->', '<!-- TT FLAT NAV v1 -->'); ha['hat'] = (ha['hat'][0], ha['hat'][1]-1)
H_r('flat', '<!-- TT FLAT NAV v1 -->', '<!-- TT ART BG v1 -->'); ha['flat'] = (ha['flat'][0], ha['flat'][1]-1)
H_r('artbg', '<!-- TT ART BG v1 -->', '<!-- TT HIDE GAMESGROK v1 -->'); ha['artbg'] = (ha['artbg'][0], ha['artbg'][1]-1)
H_r('gg', '<!-- TT HIDE GAMESGROK v1 -->', '<!-- TT HEADER CLIP ALL v1 -->'); ha['gg'] = (ha['gg'][0], ha['gg'][1]-1)
H_r('hca', '<!-- TT HEADER CLIP ALL v1 -->', '<!-- TT AREA54 MOVE v2 -->'); ha['hca'] = (ha['hca'][0], ha['hca'][1]-1)
H_r('a54', '<!-- TT AREA54 MOVE v2 -->', '<!-- TT SHOP NEW TEES v21 -->'); ha['a54'] = (ha['a54'][0], ha['a54'][1]-1)
H_r('tees', '<!-- TT SHOP NEW TEES v21 -->', '<!-- /TT SHOP NEW TEES v21 -->')
H_r('sfs', '<!-- TT SHOP FOOTER SWAP v2 -->', '<!-- /TT SHOP FOOTER SWAP v2 -->')
H_r('hbg', '<!-- TT HOME BG v1 -->', '<!-- /TT HOME BG v1 -->')
H_r('seo', '<!-- TT SEO LD v1 -->', '<!-- TT header tap-to-play OFF v1'); ha['seo'] = (ha['seo'][0], ha['seo'][1]-1)
H_r('tap', '<!-- TT header tap-to-play OFF v1', '<!-- /TT header tap-to-play OFF v1 -->')
H_r('fp', '<!-- TT HOME FIRST PAINT v1', '<!-- /TT HOME FIRST PAINT v1 -->')
horder = ['share','fixes','guard','navfix','hat','flat','artbg','gg','hca','a54','tees','sfs','hbg','seo','tap','fp']
cover = set()
for k in horder:
    a, b = ha[k]; cover |= set(range(a, b+1))
for i in range(len(H)):
    assert i in cover or not H[i].strip(), ('uncovered header line', i+1, H[i][:80])
HB = {k: seg(H, *ha[k]) for k in horder}

# FIXES: same swaps, but the page-wide observer runs at most once per frame
HB['fixes'] = must(HB['fixes'], 'new MutationObserver(function(){fix();}).observe(document.documentElement,{childList:true,subtree:true});',
                   'var ttq=0;new MutationObserver(function(){if(ttq)return;ttq=requestAnimationFrame(function(){ttq=0;fix();});}).observe(document.documentElement,{childList:true,subtree:true});')
# FLAT NAV: art folder goes straight to /toasted-art (was /glitch-art -> 301)
HB['flat'] = must(HB['flat'], '"mr-toastys-art":"/glitch-art"', '"mr-toastys-art":"/toasted-art"')
# HEADER CLIP ALL: start on the long clip directly
HB['hca'] = must(HB['hca'], 'var SRC="https://therapytoaster.github.io/tt-live/header/therapytoaster-header-480-nozoom.mp4";', 'var SRC="%s";' % LV)
HB['hca'] = must(HB['hca'], 'v.src=SRC;v.poster=POSTER;', "v.src=SRC;v.poster='%s';" % LP)
# SHOP NEW TEES v21 -> v22: the two mockup PNGs that 404 now use the products' real Shopify photos
HB['tees'] = must(HB['tees'], 'https://cdn.shopify.com/s/files/1/0787/6860/3190/files/hive-mind-skull-tee-mockup.png?v=1794050093',
                  'https://cdn.shopify.com/s/files/1/0787/6860/3190/files/unisex-staple-t-shirt-black-front-6af99e778f48f.jpg?v=1794743934&width=800')
HB['tees'] = must(HB['tees'], 'https://cdn.shopify.com/s/files/1/0787/6860/3190/files/golden-fracture-tee-mockup-v2.png?v=1794098049',
                  'https://cdn.shopify.com/s/files/1/0787/6860/3190/files/unisex-staple-t-shirt-black-front-6af9fe193f146.jpg?v=1794768416&width=800')

HOME_H = ['hbg']        # scripts move to home-v1.js, its <style> stays in the header
SHOP_H = ['tees','sfs']
DROP_H = ['artbg']

def keep_styles_only(t):
    return '\n'.join(p for p in TOKEN.findall(t) if p.startswith('<style'))

CLS = ('<link rel="preload" href="https://file.squarespace-cdn.com/content/v2/namespaces/fonts/libraries/sqsp/assets/965710dc-13da-459c-ae08-8c4637b44267/latin.woff2" as="font" type="font/woff2" crossorigin>\n'
 '<link rel="preload" href="https://file.squarespace-cdn.com/content/v2/namespaces/fonts/libraries/sqsp/assets/c8e5d1ad-81b6-48b9-a934-7d681ff1bd5d/latin.woff2" as="font" type="font/woff2" crossorigin>\n'
 '<link rel="preconnect" href="https://therapytoaster.github.io">\n'
 '<script id="tt-early-v1">(function(){var p=(location.pathname||"/").toLowerCase().replace(/\\/+$/,"");if(p!==""&&p!=="/home")return;var A="https://therapytoaster.github.io/tt-live/site-header/home-wall-v2-",m=window.matchMedia&&matchMedia("(max-width:767px)").matches;[[A+(m?"1200":"2400")+".webp","high"],[A+"fill.webp","low"]].forEach(function(x){var l=document.createElement("link");l.rel="preload";l.as="image";l.type="image/webp";l.href=x[0];l.setAttribute("fetchpriority",x[1]);document.head.appendChild(l);});})();</script>')

newH = []
for k in horder:
    if k in DROP_H: continue
    if k in HOME_H or k in SHOP_H:
        st = keep_styles_only(HB[k])
        if st: newH.append(st)
        continue
    newH.append(strip_comments(HB[k]))
header = CLS + '\n' + '\n'.join(x.strip('\n') for x in newH)

# ---------------- bundles ----------------
RUN = r'''(function(){var P=%s,A=window.__ttPagesAnchor,par=A&&A.parentNode?A.parentNode:document.body,ref=A&&A.parentNode?A:null;
var late=document.readyState!=='loading',done=document.readyState==='complete',dA=document.addEventListener,wA=window.addEventListener;
function soon(f,t){setTimeout(function(){try{f.call(t,new Event('DOMContentLoaded'));}catch(e){setTimeout(function(){throw e;});}},0);}
if(late){document.addEventListener=function(t,f,o){if(t==='DOMContentLoaded'){soon(f,document);return;}return dA.apply(this,arguments);};
window.addEventListener=function(t,f,o){if(t==='DOMContentLoaded'||(done&&t==='load')){soon(f,window);return;}return wA.apply(this,arguments);};}
try{for(var i=0;i<P.length;i++){var p=P[i],el;
if(p.t==='html'){var tp=document.createElement('template');tp.innerHTML=p.c;el=tp.content;par.insertBefore(el,ref);continue;}
el=document.createElement(p.t);for(var k in p.a)el.setAttribute(k,p.a[k]);
if(p.h){el.textContent=p.c;document.head.appendChild(el);continue;}
el.textContent=p.c;par.insertBefore(el,ref);}}
finally{if(late){try{delete document.addEventListener;delete window.addEventListener;}catch(e){}if(document.addEventListener!==dA)document.addEventListener=dA;if(window.addEventListener!==wA)window.addEventListener=wA;}}
})();
'''
def bundle(name, hkeys, fkeys):
    P = []
    for k in hkeys:                       # header blocks: scripts only (styles stayed in <head>)
        P += [p for p in parts_of(HB[k]) if p['t'] == 'script']
    for k in fkeys:
        P += parts_of(B[k])
    js = '/* TT PAGES v1: %s. Built from the 2026-11-22 Code Injection (blocks: %s). Loaded by <script id="tt-pages"> in the footer. */\n' % (name, ', '.join(hkeys+fkeys))
    js += RUN % json.dumps(P, ensure_ascii=False)
    return js

os.makedirs(OUT+'/site-pages', exist_ok=True)
open(OUT+'/site-pages/home-v1.js','w').write(bundle('Home', HOME_H, HOME_F))
open(OUT+'/site-pages/shop-v1.js','w').write(bundle('Shop', SHOP_H, SHOP_F))
open(OUT+'/header-injection-speed-v1.html','w').write(header)
open(OUT+'/footer-injection-speed-v1.html','w').write(footer)
def info(t): return '%d chars, %d utf16 units, %d lines, sha256 %s' % (len(t), len(t.encode('utf-16-le'))//2, t.count('\n')+1, hashlib.sha256(t.encode()).hexdigest())
print('header', info(header)); print('footer', info(footer))
for n in ['home','shop']:
    t = open(OUT+'/site-pages/%s-v1.js' % n).read(); print(n, info(t))
