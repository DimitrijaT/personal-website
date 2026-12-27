// Everything on the page is drawn in dots: the portrait, the air and the grain.
{
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Calls draw(seconds) about 30 times a second, only while the element is on screen.
  function loop(el, draw) {
    let on = false, last = 0;
    const tick = now => {
      if (!on) return;
      requestAnimationFrame(tick);
      if (now - last < 30) return;
      last = now;
      draw(now / 1000);
    };
    new IntersectionObserver(([e]) => {
      if (calm) { if (e.isIntersecting) draw(9); return; }
      const was = on;
      on = e.isIntersecting;
      if (on && !was) requestAnimationFrame(tick);
    }).observe(el);
    new ResizeObserver(() => draw(calm ? 9 : performance.now() / 1000)).observe(el);
  }

  function fit(canvas, max = 2) {
    const d = Math.min(max, devicePixelRatio || 1);
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (canvas.width !== Math.round(w * d) || canvas.height !== Math.round(h * d)) {
      canvas.width = Math.round(w * d);
      canvas.height = Math.round(h * d);
    }
    return { d, w, h };
  }

  // Portrait: a halftone screen in one fragment shader. Near the pointer the screen gets finer.
  function portrait() {
    const hero = document.querySelector('.hero');
    const img = hero.querySelector('.pic img');
    const canvas = hero.querySelector('canvas');
    const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false });
    if (!gl) return;
    const shader = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      return s;
    };
    const prog = gl.createProgram();
    gl.attachShader(prog, shader(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
    gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, `
      precision highp float;
      uniform vec2 size, mouse; uniform vec4 box; uniform float dpr, time, start, cell, lens;
      uniform sampler2D tex;
      const mat2 R = mat2(.9063, .4226, -.4226, .9063);
      float ink(vec2 c) {
        vec2 u = (c - box.xy) / box.zw;
        if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) return 0.;
        float l = dot(texture2D(tex, u).rgb, vec3(.35, .5, .15));
        float side = smoothstep(.1, .42, u.x) * smoothstep(1., .84, u.x) * smoothstep(1., .9, u.y);
        return (1. - smoothstep(.05, .74, l)) * side;
      }
      float screen(vec2 px, float s, float wave) {
        // Dots may outgrow their cell, so the four nearest ones all get a say.
        vec2 g = px * R / s, home = floor(g - .5) + .5;
        float a = 0.;
        for (int i = 0; i < 4; i++) {
          vec2 c = home + vec2(mod(float(i), 2.), floor(float(i) / 2.));
          float k = ink(R * c * s);
          if (k > .012) a = max(a, smoothstep(.7, -.7, (length((g - c) * s) - s * .74 * sqrt(k) * wave) * dpr));
        }
        return a;
      }
      void main() {
        vec2 px = vec2(gl_FragCoord.x, size.y * dpr - gl_FragCoord.y) / dpr;
        float w = 1. + .07 * sin(px.x * .012 + px.y * .007 - time * 1.3);
        float in_ = clamp(start * 1.7 - distance(px, box.xy + box.zw * .5) / box.z, 0., 1.);
        float near = lens * (1. - smoothstep(90., 150., distance(px, mouse)));
        float a = mix(screen(px, cell, w * in_), screen(px, cell * .42, in_), near);
        gl_FragColor = vec4(vec3(.078, .063, .055) * a, a);
      }`));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.bindAttribLocation(prog, 0, 'p');
    gl.vertexAttribPointer(gl.getAttribLocation(prog, 'p'), 2, gl.FLOAT, false, 0, 0);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); } catch { return; }
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const u = n => gl.getUniformLocation(prog, n);
    const U = Object.fromEntries(['size', 'mouse', 'box', 'dpr', 'time', 'start', 'cell', 'lens'].map(n => [n, u(n)]));

    let mx = 0, my = 0, tx = 0, ty = 0, want = 0, lens = 0, t0 = 0;
    hero.addEventListener('pointermove', e => {
      if (e.pointerType === 'touch') return;
      const r = hero.getBoundingClientRect();
      tx = e.clientX - r.left; ty = e.clientY - r.top;
      if (lens < .02) { mx = tx; my = ty; }
      want = 1;
    });
    hero.addEventListener('pointerleave', () => { want = 0; });
    canvas.addEventListener('webglcontextlost', () => hero.classList.remove('live'));

    loop(hero, t => {
      const { d, w, h } = fit(canvas);
      const a = canvas.getBoundingClientRect(), b = img.getBoundingClientRect();
      t0 = t0 || t;
      mx += (tx - mx) * .25; my += (ty - my) * .25; lens += (want - lens) * .12;
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform2f(U.size, w, h);
      gl.uniform2f(U.mouse, mx, my);
      gl.uniform4f(U.box, b.left - a.left, b.top - a.top, b.width, b.height);
      gl.uniform1f(U.dpr, d);
      gl.uniform1f(U.time, t);
      gl.uniform1f(U.start, calm ? 9 : t - t0 + .25);
      gl.uniform1f(U.cell, w < 700 ? 4.5 : Math.max(5.5, b.width / 215));
      gl.uniform1f(U.lens, lens);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    });
    hero.classList.add('live');
  }
  const pic = document.querySelector('.pic img');
  pic.decode().then(portrait, () => {});

  const dot = (c, x, y, r) => { c.moveTo(x + r, y); c.arc(x, y, r, 0, 6.2832); };
  const noise = (x, y, t) => (Math.sin(x * 1.7 + t) + Math.sin(y * 2.3 - t * .7 + x) + Math.sin((x + y) * 1.1 + t * .5)) / 6 + .5;

  // Smog lying in a valley below a ridge, under a low sun.
  const air = document.getElementById('air');
  if (air) loop(air, t => {
    const { d, w, h } = fit(air), c = air.getContext('2d'), s = Math.max(8, w / 74);
    c.setTransform(d, 0, 0, d, 0, 0);
    c.fillStyle = '#14100e'; c.fillRect(0, 0, w, h);
    const ridge = x => .4 + .1 * Math.sin(x * 4.2 + .6) + .045 * Math.sin(x * 11) + .015 * Math.sin(x * 27);
    const sun = [], smog = [];
    for (let j = 0, y = s / 2; y < h; j++, y += s * .87) for (let x = j % 2 ? s : s / 2; x < w; x += s) {
      const u = x / w, v = y / h;
      const hot = Math.hypot((u - .7) * w, (v - .27) * h) < Math.min(w, h) * .17;
      const n = noise(u * 5, v * 7, t * .5);
      let k = v < ridge(u) ? .13 + .16 * v : 0;
      const deep = Math.max(0, (v - .5 + (n - .5) * .38) * 1.75);
      k = Math.max(k, Math.min(1, deep));
      if (hot && v < ridge(u)) sun.push(x, y, s * .47);
      else if (k > .03) smog.push(x, y, s * .54 * Math.sqrt(k));
    }
    for (const [list, color] of [[smog, '#fff'], [sun, '#ffd21e']]) {
      c.fillStyle = color; c.beginPath();
      for (let i = 0; i < list.length; i += 3) dot(c, list[i], list[i + 1], list[i + 2]);
      c.fill();
    }
  });

  // Ears of wheat in the wind; every grain is a dot pulled long.
  const grain = document.getElementById('grain');
  if (grain) loop(grain, t => {
    const { d, w, h } = fit(grain), c = grain.getContext('2d');
    c.setTransform(d, 0, 0, d, 0, 0);
    c.fillStyle = '#ffd21e'; c.fillRect(0, 0, w, h);
    const n = Math.max(5, Math.round(w / 74));
    for (let layer = 0; layer < 2; layer++) {
      c.fillStyle = c.strokeStyle = layer ? '#14100e' : '#f0a800';
      for (let i = -1; i <= n; i++) {
        const x0 = (i + (layer ? .5 : 0)) / n * w * 1.02;
        const top = h * (layer ? .2 + .13 * Math.sin(i * 2.1) : .1 + .08 * Math.sin(i * 1.3));
        const bend = (.13 + .06 * Math.sin(t * .9 - i * .5) + .02 * Math.sin(t * 2.3 + i)) * h;
        const at = q => [x0 + bend * q * q * q, h + (top - h) * q];
        c.lineWidth = 2.4;
        c.beginPath(); c.moveTo(x0, h);
        for (let q = .1; q <= 1; q += .1) c.lineTo(...at(q));
        c.stroke();
        const size = h * .034;
        c.lineWidth = 1.2;
        for (let g = 0; g < 11; g++) {
          const q = .62 + g * .037, [x, y] = at(q), [x2, y2] = at(q + .02);
          const a = Math.atan2(y2 - y, x2 - x), r = size * (g > 8 ? .75 : 1);
          for (const side of g === 10 ? [0] : [-1, 1]) {
            const b = a + side * .5, gx = x + Math.cos(b) * r * .9, gy = y + Math.sin(b) * r * .9;
            c.beginPath(); c.ellipse(gx, gy, r, r * .46, b, 0, 6.2832); c.fill();
            c.beginPath(); c.moveTo(gx, gy); c.lineTo(gx + Math.cos(a + side * .22) * r * 4.2, gy + Math.sin(a + side * .22) * r * 4.2); c.stroke();
          }
        }
      }
    }
  });
}
