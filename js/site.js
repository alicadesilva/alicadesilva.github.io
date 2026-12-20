// Alica De Silva: menu on phones, poem switcher, photo viewer, copy-link button.
// Everything still works without this file: all poems show, photos open as files.
document.documentElement.classList.add("js");

// ---------- Menu on small screens ----------
(function () {
  const button = document.querySelector(".menu-button");
  const nav = document.getElementById("site-nav");
  if (!button || !nav) return;
  const label = button.querySelector(".visually-hidden");
  function set(open) {
    nav.classList.toggle("open", open);
    button.setAttribute("aria-expanded", String(open));
    if (label) label.textContent = open ? "Close menu" : "Open menu";
  }
  button.addEventListener("click", () => set(button.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", (e) => { if (e.target.closest("a")) set(false); });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && button.getAttribute("aria-expanded") === "true") { set(false); button.focus(); }
  });
})();

// ---------- Poem switcher (tabs) ----------
(function () {
  const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
  if (!tabs.length) return;
  const panels = tabs.map((t) => document.getElementById(t.getAttribute("aria-controls")));

  function pauseVideos() {
    document.querySelectorAll(".poem iframe").forEach((f) => {
      try { f.contentWindow.postMessage(JSON.stringify({ event: "command", func: "pauseVideo", args: [] }), "*"); } catch (e) {}
    });
  }
  function select(i, focus) {
    pauseVideos();
    tabs.forEach((t, n) => {
      const on = n === i;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      panels[n].hidden = !on;
    });
    if (focus) tabs[i].focus();
  }
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => select(i, false));
    t.addEventListener("keydown", (e) => {
      let n = null;
      if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
      if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
      if (e.key === "Home") n = 0;
      if (e.key === "End") n = tabs.length - 1;
      if (n !== null) { e.preventDefault(); select(n, true); }
    });
  });
  select(0, false);
})();

// ---------- Photo viewer ----------
(function () {
  const links = Array.from(document.querySelectorAll(".photos a"));
  const viewer = document.getElementById("viewer");
  if (!links.length || !viewer || typeof viewer.showModal !== "function") return;
  const img = viewer.querySelector("img");
  const count = viewer.querySelector(".viewer-count");
  let index = 0;
  let opener = null;

  function show(i) {
    index = (i + links.length) % links.length;
    const thumb = links[index].querySelector("img");
    img.src = links[index].href;
    img.alt = thumb.alt;
    count.textContent = `${index + 1} of ${links.length}`;
  }
  links.forEach((a, i) => a.addEventListener("click", (e) => {
    e.preventDefault();
    opener = a;
    show(i);
    viewer.showModal();
  }));
  viewer.querySelector(".viewer-prev").addEventListener("click", () => show(index - 1));
  viewer.querySelector(".viewer-next").addEventListener("click", () => show(index + 1));
  viewer.querySelector(".viewer-close").addEventListener("click", () => viewer.close());
  viewer.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") show(index - 1);
    if (e.key === "ArrowRight") show(index + 1);
  });
  // A click on the dark area around the photo closes the viewer
  viewer.addEventListener("click", (e) => { if (e.target === viewer || e.target.tagName === "FIGURE") viewer.close(); });
  viewer.addEventListener("close", () => { img.removeAttribute("src"); if (opener) opener.focus(); });
})();

// ---------- Copy link (blog posts) ----------
(function () {
  const button = document.querySelector(".copy-link");
  if (!button) return;
  const text = button.querySelector("span");
  // Keep the button the same width whichever words it shows, so a click never resizes it
  let widest = 0;
  ["Link copied", "Copy failed", "Copy link"].forEach((t) => { text.textContent = t; widest = Math.max(widest, text.getBoundingClientRect().width); });
  text.style.minWidth = Math.ceil(widest) + "px";
  text.setAttribute("aria-live", "polite");
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      text.textContent = "Link copied";
    } catch (e) {
      text.textContent = "Copy failed";
    }
    setTimeout(() => { text.textContent = "Copy link"; }, 2500);
  });
})();

// ---------- Share links (blog posts) ----------
document.querySelectorAll(".share-link").forEach((a) => {
  const url = encodeURIComponent(location.href);
  const title = encodeURIComponent(document.querySelector("h1") ? document.querySelector("h1").textContent : document.title);
  const base = a.getAttribute("href");
  if (a.dataset.share === "facebook") a.href = `${base}?u=${url}`;
  if (a.dataset.share === "x") a.href = `${base}?url=${url}&text=${title}`;
  if (a.dataset.share === "linkedin") a.href = `${base}?url=${url}`;
});
