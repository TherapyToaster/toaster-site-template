"""build2.py: /toasted-art page (ex-/glitch-art) = glitch-page/page-code.txt (v1, 58 pieces, untouched) + imports from imported.json
+ the v3 yellow/black theme with a calm left-to-right glitch scan sweep (step 6 below)
+ the v4 self-glitching TOASTED ART title (step 7 below).
New pieces go first (newest first), each with a small @account source tag. Lightbox gets a yellow 'View post on X' button.
Re-run after adding items to imported.json (keep them newest-first).
OUTPUT: page-code-v4.txt (OUT below). page-code-v3.txt / page-code-v2.txt are older builds kept only as a record; do not paste them.
See NOTE.md in this folder."""
import re,json,html
SRC='/workspace/glitch-page/page-code.txt'
s=open(SRC).read()
imp=json.load(open('/workspace/glitch-import/imported.json'))['items']
E=html.escape
def item(x):
    base=x['image_url'].split('?')[0]; ext=re.search(r'format=(\w+)',x['image_url']).group(1)
    u=lambda n:f'{base}?format={ext}&amp;name={n}'
    t=E(x['title']); acct=E(x['account'])
    return (f'<a class="tta-it tta-new" href="{u("large")}" data-i="0" data-w="{x["width"]}" data-h="{x["height"]}" data-post="{E(x["post_url"])}" '
            f'data-date="{E(x["date"])}" data-src="@{acct}" data-ph="1" data-file="{E(x["media_key_file"])}">'
            f'<img src="{u("small")}" srcset="{u("small")} 680w, {u("medium")} 1200w" sizes="(max-width:600px) 46vw, 200px" alt="{t}" '
            f'width="{x["width"]}" height="{x["height"]}" loading="lazy" decoding="async"><span class="tta-src">@{acct}</span><span class="tta-t">{t}</span></a>')
old=re.findall(r'<a class="tta-it[^"]*"',s); n_old=len(old); N=n_old+len(imp)
# 1) insert new items at the top of the grid
g='<div class="tta-grid">\n'; assert s.count(g)==1
s=s.replace(g,g+'\n'.join(item(x) for x in imp)+'\n',1)
# 2) renumber data-i in grid order
k=iter(range(N)); s=re.sub(r'(<a class="tta-it[^"]*" href="[^"]*" )data-i="\d+"',lambda m:m.group(1)+f'data-i="{next(k)}"',s)
# 3) counts
assert s.count(f'<b>{n_old}</b> glitch pieces')==1
s=s.replace(f'<b>{n_old}</b> glitch pieces',f'<b>{N}</b> glitch pieces',1)
s=s.replace('<!-- TT Glitch Art PAGE v1 (/glitch-art)',f'<!-- TT Toasted Art PAGE (/toasted-art): yellow/black theme + glitch sweep + glitching TOASTED ART title + All/Glitch/Alternative filters. {N} glitch pieces = {n_old} from v1 + {len(imp)} imported (glitch-import/build2.py). Primary URL /toasted-art.\n    ',1)
s=s.replace(f'({n_old} images, lightbox)',f'({n_old} images, lightbox) + imports',1)
# 4) CSS: source tag + X button
css='''#tt-art .tta-src{position:absolute;top:7px;left:7px;z-index:1;padding:2px 7px;border-radius:999px;background:#FFD400;color:#05070d;font-size:11px;font-weight:800;line-height:1.4;letter-spacing:.02em;box-shadow:-2px 0 0 rgba(0,229,255,.8),2px 0 0 rgba(176,0,0,.85);pointer-events:none;max-width:calc(100% - 14px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#tta-lb .tta-cm{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 12px}
#tta-lb .tta-xb{display:inline-flex;align-items:center;gap:6px;padding:7px 16px;border:2px solid #FFD400;border-radius:999px;background:#FFD400;color:#05070d!important;text-decoration:none!important;font-size:14px;font-weight:800;line-height:1.2;box-shadow:-3px 0 0 rgba(0,229,255,.75),3px 0 0 rgba(176,0,0,.85);transition:background .15s,color .15s}
#tta-lb .tta-xb:hover,#tta-lb .tta-xb:focus-visible{background:#000;color:#FFD400!important;outline:none}
#tta-lb .tta-xb[hidden]{display:none}
#tta-lb .tta-st{padding-bottom:116px}
@media (max-width:600px){#tta-lb .tta-st{padding-bottom:128px}#tta-lb .tta-p,#tta-lb .tta-n{bottom:80px}#tta-lb .tta-xb{font-size:13px;padding:6px 13px}}
'''
mark='@media (prefers-reduced-motion:reduce){#tt-art .tta-it'
assert s.count(mark)==1; s=s.replace(mark,css+mark,1)
# 5) JS: twimg-aware full-size URLs + caption with source tag and X button (hidden when no post)
oldfull="function full(a,w){return a.getAttribute('href').replace(/\\?format=\\d+w$/,'')+'?format='+w+'w';}"
newfull=("function full(a,w){var h=a.getAttribute('href');"
 "if(/pbs\\.twimg\\.com/.test(h))return h.replace(/([?&]name=)\\w+/,'$1'+(w>=2500?'orig':'large'));"
 "return h.replace(/\\?format=\\d+w$/,'')+'?format='+w+'w';}")
