#!/usr/bin/env python3
"""build_tt48.py - (re)generate the 'Last 48hrs or So of Twitter' block for the
therapytoaster.com home page Code block.

Usage:
  python3 build_tt48.py --posts POSTS.json --in homepage-code-vN.txt --out OUT.txt
                        [--save-posts posts.json] [--hours 48] [--max 200]

POSTS.json may be either
  * the normalized file this script writes (--save-posts), {"posts":[...]} , or
  * raw X API get_users_posts responses: one {"data":..,"includes":..} object,
    or a JSON list of them (one per pagination page).

What it does to the input file:
  * if `<!-- TT48 START -->` ... `<!-- TT48 END -->` exist, the text between
    (and including) the markers is replaced;
  * otherwise the block is inserted right after the '🎙️ My X Spaces' card
    (<div class="ttx-card ttx-spaces"> ... </div>).
It never touches anything else.  It aborts (exit 2) unless the result has
exactly one 'TherapyToaster/status/' substring (the Latest-from-Twitter embed),
exactly one START and one END marker, and the block is self-contained.
Timeline status links are built in JS ('https://x.com/'+H+'/status/'+id), and
any 'x.com/TherapyToaster/status/' inside post data is rewritten to
'x.com/i/status/', so the routine's exactly-one check keeps passing.
"""
import argparse, datetime as dt, html, json, re, sys

START, END = "<!-- TT48 START -->", "<!-- TT48 END -->"
HANDLE, USER_ID = "TherapyToaster", "215425902"
SPACES_OPEN = '<div class="ttx-card ttx-spaces">'
OWN_STATUS = re.compile(r"(?i)(?:https?://)?(?:www\.|mobile\.)?(?:x|twitter)\.com/TherapyToaster/status/")


def scrub(s):
    """Keep the routine's 'TherapyToaster/status/' count at exactly one."""
    if not isinstance(s, str):
        return s
    return OWN_STATUS.sub("https://x.com/i/status/", s)


def _urls(ent):
    out = []
    for u in (ent or {}).get("urls", []) or []:
        tco = u.get("url")
        if not tco:
            continue
        if u.get("media_key"):            # t.co that only points at attached media
            out.append([tco, "", ""])
        else:
            out.append([tco, scrub(u.get("expanded_url") or tco), scrub(u.get("display_url") or "")])
    return out


def _metrics(pm):
    if not pm:
        return None
    return {k2: pm.get(k1) for k1, k2 in (("like_count", "like"), ("retweet_count", "rt"),
            ("reply_count", "reply"), ("quote_count", "quote"), ("impression_count", "view"))
            if pm.get(k1) is not None}


def _media(keys, mmap):
    ms = [mmap[k] for k in keys or [] if k in mmap]
    if not ms:
        return None
    m = ms[0]
    if m.get("type") == "photo" and m.get("url"):
        src = m["url"] + ("&" if "?" in m["url"] else "?") + "name=small"
    elif m.get("preview_image_url"):
        src = m["preview_image_url"]
        if "/amplify_video_thumb/" in src or "/ext_tw_video_thumb/" in src:
            src += ("&" if "?" in src else "?") + "name=small"
    else:
        return {"type": m.get("type"), "thumb": "", "count": len(ms)}
    out = {"type": m.get("type"), "thumb": src, "count": len(ms)}
    if m.get("width") and m.get("height"):
        out["w"], out["h"] = m["width"], m["height"]
    if m.get("alt_text"):
        out["alt"] = m["alt_text"]
    return out


