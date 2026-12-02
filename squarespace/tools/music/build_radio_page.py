#!/usr/bin/env python3
"""Build the TOASTER RADIO Squarespace Code-block page from tracks.json.

  python3 build.py            # regenerate page-code-v3.txt (+ home-teaser-with-player.txt) from tracks.json + top10.json
  python3 build.py --fetch    # first refresh tracks.json (Suno public profile API) and top10.json (YouTube oEmbed), then build

Pinned main track: tracks.json "pinned_id" (default PINNED_ID below) is shown first with a "★ MAIN TRACK" badge and is
the featured track + the home mini-player song. It survives --fetch; if it is unlisted (not in the public profile list)
it is fetched by id from the public clip endpoint /api/clip/<id> and kept with "unlisted": true.

Data source (public, unauthenticated): https://studio-api.prod.suno.com/api/profiles/<handle>?page=N&clips_sort_by=created_at
(fallback: the Next.js flight JSON embedded in https://suno.com/@<handle>).
Playback: Suno's public `audio_url` is masked ("/api/forbidden") and cdn1.suno.ai/<id>.mp3 returns 403, so the player
uses the public cdn1.suno.ai/<id>.mp4 (H.264 + AAC, Access-Control-Allow-Origin: *) in an <audio> element.
If a file fails to load, the player swaps in Suno's official embed iframe (suno.com/embed/<id>) for that track.
"""
import json, sys, os, re, html, urllib.request, urllib.error, urllib.parse
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
HANDLE = 'therapytoaster'
PINNED_ID = '9ce7aece-669c-4791-bdd2-ff7ccf2d44a3'          # "Four Handles, One Toaster" (take 1)
PINNED_SHARE = 'https://suno.com/s/g3ykcyEDp2bI0wgl'           # share link Coty gave; 307 -> /song/<PINNED_ID>
OUT = 'page-code-v3.txt'
TOP10 = 'top10.json'   # Coty's Top 10 YouTube videos (ordered ids); titles/channels from YouTube oEmbed
TEASER_SRC = '/workspace/glitch-import/home-teaser-65.txt'      # live home Glitch Art teaser block content (unchanged prefix)
TEASER_OUT = 'home-teaser-with-player.txt'
TEASER_PRIME_SRC = '/workspace/glitch-import/home-teaser-prime.txt'   # PRIME PIECE teaser (LIVE base since 2026-10-18, see prime-art/NOTE.md)
TEASER_PRIME_OUT = '/workspace/prime-art/home-teaser-prime-with-player.txt'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json,text/html'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8')

def norm(c, order):
    md = c.get('metadata') or {}
    cid = c['id']
    return {
        'id': cid,
        'title': (c.get('title') or 'Untitled').strip(),
        'url': f'https://suno.com/song/{cid}',
        'embed': f'https://suno.com/embed/{cid}',
        'audio': c.get('video_url') or f'https://cdn1.suno.ai/{cid}.mp4',
        'audio_note': 'cdn1 mp4 (AAC audio track); API audio_url is masked',
        'api_audio_url': c.get('audio_url'),
        'media_urls': [m.get('url') for m in (c.get('media_urls') or [])],
        'cover': c.get('image_large_url') or c.get('image_url'),
        'cover_small': c.get('image_url') or c.get('image_large_url'),
        'duration': round(float(md.get('duration') or 0), 2),
        'api_duration': md.get('duration'),
        'plays': c.get('play_count'),
        'likes': c.get('upvote_count'),
        'created_at': c.get('created_at'),
        'tags': c.get('display_tags') or '',
        'model': c.get('major_model_version'),
        'public': c.get('is_public', True),
        'api_order': order,
    }

def resolve_share(url):
    """suno.com/s/<code> -> song id via the redirect Location header (public, no login)."""
    class NoRedir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    op = urllib.request.build_opener(NoRedir)
    try:
        op.open(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=20)
    except urllib.error.HTTPError as e:
        m = re.search(r'/song/([0-9a-f-]{36})', e.headers.get('Location', ''))
        if m: return m.group(1)
    return None

def fetch():
    try:
        old = json.load(open(os.path.join(HERE, 'tracks.json')))
    except Exception:
        old = {}
    pinned_share = old.get('pinned_share') or PINNED_SHARE
    pinned_id = old.get('pinned_id') or (resolve_share(pinned_share) if pinned_share != PINNED_SHARE else PINNED_ID)
    clips, prof = [], None
    try:
        page = 1
        while True:
            d = json.loads(get(f'https://studio-api.prod.suno.com/api/profiles/{HANDLE}?page={page}&playlists_sort_by=created_at&clips_sort_by=created_at'))
            prof = prof or d
            got = d.get('clips') or []
            clips += got
            if not got or len(clips) >= int(d.get('num_total_clips') or 0) or page > 50:
                break
            page += 1
        method = 'studio-api.prod.suno.com/api/profiles (public JSON)'
    except Exception as e:
        print('profile API failed, falling back to page JSON:', e)
        s = get(f'https://suno.com/@{HANDLE}')
        chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', s, re.S)
        txt = ''.join(json.loads('"' + c + '"') for c in chunks)
        dec, seen = json.JSONDecoder(), {}
        for m in re.finditer(r'\{"status":"complete","title"', txt):
            try:
                o, _ = dec.raw_decode(txt, m.start())
                if o.get('handle', HANDLE) == HANDLE: seen.setdefault(o['id'], o)
            except Exception:
                pass
        clips = list(seen.values())
        method = 'suno.com/@handle embedded Next.js flight JSON'
    tracks = [norm(c, i) for i, c in enumerate(clips) if c.get('is_public', True) and c.get('status', 'complete') == 'complete']
    if pinned_id and pinned_id not in {t['id'] for t in tracks}:
        try:   # unlisted / not on the public profile list: fetch the single clip by id (public endpoint)
            c = json.loads(get(f'https://studio-api.prod.suno.com/api/clip/{pinned_id}'))
            t = norm(c, -1); t['unlisted'] = True; tracks.append(t)
        except Exception as e:
            print('pinned clip fetch failed; keeping previous entry if any:', e)
            tracks += [t for t in old.get('tracks', []) if t.get('id') == pinned_id]
    for t in tracks:  # Suno's metadata duration can be stale; measure the actual file when ffprobe is available
        try:
            import subprocess
            d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', t['audio']],
                               capture_output=True, text=True, timeout=60).stdout.strip()
            if d: t['duration'] = round(float(d), 2)
        except Exception:
            pass
    out = {
        'handle': HANDLE,
        'profile_url': f'https://suno.com/@{HANDLE}',
        'display_name': (prof or {}).get('display_name', 'TherapyToaster'),
        'avatar': (prof or {}).get('avatar_image_url'),
        'stats': (prof or {}).get('stats'),
        'fetched_at': datetime.now().astimezone().isoformat(timespec='seconds'),
        'method': method,
        'pinned_id': pinned_id,
        'pinned_share': pinned_share,
        'tracks': tracks,
    }
    json.dump(out, open(os.path.join(HERE, 'tracks.json'), 'w'), indent=2, ensure_ascii=False)
    print(f'tracks.json: {len(tracks)} tracks via {method}')