assert s.count(oldfull)==1; s=s.replace(oldfull,newfull,1)
oldcm="""cm.innerHTML=(d?esc(d):'')+(post?(d?' · ':'')+'<a href="'+esc(post)+'" target="_blank" rel="noopener">View post on X ↗</a>':'');"""
newcm="""var src=a.getAttribute('data-src'),meta=[src?'via '+esc(src):'',d?esc(d):''].filter(Boolean).join(' · ');
    cm.innerHTML=(meta?'<span>'+meta+'</span>':'')+'<a class="tta-xb" target="_blank" rel="noopener"'+(/^https:\\/\\/(x|twitter)\\.com\\//.test(post||'')?' href="'+esc(post)+'"':' hidden')+'>View post on Twitter ↗</a>';"""
assert s.count(oldcm)==1; s=s.replace(oldcm,newcm,1)
# 6) v3 THEME: yellow/black background (block + its Squarespace section) and a calm LEFT-TO-RIGHT glitch scan band.
#    Only background/overlay layers move (one direction, transform-only, pointer-events:none, clipped by #tt-gap overflow:hidden).
#    No content moves. prefers-reduced-motion -> no sweep. Animation pauses while the tab is hidden.
theme_css=r"""<style>/* TT v3 theme: yellow/black + left-to-right glitch sweep (inline; never Custom CSS) */
section.page-section:has(#tt-gap) .section-background,section.page-section:has(#tt-gap) .section-border{background:
 repeating-linear-gradient(0deg,rgba(0,0,0,.3) 0 1px,transparent 1px 3px),
 repeating-linear-gradient(-45deg,rgba(255,212,0,.085) 0 34px,transparent 34px 68px),
 linear-gradient(180deg,#0b0b06 0%,#050505 50%,#0b0b06 100%)!important}
section.page-section:has(#tt-gap){border-top:6px solid transparent;border-image:repeating-linear-gradient(-45deg,#FFD400 0 14px,#000 14px 28px) 6}
#tt-gap{background:
  repeating-linear-gradient(0deg,rgba(255,255,255,.03) 0 1px,transparent 1px 3px),
  linear-gradient(rgba(255,212,0,.055) 1px,transparent 1px) 0 0/44px 44px,
  linear-gradient(90deg,rgba(255,212,0,.055) 1px,transparent 1px) 0 0/44px 44px,
  linear-gradient(180deg,transparent 0 9%,rgba(255,212,0,.09) 9% 9.6%,transparent 9.6% 47%,rgba(255,212,0,.07) 47% 47.4%,transparent 47.4%),
  repeating-linear-gradient(-45deg,rgba(255,212,0,.04) 0 26px,transparent 26px 52px),
  radial-gradient(ellipse at 15% 0%,rgba(255,212,0,.2),transparent 55%),
  #050505!important}
#tt-gap>:not(.gx-fx):not(style):not(script){position:relative;z-index:1}
#tt-art{background:rgba(5,5,5,.8)}
#tt-gap .gx-fx{position:absolute;inset:0;z-index:0;overflow:hidden;pointer-events:none;border-radius:inherit;contain:strict}
#tt-gap .gx-trk{position:absolute;top:0;bottom:0;left:0;width:100%;transform:translate3d(0,0,0);will-change:transform;animation:gx-sweep 9s cubic-bezier(.45,.05,.55,.95) 1.2s infinite both}
#tt-gap .gx-band{position:absolute;top:0;bottom:0;right:100%;width:max(150px,24%);
 background:
  repeating-linear-gradient(0deg,rgba(0,0,0,.4) 0 1px,transparent 1px 3px),
  linear-gradient(90deg,transparent 0,rgba(0,229,255,.34) 5%,rgba(0,229,255,.06) 11%,rgba(255,212,0,.07) 22%,rgba(255,212,0,.2) 46%,rgba(255,212,0,.3) 52%,rgba(255,212,0,.2) 58%,rgba(255,212,0,.07) 80%,rgba(176,0,0,.1) 88%,rgba(255,40,40,.42) 95%,transparent 100%)}
#tt-gap .gx-band::before,#tt-gap .gx-band::after{content:"";position:absolute;top:0;bottom:0;left:18%;right:18%}
#tt-gap .gx-band::before{transform:translateX(26px);background:repeating-linear-gradient(180deg,transparent 0 53px,rgba(255,212,0,.5) 53px 57px,transparent 57px 131px,rgba(0,229,255,.38) 131px 133px,transparent 133px 211px,rgba(255,212,0,.32) 211px 218px,transparent 218px 307px)}
#tt-gap .gx-band::after{transform:translateX(-34px);background:repeating-linear-gradient(180deg,transparent 0 89px,rgba(255,40,40,.36) 89px 92px,transparent 92px 173px,rgba(255,212,0,.42) 173px 176px,transparent 176px 263px,rgba(0,0,0,.55) 263px 271px,transparent 271px 389px)}
#tt-gap .gx-edge{position:absolute;top:0;bottom:0;right:100%;width:2px;margin-right:-1px;background:linear-gradient(180deg,rgba(255,212,0,0),rgba(255,212,0,.75) 12%,rgba(255,212,0,.75) 88%,rgba(255,212,0,0));box-shadow:-3px 0 0 rgba(0,229,255,.45),3px 0 0 rgba(255,40,40,.45)}
@keyframes gx-sweep{0%{transform:translate3d(0,0,0)}48%{transform:translate3d(calc(100% + max(150px,24%)),0,0)}100%{transform:translate3d(calc(100% + max(150px,24%)),0,0)}}
#tt-gap.gx-paused .gx-trk{animation-play-state:paused}
#tta-lb.tta-gl img{animation:tta-gl2 .32s steps(3,end) 1}
@keyframes tta-gl2{0%{filter:drop-shadow(6px 0 rgba(176,0,0,.9)) drop-shadow(-6px 0 rgba(0,229,255,.8))}50%{filter:drop-shadow(-4px 0 rgba(176,0,0,.9)) drop-shadow(4px 0 rgba(0,229,255,.8))}100%{filter:none}}
@media (max-width:600px){#tt-gap .gx-band::before{transform:translateX(14px)}#tt-gap .gx-band::after{transform:translateX(-18px)}}
@media (prefers-reduced-motion:reduce){#tt-gap .gx-fx{display:none}#tta-lb.tta-gl img{animation:none}}
</style>
"""
theme_fx='<div class="gx-fx" aria-hidden="true"><div class="gx-trk"><i class="gx-band"></i><i class="gx-edge"></i></div></div>\n'
theme_js=("<script>(function(){var g=document.getElementById('tt-gap');if(!g||g.getAttribute('data-gx'))return;g.setAttribute('data-gx','1');"
 "function v(){g.classList.toggle('gx-paused',document.hidden);}document.addEventListener('visibilitychange',v);v();})();</script>\n")
