#!/usr/bin/env python3
"""Build a/21 + a/21s from the 2026-12-02 export, copying a/20 thumbs where possible.
Sort collections by newest acquired piece, and items inside each collection newest-first."""
from __future__ import annotations
import json, re, shutil
from pathlib import Path
from PIL import Image

EXPORT = Path("/workspace/nft-export")
OLD_A = Path("/workspace/tt-live-toastybros-clone/a/20")
OLD_HOLDINGS = OLD_A / "holdings.json"
WORK = Path("/workspace/nftwall-1125/work")
A21 = WORK / "a/21"
A21S = WORK / "a/21s"
ACQ = Path("/workspace/nft-pull/raw/2026-12-02/acquisition_index.json")
THUMB_SIZE = 280
THUMB_Q = 72
BG = (11, 13, 20)
SPRITE_COLS = 24
SPRITE_SIZES = (32, 48, 64)
SPRITE_Q = 75

NEW_COLORS = {
    "H_____Watcher": "#80deea",
    "NYLVIQUE": "#ce93d8",
    "Beyond Time": "#ffcc80",
    "Skulls Of Life": "#ef9a9a",
    "The Binary Renaissance": "#69f0ae",
    "Naughty Robots! 🤖": "#ffab40",
    "Signatures": "#76ff03",
    "XXX": "#ff5252",
    "Transient Editions": "#ff80ab",
    "Royal Self Portrait Series": "#ea80fc",
    "Unbounded": "#ffd54f",
    "Random Sh!t": "#00e676",
    "Just Failed Fantasy": "#7e57c2",
    "Tezos Free Friday": "#26c6da",
    "Not": "#ff7043",
    "Skull Stamp Collection": "#8d6e63",
    "Emotional explosion of color": "#eeff41",
    "Metaverse Cemetery": "#66bb6a",
    "Heathens.": "#2979ff",
    "G̷L̷I̷T̷C̷H̷E̷D S̷K̷U̷L̷L̷Z⚡💀 by 〽️®️Ƭᴏᴀ𝙎ᴛʏ🎭": "#ff1744",
    "Broken Pieces": "#b388ff",
    "Team Work": "#ff8a65",
    "In Catz We Trust": "#ffd54f",
    "Zwarrr": "#80cbc4",
    "Oddity": "#f48fb1",
    "Zwarrr's DRiP": "#4db6ac",
    "Glitch Kitsch.": "#e040fb",
    "tzN3TIZ3N.": "#81d4fa",
    "Black & White and GIFs All Over": "#eeeeee",
    "Bloom": "#69f0ae",
    "ENDS": "#ff6e40",
    "MADE": "#18ffff",
    "People & Places": "#ffab40",
    "RESPAWN AND COPE": "#ff5252",
    "You're Gunna Die, Make More Art": "#c6ff00",
    "Chaotic Self": "#9575cd",
    "Dreamatical pixelation": "#26a69a",
    "Event": "#ec407a",
    "Heathens+": "#448aff",
    "JimmyCrypto888's Open Editions": "#8d6e63",
    "Neowhateverism.": "#7e57c2",
    "Tactile ACID": "#76ff03",
    "TBA": "#90a4ae",
    "sixtysix": "#eeff41",
    "REMIKZ": "#e040fb",
    "NYLVIQUE - Formed Soul": "#ce93d8",
    "Archi Editions": "#80cbc4",
    "𝑬𝒕𝒆𝒓𝒏𝒂𝒍 𝑮𝒍𝒐𝒐𝒎": "#ff1744",
    "Off the Rails": "#ff6e40",
    "𝒢𝒜ℛ𝒟ℰ𝒩 𝒪ℱ ℰ𝒟ℰ𝒩": "#ffd54f",
    "[Red Series IV: Dreams Grow Where Moments Die] editions": "#ef9a9a",
    "The Grind": "#b0bec5",
    "SkeleBuddies": "#ffab40",
    "fake foil editions": "#18ffff",
    "misc_req_scrap": "#ff8a65",
    "INTEXTUAL": "#69f0ae",
    "𝖨 𝖫𝖤𝖳 𝖨𝖳 𝖨𝖭 𝖠𝖭𝖣 𝖨𝖳 𝖳𝖮𝖮𝖪 𝖤𝖵𝖤𝖱𝖸𝖳𝖧𝖨𝖭𝖦": "#7e57c2",
    "Bilen": "#ff80ab",
    "𝚒 𝚠𝚊𝚜 𝚢𝚘𝚞𝚛 𝚛𝚘𝚋𝚘𝚝 𝚌𝚘𝚖𝚙𝚊𝚗𝚒𝚘𝚗.": "#ef9a9a",
    "VELKAR": "#ff6d00",
    "R3biRth": "#d50000",
    "Surfs Up": "#29b6f6",
    "Unidentified": "#c62828",
    "Cityscape": "#ffb300",
    "Unexpressed Fractality of Progress": "#536dfe",
    "Digital Art": "#00e676",
    "MK//ARCHIVES [EDITIONS]": "#7e57c2",
    "Threshold Protocols": "#ef5350",
    "Pixeltopia": "#ff4081",
    "Soul Flare": "#ff6d00",
    "Chromatown": "#d500f9",
    "re:vacio": "#26c6da",
    "║▌│█║▌Some Barcode Studies ║▌│█║▌": "#b0bec5",
    "clown show": "#ff4081",
    "Glitch": "#76ff03",
    "SAVED": "#ffd54f",
}




