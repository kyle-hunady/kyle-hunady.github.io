/* Icon sprite references. Every page carries its own copy of the sprite, but
 * a nav copied from another page can point at it as <use href="index.html#i-x">.
 * Browsers do not resolve <use> into an HTML document, so the icon renders
 * blank. Point any such reference at the local copy when one exists. */
(function () {
  document.querySelectorAll('use').forEach(function (u) {
    var h = u.getAttribute('href') || u.getAttribute('xlink:href') || '';
    var k = h.indexOf('#');
    if (k <= 0) return;
    var id = h.slice(k + 1);
    if (document.getElementById(id)) u.setAttribute('href', '#' + id);
  });
})();

/* Nav highlighting.
 *
 * Jedi's version sets the active pill on click, so it goes stale the moment
 * you scroll instead of clicking. The obvious replacement -- an
 * IntersectionObserver keyed on thresholds -- has its own staleness bug: it
 * only fires when a threshold is CROSSED, so a fast scroll can skip the
 * callback that would have zeroed a section, and the pill sticks on whatever
 * was last reported. That is exactly what happened here: scrolling from
 * #contact back to the top left the pill on "about".
 *
 * So this measures instead of remembering. On each frame that the page has
 * actually scrolled, ask every section how many pixels of it are on screen
 * right now and light the largest. No retained state to go stale.
 */
(function () {
  var links = {};
  document.querySelectorAll('nav a[data-nav]').forEach(function (a) {
    links[a.dataset.nav] = a;
  });

  var targets = [
    { id: 'top', el: document.querySelector('header') },
    { id: 'about', el: document.getElementById('about') },
    { id: 'research', el: document.getElementById('research') },
    { id: 'projects', el: document.getElementById('projects') },
    { id: 'outreach', el: document.getElementById('outreach') },
    { id: 'contact', el: document.getElementById('contact') }
  ].filter(function (t) { return t.el; });

  if (!targets.length) return;

  var current = null;

  function setActive(id) {
    if (id === current) return;
    current = id;
    Object.keys(links).forEach(function (k) {
      links[k].classList.toggle('active', k === id);
    });
  }

  /* Which section is the reader AT?
   *
   * This used to vote by visible pixel area, and that broke when the About
   * section shrank to two sentences: at 217px it can never out-cover its 930px
   * neighbour, so its pill could never light no matter where you scrolled.
   *
   * So instead: the reader is at the last section whose top edge has crossed an
   * anchor line near the top of the viewport. Section height drops out of it
   * entirely. `targets` is in document order, so a forward scan finds the last
   * one crossed. Still measured fresh on every call, so there is no retained
   * state to go stale -- which was the whole point of the original rewrite.
   */
  function update() {
    // Bottom of the page: the last section wins even if it is short enough that
    // its top never crosses the line.
    var doc = document.documentElement;
    var anchor = window.innerHeight * 0.35;
    var maxScroll = doc.scrollHeight - window.innerHeight;

    // The last section can be too short to ever reach the anchor line: the page
    // runs out of scroll first, so clicking Contact left the pill on Projects.
    // Once we are within one anchor-length of the bottom, the last section is
    // substantially on screen and is the answer.
    if (window.scrollY >= maxScroll - anchor) {
      setActive(targets[targets.length - 1].id);
      return;
    }
    var best = targets[0].id;
    targets.forEach(function (t) {
      if (t.el.getBoundingClientRect().top <= anchor) { best = t.id; }
    });
    setActive(best);
  }

  /* Two independent triggers, because neither is reliable alone.
   *
   * The scroll listener is the normal one. It is deliberately NOT rAF-throttled:
   * the obvious "queued = true; rAF(...)" guard deadlocks if rAF is ever
   * suspended -- a background or non-compositing tab never runs the callback,
   * so `queued` stays true and the handler is dead for the rest of the page's
   * life. update() is five getBoundingClientRect calls against a fixed list;
   * throttling costs more than it saves.
   *
   * The IntersectionObserver is the backstop. Some environments (a hidden or
   * non-compositing tab -- which is how this page was verified) move the scroll
   * position without ever dispatching a scroll event; IO still fires there.
   * It carries no state of its own: it only says "something moved, re-measure",
   * so it cannot go stale the way a threshold-ratio spy does. */
  window.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update);

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(update, {
      threshold: [0, 0.02, 0.1, 0.25, 0.5, 0.75, 0.98, 1]
    });
    targets.forEach(function (t) { io.observe(t.el); });
  }

  update();

  // #top has no element of its own; send it to the actual top.
  if (links.top) {
    links.top.addEventListener('click', function (ev) {
      ev.preventDefault();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
})();

/* Copy-to-clipboard for the email address.
 *
 * navigator.clipboard needs a secure context (https, or localhost) and is not
 * there on older Safari, so fall back to a hidden textarea + execCommand.
 * Either way the button says "copied" for a moment, because a copy with no
 * feedback reads as a dead button. */
(function () {
  var buttons = document.querySelectorAll('.js-copy');
  if (!buttons.length) return;

  function legacyCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:absolute;left:-9999px;top:0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function flash(btn) {
    btn.classList.add('copied');
    clearTimeout(btn._copyTimer);
    btn._copyTimer = setTimeout(function () { btn.classList.remove('copied'); }, 1600);
  }

  // Both copy paths can be refused (unfocused document, insecure context, a
  // locked-down browser). Rather than look dead, select the address so the
  // visitor can copy it by hand, and say that is what happened.
  function manual(btn) {
    try {
      var range = document.createRange();
      range.selectNodeContents(btn);
      var sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
    } catch (e) { /* selection is a nicety, not the point */ }
    btn.classList.add('copy-manual');
    clearTimeout(btn._copyTimer);
    btn._copyTimer = setTimeout(function () { btn.classList.remove('copy-manual'); }, 2400);
  }

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.dataset.copy;
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(
          function () { flash(btn); },
          function () { if (legacyCopy(text)) { flash(btn); } else { manual(btn); } }
        );
      } else if (legacyCopy(text)) {
        flash(btn);
      } else {
        manual(btn);
      }
    });
  });
})();

