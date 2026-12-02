#!/usr/bin/env python3
"""TT SPEED v1 - last step of the hourly Home patch chain (idempotent).
usage: python3 speed/apply_speed_v1.py IN OUT

1) Latest-from-Twitter embed: widgets.js loads only when the embed card is within
   ~600px of the screen (it sits inside the Choose-your-path Twitter tab), with a
   black + #FFD400 placeholder until Twitter renders it. The blockquote and its
   single TherapyToaster/status/<id> link are untouched (exactly-one check still holds).
2) Toasty's Arcade banner: slide/dot art (style="background-image:url(..)") becomes
   data-ttbg and is set when the banner is near the screen.
3) Visible wording: "My X Spaces" -> "My Twitter Spaces", "Spaces I host on X" -> "on Twitter".
4) http://ts.la -> https://ts.la
6) 404 tee mockups (Hive Mind, Golden Fracture) -> Shopify product photos
5) ttfme-place: drop the retired #ttcb (Cyber_Boy) handling; merch strip placement unchanged.
Never touches the TT48 markers or the status link.
"""
import re, sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
n0 = s.count('TherapyToaster/status/')

# 1) lazy widgets.js
OLD_W = '<script async src="https://platform.twitter.com/widgets.js"></script>'
LAZY_W = ('<style id="ttx-lazy-css">.ttx-tweet .twitter-tweet:not(.twitter-tweet-rendered){display:flex;align-items:center;justify-content:center;'
  'box-sizing:border-box;max-width:550px;min-height:220px;margin:0 auto!important;padding:18px;background:#000;border:2px solid #FFD400;border-radius:14px;'
  'color:#FFD400;font:700 15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;text-align:center}'
  '.ttx-tweet .twitter-tweet:not(.twitter-tweet-rendered)::before{content:"Loading the latest post from Twitter\\2026"}'
  '.ttx-tweet .twitter-tweet:not(.twitter-tweet-rendered) a{display:none}</style>'
  '<script id="ttx-lazy">(function(){if(window.__ttxLazy)return;window.__ttxLazy=1;'
  'function load(){if(window.twttr&&twttr.widgets){try{twttr.widgets.load();}catch(e){}return;}'
  'if(document.getElementById("ttx-wjs"))return;var s=document.createElement("script");s.id="ttx-wjs";s.async=true;s.src="https://platform.twitter.com/widgets.js";document.body.appendChild(s);}'
  'var t=document.querySelector(".ttx-tweet");if(!t||!("IntersectionObserver" in window)){load();return;}'
  'var io=new IntersectionObserver(function(es){for(var i=0;i<es.length;i++)if(es[i].isIntersecting){io.disconnect();load();return;}},{rootMargin:"600px 0px"});io.observe(t);})();</script>')
if 'id="ttx-lazy"' not in s:
    if s.count(OLD_W) == 1:
        s = s.replace(OLD_W, LAZY_W)
    else:
        print('note: widgets.js tag not found once (%d); lazy embed skipped' % s.count(OLD_W))

# 2) arcade banner art: lazy background images
A, B = '<!-- TT ARCADE BANNER v4 -->', '<!-- /TT ARCADE BANNER v4 -->'
a, b = s.find(A), s.find(B)
if a >= 0 and b > a:
    seg = s[a:b]
    seg2 = re.sub(r'(<span class="ab-(?:art|dot)[^"]*")\s+style="background-image:url\(([^)"]+)\)"', r'\1 data-ttbg="\2"', seg)
    if 'id="ttarcb-lazy"' not in seg2 and 'data-ttbg=' in seg2:
        seg2 += ('<script id="ttarcb-lazy">(function(){var a=document.getElementById("ttarcb");if(!a)return;'
                 'function go(){[].forEach.call(a.querySelectorAll("[data-ttbg]"),function(e){e.style.backgroundImage="url("+e.getAttribute("data-ttbg")+")";e.removeAttribute("data-ttbg");});}'
                 'if(!("IntersectionObserver" in window)){go();return;}var io=new IntersectionObserver(function(es){if(es[0]&&es[0].isIntersecting){io.disconnect();go();}},{rootMargin:"800px 0px"});io.observe(a);})();</script>')
    s = s[:a] + seg2 + s[b:]

# 3) wording
s = s.replace('🎙️ My X Spaces</h2>', '🎙️ My Twitter Spaces</h2>')
s = s.replace('Catch the Spaces I host on X:', 'Catch the Spaces I host on Twitter:')

# 4) https
s = s.replace('href="http://ts.la/', 'href="https://ts.la/')

# 5) ttfme-place without #ttcb
OLD_P = re.compile(r'<!-- ttfme-place v2:.*?-->\n<script id="ttfme-place">.*?</script>', re.S)
NEW_P = ('<!-- ttfme-place v3: Find me everywhere sits right after the Meet the Crew grid; the Wear the Signal strip (#ttmerch) goes right after it. -->\n'
 '<script id="ttfme-place">(function(){function place(){var c=document.querySelector("div.crew"),t=document.querySelector("div.tl"),m=document.getElementById("ttmerch");'
 'if(!c||!t||!c.parentNode||!t.parentNode)return;function vis(a,z){for(var n=a.nextElementSibling;n&&n!==z;n=n.nextElementSibling){if(n.tagName!=="STYLE"&&n.tagName!=="SCRIPT"&&n.tagName!=="LINK")return n;}return null;}'
 'var mid=vis(c,t);if(mid)c.parentNode.insertBefore(t,mid);if(m&&t.nextElementSibling!==m)t.parentNode.insertBefore(m,t.nextSibling);}'
 'place();if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",place);window.addEventListener("load",place);[0,50,250,500,1000].forEach(function(ms){setTimeout(place,ms);});})();</script>')
if 'ttfme-place v2:' in s:
    s, k = OLD_P.subn(NEW_P, s)

# 6) broken (404) tee mockups on Home -> real Shopify product photos
_F='https://cdn.shopify.com/s/files/1/0787/6860/3190/files/'
for old,new in [
  (_F+'hive-mind-skull-tee-mockup.png?v=1794050093', _F+'unisex-staple-t-shirt-black-front-6af99e778f48f.jpg?v=1794743934'),
  (_F+'golden-fracture-tee-mockup-v2.png?v=1794098049', _F+'unisex-staple-t-shirt-black-front-6af9fe193f146.jpg?v=1794768416')]:
    s = s.replace(old, new)

assert s.count('TherapyToaster/status/') == n0, 'status link count changed'
assert s.count('<!-- TT48 START -->') == s.count('<!-- TT48 END -->')
open(out, 'w', encoding='utf-8').write(s)