def raw_key(name: str) -> str:
    return re.sub(r"\s+", " ", (name or "").strip())

def short_n(title: str) -> str:
    t = (title or "").strip()
    if re.fullmatch(r"\d+", t):
        return t
    m = re.search(r"#(\d+)", t)
    if m:
        return "#" + m.group(1)
    m = re.search(r"\((\d+)\)", t)
    if m:
        return "#" + m.group(1)
    m = re.search(r"(\d+)$", t)
    if m:
        return "#" + m.group(1)
    return t

def sort_key(it: dict):
    acq = it.get("acq") or 0
    return (-int(acq), it["n"], it["title"].lower())

def acq_key(x: dict, index: dict) -> tuple:
    ch = x.get("chain")
    if ch == "solana":
        k = "|".join(("solana", x.get("mint") or "", ""))
    else:
        c = x.get("contract_address") or ""
        if ch != "tezos":
            c = c.lower()
        k = "|".join((ch, c, str(x.get("token_id") or "")))
    rec = (index.get("items") or {}).get(k) or {}
    return int(rec.get("acq") or 0), rec.get("acq_est") or "", rec.get("source") or ""

ID_OVERRIDE = {
    "𝑬𝒕𝒆𝒓𝒏𝒂𝒍 𝑮𝒍𝒐𝒐𝒎": "etgloom",
    "𝒢𝒜ℛ𝒟ℰ𝒩 𝒪ℱ ℰ𝒟ℰ𝒩": "goeden",
    "𝖨 𝖫𝖤𝖳 𝖨𝖳 𝖨𝖭 𝖠𝖭𝖣 𝖨𝖳 𝖳𝖮𝖮𝖪 𝖤𝖵𝖤𝖱𝖸𝖳𝖧𝖨𝖭𝖦": "iletitin",
    "𝚒 𝚠𝚊𝚜 𝚢𝚘𝚞𝚛 𝚛𝚘𝚋𝚘𝚝 𝚌𝚘𝚖𝚙𝚊𝚗𝚒𝚘𝚗.": "robotco",
    "║▌│█║▌Some Barcode Studies ║▌│█║▌": "sbs",
    "Glitch": "glitch",
}