/* Lightbox for project-page galleries. Any <button data-full=...> inside a
 * .gallery opens #lightbox; arrows step within that gallery, Esc or the
 * backdrop closes, focus goes back to the thumbnail. latte.html has its own. */
(function () {
  var lb = document.getElementById('lightbox');
  var thumbs = document.querySelectorAll('.gallery button[data-full]');
  if (!lb || !thumbs.length) return;
  var img = document.getElementById('lightbox-img'), cap = document.getElementById('lightbox-caption');
  var set = [], i = 0, last = null;
  function show(k) {
    i = (k + set.length) % set.length;
    img.src = set[i].dataset.full; img.alt = set[i].dataset.caption || '';
    cap.textContent = set[i].dataset.caption || '';
  }
  function close() { lb.classList.remove('open'); document.body.style.overflow = ''; img.src = ''; if (last) last.focus(); }
  thumbs.forEach(function (b) {
    b.addEventListener('click', function () {
      set = Array.prototype.slice.call(b.closest('.gallery').querySelectorAll('button[data-full]'));
      last = b; show(set.indexOf(b));
      lb.classList.add('open'); document.body.style.overflow = 'hidden';
      document.getElementById('lightbox-close').focus();
    });
  });
  document.getElementById('lightbox-close').addEventListener('click', close);
  document.getElementById('lightbox-prev').addEventListener('click', function () { show(i - 1); });
  document.getElementById('lightbox-next').addEventListener('click', function () { show(i + 1); });
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
})();

/* Phone: a horizontal swipe on an open lightbox steps photos (mobile audit
 * 2026-11). It presses the existing prev/next buttons, so it serves both this
 * file's gallery lightbox and latte.html's own. */
(function () {
  var lb = document.getElementById('lightbox');
  if (!lb) return;
  var x0 = null, y0 = 0;
  lb.addEventListener('touchstart', function (e) {
    if (e.touches.length !== 1) { x0 = null; return; }
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
  }, { passive: true });
  lb.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
    x0 = null;
    if (Math.abs(dx) < 50 || Math.abs(dx) < 1.5 * Math.abs(dy)) return;
    var b = document.getElementById(dx < 0 ? 'lightbox-next' : 'lightbox-prev');
    if (b) b.click();
  }, { passive: true });
})();

/* Videos marked data-inview-play (instrument.html piezo clips) play only while
 * on screen and pause when scrolled away, so a phone does not download and
 * decode them on load. Under prefers-reduced-motion they never start on their
 * own; the controls still work. A video the visitor paused stays paused. */
(function () {
  var vids = document.querySelectorAll('video[data-inview-play]');
  if (!vids.length || !('IntersectionObserver' in window)) return;
  var rm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
  vids.forEach(function (v) {
    v.addEventListener('pause', function () { if (!v._autoPause) v._userPaused = true; v._autoPause = false; });
    v.addEventListener('play', function () { v._userPaused = false; });
  });
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) {
        if ((rm && rm.matches) || v._userPaused || !v.paused) return;
        var p = v.play(); if (p && p.catch) p.catch(function () {});
      } else if (!v.paused) {
        v._autoPause = true; v.pause();
      }
    });
  }, { threshold: 0.25 });
  vids.forEach(function (v) { io.observe(v); });
})();

/* Optional-depth sections (<details>): figures drawn while a section was closed have zero width, so redraw them
   when it opens (every figure script already redraws on window resize). A link to an anchor inside a closed
   section opens it first, so the parts list and in-text links never land on a hidden heading. */
(function () {
  document.addEventListener('toggle', function (e) {
    if (e.target.tagName === 'DETAILS' && e.target.open) window.dispatchEvent(new Event('resize'));
  }, true);
  function openFor(hash) {
    if (!hash || hash.length < 2) return;
    var el = document.getElementById(decodeURIComponent(hash.slice(1)));
    if (!el) return;
    for (var p = el.parentElement; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
    if (el.closest('details')) setTimeout(function () { el.scrollIntoView(); }, 30);
  }
  window.addEventListener('hashchange', function () { openFor(location.hash); });
  openFor(location.hash);
})();
