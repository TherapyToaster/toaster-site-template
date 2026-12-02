# Yellow-and-black personal site

A glitchy personal site in the style of [therapytoaster.com](https://www.therapytoaster.com): X-yellow `#FFD400`, black, cyan and red text accents, hazard-tape stripes. Click **Use this template**, edit one file, and publish free on GitHub Pages. No install and no build.

![Desktop preview, including the Twitter Spaces live bar](docs/screenshot-desktop.png)

![Mobile preview](docs/screenshot-mobile.png)

<details><summary>Full page with every optional section turned on</summary>

![Full page: path picker, notices, latest post, shop video, links, spotlight card, gallery, Tag Wall](docs/screenshot-features.png)

</details>

The yellow EXAMPLE strip and placeholder cards are demo content; replace them with yours. The yellow bar in the screenshots is the live-Space preview (`?live=1`). On your site it stays hidden until you are actually live.

## Use this template

1. Click **Use this template**, then **Create a new repository**. Pick a name. `yourname.github.io` becomes a user site at the root of that domain. Any other name becomes a project site at `https://yourname.github.io/repo-name/`.
2. On GitHub, open `site.config.json` and click the pencil. Replace the EXAMPLE values. Commit to `main`.
3. Turn on Pages: **Settings → Pages → Build and deployment → Source: GitHub Actions**. The included workflow publishes `main`. Give it a minute, then open the URL shown on that settings page. If the first run does not start, open the **Actions** tab, choose **Deploy GitHub Pages**, and click **Run workflow**. New repositories sometimes ask you to enable Actions once. Do that if GitHub shows the button.

That is the whole setup. The rest of this file is for when you want to change a section or turn on the live bar.

## What you edit

Everything visitors see comes from [`site.config.json`](site.config.json). Text is plain text. A value that is a link must start with `https://`, or be a relative path like `assets/me.jpg`, or be an on-page link like `#games`.

| You want to change | Key |
| --- | --- |
| Name in the corner and the browser tab | `name` and `nameLines` |
| Yellow line under the header | `tagline` |
| Photo | `avatar.src` and `avatar.alt`. Put a square image in `assets/` and point `src` at it, for example `assets/me.jpg`. |
| Red button | `hero.tape` is the label. `hero.url` is where it goes. Leave `url` blank and the button shows `hero.message`. |
| Yellow link list | `nav`. `current: true` underlines the page you are on. |
| Digit counters | `stats`. These are words you type. They are not a live hit counter. Delete the array to hide them. |
| Notice board | `notices`. A real date (`"Oct 21, 2026"`) sorts newest first and gets a NEW mark for 4 days. A word instead of a date (`"Start here"`, `"Tip"`) keeps the notice in list order and never looks stale. The demo notices use words so they stay evergreen. |
| Social row | `socials`. Icon names: `twitter`, `tiktok`, `instagram`, `kick`, `youtube`, `twitch`, `discord`, `github`, `facebook`, `website`. |
| Latest from Twitter: one post | `twitter.mode: "post"` (the default) and `twitter.latestPostId`. On Twitter, open the post and copy the long number at the end of the link (`twitter.com/name/status/1234567890123456789`). |
| Latest from Twitter: recent posts | `twitter.mode: "recent"`, `twitter.userId`, `twitter.maxPosts` (1–20). Reads `feed.json`, which the optional feed workflow writes. See [Recent posts feed](#recent-posts-feed). |
| Choose your path hero | `paths`. `cards` is up to 6 cards (`icon`, `kicker`, `title`, `text`, `url`, `action`). `badge` is the yellow tag above the heading. `gate` is an optional reveal button label; leave it blank to show the cards right away. `paths.enabled: false` hides it. |
| Shop video | `shopVideo`. `src` is a short muted `.mp4` that autoplays and loops; `poster` is the still image. Visitors with reduced motion get the poster only. Leave `src` blank to show just the poster, or set `enabled: false`. |
| Book, shop, and other wide cards | `links` |
| Games and extra pages | `games` |
| Spotlight card (Mint-card style) | Add `"variant": "spotlight"` to any `links` or `games` item. Extra keys: `badge`, `image`, `imageAlt`, `meta`. A holo frame for the one thing you want to push. It is just a link card, so point it wherever you like. |
| Gallery with lightbox | `gallery` is a list of `{ "src", "alt", "caption", "full" }`. `full` is an optional bigger image for the lightbox. Arrow keys flip through; Esc closes. `galleryTitle` and `galleryNote` set the heading. Empty the list to hide it. |
| Tag Wall paint canvas | `tagWall`. Spray, fat marker, toast/Cybertruck stamps, glitch brush; yellow, red, cyan, white, chrome; Clear and Download PNG; double-click for a toast burst. Runs entirely in the visitor's browser. Nothing is uploaded or saved. `filename` names the download. `enabled: false` hides it. |
| Roadmap page | `roadmap` drives [`roadmap.html`](roadmap.html). Each phase has `label`, `title`, `status` (`done`, `now`, `next`, `later`) and `items` (plain strings, or `{ "text", "done": true }`). The progress bar fills from ticked items. Link to it from `nav` with `"href": "roadmap.html"`. |
| Starship back-to-top button | `backToTop`. A toaster boards a stainless Starship and flies up the side of the page while it scrolls to the top (`durationMs`, default 5000). `showAfterPx` is how far down the button appears. With reduced motion it jumps to the top with no animation. `enabled: false` removes it. |
| Glitch burst | `effects.glitchBurst: true` adds a short red/cyan split on the wordmark every `effects.glitchEverySeconds` (minimum 4). Off by default. Color only, it never moves the text, and it stays off for reduced motion. |
| View counter | `viewCounter`. **Off by default and needs an outside service** — GitHub Pages cannot count visits. Set `enabled: true` and `url` to a counter endpoint that returns JSON (for example `{ "count": 1234 }`; change `field` if the number has another name). The count is added to the digit row. Pick a privacy-friendly service you trust; the visitor's browser calls it on every page view. |
| 404 page | [`404.html`](404.html). Self-contained, so it looks right at any broken path. Edit the text in the file. |
| About paragraph | `about`. Leave it blank to hide the section. |
| Footer note | `footer.note` |
| Yellow EXAMPLE strip | Set `showExampleBanner` to `false` when the copy is yours. |

Empty a list (`"links": []`) to hide that section. Links that are not `http` or `https` are dropped, so a bad paste cannot inject a script.

## Preview on your computer

From the project folder:

```bash
python3 -m http.server 8080
```

Open `http://127.0.0.1:8080/`. Opening `index.html` as a file will not load the config.

Add `?live=1` to preview the Twitter Spaces bar. `?live=0` forces it off.

## Recent posts feed

Leave `twitter.mode` as `"post"` and nothing changes: one embedded post from `twitter.latestPostId`.

Set `twitter.mode` to `"recent"` to show a list of your latest posts instead. The page reads [`feed.json`](feed.json). That file is written by the optional workflow [`.github/workflows/twitter-feed.yml`](.github/workflows/twitter-feed.yml), which runs [`scripts/build-feed.js`](scripts/build-feed.js). It calls `GET https://api.x.com/2/users/:id/tweets` (replies and reposts left out) and commits `feed.json` when it changes.

It uses the same secret as the Spaces bar:

1. A bearer token from the [developer portal](https://developer.x.com/), saved as a repository secret named exactly `X_BEARER_TOKEN` (**Settings → Secrets and variables → Actions → New repository secret**). The token only lives in that secret. It is never written into the site, and visitors' browsers never see it. Do not paste it into any file.
2. Your numeric user id in `twitter.userId` (or `spaces.userId`, which it falls back to). See below for how to look it up.

Until both are set, the workflow logs that it is skipping and the list shows a short "no recent posts yet" note. API errors (rate limits included) leave the old `feed.json` in place. The workflow runs every 6 hours to stay within low API read limits, and you can run it by hand from **Actions → Twitter recent posts feed → Run workflow**. Check your API plan's monthly read limit before you run it more often.

## Twitter Spaces live bar

The bar is fed by [`status.json`](status.json) in this repo. It stays hidden until that file says a Space is live and the timestamp is less than 15 minutes old.

The checker is [`.github/workflows/spaces-live.yml`](.github/workflows/spaces-live.yml). It runs every 5 minutes. It calls `GET https://api.x.com/2/spaces/by/creator_ids` and writes `status.json`. It does nothing unless both of these are set:

1. `spaces.userId` in `site.config.json` — the numeric Twitter user id, not your @handle.
2. A repository secret named exactly `X_BEARER_TOKEN` — a bearer token from the [X developer portal](https://developer.x.com/). **Settings → Secrets and variables → Actions → New repository secret.** Never put the token in a file.

To find the numeric id, from your own computer (the token stays on your machine):

```bash
curl -s -H "Authorization: Bearer YOUR_TOKEN" \
  "https://api.x.com/2/users/by/username/yourhandle"
```

Copy the `id` into `spaces.userId`.

GitHub may not run the schedule until you open the **Actions** tab and enable workflows. You can also run it by hand: **Actions → Twitter Spaces live status → Run workflow**.

If the token is missing, the user id is blank, or Twitter returns an error, the script logs the problem, leaves `status.json` as it was, and exits successfully. A bad response will not mark you offline and will not fail the workflow.

While you are live, the checker refreshes `status.json` and publishes the site again, so the bar can turn on without you pushing a commit. When the Space ends, the next successful check clears it. If checks stop arriving, the bar hides after 15 minutes so a stuck file cannot say you are live forever.

`spaces.enabled: false` turns the bar off in the browser even if `status.json` says live. `spaces.statusUrl` can point at another `status.json` if you host that file somewhere else. A same-repo `status.json` is the path the workflow updates. `spaces.fallbackUrl` is used when a live Space has no usable link.

### How often scheduled checks really run

The workflow asks for every 5 minutes. **GitHub does not keep to that.** Scheduled workflows are best effort: on a free public repo, runs are delayed or dropped when Actions is busy, and in practice you often get one run every 2 to 3 hours. GitHub also pauses schedules in a repo with no activity for 60 days. So treat the cron line as a fallback, not a timer.

If you want checks on time, trigger the workflow from an outside cron service (for example cron-job.org, a cloud scheduler, or a cron job on a machine you own). Both checker workflows accept:

- **workflow_dispatch:** `POST https://api.github.com/repos/OWNER/REPO/actions/workflows/spaces-live.yml/dispatches` with body `{"ref":"main"}`
- **repository_dispatch:** `POST https://api.github.com/repos/OWNER/REPO/dispatches` with body `{"event_type":"spaces-check"}` (or `"feed-refresh"` for the posts feed)

Send the headers `Authorization: Bearer YOUR_GITHUB_TOKEN` and `Accept: application/vnd.github+json`. Use a fine-grained token limited to this one repository with **Actions: read and write** (workflow_dispatch) or **Contents: read and write** (repository_dispatch). Store it only in the cron service's secret settings. Every workflow has a `concurrency` group, so overlapping triggers queue up instead of racing, and a `timeout-minutes` cap so a stuck run cannot eat your minutes.

## Colors, type, and motion

Colors live at the top of [`css/styles.css`](css/styles.css) as `--yellow`, `--cyan`, `--red`, and the rest. The display face is [Anton](https://fonts.google.com/specimen/Anton) and the counter face is [Share Tech Mono](https://fonts.google.com/specimen/Share+Tech+Mono). Both are under the SIL Open Font License; the license files are in `assets/fonts/`.

Glitch color is a static text shadow (cyan one way, red the other). The live dot and the red button use a slow pulse. Nothing shakes or jitters. If the visitor has **prefers-reduced-motion** turned on, those pulses stop, the Starship ride becomes an instant jump to the top, the shop video shows its poster, the glitch burst stays off, and the Tag Wall burst stamps toasts in place instead of flying them.

The optional sections live in [`js/extras.js`](js/extras.js). Each reads its own config key and renders nothing when it is off.

## Remove the template credit

The footer line **Template by @TherapyToaster — therapytoaster.com** is there so people can find the original. Set `footer.showTemplateCredit` to `false` to remove it, or delete the credit block in `js/site.js`. The MIT license still applies to the code.

## Pages notes

- Paths are relative, so the same files work on a user site (`yourname.github.io`) and a project site (`yourname.github.io/repo`). Prefer `assets/me.jpg` over `/assets/me.jpg`. A leading slash points at the domain root, which skips the repository folder on a project site.
- [`.nojekyll`](.nojekyll) is included so Pages serves the files as they are.
- The Pages workflow copies the site into `_site` and deploys that. README, scripts, and workflow files are not part of the published site. `roadmap.html`, `404.html`, `status.json`, and `feed.json` are.
- Publishing from the `main` branch folder `/` also works, because `index.html` is at the root. Use **GitHub Actions** as the source if you want the Spaces checker to update the live site on its own. A commit made by the checker with the built-in token does not start a separate branch rebuild.

## If you change the scripts

The checkers are [`scripts/check-spaces.js`](scripts/check-spaces.js) and [`scripts/build-feed.js`](scripts/build-feed.js). It needs Node 18 or newer, which GitHub-hosted runners already have. From this folder:

```bash
node --test
```

## The real site: therapytoaster.com on Squarespace

This template is the free GitHub Pages version of the look. The actual [therapytoaster.com](https://www.therapytoaster.com) runs on Squarespace with a lot of custom code, and a snapshot of all of it lives in [`squarespace/`](squarespace/) (see [`squarespace/README.md`](squarespace/README.md) for the page-by-page map). It is reference material: the Pages template does not use it and the Pages workflow does not publish it.

### What the live site has now (December 2026)

- **Home:** live Twitter Spaces bar, Choose your path with an insert-coin gate, the latest Twitter post embed, a rolling 48-hour Twitter timeline, the Tag Wall paint canvas, the **Ride Starship to the Top** button, a Starship launch pad scene, merch strip, floating skulls, and a glitch-art teaser with a radio player. Two hourly and three-hourly routines keep the post and the art fresh.
- **NFT wall v22:** 179 collections and 1,091 pieces, newest first, on Home, the Skulls game page, `/mr-toastys-nft-wall`, and the standalone `/nft-wall` page with a share wrapper.
- **Toasted Art:** 342 glitch pieces with a lightbox and a link to each original post, plus the Signal Rack of art accounts.
- **Games and arcade:** Toaster Arcade, a skull-bash story game, Toaster Tanks, Stickdeath, Toasty Bros, with the source in the public `games` and `toasty-bros` repos.
- **Music / Toaster Radio**, a shop with floating merch and a new-tees spot, food reviews, Insider Threat, My One of a Kind, an NFTs-to-tees collab page, Toaster Town, and legal pages (privacy, terms, shipping, cookies).
- **Site-wide:** header and footer injection (fonts, share cards, header background, neon sign), custom CSS, and the `tt-pages` speed loader served from jsDelivr.
- **Template features that came from the site:** path picker, Starship back-to-top, recent posts feed, Tag Wall, gallery, roadmap, spotlight cards, shop video, glitch burst, 404, view counter (all in the template above).

### Changelog

- **2026-12-02:** Added [`squarespace/`](squarespace/): the live custom code (pages, injection, CSS, loaders) and the helper and verify scripts. NFT wall v22 (1,091 pieces). Home main block v670. Toasted Art page code v103.
- **Earlier:** the Pages template with the path picker, Starship back-to-top, recent posts feed, Tag Wall, gallery, roadmap, spotlight cards, shop video, glitch burst, 404 page, and view counter.

## License

[MIT](LICENSE). Copyright (c) 2026 TherapyToaster.

Template by [@TherapyToaster](https://twitter.com/TherapyToaster) — [therapytoaster.com](https://www.therapytoaster.com).
