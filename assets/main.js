{
  const root = document.querySelector('.focus');
  const ring = root.querySelector('.ring');
  const input = ring.querySelector('input');
  const planes = [...root.querySelectorAll('.plane')];
  const buttons = [...root.querySelectorAll('.layers button')];
  const last = planes.length - 1;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  let f = 0, raf = 0;

  // Pixels between two stops, measured because --gap is a clamp() that scripts read unresolved.
  const marks = ring.querySelectorAll('.marks span');
  const centre = el => { const r = el.getBoundingClientRect(); return r.left + r.width / 2; };
  const gap = () => centre(marks[1]) - centre(marks[0]);

  // Focus distance f runs 0..3; every plane blurs by how far it sits from f.
  function draw(value) {
    f = Math.max(0, Math.min(last, value));
    root.style.setProperty('--f', f.toFixed(3));
    planes.forEach((p, i) => {
      const d = Math.abs(i - f);
      p.style.setProperty('--d', d.toFixed(3));
      p.style.zIndex = 9 - Math.round(d * 2); // the sharp plane is never covered
    });
    const near = Math.round(f);
    buttons.forEach((b, i) => b.setAttribute('aria-pressed', i === near));
    input.value = near;
    input.setAttribute('aria-valuetext', buttons[near].querySelector('b').textContent);
  }

  function rack(to, ms = 520) {
    cancelAnimationFrame(raf);
    if (calm.matches) return draw(to);
    const from = f, start = performance.now();
    const step = now => {
      const t = Math.min(1, Math.max(0, (now - start) / ms));
      draw(from + (to - from) * (1 - (1 - t) ** 3));
      if (t < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }

  let drag = null;
  ring.addEventListener('pointerdown', e => {
    cancelAnimationFrame(raf);
    drag = { x: e.clientX, f, moved: false };
    ring.setPointerCapture(e.pointerId);
  });
  ring.addEventListener('pointermove', e => {
    if (!drag) return;
    const dx = e.clientX - drag.x;
    if (Math.abs(dx) > 4) drag.moved = true;
    if (drag.moved) draw(drag.f - dx / gap());
  });
  ring.addEventListener('pointerup', e => {
    if (!drag) return;
    const r = ring.getBoundingClientRect();
    // A tap on the ring turns it one stop towards the tap.
    const side = Math.sign(Math.round((e.clientX - r.left - r.width / 2) / (gap() / 2)));
    const to = drag.moved ? Math.round(f) : Math.round(f) + side;
    drag = null;
    rack(Math.max(0, Math.min(last, to)));
  });
  ring.addEventListener('pointercancel', () => { drag = null; rack(Math.round(f)); });
  input.addEventListener('input', () => rack(+input.value));
  buttons.forEach((b, i) => b.addEventListener('click', () => rack(i)));
  planes.forEach((p, i) => p.addEventListener('click', () => rack(i)));

  draw(0);
  if (!calm.matches && 'IntersectionObserver' in window) {
    // One pull from far to near the first time the stage is seen.
    const seen = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      seen.disconnect();
      if (f === 0 && !drag) { draw(last); rack(0, 1700); }
    }, { threshold: .5 });
    seen.observe(root.querySelector('.stage'));
  }
}
