# Proposed patch (Oct 21, 2026), NOT shipped: Home "LIVE NOW on Twitter Spaces" banner, pinned (sticky) at the very
# top of the page, visible ONLY while @TherapyToaster (id 215425902) has a live Space. The browser cannot call the
# Twitter API (needs a secret token, no CORS) and spacesdashboard.com has no CORS/JSON, so the page polls a small public
# JSON status file (written by a scheduled server-side check, see check_space.py / workflow) every 60s:
#   {"live":true,"id":"1Dx...","title":"...","url":"https://twitter.com/i/spaces/1Dx...","updated":"2026-10-21T04:25:00Z"}
# Banner hides if live!=true, fetch fails, or "updated" is older than 15 min (stale checker => never stuck "live").
# Preview/QA: add ?ttlive=1 to the page URL to force the live state. Polling pauses while the tab is hidden.
# Idempotent (marker: ttlive-bar). Prepends to the top of the Home code block.
# usage: python3 apply_live_banner.py SRC OUT STATUS_URL
import sys, json
src,out,url=sys.argv[1],sys.argv[2],sys.argv[3]
assert url.startswith('https://'), 'STATUS_URL must be https'
d=open(src,encoding='utf-8').read()
if 'ttlive-bar' not in d:
    CSS=('<style id="ttlive-css">/* ttlive-bar v1: LIVE on Twitter Spaces */\n'
     '#ttlive-bar{position:sticky;top:0;z-index:2147483100;display:none;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;'
     'padding:10px 16px;background:#FFD400;color:#000!important;text-decoration:none!important;font-family:inherit;font-weight:800;'
     'letter-spacing:.06em;text-transform:uppercase;font-size:15px;line-height:1.2;border-bottom:3px solid #000;'
     'box-shadow:0 3px 0 rgba(0,255,255,.85),0 6px 0 rgba(176,0,0,.85)}\n'
     '#ttlive-bar.on{display:flex}\n'
     '#ttlive-bar .tl-t{text-shadow:-2px 0 rgba(0,255,255,.9),2px 0 rgba(176,0,0,.9)}\n'
     '#ttlive-bar .tl-dot{width:12px;height:12px;border-radius:50%;background:#e00000;box-shadow:0 0 0 0 rgba(224,0,0,.7);animation:ttlivep 1.6s ease-in-out infinite;flex:none}\n'
     '#ttlive-bar .tl-n{font-weight:600;text-transform:none;letter-spacing:0;max-width:40ch;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n'
     '#ttlive-bar .tl-go{background:#000;color:#FFD400;padding:6px 12px;border-radius:999px;font-size:13px;box-shadow:-2px 0 #0ff,2px 0 #b00000}\n'
     '#ttlive-bar:hover .tl-go,#ttlive-bar:focus-visible .tl-go{background:#fff;color:#000}\n'
     '#ttlive-bar:focus-visible{outline:3px solid #000;outline-offset:-6px}\n'
     '@keyframes ttlivep{0%,100%{opacity:1;box-shadow:0 0 0 0 rgba(224,0,0,.6)}50%{opacity:.55;box-shadow:0 0 0 6px rgba(224,0,0,0)}}\n'
     '@media (max-width:600px){#ttlive-bar{font-size:13px;gap:8px;padding:8px 10px}#ttlive-bar .tl-n{display:none}}\n'
     '@media (prefers-reduced-motion:reduce){#ttlive-bar .tl-dot{animation:none}}\n'
     '</style>\n')
    EL=('<a id="ttlive-bar" href="https://spacesdashboard.com/u/TherapyToaster" target="_blank" rel="noopener" aria-live="polite">'
        '<span class="tl-dot" aria-hidden="true"></span><span class="tl-t">LIVE NOW on Twitter Spaces</span>'
        '<span class="tl-n"></span><span class="tl-go">Join &#8599;</span></a>\n')
    JS=('<script>/* ttlive-bar */(function(){var U='+json.dumps(url)+',FB="https://spacesdashboard.com/u/TherapyToaster";\n'
        'var b=document.getElementById("ttlive-bar");if(!b)return;try{document.body.insertBefore(b,document.body.firstChild)}catch(e){}\n'
        'var n=b.querySelector(".tl-n"),F=/[?&]ttlive=1/.test(location.search);\n'
        'function set(j){var on=!!(j&&j.live===true);if(on&&!F){var t=Date.parse(j.updated||"");if(!(t>0)||Date.now()-t>9e5)on=false}\n'
        'if(on){var h=j.url||(j.id?"https://twitter.com/i/spaces/"+encodeURIComponent(j.id):FB);if(!/^https:\\/\\//.test(h))h=FB;b.href=h;n.textContent=j.title?"\\u201C"+j.title+"\\u201D":""}\n'
        'b.classList.toggle("on",on)}\n'
        'function poll(){if(F){set({live:true,title:"Live with TherapyToaster"});return}if(document.hidden)return;\n'
        'fetch(U+(U.indexOf("?")<0?"?":"&")+"t="+Date.now(),{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(set,function(){set(null)})}\n'
        'poll();setInterval(poll,60000);document.addEventListener("visibilitychange",function(){if(!document.hidden)poll()})})();</script>\n')
    d=CSS+EL+JS+d
open(out,'w',encoding='utf-8').write(d)
print('ok','patched' if 'ttlive-bar' in d else 'noop')