gap='<div id="tt-gap">\n'; assert s.count(gap)==1
s=s.replace(gap,gap+theme_fx,1)
art='<div id="tt-art">'; assert s.count(art)==1   # theme CSS goes after the v1 styles so its overrides win
s=s.replace(art,theme_css+art,1)
end='<!-- /TT Glitch Art viewer v1 -->'; assert s.count(end)==1
s=s.replace(end,end+'\n'+theme_js.rstrip('\n'),1)
# 7) v4 TITLE: the GLITCH ART heading glitches itself. RGB-split copies (::before/::after from data-text) sit behind the text,
#    clip-path slice bands jump sideways in short bursts (offsets live only inside the clipped copy layers), brief opacity flicker +
#    a scanline-noise layer, and an occasional scramble of the aria-hidden copies that settles back to GLITCH ART.
#    The heading box itself never translates (no wobble), nothing blocks clicks, no layout shift (copies are absolutely positioned).
#    Paused while the tab is hidden (#tt-gap.gx-paused from step 6 + the script's own visibility handler).
#    prefers-reduced-motion -> static split, no scramble. The script is a window singleton: re-running it (soft navigation re-runs
#    inline scripts) stops the previous instance first, and timers stop themselves once the heading leaves the DOM.
title_css=r"""<style>/* TT v4: self-glitching TOASTED ART title (clip-path/transform/opacity only, inside clipped copy layers; the heading box never moves) */
#tt-gap .gap-h{--gk:1;isolation:isolate;animation:gt-flk 4.7s steps(1,end) 1.6s infinite}
#tt-gap .gap-h::before,#tt-gap .gap-h::after{content:attr(data-text);position:absolute;inset:0;z-index:-1;pointer-events:none;text-shadow:none;clip-path:inset(-20% -6%)}
#tt-gap .gap-h::before{color:#00e5ff;opacity:.8;transform:translateX(calc(var(--gk)*-4px));animation:gt-a 3.3s steps(1,end) .5s infinite}
#tt-gap .gap-h::after{color:#ff3030;opacity:.8;transform:translateX(calc(var(--gk)*4px));animation:gt-b 2.9s steps(1,end) 1.2s infinite}
#tt-gap .gap-h .s1{animation:gt-s1 3.7s steps(1,end) .9s infinite}
#tt-gap .gap-h .s2{animation:gt-s2 4.1s steps(1,end) 2.1s infinite}
#tt-gap .gap-h .s3{opacity:0;color:transparent;text-shadow:none;clip-path:inset(-20% -6%);
 background:repeating-linear-gradient(0deg,rgba(0,0,0,.9) 0 2px,rgba(255,255,255,.7) 2px 3px,transparent 3px 5px),linear-gradient(90deg,#FFD400,#fff 38%,#00e5ff 55%,#ff3030 72%,#FFD400);
 -webkit-background-clip:text;background-clip:text;animation:gt-nz 4.7s steps(1,end) 1.6s infinite}
@keyframes gt-a{0%{clip-path:inset(-20% -6%);transform:translateX(calc(var(--gk)*-4px))}
 62%{clip-path:inset(12% -6% 58% -6%);transform:translateX(calc(var(--gk)*-18px))}64%{clip-path:inset(46% -6% 30% -6%);transform:translateX(calc(var(--gk)*11px))}
 66.5%{clip-path:inset(72% -6% 4% -6%);transform:translateX(calc(var(--gk)*-9px))}69%,100%{clip-path:inset(-20% -6%);transform:translateX(calc(var(--gk)*-4px))}}
@keyframes gt-b{0%{clip-path:inset(-20% -6%);transform:translateX(calc(var(--gk)*4px))}
 40%{clip-path:inset(30% -6% 44% -6%);transform:translateX(calc(var(--gk)*16px))}42.5%{clip-path:inset(4% -6% 80% -6%);transform:translateX(calc(var(--gk)*-9px))}
 45%{clip-path:inset(62% -6% 12% -6%);transform:translateX(calc(var(--gk)*12px))}47.5%{clip-path:inset(-20% -6%);transform:translateX(calc(var(--gk)*4px))}
 85%{clip-path:inset(40% -6% 40% -6%);transform:translateX(calc(var(--gk)*-13px))}87%,100%{clip-path:inset(-20% -6%);transform:translateX(calc(var(--gk)*4px))}}
@keyframes gt-s1{0%{clip-path:inset(18% 0 62% 0);transform:translateX(calc(var(--gk)*-6px))}
 30%{clip-path:inset(8% 0 76% 0);transform:translateX(calc(var(--gk)*-24px))}32%{clip-path:inset(38% 0 44% 0);transform:translateX(calc(var(--gk)*19px))}
 34%{clip-path:inset(18% 0 62% 0);transform:translateX(calc(var(--gk)*-6px))}78%{clip-path:inset(68% 0 20% 0);transform:translateX(calc(var(--gk)*-14px))}
 80%,100%{clip-path:inset(18% 0 62% 0);transform:translateX(calc(var(--gk)*-6px))}}
@keyframes gt-s2{0%{clip-path:inset(64% 0 14% 0);transform:translateX(calc(var(--gk)*7px))}
 55%{clip-path:inset(52% 0 34% 0);transform:translateX(calc(var(--gk)*22px))}57%{clip-path:inset(22% 0 66% 0);transform:translateX(calc(var(--gk)*-16px))}
 59.5%{clip-path:inset(80% 0 6% 0);transform:translateX(calc(var(--gk)*10px))}62%,100%{clip-path:inset(64% 0 14% 0);transform:translateX(calc(var(--gk)*7px))}}
@keyframes gt-flk{0%{opacity:1}50%{opacity:.55}51%{opacity:1}52.5%{opacity:.78}53.5%,100%{opacity:1}}
@keyframes gt-nz{0%{opacity:0;clip-path:inset(-20% -6%)}49.5%{opacity:.85;clip-path:inset(18% -6% 34% -6%)}51%{opacity:0}52.5%{opacity:.7;clip-path:inset(55% -6% 10% -6%)}54.5%,100%{opacity:0;clip-path:inset(-20% -6%)}}
#tt-gap.gx-paused .gap-h,#tt-gap.gx-paused .gap-h::before,#tt-gap.gx-paused .gap-h::after,#tt-gap.gx-paused .gap-h span{animation-play-state:paused}
@media (max-width:600px){#tt-gap .gap-h{--gk:.5}}
@media (prefers-reduced-motion:reduce){#tt-gap .gap-h,#tt-gap .gap-h::before,#tt-gap .gap-h::after,#tt-gap .gap-h .s1,#tt-gap .gap-h .s2,#tt-gap .gap-h .s3{animation:none}}
</style>
"""
title_js=("<script>(function(){var W=window,K='__ttGlitchTitle',D=document;if(W[K]&&W[K].stop)W[K].stop();"
 "var h=D.querySelector('#tt-gap .gap-h');if(!h)return;"
 "var T='TOASTED ART',G='!<>/\\\\[]{}=+*#%?01ABCDEFGHKMNRSTXZ',L=[h.querySelector('.s1'),h.querySelector('.s2'),h.querySelector('.s3')],tm=0,iv=0,dead=0,api;"
 "function set(t){h.setAttribute('data-text',t);for(var i=0;i<L.length;i++)if(L[i])L[i].textContent=t;}"
 "function rm(){return !!(W.matchMedia&&W.matchMedia('(prefers-reduced-motion: reduce)').matches);}"
 "function halt(){clearTimeout(tm);clearInterval(iv);tm=iv=0;set(T);}"
 "function stop(){dead=1;halt();D.removeEventListener('visibilitychange',vis);if(W[K]===api)W[K]=null;}"
 "function ok(){if(dead)return false;if(!h.isConnected){stop();return false;}return true;}"
 "function sched(){clearTimeout(tm);tm=setTimeout(burst,5500+Math.random()*5000);}"
 "function burst(){tm=0;if(!ok())return;if(D.hidden||rm())return sched();var f=0,n=12;clearInterval(iv);"
 "iv=setInterval(function(){if(!ok())return;f++;var k=Math.floor(f/n*T.length),o='';"
 "for(var i=0;i<T.length;i++)o+=(i<k||T[i]===' ')?T[i]:G.charAt(Math.floor(Math.random()*G.length));"
 "if(f>=n){clearInterval(iv);iv=0;set(T);sched();}else set(o);},55);}"
 "function vis(){if(!ok())return;if(D.hidden)halt();else if(!tm&&!iv)sched();}"
 "api={stop:stop,el:h};W[K]=api;D.addEventListener('visibilitychange',vis);set(T);sched();})();</script>\n")