def make_id(raw: str, n: int, used: set) -> str:
    if raw in ID_OVERRIDE:
        cand = ID_OVERRIDE[raw]
        base = cand
        i = 2
        while cand in used:
            cand = (base + str(i))[:8]
            i += 1
        used.add(cand)
        return cand
    alnum = re.sub(r"[^a-z0-9]", "", raw.lower())
    cand = (alnum[:2] or "xx") if n >= 2 else (alnum[:6] or "item")
    base = cand
    i = 2
    while cand in used:
        cand = (base + str(i))[:8]
        i += 1
    used.add(cand)
    return cand

def convert_thumb(src: Path, dst: Path) -> None:
    Image.MAX_IMAGE_PIXELS = 200_000_000
    im = Image.open(src)
    im.load()
    if getattr(im, "is_animated", False):
        im.seek(0)
    if im.mode in ("P", "LA"):
        im = im.convert("RGBA")
    w, h = im.size
    sc = THUMB_SIZE / max(w, h)
    if sc < 1:
        im = im.resize((max(1, round(w * sc)), max(1, round(h * sc))), Image.Resampling.LANCZOS)
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, BG)
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != "RGB":
        im = im.convert("RGB")
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "WEBP", quality=THUMB_Q, method=6)

def filename_for(it: dict) -> str:
    ch = it.get("ch")
    if it.get("e"):
        prefix = {"base": "bas", "tezos": "xtz", "robinhood": "rhc", "optimism": "op"}.get(ch, "eth")
        return f"{prefix}-{str(it['e']).lower()}-{it['i']}.webp"
    return f"sol-{it['m']}.webp"

