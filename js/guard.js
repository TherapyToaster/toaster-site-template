/* Shared checks for the page and the Node tests. No dependencies. */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.SiteGuard = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  /* Hide a live bar whose status.json has not been refreshed in this long. */
  var LIVE_MAX_AGE_MS = 15 * 60 * 1000;

  function safeUrl(value, base) {
    if (value == null) return '';
    var raw = String(value).trim();
    if (!raw || /[\u0000-\u001F\u007F]/.test(raw)) return '';
    if (raw.indexOf('//') === 0) return '';
    var baseUrl = base || (typeof location !== 'undefined' ? location.href : '');
    if (!baseUrl) return '';
    var url;
    try {
      url = new URL(raw, baseUrl);
    } catch (err) {
      return '';
    }
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return '';
    return url.href;
  }

  function isFresh(updated, nowMs, maxAge) {
    var t = Date.parse(updated || '');
    if (!(t > 0)) return false;
    var age = nowMs - t;
    var limit = maxAge == null ? LIVE_MAX_AGE_MS : maxAge;
    return age <= limit && age >= -5 * 60 * 1000;
  }

  /*
   * preview: '' | 'on' | 'off'
   * 'on' forces the bar (for ?live=1). A fresh live status still wins so the
   * real title and link are used. 'off' forces it hidden.
   */
  function bannerDecision(status, options) {
    var opts = options || {};
    var now = opts.now != null ? opts.now : Date.now();
    var maxAge = opts.maxAge != null ? opts.maxAge : LIVE_MAX_AGE_MS;
    var preview = opts.preview || '';
    if (preview === 'off') return { show: false, preview: false };
    var fresh = !!(status && status.live === true && isFresh(status.updated, now, maxAge));
    if (fresh) return { show: true, preview: false };
    if (preview === 'on') return { show: true, preview: true };
    return { show: false, preview: false };
  }

  function isTwitterHost(href) {
    try {
      var host = new URL(href).hostname.toLowerCase().replace(/^www\./, '');
      return host === 'twitter.com' || host === 'x.com' || host === 'mobile.twitter.com';
    } catch (err) {
      return false;
    }
  }

  /* Status-file links may only point at Twitter. The config fallback may be any https URL. */
  function spaceHref(status, fallback, base) {
    var list = [];
    if (status && status.url) list.push(String(status.url));
    if (status && status.id && /^[A-Za-z0-9]+$/.test(String(status.id))) {
      list.push('https://twitter.com/i/spaces/' + encodeURIComponent(String(status.id)));
    }
    var i;
    for (i = 0; i < list.length; i++) {
      var href = safeUrl(list[i], base || 'https://example.test/');
      if (href && isTwitterHost(href)) return href;
    }
    var fb = safeUrl(fallback || '', base || 'https://example.test/');
    if (fb) return fb;
    return 'https://twitter.com/i/spaces';
  }

  /* Recent-posts feed (feed.json written by scripts/build-feed.js). Drops anything malformed. */
  function feedPosts(data, max) {
    var limit = max > 0 ? Math.min(max, 20) : 5;
    if (!data || !Array.isArray(data.posts)) return [];
    var out = [];
    data.posts.forEach(function (post) {
      if (out.length >= limit || !post) return;
      var id = String(post.id || '').trim();
      if (!/^\d{5,25}$/.test(id)) return;
      var handle = String(post.handle || data.handle || '').replace(/^@/, '');
      if (!/^[A-Za-z0-9_]{1,15}$/.test(handle)) handle = 'i';
      out.push({
        id: id,
        text: String(post.text || '').slice(0, 600),
        created: Date.parse(post.created_at || '') > 0 ? String(post.created_at) : '',
        url: 'https://twitter.com/' + handle + '/status/' + id
      });
    });
    return out;
  }

  /* Gallery entries need a safe image. Captions and alt text are plain strings. */
  function galleryItems(items, base) {
    if (!Array.isArray(items)) return [];
    return items.slice(0, 60).map(function (item) {
      if (!item) return null;
      var src = safeUrl(item.src, base);
      if (!src) return null;
      return {
        src: src,
        full: safeUrl(item.full, base) || src,
        alt: String(item.alt || item.caption || ''),
        caption: String(item.caption || '')
      };
    }).filter(Boolean);
  }

  var PHASE_STATES = { done: 'Done', now: 'In progress', next: 'Up next', later: 'Later' };

  function roadmapPhases(roadmap) {
    var phases = roadmap && Array.isArray(roadmap.phases) ? roadmap.phases : [];
    return phases.slice(0, 20).map(function (phase, index) {
      if (!phase || !phase.title) return null;
      var state = PHASE_STATES[phase.status] ? phase.status : 'later';
      var items = Array.isArray(phase.items) ? phase.items.slice(0, 30).map(function (it) {
        if (typeof it === 'string') return { text: it, done: false };
        return it && it.text ? { text: String(it.text), done: it.done === true } : null;
      }).filter(Boolean) : [];
      var done = items.filter(function (it) { return it.done; }).length;
      var pct = state === 'done' ? 100 : (items.length ? Math.round(done / items.length * 100) : 0);
      return { label: String(phase.label || 'Phase ' + (index + 1)), title: String(phase.title), status: state, statusText: PHASE_STATES[state], items: items, percent: pct };
    }).filter(Boolean);
  }

  /* Back-to-top ride length. Clamped so a typo cannot freeze scrolling. */
  function rideDuration(value) {
    var ms = Number(value);
    if (!(ms > 0)) return 5000;
    return Math.max(1500, Math.min(ms, 9000));
  }

  return {
    feedPosts: feedPosts,
    galleryItems: galleryItems,
    roadmapPhases: roadmapPhases,
    rideDuration: rideDuration,
    LIVE_MAX_AGE_MS: LIVE_MAX_AGE_MS,
    safeUrl: safeUrl,
    isFresh: isFresh,
    bannerDecision: bannerDecision,
    spaceHref: spaceHref
  };
});
