const root = document.currentScript.src.replace(/assets\/js\/.*/, "");
const $ = (id) => document.getElementById(id);
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const clamp = (x) => Math.max(0, Math.min(1, x));

// Menu on small screens: closes on a choice, on Escape and when the page gets wide
const menu = document.querySelector(".menu");
if (menu) {
  const shut = () => (menu.open = false);
  menu.addEventListener("click", (e) => e.target.closest("a") && shut());
  addEventListener("keydown", (e) => { if (e.key === "Escape" && menu.open) { shut(); menu.querySelector("summary").focus(); } });
  matchMedia("(min-width: 1181px)").addEventListener("change", shut);
}
const over = document.querySelector(".over");
if (over) new IntersectionObserver(([e]) => over.classList.toggle("solid", !e.isIntersecting), { rootMargin: "-90px 0px 0px" }).observe($("top"));

// The watch assembles with the scroll. Frames load coarse to fine, so it works before all have arrived.
const asm = $("asm");
if (asm) {
  const N = 100, cv = asm.querySelector("canvas"), cx = cv.getContext("2d"), frames = [];
  const [a, b] = asm.querySelectorAll(".say");
  const small = innerWidth < 760;
  let p = still ? 1 : 0, shown = -1;
  const progress = () => (still ? 1 : clamp(-asm.getBoundingClientRect().top / (asm.offsetHeight - innerHeight)));
  const nearest = (i) => { for (let d = 0; d < N; d++) { if (frames[i - d]) return i - d; if (frames[i + d]) return i + d; } return -1; };
  const draw = (force) => {
    const i = nearest(Math.round(clamp(p / 0.86) * (N - 1)));
    if (i < 0 || (i === shown && !force)) return;
    shown = i;
    const W = cv.width, H = cv.height, im = frames[i], tall = W / H < 1;
    const s = tall ? (W * 1.62) / im.width : Math.max(W / im.width, H / im.height);
    const w = im.width * s, h = im.height * s;
    cx.clearRect(0, 0, W, H);
    cx.drawImage(im, (W - w) / 2 + (tall ? 0 : W * 0.2), tall ? H * 0.07 : (H - h) / 2, w, h);
  };
  const fit = () => { const r = Math.min(devicePixelRatio, 1.5); cv.width = cv.clientWidth * r; cv.height = cv.clientHeight * r; draw(true); };
  const text = () => {
    const out = clamp((p - 0.16) / 0.16), inn = clamp((p - 0.74) / 0.14);
    a.style.opacity = 1 - out; a.style.visibility = out === 1 ? "hidden" : "visible";
    b.style.opacity = inn; b.style.visibility = inn ? "visible" : "hidden";
  };
  const load = async (i) => { const im = new Image(); im.src = `${root}assets/seq/${small ? "s" : "l"}/${String(i).padStart(3, "0")}.webp`; try { await im.decode(); frames[i] = im; draw(true); } catch {} };
  if (still) { asm.classList.add("still"); load(N - 1); }
  else {
    const order = [0]; for (const step of [16, 8, 4, 2, 1]) for (let i = 0; i < N; i += step) if (!order.includes(i)) order.push(i);
    (async () => { for (let k = 0; k < order.length; k += 6) await Promise.all(order.slice(k, k + 6).map(load)); })();
    // ease towards the scroll position so wheel steps don't show
    let run = false;
    const tick = () => { const t = progress(); p += (t - p) * 0.18; if (Math.abs(t - p) < 0.0005) { p = t; run = false; } draw(); text(); if (run) requestAnimationFrame(tick); };
    const wake = () => { if (!run) { run = true; requestAnimationFrame(tick); } };
    addEventListener("scroll", wake, { passive: true }); wake();
  }
  addEventListener("resize", fit); fit();
}

// Silent loops run only while they are on screen
const loops = document.querySelectorAll("video[data-auto]");
if (!still) {
  const io = new IntersectionObserver((es) => es.forEach(({ target: v, isIntersecting }) => (isIntersecting ? v.play().catch(() => {}) : v.pause())), { threshold: 0.2 });
  loops.forEach((v) => io.observe(v));
}

