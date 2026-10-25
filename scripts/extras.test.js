'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const guard = require('../js/guard');
const feed = require('./build-feed');

const root = path.resolve(__dirname, '..');
const read = (rel) => fs.readFileSync(path.join(root, rel), 'utf8');
const cfg = JSON.parse(read('site.config.json'));
const base = 'https://user.github.io/repo/';

test('every new section is optional and has a config switch', () => {
  assert.equal(typeof cfg.paths.enabled, 'boolean');
  assert.equal(typeof cfg.tagWall.enabled, 'boolean');
  assert.equal(typeof cfg.backToTop.enabled, 'boolean');
  assert.equal(typeof cfg.shopVideo.enabled, 'boolean');
  assert.equal(cfg.effects.glitchBurst, false);
  assert.equal(cfg.viewCounter.enabled, false, 'view counter must ship off');
  assert.equal(cfg.viewCounter.url, '');
  assert.ok(Array.isArray(cfg.gallery) && cfg.gallery.length);
  assert.ok(cfg.roadmap.phases.length >= 1);
  const extras = read('js/extras.js');
  ['renderPaths', 'renderTagWall', 'renderGallery', 'renderShopVideo', 'renderRecent', 'spotlightCard', 'afterRender'].forEach((name) => {
    assert.match(extras, new RegExp(name));
  });
  assert.match(extras, /enabled !== false/);
  assert.match(extras, /opt\.enabled !== true/);
});

test('path picker cards come from config and are capped', () => {
  assert.ok(cfg.paths.cards.length >= 2 && cfg.paths.cards.length <= 6);
  cfg.paths.cards.forEach((card) => assert.ok(card.title && card.url));
  assert.match(read('js/extras.js'), /slice\(0, 6\)/);
});

test('motion respects prefers-reduced-motion and never shakes', () => {
  const css = read('css/styles.css');
  const extras = read('js/extras.js');
  assert.match(extras, /prefers-reduced-motion: reduce/);
  assert.match(css, /\.ride\.ride-go[\s\S]*animation: none !important/);
  assert.doesNotMatch(css, /@keyframes[^{]*(shake|jitter)/i);
  const burst = css.slice(css.indexOf('@keyframes glitch-burst'));
  assert.doesNotMatch(burst.slice(0, burst.indexOf('}\n}') + 3), /translate/);
});

test('Starship ride lasts about 5 seconds and clamps bad values', () => {
  assert.equal(guard.rideDuration(undefined), 5000);
  assert.equal(guard.rideDuration('nope'), 5000);
  assert.equal(guard.rideDuration(100), 1500);
  assert.equal(guard.rideDuration(60000), 9000);
  assert.equal(guard.rideDuration(cfg.backToTop.durationMs), 5000);
  const extras = read('js/extras.js');
  assert.match(extras, /ride-flap/);
  assert.match(extras, /ride-flame/);
  assert.match(extras, /ride-toaster/);
});

test('feedPosts keeps valid ids, builds Twitter links, and caps the list', () => {
  const posts = guard.feedPosts({
    handle: 'yourname',
    posts: [
      { id: '1234567890123', text: 'hi', created_at: '2026-10-01T00:00:00.000Z' },
      { id: 'javascript:alert(1)', text: 'bad' },
      { id: '9876543210987', text: 'two', handle: 'bad handle!' },
      { id: '5555555555555' }
    ]
  }, 2);
  assert.equal(posts.length, 2);
  assert.equal(posts[0].url, 'https://twitter.com/yourname/status/1234567890123');
  assert.equal(posts[1].url, 'https://twitter.com/i/status/9876543210987');
  assert.deepEqual(guard.feedPosts(null, 5), []);
  assert.deepEqual(guard.feedPosts({ posts: 'x' }, 5), []);
});

test('single post mode stays the default', () => {
  assert.equal(cfg.twitter.mode, 'post');
  assert.equal(cfg.twitter.latestPostId, '');
  assert.match(read('js/site.js'), /twitter\.mode === 'recent'/);
  const shipped = JSON.parse(read('feed.json'));
  assert.deepEqual(shipped.posts, []);
});

test('build-feed skips without a token and leaves feed.json alone', async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'feed-'));
  fs.writeFileSync(path.join(dir, 'site.config.json'), JSON.stringify({ twitter: { userId: '123', handle: 'me' } }));
  fs.writeFileSync(path.join(dir, 'feed.json'), '{"posts":[]}');
  let called = false;
  const res = await feed.main({}, { root: dir, log: () => {}, fetch: () => { called = true; } });
  assert.equal(res.wrote, false);
  assert.equal(called, false);
  assert.equal(fs.readFileSync(path.join(dir, 'feed.json'), 'utf8'), '{"posts":[]}');
});

