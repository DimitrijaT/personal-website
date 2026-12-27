// The portrait, drawn live as a halftone print.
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
}
