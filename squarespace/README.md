# therapytoaster.com: the real site's custom code

The main template in this repo is the GitHub Pages version of the look. This folder is the other half: a snapshot of the custom code that runs the live **Squarespace** site at [therapytoaster.com](https://www.therapytoaster.com), as of **2026-12-02**. It is here so you can read it, borrow from it, or rebuild the site. Nothing in this folder is used by the Pages template, and the Pages workflow does not publish it.

Everything is plain HTML/CSS/JS pasted into Squarespace **Code blocks** (one or more per page), **Code Injection** (header and footer), and **Custom CSS**. Each file below is one paste. Media (images, GIFs, video, NFT art, music) is **not** stored here. It is loaded by URL from Squarespace's CDN, from the public [`tt-live`](https://github.com/TherapyToaster/tt-live) repo through jsDelivr / GitHub Pages, or from the original artist's own post.

Colors: yellow `#FFD400` on black. Visible text says "Twitter".

## Map: page → file → live URL

| Live page | File | Notes |
| --- | --- | --- |
| [Home](https://www.therapytoaster.com/) | [`pages/home/main-block.html`](pages/home/main-block.html) | The big main block (live bar, Choose your path with the coin-door gate, Latest from Twitter embed, 48-hour timeline, Spaces card, tees, footer extras). The hourly routine rewrites two marked regions in it. |
| | [`pages/home/tag-wall-and-ride-starship-button.html`](pages/home/tag-wall-and-ride-starship-button.html) | The Tag Wall paint canvas (`ttpw-root`) and the **Ride Starship to the Top** button (`ttpop-*`). |
| | [`pages/home/glitch-art-teaser-and-player.html`](pages/home/glitch-art-teaser-and-player.html) | Home glitch-art teaser ("Prime piece") plus the radio player. |
| | [`pages/home/starship-launch-pad.html`](pages/home/starship-launch-pad.html), [`merch-strip.html`](pages/home/merch-strip.html), [`floating-skulls.html`](pages/home/floating-skulls.html) | Launch pad scene, merch strip, floating skulls and dots. |
| [Toasted Art](https://www.therapytoaster.com/toasted-art) (was /glitch-art) | [`pages/glitch-art/page-code-v103.html`](pages/glitch-art/page-code-v103.html) | Graffiti wall banner, glitch gallery (342 pieces, newest first, lightbox, "View post on Twitter"). Piece images are linked from the original posts. |
| | [`pages/glitch-art/art-accounts-strip.html`](pages/glitch-art/art-accounts-strip.html) | "Signal Rack" strip of featured art accounts. |
| NFT walls: [/nft-wall](https://www.therapytoaster.com/nft-wall), [/mr-toastys-nft-wall](https://www.therapytoaster.com/mr-toastys-nft-wall), Home, [/skullz](https://www.therapytoaster.com/skullz) | [`pages/nft-wall/wall-embed-v22.html`](pages/nft-wall/wall-embed-v22.html) | **Wall v22**, the same embed on all four pages. Data comes from `tt-live@a501f785…/a/21/holdings.json`: 179 collections, 1,091 pieces, newest first. |
| | [`pages/nft-wall/nft-wall-page-share-v1.html`](pages/nft-wall/nft-wall-page-share-v1.html) | The standalone /nft-wall page: share wrapper v1 + wall v22. |
| [Skullz](https://www.therapytoaster.com/skullz) | [`pages/skullz/story-page.html`](pages/skullz/story-page.html) | Story page and game launcher. The game itself is hosted in `tt-live`. |
| [Arcade](https://www.therapytoaster.com/arcade) | [`pages/arcade/arcade-page.html`](pages/arcade/arcade-page.html) | Toaster Arcade page. Toaster Tanks and Stickdeath live inside it. |
| [Music / Toaster Radio](https://www.therapytoaster.com/music) | [`pages/music/toaster-radio-page-code-v4.html`](pages/music/toaster-radio-page-code-v4.html) | Radio page with the track list. Audio is loaded by URL. |
| [Shop](https://www.therapytoaster.com/shop) | [`pages/shop/`](pages/shop) | Shop block, floating merch, "New tees" v24. |
| [Toaster Tanks](https://www.therapytoaster.com/toaster-tanks), [Stickdeath](https://www.therapytoaster.com/stickdeath) | [`pages/toaster-tanks/`](pages/toaster-tanks), [`pages/stickdeath/`](pages/stickdeath) | Browser games. |
| [My One of a Kind](https://www.therapytoaster.com/my-one-of-a-kind) | [`pages/my-one-of-a-kind/page.html`](pages/my-one-of-a-kind/page.html) | |
| [Food reviews](https://www.therapytoaster.com/food-reviews) | [`pages/food-reviews/`](pages/food-reviews) | |
| [Insider Threat](https://www.therapytoaster.com/insider-threat) | [`pages/insider-threat/`](pages/insider-threat) | |
| [About](https://www.therapytoaster.com/about), [Therapy Toaster](https://www.therapytoaster.com/therapy-toaster), [Pinterest](https://www.therapytoaster.com/pinterest), [NFTs to Tees collab](https://www.therapytoaster.com/nfts-to-tees-collab), [Town](https://www.therapytoaster.com/town) | [`pages/about/`](pages/about), [`therapy-toaster/`](pages/therapy-toaster), [`pinterest/`](pages/pinterest), [`nfts-to-tees-collab/`](pages/nfts-to-tees-collab), [`town/`](pages/town) | |
| Privacy, Terms, Shipping & returns, Cookies | [`pages/legal/`](pages/legal) | |
| Header and footer injection | [`code-injection/header.html`](code-injection/header.html), [`code-injection/footer.html`](code-injection/footer.html) | Fonts, SEO / share meta, header background, neon sign, loaders. Captured from the live pages. |
| Custom CSS | [`code-injection/custom.css`](code-injection/custom.css) | The compiled site CSS add-on (v39). |
| tt-pages loader | [`tt-pages/home-v1.js`](tt-pages/home-v1.js), [`shop-v1.js`](tt-pages/shop-v1.js) | Speed bundles. The footer loads them from `tt-live@23df0fb…/site-pages/` through jsDelivr. |
| Retired | [`archive/cotys-space-code-v300.html`](archive/cotys-space-code-v300.html) | Coty's Space page (a throwback profile page). It is no longer in the site map; kept as an archive. |

## Helper scripts ([`tools/`](tools))

These ran on the author's machine and use paths under `/workspace`. Read them as reference; edit the paths before running.

| Script | What it does |
| --- | --- |
| [`verify/verify_live.sh`](tools/verify/verify_live.sh) | Read-only check (curl GETs only) that the speed, injection and loader changes are live on 13 pages. Exit 0 = all PASS. |
| [`home-routine/build_tt48.py`](tools/home-routine/build_tt48.py) | Builds the 48-hour Twitter timeline between the `TT48` markers in the Home block. |
| [`home-routine/apply_handle.py`](tools/home-routine/apply_handle.py), [`apply_speed_v1.py`](tools/home-routine/apply_speed_v1.py) | Chain steps for the hourly Home rebuild: handle wording, and the idempotent speed pass (keeps exactly one `TherapyToaster/status/` link). |
| [`glitch-art-routine/build_glitch_art_page.py`](tools/glitch-art-routine/build_glitch_art_page.py) | Adds new pieces to the Toasted Art grid, newest first. |
| [`nft-wall/build_wall_a21.py`](tools/nft-wall/build_wall_a21.py) | Builds the wall data folder (`a/21`) from an NFT export: collections sorted by newest piece, items newest-first, thumbnails and sprites. |
| [`music/build_radio_page.py`](tools/music/build_radio_page.py) | Builds the Toaster Radio page code from the track list. |
| [`injection/`](tools/injection) | Builders and extractors for the header/footer injection and per-page blocks. |
| [`verify/check_space.py`](tools/verify/check_space.py), [`live-status.yml`](tools/verify/live-status.yml), [`apply_live_banner.py`](tools/verify/apply_live_banner.py) | The Twitter Spaces live-bar checker. It reads `X_BEARER_TOKEN` from the environment or a GitHub secret. Never put a token in a file. |

## How the hourly routines work

- **Latest from Twitter (hourly):** swaps the one embedded post id in the Home main block, rebuilds the 48-hour timeline, runs the chain scripts, and pastes the result. Exactly one `TherapyToaster/status/` link must remain.
- **Glitch art (every 3 hours):** finds new glitch art in Coty's own posts, adds it to `/toasted-art` newest first, and refreshes the Home teaser.

## What is deliberately not here

- Ashley's `/AshleySavvie` page code. It belongs to her.
- Raw NFT, GIF, music, and image files. They are linked by URL, from `tt-live` or the original artist's post. Other artists' work stays theirs.
- Tokens, keys, remotes with credentials, and any private address or photo.
