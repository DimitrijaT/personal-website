// The letter reader: 28×28 pixels → 8 maps → 16 maps → 64 neurons → 31 letters.
// Trained by src/net/train.py. Runs here, in plain JavaScript; nothing drawn leaves the page.
{
  const base = new URL('.', document.currentScript.src);
  const lab = document.querySelector('.lab');
  const pad = lab.querySelector('.pad canvas'), maps = lab.querySelector('#maps'), wires = lab.querySelector('#wires');
  const letters = [...lab.querySelectorAll('.abc button')];
  const big = lab.querySelector('.read b'), sure = lab.querySelector('.read span');
  const hint = lab.querySelector('.pad p'), say = lab.querySelector('[aria-live]');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const RED = '#ff4a2b', INK = '#14100e', SUN = '#ffd21e';
  let net, abc, shapes, strokes = [], state = null, timer = 0, auto = true, visible = false;

  async function load() {
    const [meta, bytes] = await Promise.all([
      fetch(new URL('net.json', base)).then(r => r.json()),
      fetch(new URL('net.bin', base)).then(r => r.arrayBuffer()),
    ]);
    net = {};
    let at = 0;
    for (const [name, shape, scale] of meta.tensors) {
      const n = shape.reduce((a, b) => a * b);
      net[name] = Float32Array.from(new Int8Array(bytes, at, n), v => v * scale);
      at += n;
    }
    abc = [...meta.abc];
    shapes = meta.strokes;
  }

  // Same picture the network was trained on: strokes fitted to 20 px, drawn by distance.
  function raster(list) {
    const x = new Float32Array(784), pts = list.flat();
    if (pts.length < 2) return x;
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const k = 20 / Math.max(x1 - x0, y1 - y0, .05);
    const map = ([a, b]) => [(a - (x0 + x1) / 2) * k + 14, (b - (y0 + y1) / 2) * k + 14];
    for (const s of list) {
      const p = s.map(map);
      for (let i = 0; i < Math.max(1, p.length - 1); i++) {
        const [ax, ay] = p[i], [bx, by] = p[i + 1] || p[i], dx = bx - ax, dy = by - ay, l = Math.max(dx * dx + dy * dy, 1e-6);
        const lo = (a, b) => Math.max(0, Math.floor(Math.min(a, b) - 2)), hi = (a, b) => Math.min(27, Math.ceil(Math.max(a, b) + 2));
        for (let v = lo(ay, by); v <= hi(ay, by); v++) for (let u = lo(ax, bx); u <= hi(ax, bx); u++) {
          const px = u + .5, py = v + .5, t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l));
          const ink = 1.72 - Math.hypot(ax + t * dx - px, ay + t * dy - py);
          if (ink > x[v * 28 + u]) x[v * 28 + u] = Math.min(1, ink);
        }
      }
    }
    return x;
  }

  function conv(x, n, ci, w, b, size, co) {
    const m = (n - size >> 1) + 1, out = new Float32Array(m * m * co);
    for (let y = 0; y < m; y++) for (let z = 0; z < m; z++) for (let o = 0; o < co; o++) {
      let s = b[o];
      for (let i = 0; i < size; i++) for (let j = 0; j < size; j++) for (let c = 0; c < ci; c++)
        s += x[((y * 2 + i) * n + z * 2 + j) * ci + c] * w[((i * size + j) * ci + c) * co + o];
      out[(y * m + z) * co + o] = Math.max(0, s);
    }
    return out;
  }
  const dense = (x, w, b) => b.map((v, o) => { for (let i = 0; i < x.length; i++) v += x[i] * w[i * b.length + o]; return v; });

  function read(list) {
    const x = raster(list);
    const a = conv(x, 28, 1, net.c1w, net.c1b, 5, 8);
    const b = conv(a, 12, 8, net.c2w, net.c2b, 3, 16);
    const c = dense(b, net.d1w, net.d1b).map(v => Math.max(0, v));
    const z = dense(c, net.d2w, net.d2b), top = Math.max(...z), e = z.map(v => Math.exp(v - top)), sum = e.reduce((p, q) => p + q);
    const p = e.map(v => v / sum);
    return { x, a, b, c, p, best: p.indexOf(Math.max(...p)) };
  }

  function size(canvas) {
    const d = Math.min(2, devicePixelRatio || 1), w = canvas.clientWidth, h = canvas.clientHeight;
    canvas.width = w * d; canvas.height = h * d;
    const c = canvas.getContext('2d');
    c.scale(d, d);
    return { c, w, h };
  }

  function drawPad() {
    const { c, w } = size(pad), g = w / 14;
    c.fillStyle = '#e4dcd8';
    for (let y = g / 2; y < w; y += g) for (let x = g / 2; x < w; x += g) { c.beginPath(); c.arc(x, y, 1.6, 0, 7); c.fill(); }
    c.strokeStyle = c.fillStyle = INK; c.lineWidth = w * .062; c.lineCap = c.lineJoin = 'round';
    for (const s of strokes) {
      c.beginPath(); c.moveTo(s[0][0] * w, s[0][1] * w);
      for (const p of s) c.lineTo(p[0] * w, p[1] * w);
      c.stroke();
    }
  }

  // One layer as grids of dots; the stronger the neuron fires, the bigger its dot.
  function grid(c, x, y, w, n, value, max, color) {
    if (w < 4) return;
    const s = w / n;
    for (let v = 0; v < n; v++) for (let u = 0; u < n; u++) {
      const k = Math.min(1, value(v * n + u) / max);
      c.fillStyle = k > .04 ? color : '#443b37';
      c.beginPath(); c.arc(x + (u + .5) * s, y + (v + .5) * s, k > .04 ? s * .5 * Math.sqrt(k) + .3 : Math.min(.9, s * .12), 0, 7); c.fill();
    }
  }

  function drawMaps() {
    const { c, w, h } = size(maps), names = maps.dataset.names.split('|'), s = state;
    const label = 30, H = h - label, wide = w / h > 1.45;
    c.font = '500 14px Flex, sans-serif'; c.textBaseline = 'bottom';
    const text = (t, x, y) => { c.fillStyle = '#c9c0bb'; c.fillText(t, x, y); };
    const maxOf = a => Math.max(.001, ...a);
    const ma = maxOf(s.a), mb = maxOf(s.b);
    // On a wide canvas the three layers sit side by side; on a narrow one the maps stack.
    const gap = 14, A = wide ? Math.min(H, w * .36) : Math.min(w * .46, H);
    const left = wide ? 0 : 0, y0 = wide ? (H - A) / 2 : 0;
    const bx = A + (wide ? w * .05 : 18), rest = w - bx;
    if (wide) {
      const col = (rest - w * .05) / 2;
      const m1 = Math.min((A - 3 * gap) / 4, (col - gap) / 2), m2 = Math.min((A - 3 * gap) / 4, (col - 3 * gap) / 4);
      const w1 = m1 * 2 + gap, w2 = m2 * 4 + gap * 3, free = Math.max(0, (rest - w1 - w2) / 2);
      const x1 = bx + free * .6, x2 = w - w2;
      grid(c, left, y0, A, 28, i => s.x[i], 1, '#fff');
      for (let o = 0; o < 8; o++) grid(c, x1 + (o % 2) * (m1 + gap), y0 + (o >> 1) * (m1 + gap), m1, 12, i => s.a[i * 8 + o], ma * .8, RED);
      const g2 = (A - 4 * m2) / 3;
      for (let o = 0; o < 16; o++) grid(c, x2 + (o % 4) * (m2 + gap), y0 + (o >> 2) * (m2 + g2), m2, 5, i => s.b[i * 16 + o], mb * .8, SUN);
      text(names[0], left, y0 + A + label); text(names[1], x1, y0 + A + label); text(names[2], x2, y0 + A + label);
    } else {
      const half = (h - 2 * label - 10) / 2, a = Math.min(half, w * .42), m1 = Math.min((w - a - 24 - 3 * 8) / 4, (half - 8) / 2);
      grid(c, 0, 0, a, 28, i => s.x[i], 1, '#fff');
      const x1 = w - 4 * m1 - 24;
      for (let o = 0; o < 8; o++) grid(c, x1 + (o % 4) * (m1 + 8), (o >> 2) * (m1 + 8), m1, 12, i => s.a[i * 8 + o], ma * .8, RED);
      text(names[0], 0, a + 24); text(names[1], x1, a + 24);
      const m2 = Math.min((w - 7 * 10) / 8, (h - a - label * 2 - 20) / 2), y2 = a + label + 12, sx = (w - 8 * m2) / 7;
      for (let o = 0; o < 16; o++) grid(c, (o % 8) * (m2 + sx), y2 + (o >> 3) * (m2 + 10), m2, 5, i => s.b[i * 16 + o], mb * .8, SUN);
      text(names[2], 0, y2 + 2 * m2 + 10 + 24);
    }
  }

  function drawWires() {
    const { c, w } = size(wires), s = state, max = Math.max(.001, ...s.c), y = 26, step = w / 64;
    const X = i => (i + .5) * step, box = wires.getBoundingClientRect();
    const order = [...s.p.keys()].sort((a, b) => s.p[b] - s.p[a]);
    if (s.p[order[0]] > 0 && max > .01) order.slice(0, 3).reverse().forEach((k, r) => {
      const best = r === 2, el = letters[k].getBoundingClientRect(), tx = el.left - box.left + el.width / 2, ty = el.top - box.top + (best ? 4 : 14);
      const push = [...s.c].map((v, i) => [v * net.d2w[i * 31 + k], i]).filter(q => q[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, best ? 18 : 6);
      const m = push.length ? push[0][0] : 1;
      for (const [v, i] of push) {
        c.strokeStyle = best ? SUN : '#fff';
        c.globalAlpha = best ? .3 + .7 * v / m : .16;
        c.lineWidth = best ? .8 + 2.6 * v / m : 1;
        c.beginPath(); c.moveTo(X(i), y); c.bezierCurveTo(X(i), y + (ty - y) * .55, tx, y + (ty - y) * .45, tx, ty); c.stroke();
      }
    });
    c.globalAlpha = 1;
    for (let i = 0; i < 64; i++) {
      const k = Math.min(1, s.c[i] / max);
      c.fillStyle = k > .03 ? '#fff' : '#5d524d';
      c.beginPath(); c.arc(X(i), y, k > .03 ? Math.max(1.5, Math.min(step * .5, 10) * Math.sqrt(k)) : 1.3, 0, 7); c.fill();
    }
  }

  function show() {
    drawPad();
    if (!net) return;
    state = read(strokes);
    const some = strokes.flat().length > 1;
    if (!some) state.p.fill(0);
    letters.forEach((b, i) => b.classList.toggle('on', some && i === state.best));
    big.textContent = some ? abc[state.best] : '?';
    sure.textContent = some ? Math.round(state.p[state.best] * 100) + '%' : '\u00a0';
    drawMaps(); drawWires();
  }

  // Writes a letter with the pen, reading it all the way.
  function write(letter, done) {
    clearTimeout(timer);
    const src = shapes[letter], all = src.flat(), x1 = Math.max(...all.map(p => p[0])), y0 = Math.min(...all.map(p => p[1])), y1 = Math.max(...all.map(p => p[1]));
    const k = Math.min(.6 / (y1 - y0), .7 / x1), ox = (1 - x1 * k) / 2, oy = (.9 - (y1 - y0) * k) / 2 - y0 * k;
    // Even steps along each stroke, so the pen moves at one speed.
    const path = src.map(s => {
      const out = [s[0]];
      for (let i = 1; i < s.length; i++) {
        const [a, b] = [s[i - 1], s[i]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / .09));
        for (let j = 1; j <= n; j++) out.push([a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n]);
      }
      return out.map(p => [p[0] * k + ox, p[1] * k + oy]);
    });
    strokes = [];
    if (calm) { strokes = path; show(); return; }
    let i = 0, j = 0;
    const step = () => {
      if (!visible) { timer = setTimeout(step, 400); return; }
      if (!j) strokes.push([]);
      strokes[i].push(path[i][j++]);
      if (j === path[i].length) { i++; j = 0; }
      show();
      if (i < path.length) timer = setTimeout(step, j ? 34 : 130);
      else if (done) timer = setTimeout(done, 2300);
    };
    step();
  }

  const order = ['Ж', 'Ѓ', 'Љ', 'Ќ', 'Ѕ', 'Њ', 'Џ', 'Д'];
  let turn = 0;
  const next = () => write(order[turn++ % order.length], () => auto && next());

  let drawing = false;
  const at = e => { const r = pad.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
  pad.addEventListener('pointerdown', e => {
    if (!net) return;
    clearTimeout(timer);
    if (auto || pad.dataset.own !== '1') strokes = [];
    auto = false; pad.dataset.own = '1'; hint.hidden = true; drawing = true;
    pad.setPointerCapture(e.pointerId);
    strokes.push([at(e)]);
    show();
  });
  let queued = false;
  pad.addEventListener('pointermove', e => {
    if (!drawing) return;
    const s = strokes[strokes.length - 1], p = at(e), q = s[s.length - 1];
    if (Math.hypot(p[0] - q[0], p[1] - q[1]) < .012) return;
    s.push(p);
    if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; show(); }); }
  });
  const up = () => {
    if (!drawing) return;
    drawing = false;
    say.textContent = `${abc[state.best]}, ${Math.round(state.p[state.best] * 100)}%`;
  };
  pad.addEventListener('pointerup', up);
  pad.addEventListener('pointercancel', up);
  lab.querySelector('.clear').addEventListener('click', () => {
    clearTimeout(timer);
    auto = false; pad.dataset.own = '1'; strokes = []; hint.hidden = false; show();
  });
  letters.forEach(b => b.addEventListener('click', () => {
    if (!net) return;
    auto = false; pad.dataset.own = ''; hint.hidden = true; write(b.textContent);
  }));

  new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(lab);
  const near = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return;
    near.disconnect();
    load().then(() => { show(); next(); new ResizeObserver(show).observe(lab); }, () => { hint.textContent = lab.dataset.fail; });
  }, { rootMargin: '600px' });
  near.observe(lab);
  drawPad();
}