def normalize(raw):
    """Raw get_users_posts page(s) -> (posts, user)."""
    pages = raw if isinstance(raw, list) else [raw]
    posts, user, seen = [], {}, set()
    for pg in pages:
        inc = pg.get("includes", {}) or {}
        mmap = {m["media_key"]: m for m in inc.get("media", []) or []}
        tmap = {t["id"]: t for t in inc.get("tweets", []) or []}
        for u in inc.get("users", []) or []:
            if u.get("id") == USER_ID or u.get("username", "").lower() == HANDLE.lower():
                user = {"name": u.get("name"), "username": u.get("username"),
                        "pfp": (u.get("profile_image_url") or "").replace("_normal.", "_bigger."),
                        "verified": bool(u.get("verified"))}
        for p in pg.get("data", []) or []:
            if p["id"] in seen:
                continue
            seen.add(p["id"])
            refs = {r["type"]: r["id"] for r in p.get("referenced_tweets", []) or []}
            text = (p.get("note_tweet") or {}).get("text") or p.get("text", "")
            ent = (p.get("note_tweet") or {}).get("entities") or p.get("entities")
            q = {"id": p["id"], "created_at": p["created_at"], "kind": "post"}
            metrics = _metrics(p.get("public_metrics"))
            if "retweeted" in refs:
                q["kind"] = "repost"
                m = re.match(r"RT @(\w+):", text)
                if m:
                    q["rt_handle"] = m.group(1)
                orig = tmap.get(refs["retweeted"])
                if orig:   # full (untruncated) original text + its own entities/metrics
                    text = (orig.get("note_tweet") or {}).get("text") or orig.get("text", text)
                    ent = (orig.get("note_tweet") or {}).get("entities") or orig.get("entities")
                    metrics = _metrics(orig.get("public_metrics")) or metrics
                    keys = (orig.get("attachments") or {}).get("media_keys") or (p.get("attachments") or {}).get("media_keys")
                else:
                    keys = (p.get("attachments") or {}).get("media_keys")
                q["orig_id"] = refs["retweeted"]
            else:
                keys = (p.get("attachments") or {}).get("media_keys")
                if "replied_to" in refs:
                    q["kind"] = "reply"
                elif "quoted" in refs:
                    q["kind"] = "quote"
                if "quoted" in refs:
                    qt = tmap.get(refs["quoted"])
                    q["quote"] = {"id": refs["quoted"]}
                    if qt:
                        qtext = qt.get("text", "")
                        q["quote"]["text"] = scrub(qtext[:280] + ("…" if len(qtext) > 280 else ""))
                        qk = (qt.get("attachments") or {}).get("media_keys")
                        if not keys and qk:
                            keys = qk
            q["text"] = scrub(text)
            u = _urls(ent)
            if u:
                q["urls"] = u
            med = _media(keys, mmap)
            if med:
                q["media"] = med
            if metrics:
                q["metrics"] = metrics
            posts.append(q)
    posts.sort(key=lambda x: x["created_at"], reverse=True)
    return posts, user


def load_posts(path):
    raw = json.load(open(path, encoding="utf-8"))
    if isinstance(raw, dict) and "posts" in raw:
        return raw["posts"], raw.get("user") or {}, raw.get("meta") or {}
    posts, user = normalize(raw)
    return posts, user, {}


def select(posts, hours, maxn, now):
    cut = now - dt.timedelta(hours=hours)
    def ts(p):
        return dt.datetime.fromisoformat(p["created_at"].replace("Z", "+00:00"))
    recent = [p for p in posts if ts(p) >= cut]
    if len(recent) < 3:                  # quiet stretch: latest 10 regardless
        recent = posts[:10]
    return recent[:maxn]


