/* Roadmap page. Reads roadmap.phases from site.config.json. */
(function () {
  'use strict';

  var Guard = window.SiteGuard;

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = String(text);
    return node;
  }

  function render(cfg) {
    var app = document.getElementById('app');
    var roadmap = (cfg && cfg.roadmap) || {};
    var name = String(cfg && cfg.name || '');
    var title = String(roadmap.title || 'Roadmap');
    document.title = name ? title + ' · ' + name : title;

    var header = el('header', 'site-header');
    header.id = 'top';
    var inner = el('div', 'header-inner');
    var mark = el('h1', 'wordmark');
    title.split(/\s+/).slice(0, 3).forEach(function (w) { mark.appendChild(el('span', null, w)); });
    inner.appendChild(mark);
    var back = el('a', 'btn', '\u2190 Back home');
    back.href = './';
    inner.appendChild(back);
    header.appendChild(inner);

    var main = el('main');
    main.id = 'content';
    main.tabIndex = -1;
    if (roadmap.note) main.appendChild(el('p', 'welcome', roadmap.note));
    var phases = Guard.roadmapPhases(roadmap);
    var list = el('ol', 'roadmap section');
    list.style.listStyle = 'none';
    list.style.paddingLeft = '0';
    if (!phases.length) {
      main.appendChild(el('p', 'card-text', 'Add phases to roadmap.phases in site.config.json.'));
    }
    phases.forEach(function (phase) {
      var li = el('li', 'phase');
      li.setAttribute('data-status', phase.status);
      var hd = el('div', 'phase-hd');
      hd.appendChild(el('span', 'kicker', phase.label));
      hd.appendChild(el('h2', 'phase-title', phase.title));
      hd.appendChild(el('span', 'phase-state', phase.statusText));
      li.appendChild(hd);
      var bar = el('div', 'phase-bar');
      bar.setAttribute('role', 'progressbar');
      bar.setAttribute('aria-label', phase.title + ' progress');
      bar.setAttribute('aria-valuemin', '0');
      bar.setAttribute('aria-valuemax', '100');
      bar.setAttribute('aria-valuenow', String(phase.percent));
      var fill = el('div', 'phase-fill');
      fill.style.width = phase.percent + '%';
      bar.appendChild(fill);
      li.appendChild(bar);
      if (phase.items.length) {
        var ul = el('ul', 'phase-items');
        phase.items.forEach(function (it) {
          var item = el('li', it.done ? 'done' : '', it.text);
          if (it.done) item.appendChild(el('span', 'sr-only', ' (done)'));
          ul.appendChild(item);
        });
        li.appendChild(ul);
      }
      list.appendChild(li);
    });
    main.appendChild(list);
    var footer = el('footer', 'site-footer');
    footer.appendChild(el('p', 'footer-note', 'Progress is whatever site.config.json says. Update it as you go.'));
    app.replaceChildren(header, el('div', 'rule'), main, footer);
  }

  fetch(new URL('site.config.json', document.baseURI), { cache: 'no-cache' })
    .then(function (res) { if (!res.ok) throw new Error(); return res.json(); })
    .then(render)
    .catch(function () {
      document.getElementById('app').replaceChildren(el('p', 'error-box', 'Could not load site.config.json.'));
    });
})();
