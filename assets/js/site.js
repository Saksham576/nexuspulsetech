const $ = (id) => document.getElementById(id);
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Hero: the cream writes once and stays. Reduced motion keeps the finished frame (CSS background).
if ($("squeeze")) {
  if (still) $("squeeze").remove();
  else $("squeeze").play().catch(() => $("squeeze").remove());
}

// Silent loops run only while they are on screen
const loops = document.querySelectorAll(".col > video, video[data-auto]");
if (!still) {
  const io = new IntersectionObserver((es) => es.forEach(({ target: v, isIntersecting }) => (isIntersecting ? v.play().catch(() => {}) : v.pause())), { threshold: 0.2 });
  loops.forEach((v) => io.observe(v));
}

// Films with sound
const film = $("film");
if (film) {
  const v = film.querySelector("video");
  document.querySelectorAll("[data-film]").forEach((b) => b.addEventListener("click", () => {
    const wide = b.dataset.film === "vasool";
    film.classList.toggle("wide", wide);
    v.src = `assets/video/${b.dataset.film}.mp4`;
    film.showModal();
    v.play().catch(() => {});
  }));
  film.querySelector("button").addEventListener("click", () => film.close());
  film.addEventListener("click", (e) => e.target === film && film.close());
  film.addEventListener("close", () => v.pause());
}

// Snapshot to ad
$("wipe-x")?.addEventListener("input", (e) => $("wipe").style.setProperty("--x", e.target.value + "%"));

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
