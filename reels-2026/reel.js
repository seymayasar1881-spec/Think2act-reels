/* Deterministic frame renderer: window.renderFrame(n) draws frame n. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const C = (x) => Math.max(0, Math.min(1, x));
  const eo = (p) => 1 - Math.pow(1 - p, 3);
  const eb = (p) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  const FPS = TL.fps;

  const zoom = (beat, u, D, amt = 0.05, pan = 0) => {
    const ph = $('.ph', beat);
    ph.style.transform = `translateY(${-pan * u / D}px) scale(${1 + amt * u / D})`;
  };
  // mask reveal of the lines inside a .h block
  const reveal = (root, u, start, stagger = 0.07, dur = 0.22, from = 'y') => {
    $$('.ln>span', root).forEach((s, i) => {
      const p = eo(C((u - start - i * stagger) / dur));
      s.style.transform = from === 'x' ? `translateX(${(1 - p) * -110}%)` : `translateY(${(1 - p) * 125}%)`;
    });
  };
  const exitUp = (root, u, start, dur = 0.12) => {
    const p = C((u - start) / dur);
    if (p > 0) $$('.ln>span', root).forEach((s) => (s.style.transform = `translateY(${-108 * eo(p)}%)`));
    return p;
  };
  // number slam: hidden before t0, then scale jump with a small undershoot
  const slam = (el, u, t0, from = 1.3, dur = 0.2) => {
    if (u < t0) { el.style.opacity = 0; return; }
    const p = C((u - t0) / dur);
    el.style.opacity = 1;
    el.style.transform = `scale(${from + (1 - from) * eb(p)})`;
  };
  const rise = (el, u, t0, dist = 40, dur = 0.25) => {
    const p = eo(C((u - t0) / dur));
    el.style.opacity = C((u - t0) / (dur * 0.6));
    el.style.transform = `translateY(${(1 - p) * dist}px)`;
  };
  const drift = (el, u, D, dx, dy) => { el.style.translate = `${dx * u / D}px ${dy * u / D}px`; };

  // ---------- one-time DOM built from data ----------
  const BARS = [['Konya', 1269], ['Düzce', 790], ['Gümüşhane', 554], ['Trabzon', 506], ['Manisa', 421]];
  const barsEl = $('#bars');
  BARS.forEach(([name], i) => {
    const b = document.createElement('div');
    b.style.cssText = `position:absolute;left:${48 + i * 168}px;width:150px;background:${i ? '#3d3768' : 'var(--orange)'};transform-origin:50% 100%`;
    const l = document.createElement('div');
    l.textContent = name;
    l.style.cssText = `position:absolute;left:50%;bottom:22px;writing-mode:vertical-rl;transform:translateX(-50%) rotate(180deg);font-size:56px;font-weight:700;letter-spacing:-.01em;color:${i ? '#fff' : 'var(--navy)'};white-space:nowrap`;
    b.appendChild(l); barsEl.appendChild(b);
  });
  const tally = $('#tally');
  for (let i = 0; i < 21; i++) {
    const t = document.createElement('div');
    t.style.cssText = `position:absolute;left:${60 + i * 39.3}px;top:1330px;width:24px;height:96px;background:${i % 7 === 6 ? 'var(--orange)' : '#fff'};transform-origin:50% 100%`;
    tally.appendChild(t);
  }
  const CITIES = ['Adana', 'Ağrı', 'Amasya', 'Ankara', 'Antalya', 'Balıkesir', 'Bursa', 'Denizli', 'Düzce', 'Elazığ', 'Erzurum', 'Eskişehir', 'Giresun', 'Gümüşhane', 'Hatay', 'İstanbul', 'İzmir', 'Kastamonu', 'Kayseri', 'Kocaeli', 'Konya', 'Malatya', 'Manisa', 'Mardin', 'Muğla', 'Ordu', 'Rize', 'Sakarya', 'Samsun', 'Şanlıurfa', 'Trabzon', 'Tunceli', 'Uşak', 'Zonguldak'];
  const citiesEl = $('#cities');
  CITIES.forEach((c) => {
    const s = document.createElement('div');
    s.textContent = c;
    s.style.cssText = 'position:absolute;left:0;top:0;font-size:60px;font-weight:700;letter-spacing:-.015em;white-space:nowrap;color:#fff';
    citiesEl.appendChild(s);
  });

  // ---------- beats ----------
  const B = {
    b01(el, u, D) {
      zoom(el, u, D);
      $$('.ln', el).forEach((l, i) => (l.style.translate = `${(3 + 5 * i) * 2 * u / D}px 0`));
    },
    b02(el, u, D) {
      zoom(el, u, D, 0.05);
      rise($('#b02a'), u, -0.1);
      slam($('#b02n'), u, 0.28, 1.35);
      $('#b02b').style.transform = `translateY(${(1 - eo(C((u - 0.42) / 0.22))) * 125}%)`;
      [$('#b02a'), $('#b02n')].forEach((e) => drift(e, u, D, 0, -14));
    },
    b03(el, u, D) {
      zoom(el, u, D, 0.06);
      slam($('#b03n'), u, 0, 1.22, 0.18);
      drift($('#b03n'), u, D, -46, 0);
      $('#b03w').style.transform = `translateY(${(1 - eo(C((u - 0.12) / 0.2))) * 125}%)`;
    },
    b04(el, u, D) {
      $$('path', el).forEach((p, i) => {
        const L = p.getTotalLength();
        p.style.strokeDasharray = L;
        p.style.strokeDashoffset = L * (1 - eo(C((u - i * 0.08) / 0.75)));
      });
      slam($('#b04n'), u, 0, 1.3, 0.2);
      drift($('#b04n'), u, D, 0, 26);
      $('#b04w').style.transform = `translateY(${(1 - eo(C((u - 0.14) / 0.2))) * 125}%)`;
    },
    b05(el, u, D) {
      zoom(el, u, D, 0.05);
      const p = eo(C(u / 0.28));
      $('#b05p').style.transform = `translateY(${(1 - p) * 340}px)`;
      $$('.ln>span', el).forEach((s, i) => (s.style.transform = `translateY(${(1 - p) * 30 * (i + 1) - 10 * u / D}px)`));
      $('.body', el).style.translate = `0 ${(1 - p) * 70 - 10 * u / D}px`;
    },
    b06(el, u, D) {
      zoom(el, u, D, 0.05);
      const a = $('#b06a'), b = $('#b06b');
      if (u < 0.74) reveal(a, u, -0.08, 0.05, 0.18); else exitUp(a, u, 0.74);
      reveal(b, u, 0.8, 0.07, 0.2);
    },
    b07(el, u, D) {
      zoom(el, u, D, 0.045, 30);
      reveal(el, u, -0.1, 0.08, 0.24);
      rise($('#b07b'), u, 0.42);
    },
    b08(el, u, D) {
      zoom(el, u, D, 0.05);
      const pol = $('#b08p');
      if (u < 0.8) { pol.style.opacity = 1; pol.style.transform = `rotate(2.5deg) scale(${1 + 0.025 * u / 0.8})`; }
      else { const p = eo(C((u - 0.8) / 0.15)); pol.style.transform = `translateY(${-1500 * p}px) rotate(${2.5 + 5 * p}deg)`; pol.style.opacity = p >= 1 ? 0 : 1; }
      slam($('#b08a'), u, 0.12, 1.25, 0.18);
      $('#b08b').style.transform = `translateY(${(1 - eo(C((u - 0.3) / 0.2))) * 125}%)`;
    },
    b09(el, u, D) {
      zoom(el, u, D, 0.05);
      reveal(el, u, -0.1, 0.08, 0.24, 'x');
    },
    b10(el, u, D) {
      zoom(el, u, D, 0.05);
      reveal(el, u, -0.08, 0.1, 0.24);
      drift($('.h', el), u, D, 0, -12);
    },
    b11(el, u, D) {
      zoom(el, u, D, 0.04, 40);
      reveal(el, u, -0.08, 0.06, 0.2);
    },
    b12(el, u, D) {
      zoom(el, u, D, 0.05);
      slam($('#b12a'), u, 0.19, 1.25, 0.18);
      slam($('#b12n'), u, 0.47, 1.35, 0.2);
      $('#b12b').style.transform = `translateY(${(1 - eo(C((u - 0.62) / 0.22))) * 125}%)`;
      [$('#b12a'), $('#b12n')].forEach((e) => drift(e, u, D, 0, -12));
    },
    b13(el, u, D) {
      reveal(el, u, -0.1, 0.08, 0.22);
      const p = eo(C((u - 0.35) / 0.8));
      $$('#bars>div').forEach((b, i) => {
        const h = 760 * BARS[i][1] / 1269 * p;
        const wob = 1 + 0.008 * Math.sin(u * 8 + i * 1.3) * C((u - 1.15) / 0.2);
        b.style.top = 1470 - h + 'px'; b.style.height = h + 'px';
        b.style.transform = `scaleY(${wob})`;
        b.firstChild.style.opacity = C((u - 0.7 - i * 0.05) / 0.25);
      });
      slam($('#b13n'), u, 1.2, 1.35, 0.2);
      drift($('.h', el), u, D, 0, -10);
    },
    b14(el, u, D) {
      slam($('#b14n'), u, 0, 1.28, 0.2);
      drift($('#b14n'), u, D, -34, 0);
      $('#b14w').style.transform = `translateY(${(1 - eo(C((u - 0.12) / 0.2))) * 125}%)`;
      $$('#tally>div').forEach((t, i) => {
        const p = C((u - 0.18 - i * 0.045) / 0.16);
        t.style.opacity = p > 0 ? 1 : 0;
        t.style.transform = `scaleY(${p > 0 ? eb(p) : 0})`;
      });
    },
    b15(el, u, D) {
      zoom(el, u, D, 0.07, 24);
      rise($('#b15s'), u, -0.1, 24);
      reveal(el, u, -0.04, 0.08, 0.24);
      rise($('#b15r'), u, 0.5, 24);
    },
    b16(el, u, D) {
      rise($('#b16s'), u, -0.12, 24);
      $('#b16a').style.transform = `translateY(${(1 - eo(C((u + 0.06) / 0.22))) * 125}%)`;
      const line = $('#b16line'); const L = line.getTotalLength();
      line.style.strokeDasharray = L; line.style.strokeDashoffset = L * (1 - eo(C((u - 0.35) / 0.9)));
      $$('.b16d', el).forEach((d, i) => {
        const p = C((u - 0.45 - i * 0.22) / 0.18);
        const pulse = 1 + 0.12 * Math.sin((u - 1.4) * 9 + i) * C((u - 1.4) / 0.2);
        d.style.transformOrigin = `${d.getAttribute('cx')}px ${d.getAttribute('cy')}px`;
        d.style.transform = `scale(${(p > 0 ? eb(p) : 0) * pulse})`;
      });
      $('#b16b').style.transform = `translateY(${(1 - eo(C((u - 1.25) / 0.24))) * 125}%)`;
      $$('.h', el).forEach((h) => drift(h, u, D, 18, -30));
    },
    b17(el, u, D) {
      reveal(el, u, -0.1, 0.08, 0.22);
      slam($('#b17n'), u, 0.38, 1.35, 0.2);
      drift($('#b17n'), u, D, -70, 0);
      drift($('.h', el), u, D, 24, -18);
      rise($('#b17b'), u, 0.68, 30);
    },
    b18(el, u, D) {
      const a = $('#b18a'), b = $('#b18b');
      if (u < 1.13) reveal(a, u, -0.1, 0.07, 0.2); else exitUp(a, u, 1.13);
      reveal(b, u, 1.25, 0.06, 0.18);
      const n34 = $('#b18b .o');
      n34.style.display = 'inline-block'; n34.style.transformOrigin = '0 70%';
      n34.style.transform = u < 1.25 ? 'scale(1)' : `scale(${1.4 + (1 - 1.4) * eb(C((u - 1.25) / 0.2))})`;
      $$('#cities>div').forEach((c, i) => {
        const s = -0.04 + i * 0.066, age = (u - s) / 0.56;
        if (age < 0 || age > 1) { c.style.opacity = 0; return; }
        const x = [60, 330, 570][i % 3] + 18 * Math.sin(age * 5 + i);
        const y = 1440 - 780 * eo(age);
        c.style.opacity = Math.sin(Math.PI * age);
        c.style.transform = `translate(${x}px, ${y}px)`;
        c.style.color = i % 5 === 2 ? 'var(--orange)' : '#fff';
      });
    },
    b19(el, u, D) {
      $('#b19bg').style.backgroundPosition = `${50 + 48 * Math.sin(u * 2.4)}% ${50 + 40 * Math.cos(u * 2.1)}%`;
      reveal($('#b19h'), u, -0.1, 0.08, 0.24);
      rise($('#b19b'), u, 0.32, 30);
      drift($('#b19h'), u, D, 22, -40);
      const W = 1.45, last = D - 1 / FPS;
      const p = eo(C((u - W) / 0.35));
      const ph = $('#b19ph');
      ph.style.clipPath = `inset(${(1 - p) * 100}% 0 0 0)`;
      ph.style.visibility = p > 0 ? 'visible' : 'hidden';
      $('.ph', ph).style.transform = `scale(${1 + 0.04 * (1 - C((u - W) / (last - W)))})`;
      rise($('#b19u'), u, 1.82, 30); rise($('#b19w'), u, 1.92, 30);
      $('#b19logo').style.opacity = C((u - 1.85) / 0.2);
    },
  };

  const CAM = { b04: [0.05, 20], b13: [0.045, 24], b14: [0.05, 20], b16: [0.06, 30], b17: [0.08, 40], b18: [0.04, 18] };
  const beats = TL.beats.map((b) => ({ ...b, el: document.getElementById(b.id) }));
  let current = null;
  window.renderFrame = (f) => {
    const b = beats.find((x) => f >= x.f0 && f < x.f1) || beats[beats.length - 1];
    if (current !== b) { if (current) current.el.style.display = 'none'; b.el.style.display = 'block'; current = b; }
    const u = (f - b.f0) / FPS;
    B[b.id](b.el, u, b.dur);
    // card beats: a slow continuous push-in so no frame is ever static
    if (CAM[b.id]) { const [amt, dy] = CAM[b.id]; b.el.style.transformOrigin = '45% 40%'; b.el.style.transform = `translateY(${-dy * u / b.dur}px) scale(${1 + amt * u / b.dur})`; }
    return b.id;
  };
  window.TOTAL_FRAMES = TL.frames;
  if (location.hash === '#play') {
    const t0 = performance.now();
    document.fonts.ready.then(function loop() {
      renderFrame(Math.floor(((performance.now() - t0) / 1000 * FPS) % TL.frames));
      requestAnimationFrame(loop);
    });
  } else {
    document.fonts.ready.then(() => renderFrame(0));
  }
})();