CSS = """<style>#tt48{background:#111;border:2px solid #FFD400;border-radius:14px;padding:22px 18px 16px;margin:0 auto 50px;max-width:640px;box-sizing:border-box;font-family:inherit;color:#dee3de;position:relative;min-width:0}
#tt48 *{box-sizing:border-box}
#tt48 .t4h{margin:0 0 4px;color:#FFD400;text-align:center;text-shadow:-2px 0 rgba(255,40,60,.75),2px 0 rgba(0,240,255,.65)}
#tt48 .t4s{margin:0 0 12px;text-align:center;font-size:13px;opacity:.85}
#tt48 .t4f{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:0 0 12px}
#tt48 .t4f button{font:inherit;font-size:13px;font-weight:700;padding:5px 12px;border-radius:999px;border:2px solid #FFD400;background:#000;color:#FFD400;cursor:pointer;line-height:1.2}
#tt48 .t4f button[aria-pressed=true]{background:#FFD400;color:#05070d}
#tt48 .t4l{max-height:600px;overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;padding:2px 6px 2px 2px;scrollbar-color:#FFD400 #000;scrollbar-width:thin;border-top:1px solid rgba(255,212,0,.3);border-bottom:1px solid rgba(255,212,0,.3)}
#tt48 .t4l::-webkit-scrollbar{width:8px}#tt48 .t4l::-webkit-scrollbar-thumb{background:#FFD400;border-radius:8px}#tt48 .t4l::-webkit-scrollbar-track{background:#000}
#tt48 .t4c{display:flex;gap:10px;background:#000;border:1px solid rgba(255,212,0,.35);border-radius:12px;padding:12px;margin:10px 0;min-width:0;transition:box-shadow .2s,border-color .2s;text-align:left}
#tt48 .t4c:hover{border-color:#FFD400;box-shadow:-3px 0 0 rgba(255,40,60,.8),3px 0 0 rgba(0,240,255,.8)}
#tt48 .t4p{flex:none;width:44px;height:44px;border-radius:50%;border:2px solid #FFD400;object-fit:cover;background:#222}
#tt48 .t4b{flex:1;min-width:0}
#tt48 .t4n{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 6px;font-size:14px;line-height:1.35;min-width:0}
#tt48 .t4n b{color:#FFD400;overflow-wrap:anywhere}#tt48 .t4n span{opacity:.75}
#tt48 .t4k{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.03em;text-transform:uppercase;padding:1px 7px;border-radius:999px;margin:3px 0 0;color:#05070d;background:#FFD400}
#tt48 .t4k.r{background:rgba(0,240,255,.85)}#tt48 .t4k.p{background:rgba(255,40,60,.9);color:#fff}
#tt48 .t4t{margin:6px 0 0;font-size:15px;line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word}
#tt48 .t4t a,#tt48 .t4q a{color:#FFD400;text-decoration:none}#tt48 .t4t a:hover{text-decoration:underline}
#tt48 .t4m{position:relative;display:block;margin:10px 0 0;border-radius:10px;overflow:hidden;border:1px solid rgba(255,212,0,.3);background:#111;max-width:100%}
#tt48 .t4m img{display:block;width:100%;height:auto;max-height:300px;object-fit:cover}
#tt48 .t4m i{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:54px;height:54px;border-radius:50%;background:rgba(0,0,0,.7);border:2px solid #FFD400;color:#FFD400;font-style:normal;font-size:22px;display:flex;align-items:center;justify-content:center;padding-left:4px}
#tt48 .t4m em{position:absolute;right:8px;bottom:8px;font-style:normal;font-size:12px;font-weight:700;background:rgba(0,0,0,.75);color:#FFD400;padding:2px 8px;border-radius:999px}
#tt48 .t4q{display:block;margin:8px 0 0;padding:8px 10px;border-left:3px solid rgba(0,240,255,.8);background:#111;border-radius:6px;font-size:13px;line-height:1.4;overflow-wrap:anywhere;white-space:pre-wrap;color:#dee3de!important;text-decoration:none!important}
#tt48 .t4x{display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;margin:10px 0 0;font-size:13px}
#tt48 .t4x span{opacity:.8}
#tt48 .t4x a{margin-left:auto;color:#FFD400;font-weight:700;text-decoration:none;white-space:nowrap}#tt48 .t4x a:hover{text-decoration:underline}
#tt48 .t4e{text-align:center;padding:20px;opacity:.8}
#tt48 .t4o{margin:12px 0 0;text-align:center}#tt48 .t4o a{color:#FFD400;font-weight:700;text-decoration:none}
@media (max-width:767px){#tt48{padding:16px 10px 12px}#tt48 .t4l{max-height:560px;padding-right:2px}#tt48 .t4c{padding:10px;gap:8px}#tt48 .t4p{width:36px;height:36px}#tt48 .t4t{font-size:14px}#tt48 .t4m img{max-height:260px}#tt48 .t4x a{margin-left:0}}
</style>"""

