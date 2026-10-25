/* Optional sections. Each one reads its own key in site.config.json and renders nothing when that key is off or empty. */
(function () {
  'use strict';

  var Guard = window.SiteGuard;
  var H = null; /* helpers from site.js: el, text, hrefFor, newTab, isExternal */

  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function on(value) {
    return !!value && value.enabled !== false;
  }

  /* Static SVG artwork parsed once with DOMParser. No config text ever reaches it. */
  function svgFrom(markup) {
    var doc = new DOMParser().parseFromString(markup, 'image/svg+xml');
    var node = document.importNode(doc.documentElement, true);
    node.setAttribute('aria-hidden', 'true');
    node.setAttribute('focusable', 'false');
    return node;
  }

  function sectionHead(id, title, note) {
    return H.el('div', { class: 'section-hd' },
      H.el('h2', { id: id + '-title', text: title }),
      note ? H.el('p', { class: 'section-note', text: note }) : null
    );
  }

  function linkOrDiv(className, url) {
    var href = H.hrefFor(url);
    var node = href ? H.el('a', { class: className, href: href }) : H.el('div', { class: className });
    if (href && H.isExternal(href)) H.newTab(node);
    return node;
  }

  /* ---------- 1. Choose your path ---------- */
  function renderPaths(cfg) {
    var paths = cfg.paths;
    if (!on(paths)) return null;
    var cards = (Array.isArray(paths.cards) ? paths.cards : []).slice(0, 6).map(function (item) {
      if (!item || !item.title) return null;
      var card = linkOrDiv('path-card', item.url);
      if (item.icon) card.appendChild(H.el('span', { class: 'path-icon', 'aria-hidden': 'true', text: H.text(item.icon).slice(0, 4) }));
      if (item.kicker) card.appendChild(H.el('span', { class: 'kicker', text: H.text(item.kicker) }));
      card.appendChild(H.el('span', { class: 'path-title', text: H.text(item.title) }));
      if (item.text) card.appendChild(H.el('span', { class: 'card-text', text: H.text(item.text) }));
      card.appendChild(H.el('span', { class: 'card-go', text: H.text(item.action || 'Go') }));
      return card;
    }).filter(Boolean);
    if (!cards.length) return null;
    var section = H.el('section', { class: 'section path-hero', id: 'paths', 'aria-labelledby': 'paths-title' });
    if (paths.badge) section.appendChild(H.el('span', { class: 'path-badge', text: H.text(paths.badge) }));
    section.appendChild(H.el('h2', { id: 'paths-title', class: 'path-h', text: H.text(paths.title || 'Choose your path') }));
    if (paths.subtitle) section.appendChild(H.el('p', { class: 'path-sub', text: H.text(paths.subtitle) }));
    var grid = H.el('div', { class: 'path-grid' }, cards);
    if (paths.gate) {
      /* Optional reveal button. The cards are in the page either way, so nothing is hidden from search or screen readers after a click. */
      grid.hidden = true;
      var gate = H.el('button', { type: 'button', class: 'path-gate', 'aria-expanded': 'false', 'aria-controls': 'path-grid', text: H.text(paths.gate) });
      grid.id = 'path-grid';
      gate.addEventListener('click', function () {
        grid.hidden = false;
        gate.setAttribute('aria-expanded', 'true');
        gate.hidden = true;
        var first = grid.querySelector('a, [tabindex]');
        if (first) first.focus();
      });
      section.appendChild(gate);
    }
    section.appendChild(grid);
    return section;
  }

  /* ---------- 2. Starship back-to-top ---------- */
  var SHIP_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 66 204" class="ride-ship"><defs><linearGradient id="ride-steel" x1="0" x2="1"><stop offset="0" stop-color="#6d7278"/><stop offset=".3" stop-color="#e9edf0"/><stop offset=".55" stop-color="#b9c0c6"/><stop offset="1" stop-color="#5d6268"/></linearGradient></defs>' +
    '<path class="ride-flap" d="M10 44 2 58 10 60ZM56 44 64 58 56 60Z" fill="#3a3e43"/><path class="ride-flap" d="M10 150 0 182 10 180ZM56 150 66 182 56 180Z" fill="#3a3e43"/>' +
    '<path d="M10 50Q10 14 33 0 56 14 56 50V188H10Z" fill="url(#ride-steel)"/><path d="M10 70H56M10 110H56M10 150H56" stroke="#7d848a" stroke-width=".6"/>' +
    '<circle cx="33" cy="86" r="11" fill="#0b1a24" stroke="#d0d6db" stroke-width="2"/><path d="M16 188h10l2 10H14ZM28 188h10l2 10H26ZM40 188h10l2 10H38Z" fill="#2b2e32"/></svg>';
  var TOASTER_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 44" class="ride-toaster"><rect x="12" y="0" width="9" height="8" rx="2" fill="#e0a84a"/><rect x="25" y="2" width="9" height="6" rx="2" fill="#c98a35"/>' +
    '<rect x="3" y="6" width="42" height="34" rx="9" fill="#cfd5da" stroke="#000" stroke-width="2"/><rect x="3" y="18" width="42" height="5" fill="#FFD400"/>' +
    '<circle cx="17" cy="28" r="3" fill="#000"/><circle cx="31" cy="28" r="3" fill="#000"/><circle cx="18" cy="27" r="1" fill="#fff"/><circle cx="32" cy="27" r="1" fill="#fff"/>' +
    '<path d="M18 34q6 4 12 0" stroke="#000" stroke-width="2" fill="none" stroke-linecap="round"/><rect x="45" y="20" width="3" height="8" rx="1" fill="#555"/><rect x="10" y="40" width="5" height="4" fill="#333"/><rect x="33" y="40" width="5" height="4" fill="#333"/></svg>';

  function easeInOut(p) {
    return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
  }

  function mountBackToTop(cfg) {
    var opt = cfg.backToTop;
    if (!on(opt)) return;
    var old = document.getElementById('ride-btn');
    if (old) old.remove();
    var oldRide = document.getElementById('ride');
    if (oldRide) oldRide.remove();
    var duration = Guard.rideDuration(opt.durationMs);
    var label = H.text(opt.label || 'Ride Starship to the top');
    var btn = H.el('button', { type: 'button', id: 'ride-btn', class: 'ride-btn', 'aria-label': label + ': scroll to the top of the page', hidden: true },
      H.el('span', { 'aria-hidden': 'true', text: '\u2191' }),
      H.el('span', { class: 'ride-btn-label', text: H.text(opt.shortLabel || 'Top') })
    );
    var ride = H.el('div', { id: 'ride', class: 'ride', 'aria-hidden': 'true' });
    ride.style.setProperty('--ride-ms', duration + 'ms');
    ride.appendChild(svgFrom(SHIP_SVG));
    ride.appendChild(svgFrom(TOASTER_SVG));
    ride.appendChild(H.el('i', { class: 'ride-smoke' }));
    ride.appendChild(H.el('i', { class: 'ride-flame' }));
    document.body.appendChild(ride);
    document.body.appendChild(btn);

    var showAfter = Number(opt.showAfterPx) > 0 ? Number(opt.showAfterPx) : 600;
    var flying = false;
    function toggle() {
      btn.hidden = window.scrollY < showAfter && !flying;
    }
    window.addEventListener('scroll', toggle, { passive: true });
    toggle();

    btn.addEventListener('click', function () {
      var target = document.getElementById('top') || document.body;
      if (reducedMotion() || flying) {
        window.scrollTo(0, 0);
        if (target.focus) target.setAttribute('tabindex', '-1'), target.focus({ preventScroll: true });
        return;
      }
      flying = true;
      ride.classList.remove('ride-go');
      void ride.offsetWidth;
      ride.classList.add('ride-go');
      /* Board (0-14%), climb while scrolling (14-93%), fade out. */
      var y0 = window.scrollY;
      var t0 = performance.now();
      var S = 0.14;
      var E = 0.93;
      function frame(now) {
        var p = ((now - t0) / duration - S) / (E - S);
        p = p < 0 ? 0 : p > 1 ? 1 : p;
        window.scrollTo(0, y0 * (1 - easeInOut(p)));
        if (p < 1) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
      setTimeout(function () {
        ride.classList.remove('ride-go');
        flying = false;
        toggle();
        target.setAttribute('tabindex', '-1');
        if (target.focus) target.focus({ preventScroll: true });
      }, duration + 120);
    });
  }

  /* ---------- 3. Recent posts from feed.json ---------- */
  function renderRecent(cfg, section) {
    var twitter = cfg.twitter || {};
    var href = H.hrefFor(twitter.feedUrl || 'feed.json');
    var listNode = H.el('ol', { class: 'feed-list', 'aria-live': 'polite' });
    var empty = H.el('p', { class: 'card-text feed-empty', text: 'No recent posts yet. They show up after the Twitter feed workflow runs.' });
    section.appendChild(listNode);
    section.appendChild(empty);
    if (!href) return section;
    var url = new URL(href);
    url.searchParams.set('t', String(Math.floor(Date.now() / 60000)));
    fetch(url.href, { cache: 'no-cache' })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) {
        var posts = Guard.feedPosts(data, Number(twitter.maxPosts) || 5);
        if (!posts.length) return;
        empty.hidden = true;
        posts.forEach(function (post) {
          var link = H.el('a', { class: 'feed-post', href: post.url });
          H.newTab(link);
          var when = post.created ? new Date(post.created) : null;
          if (when) link.appendChild(H.el('time', { class: 'feed-time', datetime: post.created, text: when.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' }) }));
          link.appendChild(H.el('span', { class: 'feed-text', text: post.text || 'View post' }));
          link.appendChild(H.el('span', { class: 'card-go', text: 'Open on Twitter' }));
          listNode.appendChild(H.el('li', null, link));
        });
      })
      .catch(function () {});
    return section;
  }

  /* ---------- 4. Tag Wall ---------- */
  var WALL_COLORS = [['Yellow', '#FFD400'], ['Red', '#ff2a4d'], ['Cyan', '#00e5ff'], ['White', '#ffffff'], ['Chrome', 'chrome']];
  var WALL_TOOLS = [['spray', 'Spray'], ['marker', 'Fat marker'], ['stamp', 'Toast / Cybertruck stamp'], ['glitch', 'Glitch brush']];

  function renderTagWall(cfg) {
    var opt = cfg.tagWall;
    if (!on(opt)) return null;
    var swatches = H.el('div', { class: 'wall-grp', role: 'group', 'aria-label': 'Paint color' });
    var tools = H.el('div', { class: 'wall-grp', role: 'group', 'aria-label': 'Brush' });
    var clear = H.el('button', { type: 'button', class: 'wall-b', text: 'Clear wall' });
    var download = H.el('button', { type: 'button', class: 'wall-b wall-dl', text: 'Download PNG' });
    var canvas = H.el('canvas', { class: 'wall-cv', role: 'img', 'aria-label': 'Paint wall. Drag to paint.' });
    var fxCanvas = H.el('canvas', { class: 'wall-cv wall-fx', 'aria-hidden': 'true' });
    var wrap = H.el('div', { class: 'wall-wrap' }, canvas, fxCanvas);
    var section = H.el('section', { class: 'section tag-wall', id: 'tag-wall', 'aria-labelledby': 'tag-wall-title' },
      sectionHead('tag-wall', H.text(opt.title || 'Tag Wall'), H.text(opt.subtitle || 'Grab a can. Leave your mark.')),
      H.el('div', { class: 'wall-bar' }, swatches, tools, H.el('div', { class: 'wall-grp wall-act' }, clear, download)),
      wrap,
      H.el('p', { class: 'wall-tip', text: H.text(opt.tip || 'Hold to spray. Double-click or double-tap for a toast burst. Everything stays in your browser; download your tag and share it on Twitter.') })
    );

    var ctx = canvas.getContext('2d');
    var fx = fxCanvas.getContext('2d');
    if (!ctx || !fx) return section;
    var W = 0, Hh = 0, dpr = 1, color = '#FFD400', tool = 'spray', down = false, lx = 0, ly = 0, lastTap = 0, stampN = 0, timer = 0;

    function wallBg(c, w, h) {
      c.fillStyle = '#0d0d0d';
      c.fillRect(0, 0, w, h);
      for (var i = 0; i < 1400; i++) {
        c.fillStyle = 'rgba(255,255,255,' + (Math.random() * 0.04) + ')';
        c.fillRect(Math.random() * w, Math.random() * h, 1.5, 1.5);
      }
      c.strokeStyle = 'rgba(255,212,0,.07)';
      c.lineWidth = 1;
      c.beginPath();
      for (var gx = 0; gx < w; gx += 40) { c.moveTo(gx + 0.5, 0); c.lineTo(gx + 0.5, h); }
      for (var gy = 0; gy < h; gy += 40) { c.moveTo(0, gy + 0.5); c.lineTo(w, gy + 0.5); }
      c.stroke();
    }
    function size() {
      var r = wrap.getBoundingClientRect();
      if (!r.width) return;
      var old = null;
      if (W) {
        old = document.createElement('canvas');
        old.width = canvas.width; old.height = canvas.height;
        old.getContext('2d').drawImage(canvas, 0, 0);
      }
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = r.width; Hh = r.height;
      [canvas, fxCanvas].forEach(function (c) { c.width = Math.round(W * dpr); c.height = Math.round(Hh * dpr); });
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      fx.setTransform(dpr, 0, 0, dpr, 0, 0);
      wallBg(ctx, W, Hh);
      if (old) ctx.drawImage(old, 0, 0, old.width / dpr, old.height / dpr);
    }
    function paint(c) {
      if (c !== 'chrome') return c;
      var g = ctx.createLinearGradient(lx - 20, ly - 20, lx + 20, ly + 20);
      g.addColorStop(0, '#fff'); g.addColorStop(0.5, '#8a8f98'); g.addColorStop(1, '#e6e6e6');
      return g;
    }
    function spray(px, py) {
      ctx.fillStyle = paint(color);
      for (var i = 0; i < 26; i++) {
        var a = Math.random() * 6.283, d = Math.pow(Math.random(), 1.6) * 22;
        ctx.globalAlpha = 0.25 + Math.random() * 0.4;
        ctx.beginPath(); ctx.arc(px + Math.cos(a) * d, py + Math.sin(a) * d, Math.random() * 1.6 + 0.4, 0, 6.283); ctx.fill();
      }
      ctx.globalAlpha = 0.06; ctx.beginPath(); ctx.arc(px, py, 14, 0, 6.283); ctx.fill(); ctx.globalAlpha = 1;
    }
    function line(ax, ay, bx, by, c, w, a) {
      ctx.globalAlpha = a || 1; ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke(); ctx.globalAlpha = 1;
    }
    function toast(c, px, py, s, fill) {
      c.save(); c.translate(px, py); c.scale(s, s); c.fillStyle = fill;
      c.beginPath(); c.moveTo(-20, 22); c.lineTo(-20, -6);
      c.bezierCurveTo(-30, -10, -28, -28, -12, -28); c.bezierCurveTo(-6, -34, 6, -34, 12, -28); c.bezierCurveTo(28, -28, 30, -10, 20, -6);
      c.lineTo(20, 22); c.closePath(); c.fill();
      c.fillStyle = 'rgba(0,0,0,.55)'; c.fillRect(-9, -6, 4, 3); c.fillRect(5, -6, 4, 3);
      c.beginPath(); c.arc(0, 6, 5, 0, 3.14); c.fill(); c.restore();
    }
    function truck(px, py, fill) {
      ctx.save(); ctx.translate(px, py); ctx.fillStyle = fill;
      ctx.beginPath(); ctx.moveTo(-50, 8); ctx.lineTo(-48, -6); ctx.lineTo(-6, -22); ctx.lineTo(50, -6); ctx.lineTo(50, 8); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#000'; [-30, 30].forEach(function (w) { ctx.beginPath(); ctx.arc(w, 8, 9, 0, 6.283); ctx.fill(); });
      ctx.fillStyle = 'rgba(0,0,0,.5)'; ctx.beginPath(); ctx.moveTo(-30, -8); ctx.lineTo(-6, -18); ctx.lineTo(20, -10); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    function strokeTo(px, py) {
      if (tool === 'spray') {
        var n = Math.max(1, Math.floor(Math.hypot(px - lx, py - ly) / 6));
        for (var i = 1; i <= n; i++) spray(lx + (px - lx) * i / n, ly + (py - ly) * i / n);
      } else if (tool === 'marker') {
        line(lx, ly, px, py, paint(color), 14, 0.92);
      } else if (tool === 'glitch') {
        line(lx - 4, ly, px - 4, py, '#ff2a4d', 8, 0.85);
        line(lx + 4, ly, px + 4, py, '#00e5ff', 8, 0.85);
        line(lx, ly, px, py, color === 'chrome' ? '#fff' : color, 4, 1);
      }
      lx = px; ly = py;
    }
    var parts = [], raf = 0;
    function tick() {
      fx.clearRect(0, 0, W, Hh);
      parts = parts.filter(function (p) {
        p.x += p.vx; p.y += p.vy; p.vy += 0.15; p.l -= 0.022;
        if (p.l <= 0) return false;
        fx.globalAlpha = p.l;
        if (p.t) toast(fx, p.x, p.y, 0.3, '#e0a84a'); else { fx.fillStyle = p.c; fx.fillRect(p.x, p.y, 3, 3); }
        return true;
      });
      fx.globalAlpha = 1;
      raf = parts.length ? requestAnimationFrame(tick) : 0;
      if (!raf) fx.clearRect(0, 0, W, Hh);
    }
    function burst(px, py) {
      if (reducedMotion()) {
        /* Still give feedback: stamp a few toasts in place, no flying particles. */
        for (var k = 0; k < 5; k++) toast(ctx, px + (k - 2) * 26, py, 0.5, '#e0a84a');
        return;
      }
      for (var i = 0; i < 22; i++) {
        var a = Math.random() * 6.283, s = 2 + Math.random() * 4;
        parts.push({ x: px, y: py, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 2, l: 1, t: Math.random() < 0.5, c: ['#FFD400', '#ff2a4d', '#00e5ff', '#fff'][i % 4] });
      }
      if (!raf) raf = requestAnimationFrame(tick);
    }
    function pos(e) {
      var r = canvas.getBoundingClientRect();
      return [e.clientX - r.left, e.clientY - r.top];
    }
    canvas.addEventListener('pointerdown', function (e) {
      e.preventDefault();
      var p = pos(e), now = Date.now();
      if (now - lastTap < 300) { burst(p[0], p[1]); lastTap = 0; return; }
      lastTap = now;
      if (canvas.setPointerCapture) canvas.setPointerCapture(e.pointerId);
      down = true; lx = p[0]; ly = p[1];
      if (tool === 'stamp') {
        var f = paint(color);
        if (stampN++ % 2 === 0) toast(ctx, lx, ly, 1.2, f); else truck(lx, ly, f);
        down = false; return;
      }
      if (tool === 'spray') { spray(lx, ly); timer = setInterval(function () { if (down) spray(lx, ly); }, 40); }
      else strokeTo(lx + 0.1, ly + 0.1);
    });
    canvas.addEventListener('pointermove', function (e) {
      if (!down) return;
      e.preventDefault();
      var p = pos(e);
      strokeTo(p[0], p[1]);
    });
    function end() { down = false; clearInterval(timer); }
    canvas.addEventListener('pointerup', end);
    canvas.addEventListener('pointercancel', end);
    canvas.addEventListener('dblclick', function (e) { var p = pos(e); burst(p[0], p[1]); });

    function pick(group, button) {
      Array.prototype.forEach.call(group.children, function (b) { b.setAttribute('aria-pressed', 'false'); });
      button.setAttribute('aria-pressed', 'true');
    }
    WALL_COLORS.forEach(function (c, i) {
      var b = H.el('button', { type: 'button', class: 'wall-sw', title: c[0], 'aria-label': c[0], 'aria-pressed': i ? 'false' : 'true' });
      b.style.background = c[1] === 'chrome' ? 'linear-gradient(135deg,#fff,#8a8f98,#e6e6e6)' : c[1];
      b.addEventListener('click', function () { color = c[1]; pick(swatches, b); });
      swatches.appendChild(b);
    });
    WALL_TOOLS.forEach(function (t, i) {
      var b = H.el('button', { type: 'button', class: 'wall-b', 'aria-pressed': i ? 'false' : 'true', text: t[1] });
      b.addEventListener('click', function () { tool = t[0]; pick(tools, b); });
      tools.appendChild(b);
    });
    clear.addEventListener('click', function () { ctx.setTransform(dpr, 0, 0, dpr, 0, 0); wallBg(ctx, W, Hh); });
    download.addEventListener('click', function () {
      var a = H.el('a', { download: H.text(opt.filename || 'my-tag.png').replace(/[^\w.-]+/g, '-'), href: canvas.toDataURL('image/png') });
      document.body.appendChild(a); a.click(); a.remove();
    });
    if (window.ResizeObserver) {
      var rt = 0;
      new ResizeObserver(function () {
        clearTimeout(rt);
        rt = setTimeout(function () { if (Math.abs(wrap.getBoundingClientRect().width - W) > 1) size(); }, 120);
      }).observe(wrap);
    } else {
      setTimeout(size, 0);
    }
    return section;
  }

  /* ---------- 5. Gallery + lightbox ---------- */
  function renderGallery(cfg) {
    var items = Guard.galleryItems(cfg.gallery, document.baseURI);
    if (!items.length) return null;
    var grid = H.el('ul', { class: 'gallery-grid' });
    items.forEach(function (item, index) {
      var btn = H.el('button', { type: 'button', class: 'gallery-item', 'aria-label': 'Open image: ' + (item.alt || 'image ' + (index + 1)) },
        H.el('img', { src: item.src, alt: item.alt, loading: 'lazy', decoding: 'async', width: '400', height: '400' })
      );
      btn.addEventListener('click', function () { openLightbox(items, index, btn); });
      grid.appendChild(H.el('li', null, btn, item.caption ? H.el('span', { class: 'gallery-cap', text: item.caption }) : null));
    });
    return H.el('section', { class: 'section', id: 'gallery', 'aria-labelledby': 'gallery-title' },
      sectionHead('gallery', H.text(cfg.galleryTitle || 'Gallery'), H.text(cfg.galleryNote || '')),
      grid
    );
  }

  function openLightbox(items, start, trigger) {
    var index = start;
    var img = H.el('img', { class: 'lb-img', alt: '' });
    var cap = H.el('p', { class: 'lb-cap' });
    var count = H.el('span', { class: 'lb-count' });
    var prev = H.el('button', { type: 'button', class: 'btn lb-prev', 'aria-label': 'Previous image', text: '\u2190' });
    var next = H.el('button', { type: 'button', class: 'btn lb-next', 'aria-label': 'Next image', text: '\u2192' });
    var close = H.el('button', { type: 'button', class: 'btn lb-close', text: 'Close' });
    var dialog = H.el('dialog', { class: 'modal lightbox', 'aria-label': 'Image viewer' },
      H.el('figure', { class: 'lb-fig' }, img, H.el('figcaption', null, cap, count)),
      H.el('div', { class: 'lb-nav' }, prev, close, next)
    );
    function show(i) {
      index = (i + items.length) % items.length;
      var item = items[index];
      img.src = item.full;
      img.alt = item.alt;
      cap.textContent = item.caption;
      count.textContent = (index + 1) + ' / ' + items.length;
    }
    prev.addEventListener('click', function () { show(index - 1); });
    next.addEventListener('click', function () { show(index + 1); });
    close.addEventListener('click', function () { dialog.close(); });
    dialog.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(index - 1);
      if (e.key === 'ArrowRight') show(index + 1);
    });
    dialog.addEventListener('click', function (e) { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener('close', function () { dialog.remove(); if (trigger) trigger.focus(); });
    prev.hidden = next.hidden = items.length < 2;
    show(start);
    document.body.appendChild(dialog);
    if (typeof dialog.showModal === 'function') dialog.showModal();
    close.focus();
  }

  /* ---------- 7. Spotlight card (Mint-card style) ---------- */
  function spotlightCard(item) {
    var card = linkOrDiv('spot-card', item.url);
    card.appendChild(H.el('span', { class: 'spot-sheen', 'aria-hidden': 'true' }));
    if (item.badge) card.appendChild(H.el('span', { class: 'spot-badge', text: H.text(item.badge) }));
    var src = H.hrefFor(item.image);
    if (src) card.appendChild(H.el('img', { class: 'spot-img', src: src, alt: H.text(item.imageAlt || ''), loading: 'lazy', width: '320', height: '320' }));
    if (item.kicker) card.appendChild(H.el('span', { class: 'kicker', text: H.text(item.kicker) }));
    card.appendChild(H.el('span', { class: 'card-title', text: H.text(item.title) }));
    if (item.text) card.appendChild(H.el('span', { class: 'card-text', text: H.text(item.text) }));
    if (item.meta) card.appendChild(H.el('span', { class: 'spot-meta', text: H.text(item.meta) }));
    card.appendChild(H.el('span', { class: 'card-go', text: H.text(item.action || 'Open') }));
    return card;
  }

  /* ---------- 8. Shop video ---------- */
  function renderShopVideo(cfg) {
    var opt = cfg.shopVideo;
    if (!on(opt)) return null;
    var src = H.hrefFor(opt.src);
    var poster = H.hrefFor(opt.poster);
    if (!src && !poster) return null;
    var media;
    if (src && !reducedMotion()) {
      media = H.el('video', { class: 'shop-media', autoplay: true, muted: true, loop: true, playsinline: true, preload: 'metadata', poster: poster || null, 'aria-label': H.text(opt.alt || 'Shop video') });
      media.muted = true; /* attribute alone is not enough for some browsers to allow autoplay */
      media.appendChild(H.el('source', { src: src, type: H.text(opt.type || 'video/mp4') }));
    } else {
      /* Reduced motion, or no video: show the still poster instead of autoplaying. */
      media = H.el('img', { class: 'shop-media', src: poster || '', alt: H.text(opt.alt || 'Shop preview'), loading: 'lazy' });
      if (!poster) return null;
    }
    var frame = linkOrDiv('shop-frame', opt.url);
    frame.appendChild(media);
    if (opt.caption) frame.appendChild(H.el('span', { class: 'shop-cap', text: H.text(opt.caption) }));
    return H.el('section', { class: 'section', id: 'shop-video', 'aria-labelledby': 'shop-video-title' },
      sectionHead('shop-video', H.text(opt.title || 'Shop'), H.text(opt.note || '')),
      frame
    );
  }

  /* ---------- 9. Glitch burst + view counter ---------- */
  function startGlitchBurst(cfg) {
    var fx = cfg.effects || {};
    if (!fx.glitchBurst || reducedMotion()) return;
    var target = document.querySelector('.wordmark');
    if (!target) return;
    var every = Math.max(4, Number(fx.glitchEverySeconds) || 9) * 1000;
    setInterval(function () {
      if (document.hidden) return;
      target.classList.remove('glitch-burst');
      void target.offsetWidth;
      target.classList.add('glitch-burst');
    }, every);
  }

  /* Off by default. Needs an outside counter service that returns JSON with a numeric field. */
  function startViewCounter(cfg) {
    var opt = cfg.viewCounter;
    if (!opt || opt.enabled !== true) return;
    var href = H.hrefFor(opt.url);
    if (!href) return;
    var field = H.text(opt.field || 'count');
    var label = H.text(opt.label || 'VIEWS');
    fetch(href, { cache: 'no-store' })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) {
        var n = data && Number(data[field]);
        if (!(n >= 0)) return;
        var value = String(Math.floor(n)).padStart(6, '0').slice(-9);
        var stats = document.querySelector('.stats');
        var main = document.getElementById('content');
        if (!stats && main) {
          stats = H.el('div', { class: 'stats' });
          main.insertBefore(stats, main.firstChild);
        }
        if (!stats) return;
        if (stats.children.length) stats.appendChild(H.el('span', { class: 'dot', 'aria-hidden': 'true', text: '\u00B7' }));
        var digits = H.el('span', { class: 'digits' });
        value.split('').forEach(function (ch) { digits.appendChild(H.el('span', { class: 'digit', text: ch })); });
        stats.appendChild(H.el('span', { class: 'stat view-counter' }, H.el('span', { class: 'stat-label', text: label }), digits));
      })
      .catch(function () {});
  }

  window.SiteExtras = {
    init: function (helpers) { H = helpers; },
    renderPaths: renderPaths,
    renderRecent: renderRecent,
    renderTagWall: renderTagWall,
    renderGallery: renderGallery,
    renderShopVideo: renderShopVideo,
    spotlightCard: spotlightCard,
    afterRender: function (cfg) {
      mountBackToTop(cfg);
      startGlitchBurst(cfg);
      startViewCounter(cfg);
    }
  };
})();
