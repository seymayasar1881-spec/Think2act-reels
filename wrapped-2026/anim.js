/* Think2Act Wrapped 2026 — deterministic slide animations.
   window.T2A.setT(slideId, t) puts a slide in its state at t seconds.
   Open wrapped.html#play in a browser to watch all slides animate live. */
(function () {
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const ease = {
    out: (p) => 1 - Math.pow(1 - p, 3),
    expo: (p) => (p === 1 ? 1 : 1 - Math.pow(2, -10 * p)),
    back: (p) => { const c = 1.70158, c3 = c + 1; return 1 + c3 * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); },
  };
  const trNum = (n) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');

  // [selector, effect, delay, stagger]
  // effects: up, left, pop, fade, bar
  // counts: [selector, from, to, delay, {suffix, plain, dur, stagger}]
  const S = {
    s1: { dur: 5, fx: [['.bigLogo', 'up', 0.1], ['.year', 'pop', 0.3], ['.wr', 'up', 1.0], ['.sub', 'up', 1.4], ['.bot', 'up', 1.9]],
          counts: [['.year', 2000, 2026, 0.35, { plain: true, dur: 1.4 }]] },
    s2: { dur: 5, fx: [['.top', 'up', 0], ['h1', 'up', 0.25], ['p', 'up', 1.0], ['.bot', 'up', 1.5]] },
    s3: { dur: 6, fx: [['.top', 'up', 0], ['.stat', 'left', 0.3, 0.35], ['.note', 'up', 1.9], ['.bot', 'up', 2.3]],
          counts: [['.stat .n', 0, [34, 45, 25000], 0.4, { stagger: 0.35, suffix: ['', '', '+'] }]] },
    s4: { dur: 6.5, fx: [['.top', 'up', 0], ['h2', 'up', 0.2], ['.lead', 'up', 0.6], ['.tl .row', 'left', 1.0, 0.3], ['.tl .pill', 'pop', 1.25, 0.3], ['.total', 'up', 2.2], ['.bot', 'up', 2.7]],
          counts: [['.total b', 0, 28, 2.3, { suffix: ' kurum', dur: 1.2 }]] },
    s5: { dur: 6, photo: true, fx: [['.top', 'up', 0], ['.c .k', 'up', 0.3], ['.c h3', 'up', 0.5], ['.grid div', 'pop', 1.0, 0.2], ['.q', 'up', 1.9]],
          counts: [['.grid b', 0, [6, 2, null], 1.1, { stagger: 0.2 }]] },
    s6: { dur: 6, photo: true, fx: [['.top', 'up', 0], ['.c .k', 'up', 0.3], ['.c h3', 'up', 0.5], ['.grid div', 'pop', 1.0, 0.2], ['.q', 'up', 1.9]],
          counts: [['.grid b', 0, [4, 2, 1], 1.1, { stagger: 0.2, dur: 0.9 }]] },
    s7: { dur: 6, photo: true, fx: [['.top', 'up', 0], ['.c .k', 'up', 0.3], ['.c h3', 'up', 0.5], ['.grid div', 'pop', 1.0, 0.2], ['.q', 'up', 2.0]],
          counts: [['.grid b', 0, [9, 18, 4507], 1.1, { stagger: 0.2 }]] },
    s8: { dur: 6.5, fx: [['.top', 'up', 0], ['h2', 'up', 0.2], ['.lead', 'up', 0.5], ['.top5 .r', 'left', 0.8, 0.2], ['.top5 .bar', 'bar', 1.0, 0.2], ['.note', 'up', 2.4], ['.bot', 'up', 2.6]],
          counts: [['.top5 .nm > span:last-child', 0, [1269, 790, 554, 506, 421], 1.0, { stagger: 0.2 }]] },
    s9: { dur: 6.5, fx: [['.top', 'up', 0], ['.big2', 'pop', 0.2], ['.lead2', 'up', 0.8], ['.special', 'pop', 1.2], ['.wl2 .k', 'up', 1.7], ['.wl2 .w', 'left', 1.9, 0.18]],
          counts: [['.big2 .cnt', 0, 20, 0.25, { suffix: '+', dur: 1.2 }]] },
    s10: { dur: 6.5, fx: [['.top', 'up', 0], ['h2', 'up', 0.2], ['.lead', 'up', 0.6], ['.steps div', 'pop', 1.0, 0.18], ['.creds', 'up', 1.9], ['.bot', 'up', 2.6]],
           counts: [['.creds b', 0, [3, 3, 1, 22], 2.1, { stagger: 0.12, dur: 0.9 }]] },
    s12: { dur: 6.5, fx: [['.top', 'up', 0], ['h2', 'pop', 0.2], ['.h2b', 'up', 0.7], ['.cloud span', 'pop', 1.0, 0.05], ['.legend', 'up', 3.0], ['.bot', 'up', 3.2]],
           counts: [['h2', 0, 34, 0.25, { dur: 1.2 }]] },
    s13: { dur: 6, fx: [['.top', 'up', 0], ['h2', 'up', 0.2], ['.panel2', 'up', 0.8], ['.panel2 .r', 'left', 1.1, 0.25], ['.thx', 'up', 2.1], ['.bot', 'up', 2.4]] },
  };

  function apply(el, effect, p) {
    const e = effect === 'pop' ? ease.back(p) : ease.out(p);
    const o = clamp(p * 1.6);
    switch (effect) {
      case 'up': el.style.opacity = o; el.style.transform = `translateY(${(1 - e) * 60}px)`; break;
      case 'left': el.style.opacity = o; el.style.transform = `translateX(${(1 - e) * -90}px)`; break;
      case 'pop': el.style.opacity = o; el.style.transform = `scale(${0.6 + 0.4 * e})`; break;
      case 'fade': el.style.opacity = o; break;
      case 'bar': el.style.transformOrigin = 'left center'; el.style.transform = `scaleX(${ease.expo(p)})`; break;
    }
  }

  function setT(id, t) {
    const slide = document.getElementById(id), cfg = S[id];
    if (!slide || !cfg) return;
    for (const [sel, effect, delay, stagger = 0] of cfg.fx) {
      slide.querySelectorAll(sel).forEach((el, i) => {
        const dur = effect === 'bar' ? 1.4 : 0.7;
        apply(el, effect, clamp((t - delay - i * stagger) / dur));
      });
    }
    for (const [sel, from, to, delay, o = {}] of cfg.counts || []) {
      slide.querySelectorAll(sel).forEach((el, i) => {
        const target = Array.isArray(to) ? to[i] : to;
        if (target == null) return;
        const p = ease.expo(clamp((t - delay - i * (o.stagger || 0)) / (o.dur || 1.6)));
        const v = from + (target - from) * p;
        const suf = Array.isArray(o.suffix) ? o.suffix[i] : (o.suffix || '');
        el.textContent = (o.plain ? Math.round(v) : trNum(v)) + suf;
      });
    }
    // ambient motion
    slide.querySelectorAll('.blob').forEach((b, i) => {
      b.style.transform = `translate(${Math.sin(t * 0.9 + i * 2) * 40}px, ${Math.cos(t * 0.7 + i) * 40}px)`;
    });
    const ring = slide.querySelector('.ring');
    if (ring) { ring.style.transform = `rotate(${t * 14}deg) scale(${0.85 + 0.15 * ease.out(clamp(t / 1.5))})`; ring.style.opacity = 0.9 * clamp(t / 0.8); }
    if (cfg.photo) {
      const ph = slide.querySelector('.photo');
      ph.style.transform = `scale(${1.12 - 0.12 * ease.out(clamp(t / cfg.dur))})`;
    }
    if (id === 's13') { slide.style.backgroundSize = '200% 200%'; slide.style.backgroundPosition = `${50 + Math.sin(t * 0.8) * 50}% 50%`; }
    slide.querySelectorAll('.swipe svg, .ar svg').forEach((a) => {
      a.style.transform = `translateX(${Math.max(0, Math.sin((t - 2.5) * 5)) * 8 * (t > 2.5 ? 1 : 0)}px)`;
    });
  }

  window.T2A = { setT, slides: S };

  if (location.hash === '#play') {
    const t0 = performance.now();
    const loop = () => {
      const t = (performance.now() - t0) / 1000;
      Object.keys(S).forEach((id) => setT(id, t % (S[id].dur + 1)));
      requestAnimationFrame(loop);
    };
    document.fonts.ready.then(loop);
  }
})();
