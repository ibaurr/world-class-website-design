# Shader background

A full-bleed animated gradient drawn by a fragment shader in a canvas. Plain WebGL, no library, with a CSS gradient fallback.

- **Demo:** [demos/shader-background.html](demos/shader-background.html)
- **Dependencies:** none (WebGL 1)
- **Verified:** Chromium, by `scripts/test_recipes.py` (draws and animates, pauses off screen, static frame with reduced motion, falls back without WebGL). Not tested in Safari or Firefox, or on real GPUs: the test browser uses software rendering.

## When to use

- A hero where atmosphere is the point and there is no photograph or video to carry it.
- Expressive and experimental projects, as the signature moment or its backdrop.

## When not to use

- Behind long text: moving, shifting colour reduces legibility.
- Low-power or low-bandwidth audiences, and pages with several other heavy effects.
- When a static CSS gradient would do the job; try that first.

## Code

Markup:

<!-- recipe:html -->
```html
<section class="hero-shader">
  <canvas class="shader-bg" aria-hidden="true"></canvas>
  <div class="hero-content"><h1>Motion you can feel</h1></div>
</section>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
.hero-shader {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  /* This gradient is the fallback: it shows when WebGL is unavailable or fails. */
  background: radial-gradient(120% 90% at 70% 20%, #ff4d00 0%, #1a1a2e 55%, #0d0f1a 100%);
}
.shader-bg {
  position: absolute; inset: 0;
  width: 100%; height: 100%;
  display: block;
}
.shader-bg[hidden] { display: none; }
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
const canvas = document.querySelector('.shader-bg');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });

const VERT = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }';
const FRAG = `
precision mediump float;
uniform vec2 r;
uniform float t;
void main() {
  vec2 uv = gl_FragCoord.xy / r;
  vec2 q = uv * vec2(r.x / r.y, 1.0) * 2.2;
  float v = 0.0;
  for (int i = 0; i < 4; i++) {
    float f = float(i) + 1.0;
    q += 0.35 / f * vec2(sin(q.y * f + t * 0.25), cos(q.x * f - t * 0.20));
    v += 0.5 / f * sin(q.x + q.y + t * 0.10 * f);
  }
  vec3 dark = vec3(0.05, 0.06, 0.10);
  vec3 glow = vec3(1.0, 0.30, 0.0);
  gl_FragColor = vec4(mix(dark, glow, smoothstep(-0.6, 1.0, v) * 0.55), 1.0);
}`;

function fallback(reason) {
  canvas.hidden = true;                 // the CSS gradient behind it takes over
  canvas.dataset.state = 'fallback';
  console.info('Shader background disabled:', reason);
}

function compile(type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
  return shader;
}

if (!gl) {
  fallback('WebGL unavailable');
} else {
  try {
    const program = gl.createProgram();
    gl.attachShader(program, compile(gl.VERTEX_SHADER, VERT));
    gl.attachShader(program, compile(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);

    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); // one big triangle
    const loc = gl.getAttribLocation(program, 'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

    const uRes = gl.getUniformLocation(program, 'r');
    const uTime = gl.getUniformLocation(program, 't');
    const MAX_DPR = 1.5;   // rendering at full retina density costs a lot for little visible gain
    let onScreen = true, frames = 0, raf = 0;

    function resize() {
      const dpr = Math.min(devicePixelRatio || 1, MAX_DPR);
      const w = Math.max(1, Math.round(canvas.clientWidth * dpr));
      const h = Math.max(1, Math.round(canvas.clientHeight * dpr));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      gl.viewport(0, 0, w, h);
      gl.uniform2f(uRes, w, h);
    }

    function draw(seconds) {
      gl.uniform1f(uTime, seconds);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      canvas.dataset.frames = ++frames;
    }

    function loop(now) {
      raf = 0;
      draw(now / 1000);
      schedule();
    }

    // Animate only while it is visible, the tab is in front, and motion is allowed.
    function schedule() {
      const shouldRun = onScreen && !document.hidden && !calm.matches;
      canvas.dataset.state = calm.matches ? 'static' : shouldRun ? 'running' : 'paused';
      if (shouldRun && !raf) raf = requestAnimationFrame(loop);
      if (!shouldRun && raf) { cancelAnimationFrame(raf); raf = 0; }
      if (calm.matches) { resize(); draw(3); } // one still frame instead of motion
    }

    new ResizeObserver(() => { resize(); if (calm.matches || !raf) draw(performance.now() / 1000); }).observe(canvas);
    new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; schedule(); }).observe(canvas);
    document.addEventListener('visibilitychange', schedule);
    calm.addEventListener('change', schedule);
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); cancelAnimationFrame(raf); fallback('context lost'); });

    resize();
    schedule();
  } catch (error) {
    fallback(error.message);
  }
}
```
<!-- /recipe:js -->

## Reduced motion

With reduced motion on, the loop never starts. The shader draws one still frame (at a fixed time) and stops. If the setting changes while the page is open, the state updates.

## Mobile and touch

Works unchanged. The canvas renders at no more than 1.5x pixel density, which is the main saving on high-density phones. Test on real devices: a shader that runs well on a laptop can still drain a phone.

## Performance

- Rendering stops when the canvas is off screen (`IntersectionObserver`) or the tab is in the background (`visibilitychange`).
- The device pixel ratio is capped by `MAX_DPR`; lower it for heavier shaders.
- `powerPreference: 'low-power'` and a single triangle keep the setup minimal.
- Keep the shader loop count small. Cost scales with pixel count times loop iterations.

## Pitfalls

- **Always keep a fallback.** If WebGL is unavailable, shader compilation fails, or the context is lost, the canvas is hidden and the CSS gradient behind it shows. The test removes WebGL to prove it.
- **The canvas is decorative:** it has `aria-hidden="true"` and carries no content. Put text and controls in normal elements above it.
- **Contrast:** check text contrast against the brightest area the shader reaches, not the average.
- **`data-state` and `data-frames`** exist so tests and debugging can see what the loop is doing; remove them if you do not need them.
- **Edge visibility:** an element that only touches the viewport edge still counts as visible to the observer, so the loop stops once the canvas is fully past the edge, not at the exact boundary.