JS = r"""<script>(function(){var R=document.getElementById('tt48');if(!R||R.dataset.on)return;R.dataset.on=1;
var D;try{D=JSON.parse(document.getElementById('tt48-data').textContent)}catch(e){return}
var H=D.user&&D.user.username||'TherapyToaster',NM=D.user&&D.user.name||H,PF=D.user&&D.user.pfp||'',L=R.querySelector('.t4l'),S=R.querySelector('.t4s'),F='all';
function st(id){return 'https://x.com/'+H+'/'+'status/'+id}
function es(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function ago(t){var s=(Date.now()-t)/1e3;if(s<60)return 'now';if(s<3600)return Math.floor(s/60)+'m';if(s<86400)return Math.floor(s/3600)+'h';if(s<604800)return Math.floor(s/86400)+'d';return new Date(t).toLocaleDateString(undefined,{month:'short',day:'numeric'})}
function nf(n){return n>=1e6?(n/1e6).toFixed(1).replace(/\.0$/,'')+'M':n>=1e3?(n/1e3).toFixed(1).replace(/\.0$/,'')+'K':String(n)}
function tx(t,u){var m={};(u||[]).forEach(function(x){m[x[0]]=x});var s=es(t);
s=s.replace(/https?:\/\/t\.co\/[A-Za-z0-9]+/g,function(k){var x=m[k];if(x&&!x[1])return '';var h=x&&x[1]||k,d=x&&x[2]||k.replace(/^https?:\/\//,'');return '<a href="'+es(h)+'" target="_blank" rel="noopener noreferrer nofollow">'+es(d)+'</a>'});
s=s.replace(/(^|[^\w&\/])@(\w{1,15})/g,function(a,p,h){return p+'<a href="https://x.com/'+h+'" target="_blank" rel="noopener noreferrer">@'+h+'</a>'});
s=s.replace(/(^|\s)#(\w+)/g,function(a,p,h){return p+'<a href="https://x.com/hashtag/'+encodeURIComponent(h)+'" target="_blank" rel="noopener noreferrer">#'+h+'</a>'});return s.replace(/\s+$/,'')}
var now=Date.now(),win=(D.hours||48)*36e5,all=D.posts.map(function(p){p.t=Date.parse(p.created_at);return p}),P=all.filter(function(p){return now-p.t<=win});if(P.length<3)P=all.slice(0,10);
var K={reply:['Reply','r'],repost:['Repost','p'],quote:['Quote','']};
function card(p){var k=K[p.kind],m=p.media,x=p.metrics||{},h='<article class="t4c" data-k="'+p.kind+'"><img class="t4p" src="'+es(PF)+'" alt="" width="44" height="44" loading="lazy" decoding="async"><div class="t4b"><div class="t4n"><b>'+es(NM)+'</b><span>@'+es(H)+' · <time datetime="'+p.created_at+'" title="'+es(new Date(p.t).toLocaleString())+'">'+ago(p.t)+'</time></span></div>';
if(k)h+='<span class="t4k '+k[1]+'">'+(p.kind=='repost'&&p.rt_handle?'🔁 Reposted @'+es(p.rt_handle):k[0])+'</span>';
if(p.text)h+='<div class="t4t">'+tx(p.text,p.urls)+'</div>';
if(p.quote&&p.quote.text)h+='<a class="t4q" href="https://x.com/i/status/'+p.quote.id+'" target="_blank" rel="noopener noreferrer">'+es(p.quote.text)+'</a>';
if(m&&m.thumb){var r=m.w&&m.h?' width="'+m.w+'" height="'+m.h+'"':'';h+='<a class="t4m" href="'+st(p.id)+'" target="_blank" rel="noopener noreferrer"><img src="'+es(m.thumb)+'" alt="'+es(m.alt||'')+'"'+r+' loading="lazy" decoding="async">'+(m.type=='photo'?'':'<i>▶</i>')+(m.count>1?'<em>+'+(m.count-1)+'</em>':'')+'</a>'}
h+='<div class="t4x">';if(x.reply!=null)h+='<span title="Replies">💬 '+nf(x.reply)+'</span>';if(x.rt!=null)h+='<span title="Reposts">🔁 '+nf(x.rt)+'</span>';if(x.like!=null)h+='<span title="Likes">♥ '+nf(x.like)+'</span>';if(x.view!=null)h+='<span title="Views">👁 '+nf(x.view)+'</span>';
return h+'<a href="'+st(p.id)+'" target="_blank" rel="noopener noreferrer">View on Twitter ↗</a></div></div></article>'}
function draw(){var Q=P.filter(function(p){return F=='all'||(F=='post'?(p.kind=='post'||p.kind=='quote'):p.kind==F)});L.innerHTML=Q.length?Q.map(card).join(''):'<p class="t4e">Nothing here in the last 48 hours.</p>';L.scrollTop=0}
var c={all:P.length,post:0,reply:0,repost:0};P.forEach(function(p){c[p.kind=='quote'?'post':p.kind]++});
R.querySelectorAll('.t4f button').forEach(function(b){var f=b.getAttribute('data-f');b.textContent+=' ('+c[f]+')';b.onclick=function(){F=f;R.querySelectorAll('.t4f button').forEach(function(o){o.setAttribute('aria-pressed',o===b)});draw()}});
if(P.length){var a=ago(P[0].t);S.textContent=P.length+' posts · last '+(D.hours||48)+' hours · newest '+(a=='now'?'just now':a+' ago')}
draw()})();</script>"""


