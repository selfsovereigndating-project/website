// Theme switching (swaps every screenshot), screenshot carousel, callouts, lightbox, book mode.
(() => {
  const root = document.documentElement;
  const shots = () => document.querySelectorAll("img[data-shot]");
  function setTheme(t) {
    root.dataset.theme = t;
    localStorage.setItem("love-theme", t);
    shots().forEach(img => { img.src = `img/${t}/${img.dataset.shot}.jpg`; });
    document.querySelectorAll(".themes button").forEach(b => b.setAttribute("aria-pressed", b.dataset.t === t));
  }
  document.querySelectorAll(".themes button").forEach(b => b.addEventListener("click", () => setTheme(b.dataset.t)));
  setTheme(root.dataset.theme || "light");

  // callouts <-> notes
  document.querySelectorAll("[data-n]").forEach(el => {
    const n = el.dataset.n;
    const both = () => document.querySelectorAll(`[data-n="${n}"]`);
    el.addEventListener("mouseenter", () => both().forEach(x => x.classList.add("hot")));
    el.addEventListener("mouseleave", () => both().forEach(x => x.classList.remove("hot")));
  });

  // "Take a closer look" carousel: chapter tabs, paddles, dots
  const tabs = [...document.querySelectorAll(".ctabs button")];
  const tracks = [...document.querySelectorAll(".track")];
  const pp = document.querySelector(".paddles .pp"), pn = document.querySelector(".paddles .pn");
  const dots = document.querySelector(".closer .dots");
  const active = () => tracks.find(t => !t.hidden);
  function sync() {
    const t = active(); if (!t) return;
    const max = t.scrollWidth - t.clientWidth;
    pp.disabled = t.scrollLeft < 8; pn.disabled = t.scrollLeft > max - 8;
    const slides = [...t.children], left = t.getBoundingClientRect().left;
    let cur = 0;
    slides.forEach((s, k) => { if (s.getBoundingClientRect().left - left < t.clientWidth * 0.4) cur = k; });
    if (t.scrollLeft > max - 8) cur = slides.length - 1;
    [...dots.children].forEach((d, k) => d.classList.toggle("on", k === cur));
  }
  function pick(g) {
    if (!tabs.length) return false;
    const tab = tabs.find(b => b.dataset.g === g) || tabs[0];
    tabs.forEach(b => b.setAttribute("aria-selected", b === tab));
    tracks.forEach(t => { t.hidden = t.dataset.g !== tab.dataset.g; });
    const t = active(); t.scrollLeft = 0;
    dots.innerHTML = [...t.children].map(() => "<i></i>").join("");
    sync(); return true;
  }
  if (tabs.length) {
    tabs.forEach(b => b.addEventListener("click", () => pick(b.dataset.g)));
    tracks.forEach(t => t.addEventListener("scroll", () => requestAnimationFrame(sync), { passive: true }));
    const step = d => { const t = active(); t.scrollBy({ left: d * t.clientWidth * 0.8 }); };
    pp.onclick = () => step(-1); pn.onclick = () => step(1);
    addEventListener("resize", sync);
    pick(tabs[0].dataset.g);
  }
  // links like index.html#screens-lgbtq open the carousel on that chapter
  function fromHash() {
    const m = location.hash.match(/^#screens-([\w-]+)$/);
    if (!m || !pick(m[1])) return false;
    const go = () => document.getElementById("screens").scrollIntoView({ behavior: "instant" });
    go(); addEventListener("load", go, { once: true }); setTimeout(go, 600);
    return true;
  }
  fromHash();
  addEventListener("hashchange", fromHash);

  // lightbox
  const lb = document.querySelector(".lb");
  const lbImg = lb.querySelector("img"), lbP = lb.querySelector("p");
  let list = [], at = 0;
  function show(i) {
    at = (i + list.length) % list.length;
    const f = list[at], img = f.querySelector("img"), cap = f.querySelector("figcaption");
    lbImg.src = img.src; lbImg.alt = img.alt;
    lbP.innerHTML = cap ? cap.innerHTML.replace("</b>", "</b> · ") : img.alt;
    lb.classList.add("on");
  }
  document.querySelectorAll("figure[data-id], .strip figure, .duo figure").forEach(f => f.addEventListener("click", () => {
    const scope = f.closest(".track, .grid, .strip, .duo, .split") || document;
    list = [...scope.querySelectorAll("figure")].filter(x => !x.hidden);
    show(list.indexOf(f));
  }));
  const close = () => lb.classList.remove("on");
  lb.querySelector(".x").onclick = close;
  lb.querySelector(".prev").onclick = e => { e.stopPropagation(); show(at - 1); };
  lb.querySelector(".next").onclick = e => { e.stopPropagation(); show(at + 1); };
  lb.addEventListener("click", e => { if (e.target === lb) close(); });
  addEventListener("keydown", e => {
    if (lb.classList.contains("on")) {
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(at - 1);
      if (e.key === "ArrowRight") show(at + 1);
    } else if (document.body.classList.contains("spread")) {
      if (e.key === "ArrowLeft") turn(-2);
      if (e.key === "ArrowRight") turn(2);
    }
  });

  // manual: book (two-page spread) mode
  const pages = [...document.querySelectorAll(".page")];
  if (!pages.length) return;
  let spread = 0; // index of left page; cover shows alone
  function render() {
    pages.forEach(p => p.classList.remove("show", "left"));
    if (spread === 0) pages[0].classList.add("show");
    else {
      pages[spread]?.classList.add("show", "left");
      pages[spread + 1]?.classList.add("show");
    }
    document.getElementById("pg-n").textContent = spread === 0 ? "Cover" : `Pages ${spread + 1}–${Math.min(spread + 2, pages.length)} of ${pages.length}`;
  }
  function turn(d) {
    spread = spread === 0 ? (d > 0 ? 1 : 0) : Math.max(0, Math.min(pages.length - 1, spread + d));
    if (spread !== 0 && spread % 2 === 0) spread -= 1;
    render();
  }
  function mode(book) {
    document.body.classList.toggle("spread", book);
    document.getElementById("mode-book").setAttribute("aria-pressed", book);
    document.getElementById("mode-scroll").setAttribute("aria-pressed", !book);
    if (book) render();
  }
  document.getElementById("mode-book").onclick = () => mode(true);
  document.getElementById("mode-scroll").onclick = () => mode(false);
  document.getElementById("pg-prev").onclick = () => turn(-2);
  document.getElementById("pg-next").onclick = () => turn(2);
  // links into pages work in book mode too
  document.querySelectorAll('a[href^="#p"], a[href^="#ch"]').forEach(a => a.addEventListener("click", e => {
    if (!document.body.classList.contains("spread")) return;
    const t = document.querySelector(a.getAttribute("href"));
    const p = t?.closest(".page"); if (!p) return;
    e.preventDefault();
    const i = pages.indexOf(p); spread = i === 0 ? 0 : (i % 2 === 1 ? i : i - 1); render();
  }));
  if (location.hash === "#book") mode(true);
})();
