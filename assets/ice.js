/* Sitenin oyundaki görünümü: buz levha ve düğme biçimleri (IcePanel.swift, IceButtonStyle.swift), denizin ışık bantları
   (SeaMotion.swift), içerik belirirken sudan çıkış ve nasıl oynanır sayfa geçişi (HowToPlayView.swift). */
(() => {
  "use strict";
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const root = document.documentElement;
  root.classList.add("js");

  // ------------------------------------------------------------ buz biçimleri
  const U64 = (v) => BigInt.asUintN(64, v);
  function rng(seed) {
    let s = U64(BigInt(seed) + 0x9e3779b97f4a7c15n);
    return () => {
      s = U64(s * 6364136223846793005n + 1442695040888963407n);
      return (Number((s >> 11n) & 0x1fffffffffffffn) / 2 ** 53) * 2 - 1;
    };
  }
  const n1 = (v) => Math.round(v * 10) / 10;
  function smooth(pts) {
    const mid = pts.map((p, i) => { const q = pts[(i + 1) % pts.length]; return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; });
    const m = mid[mid.length - 1];
    return `M${n1(m[0])} ${n1(m[1])}` + pts.map((p, i) => `Q${n1(p[0])} ${n1(p[1])} ${n1(mid[i][0])} ${n1(mid[i][1])}`).join("") + "Z";
  }
  const unitOutlines = {};
  /** IceOutline: düzensiz süper elips; (x, y, w, h) kutusuna. */
  function outline(seed, x, y, w, h) {
    unitOutlines[seed] ??= (() => {
      const next = rng(seed), pw = (v) => Math.sign(v) * Math.abs(v) ** 0.62;
      return Array.from({ length: 22 }, (_, i) => {
        const a = (2 * Math.PI * (i + 0.5)) / 22;
        const px = pw(Math.cos(a)) * (1 + 0.035 * next());
        return [px, pw(Math.sin(a)) * (1 + 0.09 * next())];
      });
    })();
    return smooth(unitOutlines[seed].map(([px, py]) => [x + w / 2 + (w / 2) * px, y + h / 2 + (h / 2) * py]));
  }
  /** IcePanelOutline: pt cinsinden sabit köşe ve oynama; levha uzasa da aynı görünür. */
  function panelOutline(w, h) {
    const next = rng(20), j = () => next() * 2.5, r = Math.min(34, w / 2, h / 2), pts = [];
    const put = (x, y) => { const jx = j(); pts.push([x + jx, y + j()]); };
    const edge = (x0, y0, x1, y1) => {
      const n = Math.max(1, Math.floor(Math.hypot(x1 - x0, y1 - y0) / 46));
      for (let i = 0; i < n; i += 1) { const t = (i + 0.5) / n; put(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); }
    };
    const corner = (x, y, from) => {
      for (const s of [10, 45, 80]) { const a = ((from + s) * Math.PI) / 180; put(x + r * Math.cos(a), y + r * Math.sin(a)); }
    };
    edge(r, 0, w - r, 0); corner(w - r, r, -90); edge(w, r, w, h - r); corner(w - r, h - r, 0);
    edge(w - r, h, r, h); corner(r, h - r, 90); edge(0, h - r, 0, r); corner(r, r, 180);
    return smooth(pts);
  }
  const path = (d, attrs) => `<path d="${d}" ${attrs}/>`;
  const crack = (x, y, w, h) =>
    path([[0.85, 0.08], [0.83, 0.26], [0.865, 0.4], [0.84, 0.56]].map(([a, b], i) => `${i ? "L" : "M"}${n1(x + w * a)} ${n1(y + h * b)}`).join(""),
      'fill="none" stroke="#5fa9cc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"');
  const svg = (w, h, body, cls) => `<svg class="${cls}" aria-hidden="true" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>`;

  function drawButton(el, w, h) {
    const compact = el.classList.contains("compact"), large = el.classList.contains("large"), melted = el.matches(".melted, .tinted");
    const th = large ? 9 : 6, gap = large ? 8 : compact ? 5 : 0, main = outline(20, 0, 0, w, h);
    const ring = (g, o, lw) => path(outline(20, -g, -g + th * 0.6, w + 2 * g, h + 2 * g), `fill="none" stroke="#fff" stroke-opacity="${o}" stroke-width="${lw}"`);
    const base = (gap ? ring(gap * 1.875, 0.11, 1.2) + ring(gap, 0.2, 1.5) : "")
      + path(outline(20, -3, th + 4, w + 6, h), 'fill="#062640" fill-opacity=".3"')
      + `<g transform="translate(0 ${th})">${path(main, 'fill="#7fc1dc" stroke="#63adc9" stroke-width=".8"')}</g>`;
    const blob = (seed, fw, fh, ox, oy, attrs) => path(outline(seed, w * (0.5 - fw / 2 + ox), h * (0.5 - fh / 2 + oy), w * fw, h * fh), attrs);
    const top = path(main, `class="ice-fill" fill="${melted ? "#bde5f4" : "#eef8fc"}"`)
      + blob(7, 0.86, 0.66, -0.02, -0.07, `fill="#fff" fill-opacity="${melted ? 0.4 : 0.75}"`)
      + blob(31, 0.15, 0.24, 0.33, 0.2, 'fill="#bde5f4"') + blob(53, 0.09, 0.16, -0.37, 0.17, 'fill="#bde5f4"')
      + (el.classList.contains("melted") ? "" : crack(0, 0, w, h)) + path(main, 'fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.2"');
    el.querySelectorAll(":scope > svg.ice-base, :scope > .face > svg.ice-top").forEach((x) => x.remove());
    el.insertAdjacentHTML("afterbegin", svg(w, h, base, "ice-base"));
    el.querySelector(".face").insertAdjacentHTML("afterbegin", svg(w, h, top, "ice-top"));
  }

  function drawPanel(el, w, h) {
    const main = panelOutline(w, h), id = "pf" + (el.dataset.ice ??= String(Math.random()).slice(2, 8));
    const body = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#eef8fc"/></linearGradient></defs>`
      + `<g transform="translate(-3 16) scale(${(w + 6) / w} 1)">${path(main, 'fill="#062640" fill-opacity=".3"')}</g>`
      + `<g transform="translate(0 10)">${path(main, 'fill="#7fc1dc" stroke="#63adc9" stroke-width=".8"')}</g>`
      + path(main, `fill="url(#${id})"`)
      + path(outline(31, w - 76, h - 20, 46, 12), 'fill="#bde5f4"') + path(outline(53, 34, h - 17, 26, 8), 'fill="#bde5f4"')
      + crack(w - 200, 0, 200, 56) + path(main, 'fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.2"');
    el.querySelector(":scope > svg.ice-top")?.remove();
    el.insertAdjacentHTML("afterbegin", svg(w, h, body, "ice-top"));
  }

  const draw = (el) => {
    const isPanel = el.classList.contains("ice-panel"), box = isPanel ? el : el.querySelector(".face");
    const w = box.offsetWidth, h = box.offsetHeight;
    if (!w || !h || el.dataset.size === `${w}x${h}`) return;
    el.dataset.size = `${w}x${h}`;
    el.classList.add("iced");
    (isPanel ? drawPanel : drawButton)(el, w, h);
  };
  const sizes = new ResizeObserver((list) => list.forEach((e) => draw(e.target)));
  for (const el of document.querySelectorAll(".ice-panel, .ice-btn")) { draw(el); sizes.observe(el); }

  // ------------------------------------------------------------ denizin ışık bantları
  const cv = document.querySelector(".waves");
  if (cv) {
    const c = cv.getContext("2d"), CELL = 8, sm = (v) => { const t = Math.min(Math.max((v - 0.5) / 0.5, 0), 1); return t * t * (3 - 2 * t); };
    let data = null, lastDraw = -1e9;
    const paint = (now) => {
      const r = cv.getBoundingClientRect();
      if (r.bottom <= 0 || r.top >= innerHeight) return;
      const w = Math.ceil(r.width / CELL), h = Math.ceil(r.height / CELL);
      if (!data || cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; data = c.createImageData(w, h); }
      const top = r.top - cv.parentElement.getBoundingClientRect().top, t = calm ? 0 : now / 1000, px = data.data;
      for (let j = 0, o = 0; j < h; j += 1) {
        const y = -(top + (j + 0.5) * CELL);
        for (let i = 0; i < w; i += 1, o += 4) {
          const x = (i + 0.5) * CELL;
          const w1 = Math.sin(y * 0.04 + Math.sin(x * 0.011 + t * 0.55) * 1.9 + t * 0.85);
          const w2 = Math.sin(y * 0.067 - x * 0.018 - t * 1.25), w3 = Math.sin(x * 0.031 + y * 0.022 + t * 0.7);
          const d = sm(w1 * 0.55 + w2 * 0.3 + w3 * 0.15) * 0.075 - sm(-(w1 * 0.6 + w2 * 0.4)) * 0.05;
          px[o] = px[o + 1] = px[o + 2] = d > 0 ? 255 : 0;
          px[o + 3] = Math.abs(d) * 255;
        }
      }
      c.putImageData(data, 0, 0);
    };
    if (calm) { paint(0); addEventListener("resize", () => paint(0)); addEventListener("scroll", () => paint(0), { passive: true }); }
    else {
      const loop = (now) => { if (now - lastDraw > 30) { lastDraw = now; paint(now); } requestAnimationFrame(loop); };
      requestAnimationFrame(loop);
    }
  }

  // ------------------------------------------------------------ sudan çıkış
  if (!calm) {
    const io = new IntersectionObserver((list) => {
      for (const e of list) if (e.isIntersecting) { e.target.classList.add("up"); io.unobserve(e.target); }
    }, { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".rise").forEach((el) => io.observe(el));
  }

  // ------------------------------------------------------------ nasıl oynanır: kaydırmalı sayfalar
  const pager = document.querySelector(".pager");
  if (pager) {
    const pages = [...pager.children], dots = [...document.querySelectorAll(".dots button")], next = document.querySelector(".next"), prev = document.querySelector(".prev");
    let page = 0;
    const show = (i) => {
      page = i;
      dots.forEach((d, n) => (n === i ? d.setAttribute("aria-current", "true") : d.removeAttribute("aria-current")));
      prev.disabled = i === 0;
      next.classList.toggle("last", i === pages.length - 1);
    };
    const go = (i, smooth = true) => pager.scrollTo({ left: i * pager.clientWidth, behavior: smooth && !calm ? "smooth" : "instant" });
    const clampPage = (i) => Math.min(Math.max(i, 0), pages.length - 1);
    pager.addEventListener("scroll", () => {
      const i = clampPage(Math.round(pager.scrollLeft / pager.clientWidth));
      if (i !== page) show(i);
    }, { passive: true });
    dots.forEach((d, i) => d.addEventListener("click", () => go(i)));
    prev.addEventListener("click", () => go(clampPage(page - 1)));
    next.addEventListener("click", (e) => { if (page < pages.length - 1) { e.preventDefault(); go(page + 1); } });
    addEventListener("keydown", (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (step && !e.metaKey && !e.altKey && !e.ctrlKey) { e.preventDefault(); go(clampPage(page + step)); }
    });
    let width = pager.clientWidth;
    addEventListener("resize", () => { if (pager.clientWidth !== width) { width = pager.clientWidth; go(page, false); } });
    show(0);
  }
})();
