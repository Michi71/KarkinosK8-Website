// The player of the demo song: the sound as a field of lines, the song as bars.
// Both are drawn from audio/ebb-and-orbit.bin (see make_demo.py). Without this
// script the page shows the browser's own player.
(() => {
  const box = document.querySelector(".demo"), audio = box.querySelector("audio"), button = box.querySelector("button");
  const field = box.querySelector(".field"), strip = box.querySelector(".strip canvas"), seek = box.querySelector("input");
  const now = box.querySelector(".now"), names = box.querySelector(".names"), clock = box.querySelector(".clock");
  const PARTS = JSON.parse(box.dataset.parts), LENGTH = +box.dataset.length;
  const BARS = 200, BANDS = 40, FPS = 12, ROWS = 26, STEP = 0.11;  // STEP: seconds between two lines
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  let bars = null, sound = null, frames = 0, started = false, visible = false, asked = 0, part = -1, second = -1, dragging = false;

  const length = () => audio.duration || LENGTH;
  const time = s => Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0");

  function fit(canvas) {
    const scale = Math.min(devicePixelRatio || 1, 2), w = canvas.clientWidth, h = canvas.clientHeight;
    if (canvas.width !== Math.round(w * scale) || canvas.height !== Math.round(h * scale)) {
      canvas.width = Math.round(w * scale); canvas.height = Math.round(h * scale);
    }
    const g = canvas.getContext("2d");
    g.setTransform(scale, 0, 0, scale, 0, 0);
    g.clearRect(0, 0, w, h);
    return [g, w, h];
  }

  function level(at, band) {  // of the sound at a time, between two frames
    const f = at * FPS, i = Math.floor(f), x = f - i;
    if (i < 0 || i + 1 >= frames) return 0;
    return (sound[i * BANDS + band] * (1 - x) + sound[(i + 1) * BANDS + band] * x) / 255;
  }

  // Lines one behind the other, the newest in front. Before the first start
  // they are 26 moments from the whole song.
  function drawField(t) {
    const [g, w, h] = fit(field);
    if (!sound) return;
    const live = started && !still.matches;
    const rise = h * 0.36, floor = h * 0.95, back = h * 0.24, drift = live ? (t / STEP) % 1 : 0, newest = Math.floor(t / STEP) * STEP;
    for (let row = ROWS - 1; row >= 0; row--) {
      const depth = Math.min(1, (row + drift) / (ROWS - 1));  // 0 in front, 1 at the back
      const at = live ? newest - row * STEP : length() * (0.04 + 0.9 * (1 - row / (ROWS - 1)));
      const y = floor - (floor - back) * Math.pow(depth, 0.8), half = w * (0.485 - 0.13 * depth), dx = 2 * half / (BANDS + 1);
      const height = rise * (1 - 0.45 * depth), points = [[w / 2 - half, y]];
      for (let b = 0; b < BANDS; b++) {
        const edge = Math.min(1, (b + 1) / 4, (BANDS - b) / 4);
        points.push([w / 2 - half + (b + 1) * dx, y - height * edge * level(at, b)]);
      }
      points.push([w / 2 + half, y]);
      g.beginPath();
      g.moveTo(...points[0]);
      for (let i = 1; i < points.length - 1; i++)
        g.quadraticCurveTo(...points[i], (points[i][0] + points[i + 1][0]) / 2, (points[i][1] + points[i + 1][1]) / 2);
      g.lineTo(...points[points.length - 1]);
      g.fillStyle = "#070b10";
      g.fill();
      const front = live ? row === 0 : false;
      g.globalAlpha = front ? 1 : (1 - depth) * 0.75 + 0.16;
      g.strokeStyle = front ? "#bff9fd" : "#00e5ff";
      g.lineWidth = front ? 2.2 : 1.7 - depth;
      g.stroke();
      g.globalAlpha = 1;
    }
  }

  function drawStrip(t) {
    const [g, w, h] = fit(strip);
    if (!bars) return;
    const n = Math.min(BARS, Math.floor(w / 4)), dx = w / n, played = t / length();
    for (let i = 0; i < n; i++) {
      let v = 0;
      for (let k = Math.floor(i * BARS / n); k < (i + 1) * BARS / n; k++) v = Math.max(v, bars[k] / 255);
      const tall = Math.max(2, v * (h - 12));
      g.fillStyle = (i + 0.5) / n <= played ? "#00e5ff" : "#41515e";
      g.fillRect(i * dx, h - 10 - tall, Math.max(1.5, dx - 2), tall);
    }
    g.fillStyle = "#7f909e";
    for (const [from] of PARTS) g.fillRect(from / length() * w, h - 5, 2, 5);  // where a part begins
    if (t > 0) { g.fillStyle = "#ff8a65"; g.fillRect(Math.min(w - 2, played * w - 1), 0, 2, h); }
  }

  function tell(t) {
    let i = PARTS.length - 1;
    while (i > 0 && PARTS[i][0] > t + 0.05) i--;
    if (i !== part) { part = i; now.textContent = PARTS[i][1]; names.textContent = PARTS[i][2]; }
    const s = Math.floor(t);
    if (s !== second) {
      second = s;
      clock.textContent = time(t) + " / " + time(length());
      if (!dragging) seek.value = t;
      seek.setAttribute("aria-valuetext", time(t) + ", " + PARTS[i][1]);
    }
  }

  function draw() { drawField(audio.currentTime); drawStrip(audio.currentTime); tell(audio.currentTime); }
  function loop() {
    asked = 0;
    draw();
    if (!audio.paused && visible) asked = requestAnimationFrame(loop);
  }
  const wake = () => { if (!asked) asked = requestAnimationFrame(loop); };

  const state = () => {
    button.classList.toggle("on", !audio.paused);
    button.setAttribute("aria-label", audio.paused ? button.dataset.play : button.dataset.pause);
    wake();
  };
  button.addEventListener("click", () => {
    if (!audio.paused) return audio.pause();
    started = true;
    audio.play().catch(e => { if (e.name !== "AbortError") giveUp(); });
  });
  const go = () => { started = true; audio.currentTime = +seek.value; second = -1; wake(); };
  seek.addEventListener("input", () => { dragging = true; go(); });
  seek.addEventListener("change", () => { dragging = false; });
  for (const what of ["play", "pause", "ended"]) audio.addEventListener(what, state);
  // while the picture stands still or is out of sight, the clock goes on
  for (const what of ["timeupdate", "seeked", "loadedmetadata"]) audio.addEventListener(what, () => visible ? wake() : tell(audio.currentTime));
  audio.addEventListener("error", giveUp);
  function giveUp() { box.classList.remove("ready"); audio.controls = true; }

  seek.max = LENGTH;
  audio.controls = false;
  box.classList.add("ready");
  tell(0);
  new ResizeObserver(wake).observe(box);
  still.addEventListener("change", wake);
  let asking = false;
  new IntersectionObserver(entries => {
    visible = entries[entries.length - 1].isIntersecting;
    if (!visible) return;
    wake();
    if (asking) return;
    asking = true;
    fetch(box.dataset.sound).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(data => {
      bars = new Uint8Array(data, 0, BARS);
      sound = new Uint8Array(data, BARS);
      frames = Math.floor(sound.length / BANDS);
      wake();
    }).catch(() => box.classList.add("plain"));  // it plays without the pictures
  }, { rootMargin: "300px" }).observe(box);
})();