h1o='<h1 class="gap-h" aria-label="Glitch Art">GLITCH ART<span class="s1" aria-hidden="true">GLITCH ART</span><span class="s2" aria-hidden="true">GLITCH ART</span></h1>'
h1n='<h1 class="gap-h" aria-label="Toasted Art" data-text="TOASTED ART">TOASTED ART<span class="s1" aria-hidden="true">TOASTED ART</span><span class="s2" aria-hidden="true">TOASTED ART</span><span class="s3" aria-hidden="true">TOASTED ART</span></h1>'
assert s.count(h1o)==1; s=s.replace(h1o,h1n,1)
s=s.replace(art,title_css+art,1)    # after the v3 theme CSS
s=s.replace(end+'\n'+theme_js.rstrip('\n'),end+'\n'+theme_js+title_js.rstrip('\n'),1)

# 8) ALTERNATIVE ART (added 2026-10-22): a separate section from alt-art.json (user-supplied, NOT from X scans).
#    Lives inside #tt-art after the glitch grid so it shares the card CSS + lightbox, but is NOT counted in the glitch piece count,
#    and the viewer browses each grid on its own (counter "n / 5" inside Alternative Art). Images: GitHub Pages (TherapyToaster/tt-live/alt-art/).
#    The daily routine never edits alt-art.json; it survives every build2.py run. Add/remove alt pieces only by editing alt-art.json.
import os
ALT='/workspace/glitch-import/alt-art.json'
alt=json.load(open(ALT))['items'] if os.path.exists(ALT) else []
oldbind="items.forEach(function(a,i){a.addEventListener('click',function(e){if(e.button||e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();open(i);});});"
newbind=("[].forEach.call(root.querySelectorAll('.tta-grid'),function(g){var grp=[].slice.call(g.querySelectorAll('.tta-it'));"
 "grp.forEach(function(a,i){a.addEventListener('click',function(e){if(e.button||e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();items=grp;N=grp.length;open(i);});});});")