def cover(im: Image.Image, size: int) -> Image.Image:
    im = im.convert("RGB")
    s = size / min(im.size)
    w, h = max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))
    r = im.resize((w, h), Image.Resampling.LANCZOS)
    x = max(0, (w - size) // 2)
    y = max(0, (h - size) // 2)
    return r.crop((x, y, x + size, y + size))

def main():
    if A21.exists():
        shutil.rmtree(A21)
    if A21S.exists():
        shutil.rmtree(A21S)
    A21.mkdir(parents=True, exist_ok=True)
    A21S.mkdir(parents=True, exist_ok=True)

    nfts = json.loads((EXPORT / "nfts.json").read_text())
    spam = json.loads((EXPORT / "spam.json").read_text())
    old = json.loads(OLD_HOLDINGS.read_text())
    acq_index = json.loads(ACQ.read_text())

    spam_mints = {x.get("mint") for x in (spam if isinstance(spam, list) else spam.get("items") or []) if x.get("mint")}
    spam_keys = {
        (x.get("chain"), (x.get("contract_address") or "").lower(), str(x.get("token_id") or ""))
        for x in (spam if isinstance(spam, list) else spam.get("items") or []) if x.get("contract_address")
    }

    style = {}
    used_ids = set()
    for c in old["collections"]:
        style[raw_key(c["raw"])] = {"id": c["id"], "name": c["name"], "color": c["color"]}
        used_ids.add(c["id"])

    included = []
    for x in nfts:
        chain = x.get("chain")
        mint = x.get("mint") or ""
        key = (chain, (x.get("contract_address") or "").lower(), str(x.get("token_id") or ""))
        if x.get("is_spam") or mint in spam_mints or key in spam_keys:
            continue
        if x.get("kind") == "collection_account":
            continue
        if not x.get("in_wallet_now"):
            continue
        included.append(x)

    groups = {}
    for x in included:
        raw = raw_key(x.get("collection_name") or "")
        if x.get("kind") == "no_collection" or raw in {"", "_no_collection"}:
            raw = "_no_collection"
        groups.setdefault(raw, []).append(x)

    collections = []
    copied = made = 0
    missing = []
    for raw, items_src in groups.items():
        st = style.get(raw) or {}
        n = len(items_src)
        cid = st.get("id") or make_id(raw, n, used_ids)
        name = st.get("name") or ("Standalone" if raw == "_no_collection" else raw)
        color = st.get("color") or NEW_COLORS.get(raw) or "#9aa0a6"
        items = []
        for x in items_src:
            title = (x.get("token_name") or "NFT").strip()
            it = {"n": short_n(title), "title": title}
            ch = x.get("chain")
            if ch == "solana":
                it["m"] = x["mint"]
            else:
                it["e"] = x["contract_address"]
                it["i"] = str(x.get("token_id") or "")
                if ch in ("base", "tezos", "robinhood"):
                    it["ch"] = ch
            if x.get("has_animation") or x.get("animation_url"):
                it["a"] = 1
            if x.get("kind") == "listed_on_marketplace":
                it["l"] = 1
            unix, acq_est, acq_src = acq_key(x, acq_index)
            it["acq"] = unix
            items.append(it)

            fn = filename_for(it)
            old_p = OLD_A / fn
            dst_p = A21 / fn
            if old_p.exists():
                shutil.copy2(old_p, dst_p)
                copied += 1
            else:
                src_p = Path(x.get("local_thumb_path") or "")
                if not src_p.exists():
                    src_p = Path(x.get("local_media_path") or "")
                if not src_p.exists():
                    missing.append(f"{title} ({fn})")
                    continue
                convert_thumb(src_p, dst_p)
                made += 1

        items.sort(key=sort_key)
        collections.append({
            "id": cid, "name": name, "raw": raw, "color": color, "n": len(items), "items": items
        })

    if missing:
        raise SystemExit("Missing media/thumb:\n" + "\n".join(missing))

    def coll_sort(c):
        newest = max((it.get("acq") or 0) for it in c["items"]) if c["items"] else 0
        return (-int(newest), c["name"].lower())

    collections.sort(key=coll_sort)
    total = sum(c["n"] for c in collections)
    holdings = {"count": total, "collections": collections}
    (A21 / "holdings.json").write_text(json.dumps(holdings, ensure_ascii=False, separators=(",", ":")))

    names = [filename_for(it) for c in collections for it in c["items"]]
    rows = (len(names) + SPRITE_COLS - 1) // SPRITE_COLS
    imgs = []
    for name in names:
        im = Image.open(A21 / name)
        im.load()
        imgs.append(im)
    for cell in SPRITE_SIZES:
        sheet = Image.new("RGB", (SPRITE_COLS * cell, rows * cell), BG)
        for idx, im in enumerate(imgs):
            tile = cover(im, cell)
            sheet.paste(tile, ((idx % SPRITE_COLS) * cell, (idx // SPRITE_COLS) * cell))
        dest = A21S / f"sprite-{cell}.webp"
        sheet.save(dest, "WEBP", quality=SPRITE_Q, method=6)
        print(f"Sprite {dest.name}: {sheet.size}, {dest.stat().st_size} bytes")
        sheet.close()
    for im in imgs:
        im.close()

    manifest = {
        "cols": SPRITE_COLS,
        "cell": 64,
        "count": len(names),
        "order": "newest acquired first: collections by their newest piece, items inside each collection newest first",
        "names": names,
    }
    (A21S / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"Wall built: {old['count']} -> {total} items ({len(collections)} collections); thumbs copied={copied} made={made}")
    new_ids = [c for c in collections if c["raw"] not in style]
    for c in new_ids:
        print(" new collection", c["id"], c["raw"], c["n"], c["color"])
    shown = []
    for c in collections:
        for it in c["items"]:
            shown.append((c["name"], it.get("title") or it.get("n"), it.get("acq")))
            if len(shown) >= 8:
                break
        if len(shown) >= 8:
            break
    print("first pieces in packed/file order:")
    for i, row in enumerate(shown, 1):
        print(f"  {i}. {row[0]} / {row[1]} acq={row[2]}")

if __name__ == "__main__":
    main()