def fetch_top10():
    """Refresh titles/channels for the ordered ids in top10.json via YouTube oEmbed (never invents titles)."""
    p = os.path.join(HERE, TOP10)
    d = json.load(open(p))
    prev = {v['id']: v for v in d.get('videos', [])}
    vids = []
    for r, vid in enumerate(d['ids'], 1):
        v = {'rank': r, 'id': vid, 'url': f'https://www.youtube.com/watch?v={vid}', 'thumb': f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'}
        try:
            o = json.loads(get('https://www.youtube.com/oembed?url=' + urllib.parse.quote(v['url'], safe='') + '&format=json'))
            v.update(title=o['title'], channel=o['author_name'], channel_url=o.get('author_url'), ok=True)
        except Exception as ex:   # 401 = embedding disabled, 404/400 = private/removed
            old = prev.get(vid, {})
            v.update(title=old.get('title'), channel=old.get('channel'), channel_url=old.get('channel_url'), ok=False, error=str(ex))
            print('oEmbed failed', vid, ex)
        vids.append(v)
    d['videos'] = vids
    d['fetched_at'] = datetime.now().astimezone().isoformat(timespec='seconds')
    json.dump(d, open(p, 'w'), indent=2, ensure_ascii=False)
    print(f'{TOP10}: {sum(v["ok"] for v in vids)}/{len(vids)} resolved via oEmbed')

def top10_html(e):
    p = os.path.join(HERE, TOP10)
    if not os.path.exists(p): return ''
    vids = [v for v in json.load(open(p)).get('videos', []) if v.get('title')]   # skip ids with no real title
    if not vids: return ''
    cards = []
    for v in vids:
        cards.append(f'''<li class="tv-card"><button type="button" class="tv-hit" data-v="{e(v['id'])}" data-r="{v['rank']}" data-t="{e(v['title'])}" aria-label="Play #{v['rank']}: {e(v['title'])}">
<span class="tv-th"><img src="{e(v['thumb'])}" alt="" loading="lazy" decoding="async" width="480" height="270"><span class="tv-rk">#{v['rank']}</span><span class="tv-pi" aria-hidden="true"></span></span>
<span class="tv-t">{e(v['title'])}</span><span class="tv-ch">{e(v.get('channel') or '')}</span></button>
<a class="tv-yt" href="{e(v['url'])}" target="_blank" rel="noopener">Watch on YouTube ↗</a></li>''')
    return TOP10_TPL.replace('{{TV_CARDS}}', '\n'.join(cards))

def mmss(s):
    s = int(round(s or 0)); return f'{s//60}:{s%60:02d}'

def fdate(iso):
    try: return datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone().strftime('%b %-d, %Y')
    except Exception: return ''

def build():
    data = json.load(open(os.path.join(HERE, 'tracks.json')))
    tr = sorted(data['tracks'], key=lambda t: (t.get('created_at') or '', -t.get('api_order', 0)), reverse=True)
    pid = data.get('pinned_id', PINNED_ID)
    tr = [t for t in tr if t['id'] == pid] + [t for t in tr if t['id'] != pid]   # pinned main track first, rest newest first
    for t in tr: t['main'] = (t['id'] == pid)
    # label duplicate titles as takes (oldest = take 1)
    by = {}
    for t in sorted(tr, key=lambda t: t.get('created_at') or ''):
        by.setdefault(t['title'].lower(), []).append(t)
    for lst in by.values():
        for i, t in enumerate(lst):
            t['take'] = (i + 1) if len(lst) > 1 else 0
    e = lambda s: html.escape(str(s), quote=True)
    js_tracks = [{'id': t['id'], 't': t['title'], 'k': t['take'], 'a': t['audio'], 'c': t['cover'], 'u': t['url'], 'e': t['embed'],
                  'd': t['duration'], 'm': 1 if t['main'] else 0, 'p': t.get('plays') or 0, 'dt': fdate(t.get('created_at') or ''), 'g': t.get('tags') or ''} for t in tr]
    cards = []
    for i, t in enumerate(tr):
        take = f' <span class="tm-take">take {t["take"]}</span>' if t['take'] else ''
        plays = f' · {t["plays"]} plays' if t.get('plays') is not None else ''
        cards.append(f'''<li class="tm-card{' tm-pin' if t['main'] else ''}" data-i="{i}">
<button type="button" class="tm-hit" data-i="{i}" aria-label="Play {e(t['title'])}{' take '+str(t['take']) if t['take'] else ''}">
<span class="tm-cov"><img src="{e(t['cover'])}" alt="" loading="{'eager' if i == 0 else 'lazy'}" decoding="async" width="300" height="300">{'<span class="tm-main">★ MAIN TRACK</span>' if t['main'] else ''}<span class="tm-pi" aria-hidden="true"></span></span>
<span class="tm-ct">{e(t['title'])}{take}</span>
<span class="tm-cm">{mmss(t['duration'])} · {e(fdate(t.get('created_at') or ''))}{plays}</span>
</button>
<a class="tm-sl" href="{e(t['url'])}" target="_blank" rel="noopener">Listen on Suno ↗</a>
</li>''')
    first = tr[0]
    n = len(tr)
    tpl = TEMPLATE
    out = (tpl.replace('{{N}}', str(n))
              .replace('{{PROFILE}}', e(data['profile_url']))
              .replace('{{CARDS}}', '\n'.join(cards))
              .replace('{{F_COVER}}', e(first['cover']))
              .replace('{{F_TITLE}}', e(first['title']))
              .replace('{{F_URL}}', e(first['url']))
              .replace('{{F_AUDIO}}', e(first['audio']))
              .replace('{{F_DUR}}', mmss(first['duration']))
              .replace('{{UPDATED}}', e(fdate(data.get('fetched_at', ''))))
              .replace('{{TRACKS_JSON}}', json.dumps(js_tracks, ensure_ascii=False).replace('</', '<\\/')))
    out = out.replace('{{TOP10}}', top10_html(e))
    out = out.replace('{{NP}}', '★ MAIN TRACK · NOW PLAYING' if first['main'] else '▶ NOW PLAYING')
    open(os.path.join(HERE, OUT), 'w', encoding='utf-8').write(out)
    print(f'{OUT}: {len(out)} chars, {n} tracks, featured: {first["title"]} ({first["id"]})')
    # home mini-player appended to the (unchanged) Glitch Art teaser block
    if os.path.exists(TEASER_SRC):
        teaser = open(TEASER_SRC, encoding='utf-8', newline='').read()
        mp = (HOME_PLAYER.replace('{{TITLE}}', e(first['title'])).replace('{{COVER}}', e(first.get('cover_small') or first['cover']))
              .replace('{{AUDIO}}', e(first['audio'])).replace('{{URL}}', e(first['url'])))
        sep = '' if teaser.endswith('\n') else '\n'
        open(os.path.join(HERE, TEASER_OUT), 'w', encoding='utf-8', newline='').write(teaser + sep + mp)
        print(f'{TEASER_OUT}: teaser {len(teaser)} chars + player {len(sep + mp)} chars')
    # PRIME PIECE variant (now the live home teaser): same unchanged player appended to the new base teaser
    if os.path.exists(TEASER_PRIME_SRC):
        tp = open(TEASER_PRIME_SRC, encoding='utf-8', newline='').read()
        sep = '' if tp.endswith('\n') else '\n'
        open(TEASER_PRIME_OUT, 'w', encoding='utf-8', newline='').write(tp + sep + mp)
        print(f'{TEASER_PRIME_OUT}: teaser {len(tp)} chars + player {len(sep + mp)} chars')

TOP10_TPL = r'''<style>
#tt-mus .tv-sec{max-width:1100px;margin:44px auto 0}
#tt-mus .tv-stage{display:none;max-width:880px;margin:0 auto 22px;padding:12px;background:rgba(5,7,13,.85);border:2px solid var(--y);border-radius:16px;box-shadow:-4px 0 0 rgba(0,229,255,.6),4px 0 0 rgba(176,0,0,.7)}
#tt-mus .tv-stage.on{display:block}
#tt-mus .tv-sh2{display:flex;align-items:center;gap:10px;margin:0 0 10px}
#tt-mus .tv-now{flex:1;min-width:0;margin:0;font-size:14px;font-weight:800;color:var(--y);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#tt-mus .tv-now small{color:var(--c);font-size:11px;letter-spacing:.14em;margin-right:8px}
#tt-mus .tv-close{flex:none;width:30px;height:30px;padding:0;border:1px solid rgba(255,212,0,.5);border-radius:8px;background:transparent;color:var(--y);font:700 18px/1 inherit;cursor:pointer}
#tt-mus .tv-close:hover,#tt-mus .tv-close:focus-visible{background:var(--y);color:#05070d;outline:none}
#tt-mus .tv-fr{position:relative;width:100%;aspect-ratio:16/9;border-radius:10px;overflow:hidden;background:#000}
#tt-mus .tv-fr iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
#tt-mus .tv-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px;margin:0;padding:0;list-style:none;counter-reset:none}
#tt-mus .tv-card{display:flex;flex-direction:column;min-width:0;margin:0;padding:0;background:#05070d;border:2px solid rgba(255,212,0,.5);border-radius:14px;overflow:hidden;transition:transform .18s,border-color .18s,box-shadow .18s}
#tt-mus .tv-card::before{display:none}
#tt-mus .tv-card:hover,#tt-mus .tv-card:focus-within{transform:translateY(-2px);border-color:var(--y);box-shadow:-3px 0 0 rgba(0,229,255,.7),3px 0 0 rgba(176,0,0,.8),0 0 16px rgba(255,212,0,.3)}
#tt-mus .tv-card.on{border-color:var(--y);box-shadow:-3px 0 0 rgba(0,229,255,.8),3px 0 0 rgba(176,0,0,.9),0 0 22px rgba(255,212,0,.35)}
#tt-mus .tv-hit{display:block;width:100%;margin:0;padding:0;border:0;background:none;color:var(--tx);text-align:left;cursor:pointer;font-family:inherit}
#tt-mus .tv-hit:focus-visible{outline:2px solid var(--c);outline-offset:-4px}
#tt-mus .tv-th{position:relative;display:block;aspect-ratio:16/9;background:#111;overflow:hidden}
#tt-mus .tv-th img{display:block;width:100%;height:100%;object-fit:cover;transition:filter .18s}
#tt-mus .tv-card:hover .tv-th img,#tt-mus .tv-hit:focus-visible .tv-th img{filter:drop-shadow(-3px 0 rgba(0,229,255,.7)) drop-shadow(3px 0 rgba(176,0,0,.8)) saturate(1.2)}
#tt-mus .tv-rk{position:absolute;left:6px;top:6px;min-width:34px;padding:2px 8px;border-radius:8px;background:var(--y);color:#05070d;font-size:16px;font-weight:900;line-height:1.2;text-align:center;box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r)}
#tt-mus .tv-pi{position:absolute;left:50%;top:50%;width:44px;height:31px;margin:-15px 0 0 -22px;border-radius:9px;background:rgba(0,0,0,.72);border:2px solid var(--y);transition:background .18s}
#tt-mus .tv-pi::before{content:"";position:absolute;left:15px;top:6px;border-style:solid;border-width:7.5px 0 7.5px 12px;border-color:transparent transparent transparent var(--y)}
#tt-mus .tv-card:hover .tv-pi,#tt-mus .tv-hit:focus-visible .tv-pi{background:var(--rd)}
#tt-mus .tv-t{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;padding:9px 11px 2px;font-size:14px;font-weight:800;line-height:1.3;color:var(--y)}
#tt-mus .tv-ch{display:block;padding:0 11px 8px;font-size:12px;opacity:.75;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#tt-mus .tv-yt{display:block;margin-top:auto;padding:8px 11px 10px;border-top:1px solid rgba(255,212,0,.18);color:var(--c)!important;font-size:12px;font-weight:700;text-decoration:none!important}
#tt-mus .tv-yt:hover,#tt-mus .tv-yt:focus-visible{background:rgba(0,229,255,.1);outline:none}
@media (max-width:900px){#tt-mus .tv-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:600px){#tt-mus .tv-sec{margin-top:34px}#tt-mus .tv-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}#tt-mus .tv-t{font-size:12.5px;padding:7px 8px 2px}#tt-mus .tv-ch{font-size:11px;padding:0 8px 7px}#tt-mus .tv-yt{font-size:11.5px;padding:7px 8px 8px}#tt-mus .tv-rk{font-size:13px;min-width:28px;padding:1px 6px}#tt-mus .tv-stage{padding:8px;border-radius:12px}}
@media (prefers-reduced-motion:reduce){#tt-mus .tv-card:hover,#tt-mus .tv-card:focus-within{transform:none}}
</style>
<section class="tv-sec" aria-label="Coty's Top 10 videos">
<div class="tm-sh"><h2>COTY&#39;S TOP 10</h2><small>favorite YouTube videos · tap to play</small></div>
<div class="tv-stage" aria-live="polite"><div class="tv-sh2"><p class="tv-now"></p><button type="button" class="tv-close" aria-label="Close video">×</button></div><div class="tv-fr"></div></div>
<ol class="tv-grid">
{{TV_CARDS}}
</ol>
</section>
<script>
(function(){
var R=document.getElementById('tt-mus');if(!R||R.dataset.tv)return;R.dataset.tv='1';
var S=R.querySelector('.tv-stage'),F=S.querySelector('.tv-fr'),N=S.querySelector('.tv-now'),A=R.querySelector('.tm-au'),cur=null;
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,O='https://www.youtube-nocookie.com';
function ifr(){return F.querySelector('iframe')}
function cmd(f){var i=ifr();if(i&&i.contentWindow)try{i.contentWindow.postMessage(JSON.stringify({event:'command',func:f,args:[]}),O)}catch(e){}}
function stop(){F.innerHTML='';S.classList.remove('on');cur=null;R.querySelectorAll('.tv-card.on').forEach(function(c){c.classList.remove('on')})}
function play(b){
 var id=b.dataset.v,c=b.closest('.tv-card');if(A&&!A.paused)A.pause();
 R.querySelectorAll('.tv-card.on').forEach(function(x){x.classList.remove('on')});c.classList.add('on');cur=id;
 N.innerHTML='';var s=document.createElement('small');s.textContent='#'+b.dataset.r+' · NOW WATCHING';N.appendChild(s);N.appendChild(document.createTextNode(b.dataset.t));
 var i=document.createElement('iframe');i.src=O+'/embed/'+id+'?autoplay=1&rel=0&playsinline=1&enablejsapi=1&origin='+encodeURIComponent(location.origin);
 i.title=b.dataset.t;i.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';i.allowFullscreen=true;i.referrerPolicy='strict-origin-when-cross-origin';
 i.addEventListener('load',function(){try{i.contentWindow.postMessage(JSON.stringify({event:'listening',id:'tv'}),O)}catch(e){}});
 F.innerHTML='';F.appendChild(i);S.classList.add('on');
 var r=S.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)S.scrollIntoView({behavior:RM?'auto':'smooth',block:'center'});
}
R.querySelectorAll('.tv-hit').forEach(function(b){b.addEventListener('click',function(){if(cur===b.dataset.v)return;play(b)})});
S.querySelector('.tv-close').addEventListener('click',stop);
if(A)A.addEventListener('play',function(){cmd('pauseVideo')});
window.addEventListener('message',function(e){if(e.origin!==O||!ifr()||e.source!==ifr().contentWindow)return;var d;try{d=JSON.parse(e.data)}catch(x){return}
 var st=d&&d.info&&typeof d.info==='object'?d.info.playerState:(d&&d.event==='onStateChange'?d.info:undefined);if(st===1&&A&&!A.paused)A.pause()});
})();
</script>
'''

HOME_PLAYER = r'''<!-- TT TOASTER RADIO MINI PLAYER v1 (HOME only; appended to the Glitch Art teaser block, generated by music-page/build.py).
     position:fixed bottom-left, moved to <body> on load so no block wrapper/transform can affect it. Keeps clear of the
     bottom-right #ttcl Chipotle widget (lifts above it if they would overlap). No autoplay; plays public Suno mp4 audio. -->
<style>
#ttmp{--y:#FFD400;--c:#00e5ff;--r:#ff3030;position:fixed;left:16px;bottom:16px;z-index:9989;width:300px;max-width:calc(100vw - 24px);margin:0;font-family:inherit;color:#dee3de;text-align:left;line-height:1.25;transition:bottom .25s ease}
#ttmp *{box-sizing:border-box}
#ttmp .mp-card{position:relative;display:grid;grid-template-columns:48px minmax(0,1fr) auto auto;align-items:center;gap:10px;padding:9px 9px 12px;background:rgba(5,7,13,.95);border:2px solid var(--y);border-radius:14px;box-shadow:-3px 0 0 rgba(0,229,255,.7),3px 0 0 rgba(176,0,0,.8),0 8px 26px rgba(0,0,0,.5);overflow:hidden}
#ttmp .mp-card::after{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(255,255,255,.03) 0 1px,transparent 1px 3px)}
#ttmp .mp-th{display:block;width:48px;height:48px;border-radius:8px;object-fit:cover;border:1px solid rgba(255,212,0,.55);background:#111}
#ttmp .mp-tx{min-width:0}
#ttmp .mp-k{display:block;margin:0 0 1px;font-size:10px;font-weight:800;letter-spacing:.14em;color:var(--c)}
#ttmp .mp-t{display:block;font-size:14px;font-weight:800;color:var(--y);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:-1px 0 rgba(0,229,255,.6),1px 0 rgba(176,0,0,.7)}
#ttmp .mp-l{display:inline-block;margin-top:2px;font-size:12px;font-weight:700;color:#dee3de!important;text-decoration:none!important;opacity:.85}
#ttmp .mp-l:hover,#ttmp .mp-l:focus-visible{color:var(--y)!important;opacity:1}
#ttmp .mp-pp{display:grid;place-items:center;width:42px;height:42px;margin:0;padding:0;border:2px solid var(--y);border-radius:50%;background:var(--y);color:#05070d!important;cursor:pointer;text-decoration:none!important;box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r);transition:background .15s,color .15s}
#ttmp .mp-pp:hover,#ttmp .mp-pp:focus-visible{background:#000;color:var(--y)!important;outline:none}
#ttmp .mp-pp svg{width:18px;height:18px;fill:currentColor}
#ttmp .i-pa,#ttmp.on .i-pl{display:none}
#ttmp.on .i-pa{display:block}
#ttmp .mp-sl{display:none;font-size:16px;font-weight:900}
#ttmp.err .mp-play{display:none}
#ttmp.err .mp-sl{display:grid}
#ttmp .mp-x{align-self:start;width:24px;height:24px;margin:0;padding:0;border:1px solid rgba(255,212,0,.45);border-radius:6px;background:transparent;color:var(--y);font:700 16px/1 inherit;cursor:pointer}
#ttmp .mp-x:hover,#ttmp .mp-x:focus-visible{background:var(--y);color:#05070d;outline:none}
#ttmp .mp-bar{position:absolute;left:0;right:0;bottom:0;height:3px;background:rgba(255,255,255,.12)}
#ttmp .mp-bar i{display:block;width:0;height:100%;background:var(--y);box-shadow:0 0 6px rgba(255,212,0,.6)}
#ttmp .mp-mini{display:none;position:relative;width:52px;height:52px;margin:0;padding:0;border:2px solid var(--y);border-radius:50%;background:#000;cursor:pointer;box-shadow:-3px 0 0 rgba(0,229,255,.7),3px 0 0 rgba(176,0,0,.8),0 6px 18px rgba(0,0,0,.5)}
#ttmp .mp-mini img{display:block;width:100%;height:100%;border-radius:50%;object-fit:cover}
#ttmp .mp-mini b{position:absolute;right:-4px;bottom:-4px;display:grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--y);color:#05070d;font-size:12px;line-height:1;border:2px solid #000}
#ttmp.min{width:auto}
#ttmp.min .mp-card{display:none}
#ttmp.min .mp-mini{display:block}
@media (max-width:600px){#ttmp{left:12px;bottom:12px;width:250px}
 #ttmp .mp-card{grid-template-columns:40px minmax(0,1fr) auto auto;gap:8px;padding:6px 6px 9px;border-radius:12px}
 #ttmp .mp-th{width:40px;height:40px}#ttmp .mp-pp{width:36px;height:36px}#ttmp .mp-pp svg{width:16px;height:16px}
 #ttmp .mp-k{display:none}#ttmp .mp-t{font-size:13px}#ttmp .mp-l{font-size:11px;margin-top:1px}#ttmp .mp-x{width:22px;height:22px;font-size:14px}
 #ttmp .mp-mini{width:46px;height:46px}}
@media (prefers-reduced-motion:reduce){#ttmp,#ttmp *{transition:none!important}}
</style>
<div id="ttmp" data-nosnippet>
<div class="mp-card" role="region" aria-label="Toaster Radio mini player">
<img class="mp-th" src="{{COVER}}" alt="" width="48" height="48" loading="lazy" decoding="async">
<div class="mp-tx"><span class="mp-k">★ MAIN TRACK</span><span class="mp-t" title="{{TITLE}}">{{TITLE}}</span><a class="mp-l" href="/music">Toaster Radio →</a></div>
<button type="button" class="mp-pp mp-play" aria-label="Play {{TITLE}}"><svg class="i-pl" viewBox="0 0 24 24"><path d="M7 4v16l13-8z"/></svg><svg class="i-pa" viewBox="0 0 24 24"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg></button>
<a class="mp-pp mp-sl" href="{{URL}}" target="_blank" rel="noopener" aria-label="Listen on Suno (opens new tab)" title="Listen on Suno">↗</a>
<button type="button" class="mp-x" aria-label="Minimize player" title="Minimize">–</button>
<div class="mp-bar" aria-hidden="true"><i></i></div>
</div>
<button type="button" class="mp-mini" aria-label="Show Toaster Radio player"><img src="{{COVER}}" alt="" width="52" height="52" loading="lazy" decoding="async"><b aria-hidden="true">♪</b></button>
<audio class="mp-au" preload="none" src="{{AUDIO}}"></audio>
</div>
<script>
(function(){
var P=document.getElementById('ttmp');if(!P||P.dataset.ok)return;P.dataset.ok='1';
var old=document.querySelectorAll('body > #ttmp');for(var k=0;k<old.length;k++)if(old[k]!==P)old[k].remove();
if(P.parentNode!==document.body)document.body.appendChild(P);
var A=P.querySelector('.mp-au'),pp=P.querySelector('.mp-play'),bar=P.querySelector('.mp-bar i'),KEY='ttmp-min',BASE=window.innerWidth<=600?12:16;
function ls(v){try{if(v===undefined)return localStorage.getItem(KEY);v?localStorage.setItem(KEY,'1'):localStorage.removeItem(KEY)}catch(e){}}
function setMin(m){P.classList.toggle('min',m);ls(m?1:0);place();(m?P.querySelector('.mp-mini'):P.querySelector('.mp-x')).focus({preventScroll:true})}
if(ls()==='1')P.classList.add('min');
P.querySelector('.mp-x').addEventListener('click',function(){setMin(true)});
P.querySelector('.mp-mini').addEventListener('click',function(){setMin(false)});
pp.addEventListener('click',function(){if(A.paused){var p=A.play();if(p&&p.catch)p.catch(function(e){if(e&&e.name==='NotSupportedError')fail()})}else A.pause()});
A.addEventListener('play',function(){P.classList.add('on');pp.setAttribute('aria-label','Pause')});
A.addEventListener('pause',function(){P.classList.remove('on');pp.setAttribute('aria-label','Play')});
A.addEventListener('ended',function(){bar.style.width='0'});
A.addEventListener('timeupdate',function(){if(A.duration)bar.style.width=(A.currentTime/A.duration*100).toFixed(2)+'%'});
function fail(){P.classList.add('err');P.classList.remove('on')}
A.addEventListener('error',fail);
if('mediaSession' in navigator&&window.MediaMetadata){A.addEventListener('play',function(){try{navigator.mediaSession.metadata=new MediaMetadata({title:P.querySelector('.mp-t').textContent,artist:'TherapyToaster',album:'Toaster Radio',artwork:[{src:P.querySelector('.mp-th').src,type:'image/jpeg'}]})}catch(e){}},{once:true})}
/* stay clear of the bottom-right Chipotle widget (#ttcl): lift above it if the two would overlap */
function place(){
 BASE=window.innerWidth<=600?12:16;var c=document.getElementById('ttcl'),b=BASE;
 if(c){var w=c.querySelector(':scope > .ttcl-wrap')||c,r=w.getBoundingClientRect();
  if(r.width>0&&r.height>0&&getComputedStyle(c).display!=='none'){
   var me=P.getBoundingClientRect(),L=BASE,R=L+me.width,H=me.height,ih=window.innerHeight;
   if(r.left<R+6&&r.right>L-6&&r.bottom>ih-BASE-H-6)b=Math.max(BASE,Math.round(ih-r.top+10));
  }}
 P.style.bottom=b+'px';
}
place();window.addEventListener('resize',place);
var c0=null;function watch(){var c=document.getElementById('ttcl');if(c&&c!==c0){c0=c;
 try{new MutationObserver(place).observe(c,{attributes:true,subtree:true,childList:true})}catch(e){}
 try{new ResizeObserver(place).observe(c.querySelector(':scope > .ttcl-wrap')||c)}catch(e){}}place()}
watch();setTimeout(watch,1500);setTimeout(watch,4000);setInterval(place,2000);
})();
</script>
'''

TEMPLATE = r'''<!-- TT TOASTER RADIO PAGE v3 (/music): one full-page Code block, all styling inline (plain CSS, no Custom CSS edits).
     Generated by /workspace/music-page/build.py from tracks.json ({{N}} Suno tracks: pinned main track first, then newest first; data as of {{UPDATED}}).
     Audio = public cdn1.suno.ai/<id>.mp4 (AAC) in <audio>; on load failure the player swaps to Suno's official embed iframe.
     Calm: no shake, no flicker; visualizer is static under prefers-reduced-motion. -->
<style>
.fluid-engine:has(#tt-mus){grid-template-rows:auto!important;grid-auto-rows:auto!important}
.fe-block:has(#tt-mus){grid-column:2 / -2!important;grid-row:1 / auto!important;height:auto!important;min-height:0!important}
.fe-block:has(#tt-mus) .sqs-block,.fe-block:has(#tt-mus) .sqs-block-content{width:100%;height:auto!important}
.sqs-block:has(#tt-mus){padding-left:0!important;padding-right:0!important}
#tt-mus{--y:#FFD400;--r:#ff3030;--rd:#b00000;--c:#00e5ff;--tx:#dee3de;--bg:#05070d;position:relative;isolation:isolate;width:100%;padding:44px 18px 40px;box-sizing:border-box;border-radius:20px;overflow:hidden;color:var(--tx);font-family:inherit;text-align:left;
 background:
  repeating-linear-gradient(0deg,rgba(255,255,255,.035) 0 1px,transparent 1px 3px),
  linear-gradient(90deg,transparent 0 9%,rgba(0,229,255,.10) 9% 9.6%,transparent 9.6% 78%,rgba(176,0,0,.14) 78% 79%,transparent 79%),
  radial-gradient(ellipse at 15% 0%,rgba(255,212,0,.22),transparent 55%),
  radial-gradient(ellipse at 90% 100%,rgba(0,229,255,.14),transparent 50%),
  radial-gradient(ellipse at 70% 30%,rgba(176,0,0,.16),transparent 45%),
  var(--bg);border:2px solid var(--y);box-shadow:-4px 0 0 rgba(0,229,255,.55),4px 0 0 rgba(176,0,0,.6)}
#tt-mus *{box-sizing:border-box}
#tt-mus button{font-family:inherit}
#tt-mus .tm-h{margin:0 0 6px;text-align:center;font-family:inherit;font-weight:900;letter-spacing:.06em;line-height:1;font-size:clamp(44px,10vw,124px);color:var(--y);position:relative;text-shadow:-3px 0 rgba(0,229,255,.85),3px 0 rgba(176,0,0,.9)}
#tt-mus .tm-h span{position:absolute;inset:0;pointer-events:none;opacity:.55}
#tt-mus .tm-h .s1{clip-path:inset(18% 0 62% 0);transform:translateX(-6px);color:var(--c)}
#tt-mus .tm-h .s2{clip-path:inset(64% 0 14% 0);transform:translateX(7px);color:var(--r)}
#tt-mus .tm-tag{margin:0 auto 26px;text-align:center;font-size:15px;max-width:680px;opacity:.92;line-height:1.5}
#tt-mus .tm-tag b{background:var(--y);color:#000;padding:1px 7px;border-radius:4px}
#tt-mus .tm-air{display:inline-flex;align-items:center;gap:7px;margin:0 8px 0 0;padding:2px 10px;border:1px solid var(--r);border-radius:999px;color:var(--r);font-size:12px;font-weight:800;letter-spacing:.12em;vertical-align:1px}
#tt-mus .tm-air i{width:8px;height:8px;border-radius:50%;background:var(--r);box-shadow:0 0 8px var(--r)}
#tt-mus.tm-playing .tm-air i{animation:tmGlow 2.4s ease-in-out infinite}
@keyframes tmGlow{50%{opacity:.35}}
/* player */
#tt-mus .tm-pl{display:grid;grid-template-columns:minmax(0,320px) minmax(0,1fr);gap:26px;max-width:1100px;margin:0 auto 34px;padding:20px;background:rgba(5,7,13,.78);border:1px solid rgba(255,212,0,.35);border-radius:18px;box-shadow:0 0 0 1px rgba(0,0,0,.4),0 10px 40px rgba(0,0,0,.45)}
#tt-mus .tm-art{position:relative;margin:0;border-radius:14px;overflow:hidden;border:2px solid var(--y);box-shadow:-4px 0 0 rgba(0,229,255,.6),4px 0 0 rgba(176,0,0,.7);background:#111;aspect-ratio:1}
#tt-mus .tm-art img{display:block;width:100%;height:100%;object-fit:cover}
#tt-mus .tm-art::after{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(0,0,0,.14) 0 1px,transparent 1px 3px)}
#tt-mus .tm-info{display:flex;flex-direction:column;min-width:0}
#tt-mus .tm-np{margin:0 0 6px;font-size:12px;font-weight:800;letter-spacing:.18em;color:var(--c)}
#tt-mus .tm-ti{margin:0 0 6px;font-family:inherit;font-weight:900;font-size:clamp(24px,3.4vw,40px);line-height:1.1;color:var(--y);text-shadow:-2px 0 rgba(0,229,255,.7),2px 0 rgba(176,0,0,.8);overflow-wrap:anywhere}
#tt-mus .tm-me{margin:0 0 4px;font-size:14px;opacity:.85}
#tt-mus .tm-g{margin:0 0 12px;font-size:13px;opacity:.65;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#tt-mus .tm-viz{display:block;width:100%;height:96px;margin:4px 0 12px;border-radius:10px;background:rgba(255,212,0,.04);border:1px solid rgba(255,212,0,.15)}
#tt-mus .tm-seek{display:flex;align-items:center;gap:10px;font-size:13px;font-variant-numeric:tabular-nums}
#tt-mus .tm-seek span{min-width:40px;opacity:.85}
#tt-mus .tm-seek span:last-child{text-align:right}
#tt-mus .tm-rng{--p:0%;flex:1;min-width:0;height:22px;margin:0;background:transparent;-webkit-appearance:none;appearance:none;cursor:pointer}
#tt-mus .tm-rng::-webkit-slider-runnable-track{height:6px;border-radius:3px;background:linear-gradient(90deg,var(--y) var(--p),rgba(255,255,255,.18) var(--p))}
#tt-mus .tm-rng::-moz-range-track{height:6px;border-radius:3px;background:linear-gradient(90deg,var(--y) var(--p),rgba(255,255,255,.18) var(--p))}
#tt-mus .tm-rng::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;margin-top:-5px;border-radius:50%;background:var(--y);border:2px solid #000;box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r)}
#tt-mus .tm-rng::-moz-range-thumb{width:14px;height:14px;border-radius:50%;background:var(--y);border:2px solid #000;box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r)}
#tt-mus .tm-rng:focus-visible{outline:2px solid var(--c);outline-offset:2px;border-radius:4px}
#tt-mus .tm-ctl{display:flex;align-items:center;flex-wrap:wrap;gap:14px;margin:14px 0 0}
#tt-mus .tm-b{display:inline-grid;place-items:center;width:46px;height:46px;padding:0;border:2px solid rgba(255,212,0,.6);border-radius:50%;background:rgba(0,0,0,.4);color:var(--y);cursor:pointer;transition:background .15s,border-color .15s,box-shadow .15s}
#tt-mus .tm-b svg{width:20px;height:20px;fill:currentColor}
#tt-mus .tm-b:hover,#tt-mus .tm-b:focus-visible{border-color:var(--y);box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r);outline:none}
#tt-mus .tm-pp{width:64px;height:64px;background:var(--y);color:#05070d;border-color:var(--y);box-shadow:-3px 0 0 rgba(0,229,255,.75),3px 0 0 rgba(176,0,0,.85)}
#tt-mus .tm-pp svg{width:26px;height:26px}
#tt-mus .tm-pp:hover,#tt-mus .tm-pp:focus-visible{background:#000;color:var(--y)}
#tt-mus .tm-pp .i-pa,#tt-mus.tm-playing .tm-pp .i-pl{display:none}
#tt-mus.tm-playing .tm-pp .i-pa{display:block}
#tt-mus .tm-lk{margin-left:auto;padding:9px 16px;border:2px solid var(--c);border-radius:999px;color:var(--c)!important;text-decoration:none!important;font-weight:800;font-size:14px;white-space:nowrap;transition:background .15s,color .15s}
#tt-mus .tm-lk:hover,#tt-mus .tm-lk:focus-visible{background:var(--c);color:#05070d!important;outline:none}
#tt-mus .tm-st{min-height:1.3em;margin:10px 0 0;font-size:12px;opacity:.7}
#tt-mus .tm-emb{display:none;width:100%;height:240px;margin:10px 0 0;border:0;border-radius:12px;background:#000}
#tt-mus.tm-embed .tm-emb{display:block}
#tt-mus.tm-embed .tm-viz,#tt-mus.tm-embed .tm-seek,#tt-mus.tm-embed .tm-pp{display:none}
/* tracklist */
#tt-mus .tm-sec{max-width:1100px;margin:0 auto}
#tt-mus .tm-sh{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:0 0 14px;padding:0 0 8px;border-bottom:1px solid rgba(255,212,0,.25)}
#tt-mus .tm-sh h2{margin:0;font-family:inherit;font-weight:900;font-size:clamp(22px,3vw,30px);letter-spacing:.06em;color:var(--y);text-shadow:-2px 0 rgba(0,229,255,.7),2px 0 rgba(176,0,0,.8)}
#tt-mus .tm-sh small{font-size:13px;opacity:.7}
#tt-mus .tm-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px;margin:0;padding:0;list-style:none}
#tt-mus .tm-card{display:flex;flex-direction:column;min-width:0;margin:0;padding:0;background:#05070d;border:2px solid rgba(255,212,0,.5);border-radius:14px;overflow:hidden;transition:transform .18s,border-color .18s,box-shadow .18s}
#tt-mus .tm-card::before{display:none}
#tt-mus .tm-card:hover,#tt-mus .tm-card:focus-within{transform:translateY(-2px);border-color:var(--y);box-shadow:-3px 0 0 rgba(0,229,255,.7),3px 0 0 rgba(176,0,0,.8),0 0 16px rgba(255,212,0,.3)}
#tt-mus .tm-card.tm-on{border-color:var(--y);box-shadow:-3px 0 0 rgba(0,229,255,.8),3px 0 0 rgba(176,0,0,.9),0 0 22px rgba(255,212,0,.35)}
#tt-mus .tm-hit{display:block;width:100%;margin:0;padding:0;border:0;background:none;color:var(--tx);text-align:left;cursor:pointer}
#tt-mus .tm-hit:focus-visible{outline:2px solid var(--c);outline-offset:-4px}
#tt-mus .tm-cov{position:relative;display:block;aspect-ratio:1;background:#111;overflow:hidden}
#tt-mus .tm-cov img{display:block;width:100%;height:100%;object-fit:cover;transition:filter .18s}
#tt-mus .tm-card:hover .tm-cov img,#tt-mus .tm-hit:focus-visible .tm-cov img{filter:drop-shadow(-3px 0 rgba(0,229,255,.7)) drop-shadow(3px 0 rgba(176,0,0,.8)) saturate(1.2)}
#tt-mus .tm-pi{position:absolute;right:10px;bottom:10px;width:46px;height:46px;border-radius:50%;background:var(--y);box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r);opacity:0;transform:translateY(4px);transition:opacity .18s,transform .18s}
#tt-mus .tm-pi::before{content:"";position:absolute;left:18px;top:14px;border-style:solid;border-width:9px 0 9px 14px;border-color:transparent transparent transparent #05070d}
#tt-mus .tm-card:hover .tm-pi,#tt-mus .tm-hit:focus-visible .tm-pi,#tt-mus .tm-card.tm-on .tm-pi{opacity:1;transform:none}
#tt-mus.tm-playing .tm-card.tm-on .tm-pi::before{left:15px;top:14px;width:16px;height:18px;border:0;border-left:5px solid #05070d;border-right:5px solid #05070d;box-sizing:border-box}
#tt-mus .tm-main{position:absolute;left:8px;top:8px;padding:3px 9px;border-radius:999px;background:var(--y);color:#05070d;font-size:11px;font-weight:900;letter-spacing:.08em;box-shadow:-2px 0 0 var(--c),2px 0 0 var(--r)}
#tt-mus .tm-card.tm-pin{border-color:var(--y)}
#tt-mus .tm-ct{display:block;padding:10px 12px 2px;font-size:15px;font-weight:800;line-height:1.3;color:var(--y)}
#tt-mus .tm-take{display:inline-block;margin-left:4px;padding:0 6px;border:1px solid var(--c);border-radius:4px;color:var(--c);font-size:11px;font-weight:700;vertical-align:2px}
#tt-mus .tm-cm{display:block;padding:0 12px 8px;font-size:12px;opacity:.75;font-variant-numeric:tabular-nums}
#tt-mus .tm-sl{display:block;margin-top:auto;padding:9px 12px 11px;border-top:1px solid rgba(255,212,0,.18);color:var(--c)!important;font-size:13px;font-weight:700;text-decoration:none!important}
#tt-mus .tm-sl:hover,#tt-mus .tm-sl:focus-visible{background:rgba(0,229,255,.1);outline:none}
#tt-mus .tm-ft{margin:36px 0 0;text-align:center}
#tt-mus .tm-fb{display:inline-flex;align-items:center;gap:10px;padding:15px 32px;border:2px solid var(--y);border-radius:999px;background:var(--y);color:#05070d!important;text-decoration:none!important;font-weight:900;font-size:18px;letter-spacing:.02em;box-shadow:-3px 0 0 rgba(0,229,255,.75),3px 0 0 rgba(176,0,0,.85);transition:background .15s,color .15s}
#tt-mus .tm-fb:hover,#tt-mus .tm-fb:focus-visible{background:#000;color:var(--y)!important;outline:none}
#tt-mus .tm-fn{margin:10px 0 0;font-size:12px;opacity:.6}
@media (max-width:760px){#tt-mus .tm-pl{grid-template-columns:1fr;gap:16px;padding:14px}#tt-mus .tm-art{max-width:340px;width:100%;margin:0 auto}}
@media (max-width:600px){#tt-mus{padding:28px 8px 24px;border-radius:14px}#tt-mus .tm-h .s1{transform:translateX(-3px)}#tt-mus .tm-h .s2{transform:translateX(4px)}
 #tt-mus .tm-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}#tt-mus .tm-ct{font-size:13px;padding:8px 9px 2px}#tt-mus .tm-cm{padding:0 9px 7px;font-size:11px}#tt-mus .tm-sl{padding:8px 9px 9px;font-size:12px}
 #tt-mus .tm-ctl{gap:10px}#tt-mus .tm-lk{margin-left:0;width:100%;text-align:center}#tt-mus .tm-viz{height:72px}#tt-mus .tm-pi{width:38px;height:38px}#tt-mus .tm-pi::before{left:15px;top:11px;border-width:8px 0 8px 12px}#tt-mus.tm-playing .tm-card.tm-on .tm-pi::before{left:12px;top:11px;width:14px;height:16px;border-width:0 4px}}
@media (prefers-reduced-motion:reduce){#tt-mus *{transition:none!important;animation:none!important}#tt-mus .tm-card:hover,#tt-mus .tm-card:focus-within{transform:none}}
</style>
<div id="tt-mus">
<h1 class="tm-h" aria-label="Toaster Radio">TOASTER RADIO<span class="s1" aria-hidden="true">TOASTER RADIO</span><span class="s2" aria-hidden="true">TOASTER RADIO</span></h1>
<p class="tm-tag"><span class="tm-air"><i></i>ON AIR</span>Songs by <b>TherapyToaster</b>, made on Suno · {{N}} tracks, main track first.</p>
<section class="tm-pl" aria-label="Now playing">
<figure class="tm-art"><img class="tm-ai" src="{{F_COVER}}" alt="Cover art: {{F_TITLE}}" width="320" height="320"></figure>
<div class="tm-info">
<p class="tm-np">{{NP}}</p>
<h2 class="tm-ti">{{F_TITLE}}</h2>
<p class="tm-me"></p>
<p class="tm-g"></p>
<canvas class="tm-viz" aria-hidden="true"></canvas>
<div class="tm-seek"><span class="tm-cur">0:00</span><input class="tm-rng" type="range" min="0" max="1000" value="0" step="1" aria-label="Seek"><span class="tm-dur">{{F_DUR}}</span></div>
<div class="tm-ctl">
<button type="button" class="tm-b tm-pv" aria-label="Previous track"><svg viewBox="0 0 24 24"><path d="M6 5h2v14H6zM20 5v14L9 12z"/></svg></button>
<button type="button" class="tm-b tm-pp" aria-label="Play"><svg class="i-pl" viewBox="0 0 24 24"><path d="M7 4v16l13-8z"/></svg><svg class="i-pa" viewBox="0 0 24 24"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg></button>
<button type="button" class="tm-b tm-nx" aria-label="Next track"><svg viewBox="0 0 24 24"><path d="M16 5h2v14h-2zM4 5v14l11-7z"/></svg></button>
<a class="tm-lk" href="{{F_URL}}" target="_blank" rel="noopener">Listen on Suno ↗</a>
</div>
<iframe class="tm-emb" title="Suno player" loading="lazy" allow="autoplay; encrypted-media"></iframe>
<p class="tm-st" aria-live="polite"></p>
</div>
<audio class="tm-au" preload="metadata" crossorigin="anonymous" src="{{F_AUDIO}}"></audio>
</section>
<section class="tm-sec" aria-label="All tracks">
<div class="tm-sh"><h2>TRACKLIST</h2><small>{{N}} songs · tap one to play</small></div>
<ol class="tm-grid">
{{CARDS}}
</ol>
<div class="tm-ft"><a class="tm-fb" href="{{PROFILE}}" target="_blank" rel="noopener">Follow on Suno ↗</a>
<p class="tm-fn">All songs stream from Suno. Updated {{UPDATED}}.</p></div>
</section>
{{TOP10}}
</div>
<script>
(function(){
var R=document.getElementById('tt-mus');if(!R||R.dataset.ok)return;R.dataset.ok='1';
var T={{TRACKS_JSON}};
var $=function(s){return R.querySelector(s)},A=$('.tm-au'),pp=$('.tm-pp'),rng=$('.tm-rng'),cur=$('.tm-cur'),dur=$('.tm-dur'),st=$('.tm-st'),cv=$('.tm-viz'),emb=$('.tm-emb');
var cards=[].slice.call(R.querySelectorAll('.tm-card')),idx=0,seeking=false,retried=false;
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function f(s){s=Math.max(0,Math.floor(s||0));return Math.floor(s/60)+':'+('0'+s%60).slice(-2)}
function meta(t){return f(t.d)+' · '+t.dt+(t.p?' · '+t.p+' plays':'')+(t.k?' · take '+t.k:'')}
function load(i,play){
 idx=(i+T.length)%T.length;var t=T[idx];retried=false;R.classList.remove('tm-embed');emb.removeAttribute('src');
 if(!A.hasAttribute('crossorigin'))A.setAttribute('crossorigin','anonymous');
 if(A.getAttribute('src')!==t.a){A.src=t.a;A.load()}
 $('.tm-ai').src=t.c;$('.tm-ai').alt='Cover art: '+t.t;$('.tm-ti').textContent=t.t;$('.tm-me').textContent=meta(t);$('.tm-g').textContent=t.g;
 $('.tm-np').textContent=t.m?'\u2605 MAIN TRACK \u00b7 NOW PLAYING':'\u25b6 NOW PLAYING';$('.tm-lk').href=t.u;dur.textContent=f(t.d);cur.textContent='0:00';setP(0);st.textContent='';
 cards.forEach(function(c,j){c.classList.toggle('tm-on',j===idx)});
 if('mediaSession' in navigator&&window.MediaMetadata){try{navigator.mediaSession.metadata=new MediaMetadata({title:t.t,artist:'TherapyToaster',album:'Toaster Radio',artwork:[{src:t.c,sizes:'1024x1024',type:'image/jpeg'}]})}catch(e){}}
 if(play)go();
}
function setP(p){rng.value=Math.round(p*1000);rng.style.setProperty('--p',(p*100).toFixed(2)+'%')}
var ctx,an,buf;
function audioGraph(){
 if(ctx||!A.hasAttribute('crossorigin'))return;var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
 try{ctx=new AC();var src=ctx.createMediaElementSource(A);an=ctx.createAnalyser();an.fftSize=128;an.smoothingTimeConstant=.86;src.connect(an);an.connect(ctx.destination);buf=new Uint8Array(an.frequencyBinCount)}catch(e){ctx=null;an=null}
}
function go(){
 if(R.classList.contains('tm-embed'))return;
 audioGraph();if(ctx&&ctx.state==='suspended')ctx.resume();
 var p=A.play();if(p&&p.catch)p.catch(function(e){if(e&&e.name!=='AbortError')st.textContent='Tap play to start.'});
}
pp.addEventListener('click',function(){A.paused?go():A.pause()});
$('.tm-nx').addEventListener('click',function(){load(idx+1,!A.paused||R.classList.contains('tm-playing'))});
$('.tm-pv').addEventListener('click',function(){if(A.currentTime>3){A.currentTime=0}else load(idx-1,!A.paused)});
R.querySelectorAll('.tm-hit').forEach(function(b){b.addEventListener('click',function(){var i=+b.dataset.i;if(i===idx&&!A.paused){A.pause();return}if(i!==idx)load(i,false);go();
 var pl=$('.tm-pl'),r=pl.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight*.6)pl.scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})})});
A.addEventListener('play',function(){R.classList.add('tm-playing');pp.setAttribute('aria-label','Pause');st.textContent=''});
A.addEventListener('pause',function(){R.classList.remove('tm-playing');pp.setAttribute('aria-label','Play')});
A.addEventListener('ended',function(){load(idx+1,true)});
A.addEventListener('waiting',function(){st.textContent='Buffering…'});
A.addEventListener('playing',function(){st.textContent=''});
A.addEventListener('loadedmetadata',function(){if(isFinite(A.duration))dur.textContent=f(A.duration)});
A.addEventListener('timeupdate',function(){if(seeking||!A.duration)return;cur.textContent=f(A.currentTime);setP(A.currentTime/A.duration)});
A.addEventListener('error',function(){
 if(!A.getAttribute('src'))return;
 if(!retried&&!ctx){retried=true;A.removeAttribute('crossorigin');A.load();return}
 var t=T[idx];R.classList.add('tm-embed');R.classList.remove('tm-playing');emb.src=t.e;st.textContent='Direct audio unavailable, playing through Suno\u2019s player.';
});
rng.addEventListener('input',function(){seeking=true;var d=A.duration||T[idx].d;rng.style.setProperty('--p',(rng.value/10)+'%');cur.textContent=f(rng.value/1000*d)});
rng.addEventListener('change',function(){var d=A.duration||T[idx].d;if(d)A.currentTime=rng.value/1000*d;seeking=false});
if('mediaSession' in navigator){try{navigator.mediaSession.setActionHandler('previoustrack',function(){load(idx-1,true)});navigator.mediaSession.setActionHandler('nexttrack',function(){load(idx+1,true)})}catch(e){}}
/* calm bar visualizer */
var g=cv.getContext('2d'),N=40,lv=new Float32Array(N),W=0,H=0;
function size(){var r=cv.getBoundingClientRect(),d=Math.min(window.devicePixelRatio||1,2);W=Math.max(1,Math.round(r.width*d));H=Math.max(1,Math.round(r.height*d));cv.width=W;cv.height=H}
function idle(i){return .08+.05*Math.abs(Math.sin(i*1.7))}
function draw(){
 g.clearRect(0,0,W,H);var bw=W/N,gap=Math.max(1,bw*.28),o=Math.max(1,Math.round(W/400));
 for(var i=0;i<N;i++){var v=lv[i],h=Math.max(2,v*H*.92),x=i*bw+gap/2,w=bw-gap,y=H-h;
  g.fillStyle='rgba(0,229,255,.45)';g.fillRect(x-o,y,w,h);g.fillStyle='rgba(255,48,48,.5)';g.fillRect(x+o,y,w,h);g.fillStyle='#FFD400';g.fillRect(x,y,w,h)}
}
function tick(){
 var live=an&&!A.paused;if(live)an.getByteFrequencyData(buf);
 for(var i=0;i<N;i++){var tgt=idle(i);if(live){var b=Math.floor(Math.pow(i/N,1.35)*buf.length*.8);tgt=Math.max(tgt,buf[b]/255*(.75+i/N*.4))}lv[i]+=(Math.min(1,tgt)-lv[i])*.18}
 draw();requestAnimationFrame(tick)
}
size();window.addEventListener('resize',function(){size();if(RM)draw()});
for(var i=0;i<N;i++)lv[i]=RM?.12+.5*Math.pow(Math.sin((i+2)/N*Math.PI),2)*(.6+.4*Math.abs(Math.sin(i*2.3))):idle(i);
if(RM)draw();else requestAnimationFrame(tick);
load(0,false);
})();
</script>
'''

if __name__ == '__main__':
    if '--fetch' in sys.argv: fetch(); fetch_top10()
    build()