assert s.count(oldbind)==1; s=s.replace(oldbind,newbind,1)
oldf="function full(a,w){var h=a.getAttribute('href');"
assert s.count(oldf)==1; s=s.replace(oldf,oldf+"if(a.hasAttribute('data-alt'))return h;",1)
if alt:
    def aitem(i,x):
        t=E(x['title'])
        return (f'<a class="tta-it tta-alt" href="{E(x["full_url"])}" data-i="{i}" data-alt="1" data-w="{x["width"]}" data-h="{x["height"]}" data-src="Alternative Art">'
                f'<img src="{E(x["thumb_url"])}" alt="{t}" width="{x["width"]}" height="{x["height"]}" loading="lazy" decoding="async">'
                f'<span class="tta-t">{t}</span></a>')
    sec=('<section class="tta-altsec" aria-labelledby="tta-alt-h">\n'
         '<h2 id="tta-alt-h" class="tta-alt-h" data-text="ALTERNATIVE">ALTERNATIVE</h2>\n'
         f'<p class="tta-alt-s"><b>{len(alt)}</b> alternative pieces · tap any piece to open the viewer</p>\n'
         '<div class="tta-grid tta-alt-grid">\n'+'\n'.join(aitem(i,x) for i,x in enumerate(alt))+'\n</div>\n</section>\n')
    gend='</div>\n</div>\n<script>(function(){\n  var root=document.getElementById(\'tt-art\')'
    assert s.count(gend)==1; s=s.replace(gend,'</div>\n'+sec+'</div>\n<script>(function(){\n  var root=document.getElementById(\'tt-art\')',1)
    acss=r"""<style>/* TT Alternative Art section (static: no shake/jitter) */
#tt-art .tta-altsec{margin:46px 0 4px;padding:30px 0 0;position:relative;border-top:6px solid transparent;border-image:repeating-linear-gradient(-45deg,#FFD400 0 14px,#000 14px 28px) 6}
#tt-art .tta-alt-h{position:relative;margin:0 0 6px;text-align:center;font-family:inherit;font-weight:900;letter-spacing:.06em;line-height:1;font-size:clamp(32px,6.5vw,72px);color:#FFD400;
 text-shadow:-3px 0 rgba(0,229,255,.85),3px 0 rgba(176,0,0,.9)}
#tt-art .tta-alt-h::before,#tt-art .tta-alt-h::after{content:attr(data-text);position:absolute;inset:0;pointer-events:none;opacity:.6}
#tt-art .tta-alt-h::before{color:#00e5ff;clip-path:inset(20% 0 60% 0);transform:translateX(-5px)}
#tt-art .tta-alt-h::after{color:#ff3030;clip-path:inset(62% 0 16% 0);transform:translateX(6px)}
#tt-art .tta-alt-s{margin:0 auto 22px;text-align:center;color:#dee3de;font-size:15px;opacity:.9}
#tt-art .tta-alt-s b{background:#FFD400;color:#000;padding:1px 7px;border-radius:4px}
#tt-art .tta-alt{border-color:#FFD400;box-shadow:-3px 0 0 rgba(0,229,255,.45),3px 0 0 rgba(176,0,0,.5)}
@media (max-width:600px){#tt-art .tta-altsec{margin-top:30px;padding-top:22px}#tt-art .tta-alt-h::before{transform:translateX(-3px)}#tt-art .tta-alt-h::after{transform:translateX(3px)}}
</style>
"""
    s=s.replace(art,acss+art,1)