test('build-feed writes posts and keeps the old file on API errors', async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'feed-'));
  fs.writeFileSync(path.join(dir, 'site.config.json'), JSON.stringify({ twitter: { userId: '123', handle: 'me', maxPosts: 2 } }));
  fs.writeFileSync(path.join(dir, 'feed.json'), '{"posts":[]}');
  const fail = await feed.main({ X_BEARER_TOKEN: 't' }, { root: dir, log: () => {}, fetch: async () => ({ ok: false, status: 429 }) });
  assert.equal(fail.wrote, false);
  assert.equal(fs.readFileSync(path.join(dir, 'feed.json'), 'utf8'), '{"posts":[]}');
  let seen = '';
  const ok = await feed.main({ X_BEARER_TOKEN: 't' }, {
    root: dir, log: () => {}, now: '2026-10-24T00:00:00.000Z',
    fetch: async (url, opts) => {
      seen = url + ' ' + opts.headers.Authorization;
      return { ok: true, json: async () => ({ data: [{ id: '11111', text: 'a\u0007b' }, { id: '22222', text: 'c' }, { id: '33333', text: 'd' }] }) };
    }
  });
  assert.equal(ok.wrote, true);
  assert.match(seen, /users\/123\/tweets/);
  assert.match(seen, /Bearer t$/);
  const out = JSON.parse(fs.readFileSync(path.join(dir, 'feed.json'), 'utf8'));
  assert.equal(out.posts.length, 2);
  assert.equal(out.posts[0].text, 'a b');
  assert.equal(out.handle, 'me');
});

test('gallery drops unsafe images and fills alt text', () => {
  const items = guard.galleryItems([
    { src: 'assets/gallery/example-1.svg', caption: 'One' },
    { src: 'javascript:alert(1)' },
    null,
    { src: 'https://example.com/a.jpg', full: 'data:text/html,x', alt: 'A' }
  ], base);
  assert.equal(items.length, 2);
  assert.equal(items[0].src, base + 'assets/gallery/example-1.svg');
  assert.equal(items[0].alt, 'One');
  assert.equal(items[1].full, 'https://example.com/a.jpg');
  cfg.gallery.forEach((g) => assert.ok(fs.existsSync(path.join(root, g.src)), g.src));
});

test('roadmap phases compute status and progress', () => {
  const phases = guard.roadmapPhases({ phases: [
    { title: 'A', status: 'done', items: ['x'] },
    { title: 'B', status: 'now', items: [{ text: 'y', done: true }, { text: 'z' }] },
    { title: 'C', status: 'weird' },
    { status: 'now' }
  ] });
  assert.equal(phases.length, 3);
  assert.equal(phases[0].percent, 100);
  assert.equal(phases[1].percent, 50);
  assert.equal(phases[2].status, 'later');
  assert.equal(phases[1].label, 'Phase 2');
  assert.equal(guard.roadmapPhases(cfg.roadmap).length, cfg.roadmap.phases.length);
  assert.match(read('roadmap.html'), /js\/roadmap\.js/);
});

test('spotlight card variant has no mint or wallet links', () => {
  const spot = cfg.games.concat(cfg.links).filter((c) => c.variant === 'spotlight');
  assert.ok(spot.length >= 1);
  const blob = JSON.stringify(cfg) + read('js/extras.js') + read('README.md');
  assert.doesNotMatch(blob, /opensea|magiceden|mint\.fun|pump\.fun|zora\.co|skullz/i);
});

test('tag wall is local only: canvas, PNG download, no network calls', () => {
  const extras = read('js/extras.js');
  const start = extras.indexOf('/* ---------- 4.');
  const wall = extras.slice(start, extras.indexOf('/* ---------- 5.', start));
  ['Yellow', 'Red', 'Cyan', 'White', 'Chrome', 'Spray', 'Fat marker', 'Glitch brush', 'Cybertruck', 'Clear wall', 'Download PNG', 'dblclick'].forEach((word) => {
    assert.ok(wall.includes(word), word);
  });
  assert.match(wall, /toDataURL\('image\/png'\)/);
  assert.doesNotMatch(wall, /fetch\(|XMLHttpRequest|sendBeacon/);
});

test('new pages ship, stay self-contained, and say Twitter not X', () => {
  const collect = read('scripts/collect-site.sh');
  ['roadmap.html', '404.html', 'feed.json'].forEach((f) => assert.match(collect, new RegExp(f.replace('.', '\\.'))));
  const notFound = read('404.html');
  assert.doesNotMatch(notFound, /<link rel="stylesheet"/);
  assert.match(read('index.html'), /js\/extras\.js/);
  const extras = read('js/extras.js');
  assert.equal(extras.includes('innerHTML'), false);
  assert.doesNotMatch(extras.replace(/api\.x\.com/g, ''), /['"][^'"]*\b(on|to) X\b[^'"]*['"]/);
});

test('demo notices are evergreen', () => {
  cfg.notices.forEach((n) => assert.equal(Date.parse(n.date) > 0, false, n.date));
});

test('every workflow has concurrency and timeouts, plus outside-cron triggers', () => {
  const dir = path.join(root, '.github/workflows');
  fs.readdirSync(dir).forEach((f) => {
    const y = fs.readFileSync(path.join(dir, f), 'utf8');
    assert.match(y, /^concurrency:/m, f);
    const jobs = (y.match(/runs-on:/g) || []).length;
    assert.equal((y.match(/timeout-minutes:/g) || []).length, jobs, f);
  });
  const feedYml = read('.github/workflows/twitter-feed.yml');
  assert.match(feedYml, /X_BEARER_TOKEN/);
  assert.match(feedYml, /repository_dispatch/);
  assert.match(read('.github/workflows/spaces-live.yml'), /repository_dispatch/);
  assert.match(read('README.md'), /2 to 3 hours/);
});
