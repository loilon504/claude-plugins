/* tech-explainer interactive parts. build.py inlines this file at the page's JS marker, in the
   <script> that ends the page. Everything is driven by data- attributes and works without it:
   with no script, every step, view and component shows at once.

   [data-steps]    a figure whose [data-step="n"] parts appear step by step, with one <li> per step in
                   .step-notes. Adds Back / Play / Next and a counter. An <animateMotion begin="indefinite">
                   inside a step (a packet moving along an arrow) runs when its step starts.
   [data-toggle]   a block with a .seg of buttons [data-show="x"] and views [data-view="x"]; one view shows.
   [data-c="name"] the same component everywhere (legend chip, diagram group, table row). Hovering,
                   focusing or tapping a chip, or hovering a diagram group, lights that component up.
   video[autoplay] paused, with controls, when the reader asks for reduced motion.
   <html data-sound> a soft click (about 20 ms, made with Web Audio, no file) when the reader presses a
                   step, view or chip button. Only on a press, never on autoplay. Leave the attribute out
                   for silence.

   Reduced motion: no autoplay, no moving packets, no transitions; stepping by hand still works.
   Test it: the artifact viewer honours the OS setting, so check a page with reduced motion on and off. */
{
  const root = document.documentElement;
  root.classList.add('js');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const vi = (root.lang || '').toLowerCase().startsWith('vi');
  const T = vi
    ? { back: '‹ Trước', next: 'Tiếp ›', play: '▶ Chạy', pause: '❚❚ Dừng', again: '↺ Lại', step: 'Bước' }
    : { back: '‹ Back', next: 'Next ›', play: '▶ Play', pause: '❚❚ Pause', again: '↺ Again', step: 'Step' };

  // ---- soft click: a short band-passed noise burst, built once on the first press ----
  let audio = null, noise = null;
  const tick = (on = true) => {
    if (!root.hasAttribute('data-sound')) return;
    try {
      if (!audio) {
        audio = new AudioContext();
        noise = audio.createBuffer(1, Math.round(audio.sampleRate * 0.03), audio.sampleRate);
        const d = noise.getChannelData(0);
        for (let k = 0; k < d.length; k++) d[k] = (Math.random() * 2 - 1) * Math.pow(1 - k / d.length, 4);
      }
      if (audio.state === 'suspended') audio.resume();
      const src = audio.createBufferSource(), band = audio.createBiquadFilter(), gain = audio.createGain();
      src.buffer = noise;
      band.type = 'bandpass'; band.Q.value = 1.2;
      band.frequency.value = (on ? 3200 : 2400) * (0.95 + Math.random() * 0.1);
      gain.gain.value = 0.35;
      src.connect(band).connect(gain).connect(audio.destination);
      src.start();
    } catch (e) { /* no Web Audio: stay silent */ }
  };
  document.addEventListener('click', (e) => {
    const b = e.target.closest('.stepbar button, .seg button');
    if (b && !b.disabled) tick();
  });

  const button = (label, cls) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = cls || 'btn'; b.textContent = label;
    return b;
  };

  // ---- step-through diagrams ----
  for (const fig of document.querySelectorAll('[data-steps]')) {
    const notes = [...fig.querySelectorAll('.step-notes > li')];
    const parts = [...fig.querySelectorAll('[data-step]')];
    const n = Math.max(notes.length, ...parts.map((p) => +p.dataset.step || 0));
    if (!n) continue;
    const ms = +fig.dataset.steps || 1800;
    const bar = document.createElement('div');
    bar.className = 'stepbar';
    const back = button(T.back), play = button(T.play), next = button(T.next);
    const count = document.createElement('span');
    count.className = 'count'; count.setAttribute('aria-live', 'polite');
    bar.append(back, play, next, count);
    fig.prepend(bar);
    let i = 1, timer = null;

    const show = (k) => {
      i = Math.min(Math.max(k, 1), n);
      for (const p of parts) {
        const s = +p.dataset.step;
        p.classList.toggle('off', s > i);
        p.classList.toggle('now', s === i);
        for (const a of p.querySelectorAll('animateMotion, animate, animateTransform')) {
          let go = false;
          if (s === i && !reduce.matches) {
            try { a.beginElement(); go = true; } catch (e) { /* no SMIL: the packet stays hidden */ }
          }
          a.parentElement.classList.toggle('go', go);
        }
      }
      notes.forEach((li, j) => li.classList.toggle('now', j + 1 === i));
      count.textContent = `${T.step} ${i}/${n}`;
      back.disabled = i === 1;
      next.disabled = i === n;
      if (!timer) play.textContent = i === n ? T.again : T.play;
    };
    const stop = () => { clearInterval(timer); timer = null; play.textContent = i === n ? T.again : T.play; };
    const start = () => {
      if (i === n) show(1);
      play.textContent = T.pause;
      timer = setInterval(() => { if (i >= n) stop(); else show(i + 1); }, ms);
    };
    back.addEventListener('click', () => { stop(); show(i - 1); });
    next.addEventListener('click', () => { stop(); show(i + 1); });
    play.addEventListener('click', () => (timer ? stop() : start()));
    fig.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight') { stop(); show(i + 1); }
      if (e.key === 'ArrowLeft') { stop(); show(i - 1); }
    });
    show(1);
    // Autoplay once when it scrolls into view, unless the reader asked for less motion.
    if ('autoplay' in fig.dataset && !reduce.matches && 'IntersectionObserver' in window) {
      const seen = new IntersectionObserver((es) => {
        if (es.some((x) => x.isIntersecting)) { seen.disconnect(); if (!timer) start(); }
      }, { threshold: 0.6 });
      seen.observe(fig);
    }
  }

  // ---- before / after toggles ----
  for (const box of document.querySelectorAll('[data-toggle]')) {
    const btns = [...box.querySelectorAll('[data-show]')];
    const views = [...box.querySelectorAll('[data-view]')];
    const pick = (name) => {
      for (const b of btns) b.setAttribute('aria-pressed', String(b.dataset.show === name));
      for (const v of views) v.hidden = v.dataset.view !== name;
    };
    for (const b of btns) b.addEventListener('click', () => pick(b.dataset.show));
    const first = btns.find((b) => b.getAttribute('aria-pressed') === 'true') || btns[0];
    if (first) pick(first.dataset.show);
  }

  // ---- hover a component to find it everywhere ----
  const wrap = document.querySelector('.wrap') || document.body;
  let pinned = null;
  const light = (name) => {
    wrap.classList.toggle('hl-on', !!name);
    for (const el of document.querySelectorAll('[data-c]')) el.classList.toggle('hl', !!name && el.dataset.c === name);
  };
  for (const chip of document.querySelectorAll('.chip[data-c]')) {
    chip.tabIndex = 0;
    chip.setAttribute('role', 'button');
    chip.setAttribute('aria-pressed', 'false');
    chip.addEventListener('mouseenter', () => { if (!pinned) light(chip.dataset.c); });
    chip.addEventListener('mouseleave', () => { if (!pinned) light(null); });
    chip.addEventListener('focus', () => { if (!pinned) light(chip.dataset.c); });
    chip.addEventListener('blur', () => { if (!pinned) light(null); });
    const toggle = () => {
      pinned = pinned === chip.dataset.c ? null : chip.dataset.c;
      for (const c of document.querySelectorAll('.chip[data-c]')) c.setAttribute('aria-pressed', String(c.dataset.c === pinned));
      light(pinned);
      tick(!!pinned);  /* pinning clicks a little higher than letting go */
    };
    chip.addEventListener('click', toggle);
    chip.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
  }
  for (const g of document.querySelectorAll('.dg [data-c]')) {
    g.addEventListener('mouseenter', () => { if (!pinned) light(g.dataset.c); });
    g.addEventListener('mouseleave', () => { if (!pinned) light(null); });
  }

  // ---- videos respect reduced motion ----
  const calm = () => {
    for (const v of document.querySelectorAll('video[autoplay]')) {
      if (reduce.matches) { v.pause(); v.controls = true; } else if (v.paused && !v.controls) { v.play().catch(() => {}); }
    }
  };
  calm();
  reduce.addEventListener('change', calm);
}