# 9) TOASTED ART unify (2026-11-09): filters + combined subtitle; keep alt section.
#    Applied after alt injection so every rebuild matches /workspace/toasted-art/page-code-v67 branding.
n_alt = len(alt)
total = N + n_alt
old_sub = f'<p class="tta-sub"><b>{N}</b> glitch pieces by Mr. Toasty · tap any piece to open the viewer · ←/→ to browse</p>\n<div class="tta-grid">'
new_sub = (
    f'<p class="tta-sub"><b>{total}</b> toasted pieces by Mr. Toasty · <b>{N}</b> glitch · <b>{n_alt}</b> alternative · tap any piece to open the viewer · ←/→ to browse</p>\n'
    '<nav class="tta-filters" aria-label="Filter art" role="tablist">\n'
    '<button type="button" class="tta-f is-on" data-f="all" role="tab" aria-selected="true">All</button>\n'
    '<button type="button" class="tta-f" data-f="glitch" role="tab" aria-selected="false">Glitch</button>\n'
    '<button type="button" class="tta-f" data-f="alt" role="tab" aria-selected="false">Alternative</button>\n'
    '</nav>\n'
    '<div class="tta-grid tta-glitch-grid" data-kind="glitch">'
)
if s.count(old_sub) == 1:
    s = s.replace(old_sub, new_sub, 1)