// Films with sound
const film = $("film");
if (film) {
  const v = film.querySelector("video");
  document.querySelectorAll("[data-film]").forEach((b) => b.addEventListener("click", () => {
    film.classList.toggle("wide", !b.dataset.film.startsWith("phataka"));
    v.src = `${root}assets/video/${b.dataset.film}.mp4`;
    film.showModal();
    v.play().catch(() => {});
  }));
  film.querySelector("button").addEventListener("click", () => film.close());
  film.addEventListener("click", (e) => e.target === film && film.close());
  film.addEventListener("close", () => v.pause());
}

// One ad, two openings
document.querySelectorAll("[data-open]").forEach((b) => b.addEventListener("click", () => {
  const reel = $("reel"), v = reel.querySelector("video");
  document.querySelectorAll("[data-open]").forEach((o) => o.setAttribute("aria-pressed", o === b));
  reel.dataset.film = b.dataset.open;
  v.poster = `${root}assets/img/${b.dataset.open}.jpg`;
  v.src = `${root}assets/video/${b.dataset.open}-loop.mp4`;
  if (!still) v.play().catch(() => {});
}));

// How it's made: wireframe, form, light, material
const layers = $("layers");
if (layers) {
  const r = layers.querySelector("input"), items = document.querySelectorAll(".stages li");
  const set = (v) => {
    const t = (v / 100) * 3;
    ["--a", "--b", "--c"].forEach((n, i) => layers.style.setProperty(n, clamp(t - i) * 100 + "%"));
    layers.style.setProperty("--edge", v >= 100 ? "-1%" : (t % 1) * 100 + "%");
    items.forEach((li, i) => li.classList.toggle("on", i === Math.min(3, Math.floor(t + 0.5))));
  };
  let auto = !still;
  r.addEventListener("input", () => { auto = false; set(+r.value); });
  r.addEventListener("pointerdown", () => (auto = false));
  set(still ? 50 : 0); r.value = still ? 50 : 0;
  if (!still) new IntersectionObserver((es, io) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    io.disconnect();
    const t0 = performance.now(), ease = (x) => x * x * (3 - 2 * x);
    const go = (t) => { if (!auto) return; const u = clamp((t - t0) / 7500) * 3, k = Math.min(2, Math.floor(u)); r.value = ((k + ease(clamp((u - k) * 1.35))) / 3) * 100; set(+r.value); if (u < 3) requestAnimationFrame(go); };
    requestAnimationFrame(go);
  }), { threshold: 0.45 }).observe(layers);
}

if (document.documentElement.classList.contains("in")) document.querySelectorAll("[data-inr]").forEach((r) => (r.value = r.dataset.inr));

// "Order" links preselect the matching option in the form
const pick = (need) => { const r = $("need-" + need); if (r) r.checked = true; };
document.querySelectorAll("[data-need]").forEach((a) => a.addEventListener("click", () => pick(a.dataset.need)));
pick(new URLSearchParams(location.search).get("need"));

// Form: opens the visitor's email with the details filled in. They press Send.
$("brief")?.addEventListener("submit", (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(e.target));
  const to = "team@nexuspulsetech.com";
  const subject = encodeURIComponent(`${d.need}: ${d.website}`);
  const body = encodeURIComponent(`What I need: ${d.need}\nName: ${d.name}\nProduct or website: ${d.website}\n\n${d.notes}`);
  const gmail = document.createElement("a");
  gmail.href = `https://mail.google.com/mail/?view=cm&fs=1&to=${to}&su=${subject}&body=${body}`;
  gmail.target = "_blank";
  gmail.rel = "noopener";
  gmail.textContent = "Open it in Gmail";
  e.target.querySelector(".formmsg").replaceChildren("Press Send in your email app to finish. If nothing opened: ", gmail, `, or write to ${to}.`);
  location.href = `mailto:${to}?subject=${subject}&body=${body}`;
});

document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