def render_block(posts, user, meta):
    data = {"user": user or {"username": HANDLE}, "hours": meta.get("hours", 48),
            "fetched_at": meta.get("fetched_at"), "posts": [
                {k: v for k, v in p.items() if k != "t"} for p in posts]}
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    js = js.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    js = scrub(js)
    html_ = (START + CSS +
             '<section id="tt48" class="tt48" aria-label="Last 48hrs or So of Twitter">'
             '<h2 class="t4h">Last 48hrs or So of Twitter</h2>'
             '<p class="t4s">@' + HANDLE + '’s posts from roughly the last two days</p>'
             '<div class="t4f" role="group" aria-label="Filter posts">'
             '<button type="button" data-f="all" aria-pressed="true">All</button>'
             '<button type="button" data-f="post" aria-pressed="false">Posts</button>'
             '<button type="button" data-f="reply" aria-pressed="false">Replies</button>'
             '<button type="button" data-f="repost" aria-pressed="false">Reposts</button></div>'
             '<div class="t4l" tabindex="0"><p class="t4e">Loading the last 48 hours…</p></div>'
             '<noscript><p class="t4e">Turn on JavaScript to see the timeline.</p></noscript>'
             '<p class="t4o"><a href="https://x.com/' + HANDLE + '" target="_blank" rel="noopener noreferrer">See everything on Twitter ↗</a></p>'
             '<script type="application/json" id="tt48-data">' + js + '</script>'
             + JS + '</section>' + END)
    return html_


def _spaces_end(src):
    i = src.find(SPACES_OPEN)
    if i < 0:
        return -1
    depth, pos = 0, i
    tag = re.compile(r"<(/?)div\b[^>]*>", re.I)
    for m in tag.finditer(src, i):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    return -1


def splice(src, block):
    a, b = src.find(START), src.find(END)
    if a >= 0 and b > a:
        return src[:a] + block + src[b + len(END):]
    if a >= 0 or b >= 0:
        raise SystemExit("TT48 markers are unbalanced; refusing to edit")
    j = _spaces_end(src)
    if j < 0:
        raise SystemExit("Could not find the My X Spaces card to anchor after")
    return src[:j] + block + src[j:]


def check(out):
    errs = []
    if out.count("TherapyToaster/status/") != 1:
        errs.append("TherapyToaster/status/ count = %d (need 1)" % out.count("TherapyToaster/status/"))
    if out.count(START) != 1 or out.count(END) != 1:
        errs.append("marker counts %d/%d" % (out.count(START), out.count(END)))
    if 'id="tt48"' not in out[out.find(START):out.find(END)]:
        errs.append("block missing")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--posts", required=True)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--save-posts")
    ap.add_argument("--hours", type=float, default=48)
    ap.add_argument("--max", type=int, default=200)
    a = ap.parse_args()
    posts, user, meta = load_posts(a.posts)
    now = dt.datetime.now(dt.timezone.utc)
    sel = select(posts, a.hours, a.max, now)
    meta = dict(meta, hours=a.hours, fetched_at=meta.get("fetched_at") or now.strftime("%Y-%m-%dT%H:%M:%SZ"))
    if a.save_posts:
        json.dump({"meta": dict(meta, source="x get_users_posts id=" + USER_ID, count=len(sel)),
                   "user": user, "posts": sel}, open(a.save_posts, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    src = open(a.inp, encoding="utf-8").read()
    out = splice(src, render_block(sel, user, meta))
    errs = check(out)
    if errs:
        print("ABORT:", "; ".join(errs), file=sys.stderr)
        sys.exit(2)
    open(a.out, "w", encoding="utf-8").write(out)
    blk = out[out.find(START):out.find(END) + len(END)]
    print("posts=%d range=%s..%s in=%d out=%d block=%d" % (
        len(sel), sel[-1]["created_at"] if sel else "-", sel[0]["created_at"] if sel else "-",
        len(src), len(out), len(blk)))


if __name__ == "__main__":
    main()