else:
    # fallback: already toasted or unexpected
    pass
filter_css = r"""<style>/* TT Toasted Art filters */
#tt-art .tta-filters{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:0 0 22px}
#tt-art .tta-f{appearance:none;border:2px solid #FFD400;background:transparent;color:#FFD400;font:inherit;font-weight:800;letter-spacing:.04em;text-transform:uppercase;font-size:13px;padding:8px 16px;border-radius:999px;cursor:pointer;box-shadow:-2px 0 0 rgba(0,229,255,.45),2px 0 0 rgba(176,0,0,.5)}
#tt-art .tta-f:hover,#tt-art .tta-f:focus-visible{background:rgba(255,212,0,.12);outline:none}
#tt-art .tta-f.is-on{background:#FFD400;color:#000;box-shadow:none}
#tt-art.is-f-glitch .tta-altsec{display:none!important}
#tt-art.is-f-alt .tta-glitch-grid{display:none!important}
#tt-art.is-f-alt .tta-altsec{margin-top:8px;padding-top:0;border-top:0;border-image:none}
@media (max-width:600px){#tt-art .tta-f{font-size:12px;padding:7px 12px;gap:8px}}
</style>
"""
if 'TT Toasted Art filters' not in s:
    needle = '<div id="tt-art">'
    assert s.count(needle) == 1
    s = s.replace(needle, filter_css + needle, 1)
filter_js = """<script>(function(){var root=document.getElementById('tt-art');if(!root)return;var nav=root.querySelector('.tta-filters');if(!nav||nav.getAttribute('data-ready'))return;nav.setAttribute('data-ready','1');
function setF(f){root.classList.remove('is-f-glitch','is-f-alt');if(f==='glitch')root.classList.add('is-f-glitch');if(f==='alt')root.classList.add('is-f-alt');
[].forEach.call(nav.querySelectorAll('.tta-f'),function(b){var on=b.getAttribute('data-f')===f;b.classList.toggle('is-on',on);b.setAttribute('aria-selected',on?'true':'false');});}
nav.addEventListener('click',function(e){var b=e.target.closest('.tta-f');if(!b||!nav.contains(b))return;setF(b.getAttribute('data-f')||'all');});
})();</script>
"""
end_mark = '<!-- /TT Glitch Art viewer v1 -->'
if filter_js.strip() not in s and s.count(end_mark) == 1:
    s = s.replace(end_mark, filter_js + end_mark, 1)
    s = s.replace(end_mark, '<!-- /TT Glitch Art viewer v1 (Toasted Art; marker kept for build2 compatibility) -->', 1)


OUT='/workspace/glitch-import/page-code-v4.txt'
open(OUT,'w',encoding='utf-8',newline='').write(s)
import hashlib
print('alt',len(alt),'pieces',N,'imported',len(imp),'UTF-16 units',len(s.encode('utf-16-le'))//2,'sha256',hashlib.sha256(s.encode()).hexdigest())
print('wrote',OUT)
