const $ = (id) => document.getElementById(id);
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Hero: an edit timeline. Each clip recolours the page and reshapes the frame and the headline.
// s = film length in seconds (clip width), w = headline width, v = loop files, img = posters
const CLIPS = [
  { n: "Halfsies, a 30 second concept film for an invented app", s: 30, bg: "#d4ff3a", fg: "#121019", w: 108, v: ["halfsies"], img: ["halfsies-12.5"] },
  { n: "Serum ad with two openings, a practice piece Minimalist did not commission", s: 21, bg: "#cfc8c0", fg: "#111114", w: 62, v: ["ad-serum-a", "ad-serum-b"], img: ["ad-serum-a", "ad-serum-b"] },
  { n: "Brevio, a 25 second concept demo for an invented AI tool", s: 25, bg: "#2e3bff", fg: "#ffffff", w: 108, v: ["brevio"], img: ["brevio-8.8"] },
  { n: "Mira, a 15 second concept ad for an invented sleep app", s: 15, bg: "#2a2347", fg: "#fff8f0", w: 84, v: ["mira"], img: ["mira-6.4"] },
  { n: "Tidewell, a 32 second concept film in 3D for an invented company", s: 32, bg: "#ece6da", fg: "#1c2230", w: 108, v: ["tidewell"], img: ["tidewell-12.5"] },
  { n: "Sunscreen ads, practice pieces Foxtale did not commission", s: 17, bg: "#f2803a", fg: "#111114", w: 62, v: ["ad-spf-a", "ad-spf-b"], img: ["ad-spf-a", "ad-spf-b"] },
  { n: "Ledgerline, a 20 second concept film for invented finance software", s: 20, bg: "#d3221d", fg: "#ffffff", w: 108, v: ["ledgerline"], img: ["ledgerline-8.5"] },
  { n: "Loopline, a 20 second concept film for an invented developer tool", s: 20, bg: "#151410", fg: "#ffb23f", w: 108, v: ["loopline"], img: ["loopline-8.6"] },
];
if ($("clips")) {
  const HOLD = 5000;
  const root = $("stagey"), frames = $("frames"), slots = [...frames.children];
  let now = -1, t = 0, last = 0, paused = still, visible = true;

  const btns = CLIPS.map((c, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.setAttribute("aria-label", c.n);
    b.style.setProperty("--s", c.s);
    b.style.backgroundImage = `url(assets/img/${c.img[0]}.jpg)`;
    b.append(document.createElement("i"));
    b.addEventListener("click", () => show(i));
    $("clips").append(b);
    return b;
  });

  // Build a clip's media the first time it is needed
  const load = (i) => {
    const c = CLIPS[i];
    c.el ??= c.v.map((name, k) => {
      const v = document.createElement("video");
      Object.assign(v, { muted: true, loop: true, playsInline: true, preload: "auto", poster: `assets/img/${c.img[k]}.jpg`, src: `assets/video/${name}-loop.mp4` });
      slots[k].append(v);
      return v;
    });
    return c.el;
  };
  const sync = () => CLIPS.forEach((c, i) => c.el?.forEach((v) => (i === now && !paused && visible ? v.play().catch(() => {}) : v.pause())));

  function show(i) {
    const c = CLIPS[i];
    now = i; t = 0;
    load(i);
    slots.forEach((s) => [...s.children].forEach((m) => m.classList.toggle("on", c.el.includes(m))));
    c.el.forEach((v) => (v.currentTime = 0));
    frames.className = "frames-live" + (c.v.length > 1 ? " pair" : c.v[0] === "mira" ? " tall" : "");
    root.style.setProperty("--bg", c.bg);
    root.style.setProperty("--fg", c.fg);
    root.style.setProperty("--w", c.w + "%");
    $("clipname").textContent = c.n;
    btns.forEach((b, k) => b.setAttribute("aria-current", k === i));
    btns[i].style.setProperty("--p", 0);
    sync();
    if (!paused) load((i + 1) % CLIPS.length);
  }
  const label = () => ($("pause").textContent = paused ? "Play" : "Pause");
  $("pause").addEventListener("click", () => { paused = !paused; label(); sync(); });
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync(); }).observe(root);

  const tick = (ts) => {
    const dt = Math.min(ts - last, 100);
    last = ts;
    if (!paused && visible && !$("reel").open) {
      t += dt;
      if (t >= HOLD) show((now + 1) % CLIPS.length);
      else btns[now].style.setProperty("--p", t / HOLD);
    }
    requestAnimationFrame(tick);
  };
  label();
  show(0);
  requestAnimationFrame(tick);

  // Reel with sound
  const reel = $("reel"), rv = reel.querySelector("video");
  $("openreel").addEventListener("click", () => { reel.showModal(); rv.play().catch(() => {}); });
  $("closereel").addEventListener("click", () => reel.close());
  reel.addEventListener("click", (e) => e.target === reel && reel.close());
  reel.addEventListener("close", () => rv.pause());
}

// Preview loops: on hover or focus with a mouse, when scrolled into view on touch
const play = (el, on) => {
  const v = el.querySelector("video");
  el.classList.toggle("playing", on);
  on ? v.play().catch(() => {}) : v.pause();
};
const previews = document.querySelectorAll("[data-hover]");
if (!still && matchMedia("(hover: none)").matches) {
  const io = new IntersectionObserver((es) => es.forEach((e) => play(e.target, e.isIntersecting)), { threshold: 0.6 });
  previews.forEach((el) => io.observe(el));
} else if (!still) {
  previews.forEach((el) => {
    for (const ev of ["mouseenter", "focus"]) el.addEventListener(ev, () => play(el, true));
    for (const ev of ["mouseleave", "blur"]) el.addEventListener(ev, () => play(el, false));
  });
}

// "Order" links preselect the matching option in the form
const pick = (need) => { const r = $("need-" + need); if (r) r.checked = true; };
document.querySelectorAll("[data-need]").forEach((a) => a.addEventListener("click", () => pick(a.dataset.need)));
pick(new URLSearchParams(location.search).get("need"));

// Form, sent on-page via FormSubmit
const ENDPOINT = "https://formsubmit.co/ajax/team@nexuspulsetech.com";
document.querySelectorAll("form[data-kind]").forEach((form) => {
  const msg = form.querySelector(".formmsg"), btn = form.querySelector("button[type=submit]");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data._honey) return; // bot
    data._subject = `${form.dataset.kind}: ${data.need}, ${data.website}`;
    data._template = "table";
    btn.disabled = true;
    msg.textContent = "Sending…";
    try {
      const r = await fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) });
      if (!r.ok) throw new Error(r.status);
      form.reset();
      msg.textContent = "Sent. We’ll reply within 24 hours.";
    } catch {
      const body = Object.entries(data).filter(([k]) => !k.startsWith("_")).map(([k, v]) => `${k}: ${v}`).join("\n");
      const a = document.createElement("a");
      a.href = `https://mail.google.com/mail/?view=cm&to=team@nexuspulsetech.com&su=${encodeURIComponent(data._subject)}&body=${encodeURIComponent(body)}`;
      a.target = "_blank";
      a.rel = "noopener";
      a.textContent = "Send it with Gmail";
      msg.replaceChildren("The form didn’t send. ", a, " or email team@nexuspulsetech.com.");
    }
    btn.disabled = false;
  });
});

document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
