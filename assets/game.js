/* Oyundaki "How to play" demolarının tarayıcı karşılığı. Kaynak: floelings/Floelings/Game/HowToPlayScene.swift ve
   oradaki düğümler (IceNode, PenguinNode, BearNode, HeartNode, FrostNode, TrampolineNode, SplashEffect, SeaMotion).
   Ölçü, renk ve süreler Swift'le aynıdır. Sahne 360×240, merkez orijinde, y yukarı (SpriteKit gibi). */
(() => {
  "use strict";
  const W = 360, H = 240, TAU = Math.PI * 2;
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const isTR = document.documentElement.lang === "tr";
  const T = isTR
    ? { perfect: "Tam isabet!", good: "İyi", slow: "Yavaş erime!", long: "Uzun zıplama!", level: "Seviye 2!" }
    : { perfect: "Perfect!", good: "Good", slow: "Slow melt!", long: "Long jump!", level: "Level 2!" };

  const P = {
    seaTop: "#428eb5", seaMid: "#2b6f9c", seaBottom: "#0c3256",
    iceFresh: "#eef8fc", iceMelting: "#bde5f4", iceSide: "#7fc1dc", iceSideDeep: "#63adc9", iceCrack: "#5fa9cc",
    iceWash: "#4c9cc4", iceShadow: "rgba(6,38,64,.3)", penguin: "#1b2433", penguinLight: "#2a3750",
    basket: "#d9a15c", basketRim: "#9c6630", basketInside: "#6b4220", bearFur: "#fbf3e0", bearShade: "#e6d6b8",
    bearOutline: "#b89f78", accent: "#ffb547", meltFull: "#7fd0f0", meltLow: "#ff7a59", heart: "#ff7a59",
    frost: "#9fe6ff", reach: "#b8f27a", reachDeep: "#6fae2e",
  };
  const FONT = '"Avenir Next", ui-rounded, "SF Pro Rounded", "Arial Rounded MT Bold", system-ui, sans-serif';

  const base = new URL("game/", document.currentScript.src).href;
  const img = {};
  for (const n of ["PenguinBody", "PenguinFlipper", "ChickBody", "SplashDrop", "WaveGlint"]) {
    img[n] = new Image();
    img[n].src = base + n + ".png";
  }

  // ------------------------------------------------------------ geometri
  const pt = (x, y) => ({ x, y });
  const add = (a, b) => pt(a.x + b.x, a.y + b.y);
  const sub = (a, b) => pt(a.x - b.x, a.y - b.y);
  const mul = (a, k) => pt(a.x * k, a.y * k);
  const len = (a) => Math.hypot(a.x, a.y);
  const unit = (a) => mul(a, 1 / Math.max(len(a), 0.001));
  const lerp = (a, b, t) => a + (b - a) * t;
  const lerpPt = (a, b, t) => pt(lerp(a.x, b.x, t), lerp(a.y, b.y, t));
  const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi);
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, t) => { const x = rgb(a), y = rgb(b); return `rgb(${x.map((v, i) => Math.round(lerp(v, y[i], t)))})`; };
  const ellipse = (rx, ry = rx, x = 0, y = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, 0, 0, TAU); return p; };

  // ------------------------------------------------------------ eylemler (SKAction karşılığı)
  const linear = (t) => t, easeOut = (t) => 1 - (1 - t) ** 2, easeIn = (t) => t * t;
  const easeInOut = (t) => (t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) ** 2);
  const A = {
    tween: (dur, begin, ease = linear) => ({ dur, begin, ease }),
    wait: (dur) => A.tween(dur, () => null),
    call: (fn) => A.tween(0, () => { fn(); return null; }),
    seq: (...list) => ({ seq: list }),
    group: (...list) => ({ group: list }),
    forever: (a) => ({ forever: a }),
    custom: (dur, fn) => A.tween(dur, () => fn),
    moveTo: (p, d, e) => A.tween(d, (n) => { const x = n.x, y = n.y; return (t) => { n.x = lerp(x, p.x, t); n.y = lerp(y, p.y, t); }; }, e),
    moveX: (to, d, e) => A.tween(d, (n) => { const x = n.x; return (t) => { n.x = lerp(x, to, t); }; }, e),
    moveBy: (dx, dy, d, e) => A.tween(d, (n) => { let last = 0; return (t) => { n.x += dx * (t - last); n.y += dy * (t - last); last = t; }; }, e),
    scale: (to, d, e) => A.scaleXY(to, to, d, e),
    scaleXY: (sx, sy, d, e) => A.tween(d, (n) => {
      const x = n.sx, y = n.sy;
      return (t) => { if (sx !== null) n.sx = lerp(x, sx, t); if (sy !== null) n.sy = lerp(y, sy, t); };
    }, e),
    rot: (to, d, e) => A.tween(d, (n) => { const r = n.rot; return (t) => { n.rot = lerp(r, to, t); }; }, e),
    rotBy: (by, d, e) => A.tween(d, (n) => { const r = n.rot; return (t) => { n.rot = r + by * t; }; }, e),
    fade: (to, d, e) => A.tween(d, (n) => { const a = n.alpha; return (t) => { n.alpha = lerp(a, to, t); }; }, e),
    remove: () => A.tween(0, (n) => { n.remove(); return null; }),
  };

  /** dt alır; bittiyse artan süreyi (>= 0), sürüyorsa -1 döndürür. */
  function stepper(a, node) {
    if (a.seq) {
      let i = 0, cur = null;
      return (dt) => {
        while (i < a.seq.length) {
          cur ??= stepper(a.seq[i], node);
          const left = cur(dt);
          if (left < 0) return -1;
          dt = left; i += 1; cur = null;
        }
        return dt;
      };
    }
    if (a.group) {
      const all = a.group.map((x) => ({ run: stepper(x, node), left: -1 }));
      return (dt) => {
        for (const s of all) s.left = s.left < 0 ? s.run(dt) : s.left + dt;
        return all.some((s) => s.left < 0) ? -1 : Math.min(...all.map((s) => s.left));
      };
    }
    if (a.forever) {
      let cur = stepper(a.forever, node);
      return (dt) => {
        for (let guard = 0; guard < 8; guard += 1) {
          const left = cur(dt);
          if (left < 0) return -1;
          dt = left; cur = stepper(a.forever, node);
        }
        return -1;
      };
    }
    let t = 0, fn;
    return (dt) => {
      if (fn === undefined) fn = a.begin(node);
      t += dt;
      if (fn) fn(a.ease(a.dur ? Math.min(t / a.dur, 1) : 1));
      return t >= a.dur ? t - a.dur : -1;
    };
  }

  // ------------------------------------------------------------ düğüm (SKNode karşılığı)
  class Node {
    constructor(x = 0, y = 0, z = 0, paint = null) {
      Object.assign(this, { x, y, z, sx: 1, sy: 1, rot: 0, alpha: 1, hidden: false, kids: [], parent: null, actions: [], paint });
    }
    add(child) { child.parent = this; this.kids.push(child); this.kids.sort((a, b) => a.z - b.z); return child; }
    remove() { const p = this.parent; if (p) { p.kids = p.kids.filter((k) => k !== this); this.parent = null; } }
    run(action, key) { if (key) this.stop(key); this.actions.push({ key, step: stepper(action, this) }); }
    stop(key) { this.actions = this.actions.filter((a) => a.key !== key); }
    stopAll() { this.actions = []; }
    scale(k) { this.sx = this.sy = k; }
    update(dt) {
      for (const a of this.actions.slice()) {
        if (!this.actions.includes(a)) continue;
        if (a.step(dt) >= 0) this.actions = this.actions.filter((b) => b !== a);
      }
      for (const k of this.kids.slice()) if (k.parent === this) k.update(dt);
    }
    draw(c) {
      if (this.hidden || this.alpha <= 0.002) return;
      c.save();
      c.translate(this.x, this.y);
      c.rotate(this.rot);
      c.scale(this.sx, this.sy);
      c.globalAlpha *= this.alpha;
      let i = 0;
      for (; i < this.kids.length && this.kids[i].z < 0; i += 1) this.kids[i].draw(c);
      if (this.paint) { c.save(); this.paint(c, this); c.restore(); }
      for (; i < this.kids.length; i += 1) this.kids[i].draw(c);
      c.restore();
    }
  }

  const shape = (path, { fill, stroke, lw = 1, x = 0, y = 0, z = 0 } = {}) => {
    const n = new Node(x, y, z, (c) => {
      if (n.fill) { c.fillStyle = n.fill; c.fill(n.path); }
      if (n.stroke) { c.strokeStyle = n.stroke; c.lineWidth = lw; c.lineCap = c.lineJoin = "round"; c.stroke(n.path); }
    });
    Object.assign(n, { path, fill, stroke });
    return n;
  };
  /** Dik çizim: sahne y yukarı olduğu için resim ve yazılarda eksen geri çevrilir. */
  const sprite = (name, w, h, { x = 0, y = 0, z = 0, ax = 0.5, ay = 0.5 } = {}) =>
    new Node(x, y, z, (c) => {
      if (!img[name].naturalWidth) return;
      c.scale(1, -1);
      c.drawImage(img[name], -ax * w, -(1 - ay) * h, w, h);
    });
  const text = (get, size, color, { x = 0, y = 0, z = 0, align = "center", base: bl = "alphabetic" } = {}) =>
    new Node(x, y, z, (c) => {
      c.scale(1, -1);
      c.font = `900 ${size}px ${FONT}`;
      c.textAlign = align; c.textBaseline = bl; c.fillStyle = color;
      c.fillText(get(), 0, 0);
    });

  // ------------------------------------------------------------ simgeler (SF Symbols yerine kendi çizimimiz, 24×24)
  const HEART = new Path2D("M12 21.2C5 16 1.5 12.2 1.5 7.9 1.5 4.6 4 2.2 7 2.2c2 0 3.9 1.1 5 3 1.1-1.9 3-3 5-3 3 0 5.500 2.400 5.500 5.700 0 4.300-3.500 8.100-10.500 13.300Z");
  const GLASS = new Path2D("M5.500 1.500h13a1.300 1.300 0 0 1 0 2.600h-.6c0 3.700-1.700 6-4 7.900 2.300 1.900 4 4.200 4 7.900h.6a1.300 1.300 0 0 1 0 2.600h-13a1.300 1.300 0 0 1 0-2.600h.6c0-3.700 1.700-6 4-7.900-2.300-1.900-4-4.200-4-7.900h-.6a1.300 1.300 0 0 1 0-2.600Z");
  const GLASS_HOLE = new Path2D("M8.600 4.300h6.800c-.1 1.500-.5 2.600-1.200 3.600H9.800c-.7-1-1.100-2.100-1.200-3.600Z");
  // İşaret eden el; parmak ucu (0,0)'da, sol üste bakar.
  const HAND = new Path2D("M-4 4.500a4 4 0 0 1 8 0V17.500h1.200a3.600 3.600 0 0 1 4.300-1.600 3.600 3.600 0 0 1 5.200 1 3.800 3.800 0 0 1 5.300 3.500V28c0 8-4.600 13-11.500 13-5.500 0-8.600-2-11.300-6.500l-6.800-11c-2.200-3.600 2.600-6.700 5.600-3.200Z");

  const icon24 = (c, path, w, h) => { c.scale(w / 24, -h / 24); c.translate(-12, -12); c.fill(path); };

  // ------------------------------------------------------------ buz
  const U64 = (v) => BigInt.asUintN(64, v);
  function rng(seed) {
    let s = U64(seed);
    return () => {
      s = U64(s * 6364136223846793005n + 1442695040888963407n);
      return Number((s >> 11n) & 0x1fffffffffffffn) / 2 ** 53;
    };
  }
  function blob(cx, cy, rx, ry, seed, jitter, n) {
    const next = rng(seed), pts = [];
    for (let i = 0; i < n; i += 1) {
      const a = (TAU * i) / n, k = 1 - jitter + 2 * jitter * next();
      pts.push(pt(cx + rx * k * Math.cos(a), cy + ry * k * Math.sin(a)));
    }
    const mid = pts.map((p, i) => lerpPt(p, pts[(i + 1) % n], 0.5));
    const path = new Path2D();
    path.moveTo(mid[n - 1].x, mid[n - 1].y);
    for (let i = 0; i < n; i += 1) path.quadraticCurveTo(pts[i].x, pts[i].y, mid[i].x, mid[i].y);
    path.closePath();
    return path;
  }

  class Ice extends Node {
    constructor(p, r, bear) {
      super(p.x, p.y, 1);
      const big = (v) => U64(BigInt(Math.round(v)));
      const seed = U64(big(p.x * 13) * 0x9e3779b97f4a7c15n) ^ U64(big(p.y * 31) * 0xbf58476d1ce4e5b9n) ^ big(r * 17) ^ 0x94d049bb133111ebn;
      const th = clamp(r * 0.14, 6, 10);
      const top = blob(0, 0, r, r * 0.94, seed, 0.085, 16);
      Object.assign(this, { baseRadius: r, mass: 1, isSunk: false });
      const v = (this.visual = this.add(new Node()));
      this.ripple = v.add(shape(ellipse(r * 1.19, r * 1.13), { stroke: "rgba(255,255,255,.11)", lw: 1.2, y: -th * 0.45, z: -3 }));
      v.add(shape(ellipse(r * 1.09, r * 1.03), { stroke: "rgba(255,255,255,.2)", lw: 1.5, y: -th * 0.45, z: -2.5 }));
      v.add(shape(blob(0, -th - 3, r * 1.03, r * 0.98, seed, 0.085, 16), { fill: P.iceShadow, z: -2 }));
      v.add(shape(top, { fill: P.iceSide, stroke: P.iceSideDeep, lw: 0.8, y: -th, z: -1 }));
      this.top = v.add(shape(top, { fill: P.iceFresh, stroke: "rgba(255,255,255,.9)", lw: 1.2 }));
      v.add(shape(blob(-r * 0.08, r * 0.08, r * 0.72, r * 0.64, seed + 7n, 0.06, 14), { fill: "rgba(255,255,255,.75)", z: 0.1 }));
      this.puddle1 = v.add(shape(blob(r * 0.3, -r * 0.22, r * 0.28, r * 0.18, seed + 31n, 0.14, 10), { fill: P.iceMelting, z: 0.2 }));
      this.puddle2 = v.add(shape(blob(-r * 0.3, r * 0.14, r * 0.22, r * 0.15, seed + 53n, 0.14, 10), { fill: P.iceMelting, z: 0.2 }));
      const crack = new Path2D();
      crack.moveTo(r * 0.12, r * 0.68); crack.lineTo(-r * 0.06, r * 0.28); crack.lineTo(r * 0.14, -r * 0.04); crack.lineTo(-r * 0.08, -r * 0.36);
      this.crack = v.add(shape(crack, { stroke: P.iceCrack, lw: 2, z: 0.3 }));
      this.wash = v.add(shape(blob(r * 0.36, -r * 0.26, r * 0.48, r * 0.38, seed + 99n, 0.12, 12), { fill: P.iceWash, z: 0.4 }));
      this.frost = v.add(shape(top, { fill: "rgba(159,230,255,.45)", stroke: P.frost, lw: 2.5, z: 0.5 }));
      for (const n of [this.puddle1, this.puddle2, this.crack, this.wash, this.frost]) n.alpha = 0;
      if (bear) this.add(bear);
    }
    melt(amount) {
      this.mass = Math.max(0, this.mass - amount);
      this.visual.scale(Math.sqrt(this.mass));
      const p = clamp((1 - this.mass) / 0.8, 0, 1);
      this.top.fill = mix(P.iceFresh, P.iceMelting, p * 0.55);
      this.puddle1.alpha = clamp((p - 0.12) / 0.42, 0, 1);
      this.puddle2.alpha = clamp((p - 0.36) / 0.4, 0, 0.92);
      this.crack.alpha = clamp((p - 0.28) / 0.35, 0, 1);
      this.wash.alpha = clamp(((p - 0.65) / 0.35) * 0.68, 0, 0.68);
    }
    sink() {
      this.isSunk = true;
      this.visual.run(A.group(A.fade(0, 0.5), A.scale(0.2, 0.5)));
      this.run(A.seq(A.wait(0.6), A.remove()));
    }
  }

  // ------------------------------------------------------------ karakterler
  const headOffsets = (n) => [
    [], [[0, 0]], [[-4.5, 0], [4.5, 0]], [[-5.5, -2], [5.5, -2], [0, 2.5]],
    [[-5, -2.5], [5, -2.5], [-5, 2.5], [5, 2.5]], [[-6, -2.5], [6, -2.5], [-6, 2.5], [6, 2.5], [0, 0]],
  ][clamp(n, 0, 5)];

  class Basket extends Node {
    constructor() {
      super(0, -11, 2);
      this.count = 0;
      this.heads = [];
      this.add(shape(ellipse(13.5, 9.5), { fill: P.basket, stroke: P.basketRim, lw: 1.6 }));
      for (const y of [-5.5, 5.5]) {
        const band = new Path2D();
        band.roundRect(-10.5, y - 0.6, 21, 1.2, 0.6);
        this.add(shape(band, { fill: "rgba(156,102,48,.55)" }));
      }
      this.add(shape(ellipse(10, 6), { fill: P.basketInside }));
      this.layer = this.add(new Node(0, 0, 1));
    }
    set(n, animated) {
      n = Math.max(n, 0);
      const grew = n > this.count, offsets = headOffsets(n), motion = animated && !calm;
      this.count = n;
      while (this.heads.length > offsets.length) this.heads.pop().remove();
      offsets.forEach(([x, y], i) => {
        const old = this.heads[i];
        if (old) {
          if (motion) old.run(A.moveTo(pt(x, y), 0.12), "slide"); else Object.assign(old, { x, y });
          return;
        }
        const head = this.layer.add(sprite("ChickBody", 12, 12, { x, y }));
        this.heads.push(head);
        if (motion) { head.scale(0); head.run(A.seq(A.wait(0.2), A.scale(1.25, 0.08), A.scale(1, 0.1))); }
      });
      const k = 1 + (0.15 * Math.min(n, 15)) / 15;
      if (motion && grew) this.run(A.seq(A.wait(0.2), A.scale(k * 1.12, 0.08), A.scale(k, 0.1)), "grow"); else this.scale(k);
    }
  }

  class Penguin extends Node {
    constructor(p) {
      super(p.x, p.y, 3);
      this.shadow = this.add(shape(ellipse(12, 9), { fill: P.iceShadow, y: -3, z: -1 }));
      this.ring = this.add(shape(ellipse(18), { stroke: "rgba(255,255,255,.42)", lw: 1.8, z: -0.5 }));
      this.ring.hidden = true;
      this.left = this.add(sprite("PenguinFlipper", 15, 22, { x: -10, ax: 0.62, ay: 0.62 }));
      this.right = this.add(sprite("PenguinFlipper", 15, 22, { x: 10, ax: 0.62, ay: 0.62 }));
      this.right.sx = -1;
      this.add(sprite("PenguinBody", 34, 34, { z: 1 }));
      this.basket = this.add(new Basket());
      this.mode = "idle";
      this.pose();
    }
    get back() { return pt(Math.sin(this.rot), -Math.cos(this.rot)); }
    get basketPoint() { return add(pt(this.x, this.y), mul(this.back, 11)); }
    face(p) { this.rot = Math.atan2(p.y - this.y, p.x - this.x) - Math.PI / 2; }
    aim() { this.mode = "aim"; this.pose(); }
    jumping(on, dur = 0.45) {
      this.mode = on ? "jump" : "idle";
      this.shadow.stopAll();
      const h = dur / 2;
      if (on) {
        this.shadow.run(A.seq(
          A.group(A.moveTo(pt(0, -12), h, easeOut), A.scale(0.72, h, easeOut), A.fade(0.55, h, easeOut)),
          A.group(A.moveTo(pt(0, -3), h, easeIn), A.scale(1, h, easeIn), A.fade(1, h, easeIn))));
      } else { Object.assign(this.shadow, { y: -3, alpha: 1 }); this.shadow.scale(1); }
      this.pose();
    }
    swimming(on) {
      this.mode = on ? "swim" : "idle";
      this.alpha = on ? 0.78 : 1;
      this.shadow.hidden = on;
      this.ring.hidden = !on;
      this.ring.stopAll();
      if (on && !calm) {
        this.ring.scale(0.92);
        this.ring.run(A.forever(A.seq(
          A.group(A.scale(1.18, 0.65), A.fade(0.25, 0.65)), A.group(A.scale(0.92, 0.01), A.fade(0.85, 0.01)))));
      }
      this.pose();
    }
    pose() {
      this.left.stopAll(); this.right.stopAll();
      const both = (to, d) => { this.left.run(A.rot(-to, d)); this.right.run(A.rot(to, d)); };
      if (this.mode === "swim") {
        const stroke = (s) => A.forever(A.seq(A.rot(0.95 * s, 0.24), A.rot(0.25 * s, 0.24)));
        this.left.run(stroke(-1)); this.right.run(stroke(1));
      } else if (this.mode === "jump") both(0.78, 0.08);
      else if (this.mode === "aim") both(-0.18, 0.08);
      else both(0.12, 0.12);
    }
  }

  class Chick extends Node {
    constructor(p, waiting) {
      super(p.x, p.y, 2);
      this.add(shape(ellipse(7, 5), { fill: P.iceShadow, y: -2, z: -1 }));
      this.body = this.add(sprite("ChickBody", 20, 20));
      if (waiting && !calm) {
        this.body.run(A.forever(A.seq(
          A.group(A.scaleXY(null, 1.08, 0.38), A.rot(0.06, 0.38)), A.group(A.scaleXY(null, 0.94, 0.38), A.rot(-0.06, 0.38)))));
      }
    }
    settle() { this.body.stopAll(); this.body.scale(1); this.body.rot = 0; this.z = 4; this.parent?.kids.sort((a, b) => a.z - b.z); }
    flyTo(p) {
      this.settle();
      this.run(A.seq(A.group(A.moveTo(p, 0.2, easeIn), A.seq(A.scale(1.45, 0.1), A.scale(0.55, 0.1))), A.remove()));
    }
    eject(p) {
      this.settle();
      this.scale(0.6);
      this.run(A.seq(
        A.group(A.moveTo(p, 0.3, easeOut), A.seq(A.scale(1.3, 0.15), A.scale(1, 0.15))),
        A.group(A.fade(0, 0.35), A.scale(0.2, 0.35)), A.remove()));
    }
  }

  class Bear extends Node {
    constructor() {
      super(0, 0, 1.5);
      const oval = (w, h, fill, x, y, line = true) => shape(ellipse(w / 2, h / 2), { fill, stroke: line ? P.bearOutline : null, lw: 1.2, x, y });
      this.add(shape(ellipse(20, 23), { fill: P.iceShadow, y: -4, z: -1 }));
      const body = this.add(new Node());
      for (const [x, y] of [[-13, 10], [13, 10], [-12, -14], [12, -14]]) body.add(oval(11, 12, P.bearShade, x, y));
      body.add(oval(32, 38, P.bearFur, 0, -3));
      const head = body.add(new Node(0, 17));
      for (const x of [-8, 8]) head.add(oval(8, 8, P.bearFur, x, 4)).add(oval(4, 4, P.bearShade, 0, 0, false));
      head.add(oval(21, 19, P.bearFur, 0, 0));
      head.add(oval(11, 9, P.bearShade, 0, 6, false));
      head.add(oval(5, 3.6, P.penguin, 0, 9, false));
      for (const x of [-4.5, 4.5]) head.add(oval(3.2, 3.2, P.penguin, x, 1.5, false));
      if (!calm) body.run(A.forever(A.seq(A.scaleXY(1.04, 0.97, 0.9), A.scaleXY(1, 1, 0.9))));
    }
    lookAt(p) {
      const d = sub(p, this.parent);
      if (len(d) <= 4) return;
      let diff = Math.atan2(d.y, d.x) - Math.PI / 2 - this.rot;
      while (diff > Math.PI) diff -= TAU;
      while (diff < -Math.PI) diff += TAU;
      this.rot += diff * 0.12;
    }
    swipe(dir) {
      this.rot = Math.atan2(dir.y, dir.x) - Math.PI / 2;
      this.run(A.seq(
        A.group(A.moveBy(dir.x * 9, dir.y * 9, 0.08, easeOut), A.scale(1.15, 0.08)),
        A.group(A.moveBy(-dir.x * 9, -dir.y * 9, 0.22, easeInOut), A.scale(1, 0.22))));
    }
  }

  const collectItem = (n) => n.run(A.seq(A.group(A.moveBy(0, 40, 0.45), A.scale(1.8, 0.45), A.fade(0, 0.45)), A.remove()));

  function heartItem() {
    const n = new Node(0, 0, 2), s = n.add(new Node(0, 0, 0, (c) => {
      c.save(); c.fillStyle = "#fff"; icon24(c, HEART, 26, 24); c.restore();
      c.fillStyle = P.heart; icon24(c, HEART, 21, 19);
    }));
    if (!calm) s.run(A.forever(A.seq(A.scale(1.15, 0.45), A.scale(0.95, 0.45))));
    return n;
  }

  function frostItem() {
    const n = new Node(0, 0, 2), s = n.add(new Node(0, 0, 0, (c) => {
      c.save(); c.scale(28 / 24, -28 / 24); c.translate(-12, -12);
      c.lineJoin = "round"; c.lineWidth = 3.4; c.strokeStyle = c.fillStyle = P.seaBottom;
      c.stroke(GLASS); c.fill(GLASS);
      c.fillStyle = P.frost; c.fill(GLASS);
      c.fillStyle = P.seaBottom; c.fill(GLASS_HOLE);
      c.restore();
    }));
    if (!calm) {
      s.run(A.forever(A.seq(A.wait(1.6), A.rotBy(Math.PI, 0.4, easeInOut))));
      s.run(A.forever(A.seq(A.scale(1.12, 0.6), A.scale(0.94, 0.6))));
    }
    return n;
  }

  class Trampoline extends Node {
    constructor() {
      super(0, 0, 2);
      const r = 25;
      this.add(shape(ellipse(r + 1), { fill: P.iceShadow, y: -4, z: -1 }));
      this.rim = this.add(shape(ellipse(r), { fill: P.reach, stroke: P.reachDeep, lw: 2 }));
      const springs = new Path2D();
      for (let i = 0; i < 12; i += 1) {
        const a = (i / 12) * TAU;
        springs.moveTo(Math.cos(a) * r * 0.62, Math.sin(a) * r * 0.62);
        springs.lineTo(Math.cos(a) * r * 0.84, Math.sin(a) * r * 0.84);
      }
      this.add(shape(springs, { stroke: P.reachDeep, lw: 1.6, z: 0.1 }));
      this.mat = this.add(new Node(0, 0, 0.2));
      this.mat.add(shape(ellipse(r * 0.64), { fill: P.penguin, stroke: P.penguinLight, lw: 1.5 }));
      this.mat.add(shape(ellipse(r * 0.42), { stroke: "rgba(255,255,255,.22)", lw: 1.2 }));
      this.mat.add(shape(ellipse(r * 0.2), { stroke: "rgba(255,255,255,.16)", lw: 1.2 }));
      if (!calm) this.mat.run(A.forever(A.seq(A.scale(0.94, 0.7), A.scale(1, 0.7))), "idle");
    }
    bounce() {
      this.mat.run(A.seq(A.scale(0.72, 0.06), A.scale(1.12, 0.12), A.scale(1, 0.16)), "bounce");
      this.rim.run(A.seq(A.scale(1.08, 0.08), A.scale(1, 0.2)));
    }
  }

  // ------------------------------------------------------------ deniz zemini (SeaMotion gölgelendiricisi, düşük çözünürlükte)
  const sea = (() => {
    const w = 72, h = 48, cv = document.createElement("canvas");
    cv.width = w; cv.height = h;
    const c = cv.getContext("2d"), data = c.createImageData(w, h);
    const stops = [rgb(P.seaTop), rgb(P.seaMid), rgb(P.seaBottom)];
    const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
    let last = -1;
    return (time) => {
      const t = calm ? 0 : time;
      if (t === last) return cv;
      last = t;
      for (let j = 0; j < h; j += 1) {
        const f = (j + 0.5) / h, y = (0.5 - f) * H;
        const [from, to, k] = f < 0.42 ? [stops[0], stops[1], f / 0.42] : [stops[1], stops[2], (f - 0.42) / 0.58];
        for (let i = 0; i < w; i += 1) {
          const x = ((i + 0.5) / w - 0.5) * W, o = (j * w + i) * 4;
          const w1 = Math.sin(y * 0.04 + Math.sin(x * 0.011 + t * 0.55) * 1.9 + t * 0.85);
          const w2 = Math.sin(y * 0.067 - x * 0.018 - t * 1.25), w3 = Math.sin(x * 0.031 + y * 0.022 + t * 0.7);
          const d = 255 * (smooth(0.5, 1, w1 * 0.55 + w2 * 0.3 + w3 * 0.15) * 0.055 - smooth(0.55, 1, -(w1 * 0.6 + w2 * 0.4)) * 0.035);
          for (let n = 0; n < 3; n += 1) data.data[o + n] = lerp(from[n], to[n], k) + d;
          data.data[o + 3] = 255;
        }
      }
      c.putImageData(data, 0, 0);
      return cv;
    };
  })();

  // ------------------------------------------------------------ sahne
  class Scene {
    constructor(lesson) {
      this.lesson = lesson;
      this.time = 0;
      this.root = new Node();
      for (const [x, y, w] of [[-140, 92, 52], [120, 104, 44], [-40, -96, 60], [150, -70, 40], [-165, -20, 36]]) {
        const g = this.root.add(sprite("WaveGlint", w, 8, { x, y, z: -9 }));
        g.alpha = 0.65;
        if (calm) continue;
        const ph = (Math.abs(x + y) % 100) / 100, d = 2.2 + ph * 1.3, b = 1.4 + ph * 0.9, dx = 7 + ph * 6;
        g.run(A.seq(A.wait(ph * 2), A.group(
          A.forever(A.seq(A.moveBy(dx, 1.5, d, easeInOut), A.moveBy(-dx, -1.5, d, easeInOut))),
          A.forever(A.seq(
            A.group(A.fade(0.28, b, easeInOut), A.scaleXY(0.82, null, b, easeInOut)),
            A.group(A.fade(0.72, b, easeInOut), A.scaleXY(1.08, null, b, easeInOut)))))));
      }
      this.stage = this.root.add(new Node());
      this.restart();
    }
    restart() {
      this.stage.kids = [];
      this.hearts = []; this.melting = []; this.meltBars = []; this.meltFactor = 1; this.bear = null;
      this.aimColor = P.accent;
      this.aim = new Node(0, 0, 10, (c) => this.paintAim(c));
      this.aim.hidden = true;
      this.stage.add(this.aim);
      const script = LESSONS[this.lesson](this);
      this.root.run(A.seq(script, A.wait(1.2), A.call(() => this.restart())), "script");
    }
    update(dt) {
      this.time += dt;
      this.root.update(dt);
      for (const m of this.melting) {
        if (m.ice.isSunk) continue;
        m.ice.melt(m.rate * this.meltFactor * dt);
        if (m.ice.mass <= 0.2) m.ice.sink();
      }
      for (const b of this.meltBars) {
        b.left = Math.max(0, (b.ice.mass - 0.2) / 0.8);
        if (b.ice.isSunk) b.node.alpha = Math.max(0, b.node.alpha - dt * 3);
      }
      if (this.bear) this.bear.node.lookAt(this.bear.target);
    }
    draw(c, k) {
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high";
      c.globalAlpha = 1;
      c.drawImage(sea(this.time), 0, 0, W * k, H * k);
      c.setTransform(k, 0, 0, -k, (W / 2) * k, (H / 2) * k);
      this.root.draw(c);
    }

    // ---- yapı taşları
    ice(x, y, r, bear) { return this.stage.add(new Ice(pt(x, y), r, bear)); }
    penguin(p) { return this.stage.add(new Penguin(p)); }
    chicks(n, ice) {
      return Array.from({ length: n }, (_, i) => {
        const a = (n === 2 ? 0 : Math.PI / 2) + (TAU * i) / n, o = n > 1 ? pt(Math.cos(a) * 11, Math.sin(a) * 11) : pt(0, 0);
        return this.stage.add(new Chick(add(ice, o), true));
      });
    }
    collect(chicks, penguin, total) {
      for (const c of chicks) c.flyTo(penguin.basketPoint);
      penguin.basket.set(total, true);
    }
    addHearts(lives) {
      this.hearts = [0, 1, 2].map((i) => {
        const n = this.stage.add(new Node(-160 + i * 24, 100, 40, (c) => {
          if (n.full) { c.save(); c.fillStyle = "#fff"; icon24(c, HEART, 20, 18); c.restore(); c.fillStyle = P.heart; icon24(c, HEART, 15.500, 14); return; }
          c.scale(19 / 24, -17 / 24); c.translate(-12, -12);
          c.strokeStyle = "rgba(255,255,255,.5)"; c.lineWidth = 2.6; c.stroke(HEART);
        }));
        n.full = i < lives;
        return n;
      });
    }
    setLives(lives) {
      this.hearts.forEach((h, i) => {
        if (h.full === i < lives) return;
        h.full = i < lives;
        h.run(A.seq(A.scale(1.4, 0.12), A.scale(1, 0.18)));
      });
    }
    meltBar(ice, chicks) {
      const b = { ice, left: 1 };
      b.node = this.stage.add(new Node(ice.x, ice.y + ice.baseRadius + 22, 40, (c) => {
        const bar = (w, fill) => { c.fillStyle = fill; c.beginPath(); c.roundRect(-32, -4, w, 8, Math.min(4, w / 2)); c.fill(); };
        bar(64, "rgba(255,255,255,.25)");
        if (b.left > 0.005) bar(64 * b.left, b.left < 0.25 ? P.meltLow : P.meltFull);
      }));
      if (chicks !== undefined) {
        b.node.add(sprite("ChickBody", 16, 16, { x: -12, y: 15 }));
        b.node.add(text(() => `×${chicks}`, 14, "#fff", { x: -2, y: 15, align: "left", base: "middle" }));
      }
      this.meltBars.push(b);
    }
    hop(penguin, to) {
      penguin.face(to);
      penguin.jumping(true);
      penguin.run(A.seq(
        A.group(A.moveTo(to, 0.45), A.seq(A.scale(1.5, 0.225, easeOut), A.scale(1, 0.225, easeIn))),
        A.call(() => penguin.jumping(false))));
    }
    aimAndHop(penguin, to) {
      return A.seq(
        A.call(() => { penguin.aim(); penguin.face(to); this.showAim(pt(penguin.x, penguin.y), to, 0.5); }),
        A.wait(0.75),
        A.call(() => { this.hideAim(); this.hop(penguin, to); }),
        A.wait(0.5));
    }
    showAim(from, to, dur, startAt = 0) {
      this.aim.hidden = false;
      this.aimFrom = from; this.aimTo = lerpPt(from, to, startAt);
      this.aim.run(A.custom(dur, (t) => { this.aimTo = lerpPt(from, to, startAt + (1 - startAt) * t); }), "aim");
    }
    hideAim() { this.aim.stopAll(); this.aim.hidden = true; }
    paintAim(c) {
      const { aimFrom: a, aimTo: b } = this;
      const line = (w, color) => {
        c.strokeStyle = color; c.lineWidth = w; c.lineCap = "round"; c.setLineDash([6, 9]);
        c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); c.stroke(); c.setLineDash([]);
      };
      const ring = ellipse(10, 10, b.x, b.y);
      line(6, "rgba(12,50,86,.65)");
      c.lineWidth = 5.5; c.strokeStyle = "rgba(12,50,86,.65)"; c.stroke(ring);
      line(3.2, this.aimColor);
      c.save(); c.globalAlpha *= 0.18; c.fillStyle = this.aimColor; c.fill(ring); c.restore();
      c.lineWidth = 2.8; c.strokeStyle = this.aimColor; c.stroke(ring);
    }
    fall(penguin, lives) {
      this.splash(pt(penguin.x, penguin.y));
      penguin.swimming(true);
      this.setLives(lives);
      const n = penguin.basket.count;
      if (!n) return;
      this.stage.add(new Chick(penguin.basketPoint)).eject(add(penguin, mul(penguin.back, 30)));
      penguin.basket.set(n - 1, true);
    }
    swim(penguin, to) {
      return A.call(() => {
        penguin.face(to);
        const target = lerpPt(penguin, to, 0.85);
        penguin.run(A.seq(A.moveTo(target, len(sub(target, penguin)) / 70, easeOut), A.call(() => penguin.swimming(false))));
      });
    }
    splash(p) {
      const ring = this.stage.add(shape(ellipse(12), { stroke: "rgba(255,255,255,.55)", lw: 2.2, x: p.x, y: p.y, z: 0.5 }));
      ring.run(A.seq(A.group(A.scale(2.8, 0.55, easeOut), A.fade(0, 0.55, easeOut)), A.remove()));
      for (let i = 0; i < 28; i += 1) {
        const a = Math.random() * TAU, v = 88 + (Math.random() - 0.5) * 55, life = 0.6 + (Math.random() - 0.5) * 0.25;
        const s = 1 + (Math.random() - 0.5) * 0.55, spread = () => (Math.random() - 0.5) * 8;
        const drop = this.stage.add(sprite("SplashDrop", 8, 8, { x: p.x + spread(), y: p.y + spread(), z: 6 }));
        drop.alpha = 0;
        drop.run(A.seq(A.wait(i / 400), A.group(
          A.moveBy(Math.cos(a) * v * life, Math.sin(a) * v * life, life),
          A.custom(life, (t) => { drop.alpha = Math.max(0, 0.92 - 1.4 * t * life); drop.scale(Math.max(0, s - 0.7 * t * life)); })), A.remove()));
      }
    }
    popup(str, p, size, color = P.accent) {
      const half = str.length * size * 0.3, x = clamp(p.x, half - 172, 172 - half); // kenardan taşmasın
      const n = this.stage.add(text(() => str, size, color, { x, y: p.y + 16, z: 50 }));
      n.run(A.seq(A.group(A.moveBy(0, 34, 0.8), A.seq(A.wait(0.45), A.fade(0, 0.35))), A.remove()));
    }
  }

  // ------------------------------------------------------------ dersler (HowToPlayScene.build)
  const LESSONS = {
    hop(s) {
      s.ice(-95, -55, 46);
      const target = s.ice(95, 45, 46), start = pt(-95, -55), penguin = s.penguin(start);
      const dir = unit(sub(target, start));
      const hand = s.stage.add(new Node(start.x + 6, start.y - 10, 30, (c) => {
        c.scale(1, -1); c.rotate(-0.6);
        c.save(); c.translate(2, 3); c.fillStyle = "rgba(0,0,0,.3)"; c.fill(HAND); c.restore();
        c.fillStyle = "#fff"; c.fill(HAND);
      }));
      hand.alpha = 0;
      return A.seq(
        A.wait(0.5), A.call(() => hand.run(A.fade(1, 0.25))), A.wait(0.3),
        A.call(() => {
          penguin.aim(); penguin.face(target);
          hand.run(A.moveBy(-dir.x * 70, -dir.y * 70, 0.9, easeInOut));
          s.showAim(start, pt(target.x, target.y), 0.9);
        }),
        A.wait(1.3), A.call(() => { hand.run(A.fade(0, 0.2)); s.hideAim(); s.hop(penguin, target); }),
        A.wait(0.45), A.call(() => s.popup(T.perfect + " +3", target, 27)), A.wait(1.2));
    },
    chicks(s) {
      s.ice(-115, -55, 42);
      const a = s.ice(5, 45, 40), b = s.ice(125, -35, 40), ca = s.chicks(2, a), cb = s.chicks(1, b);
      const penguin = s.penguin(pt(-115, -55));
      return A.seq(
        A.wait(0.6), s.aimAndHop(penguin, a),
        A.call(() => { s.collect(ca, penguin, 2); s.popup(T.perfect + " +33", a, 27); }), A.wait(1.1),
        s.aimAndHop(penguin, b),
        A.call(() => { s.collect(cb, penguin, 3); s.popup(T.perfect + " +18", b, 27); }), A.wait(1.3));
    },
    melt(s) {
      const light = s.ice(-90, -20, 50), heavy = s.ice(90, -20, 50), refuge = s.ice(-20, 82, 30);
      const lp = s.penguin(light), hp = s.penguin(heavy);
      hp.basket.set(4, false);
      s.meltBar(light, 0); s.meltBar(heavy, 4);
      const rate = 0.8 / 6;
      return A.seq(
        A.wait(0.6), A.call(() => { s.melting = [{ ice: light, rate }, { ice: heavy, rate: rate * 1.5 }]; }),
        A.wait(4), A.call(() => s.fall(hp, 0)), A.wait(0.2), s.aimAndHop(lp, refuge), A.wait(1.4));
    },
    aim(s) {
      s.ice(-125, -60, 38);
      const t = s.ice(55, 10, 72), home = pt(-125, -60);
      t.add(shape(ellipse(72 * 0.55), { fill: "rgba(189,229,244,.35)", stroke: "rgba(43,111,156,.55)", lw: 2, z: 0.6 }));
      t.add(shape(ellipse(72 * 0.2), { fill: "rgba(255,181,71,.3)", stroke: P.accent, lw: 2, z: 0.7 }));
      const penguin = s.penguin(home), steps = [A.wait(0.5)];
      for (const [p, str, size] of [[add(t, pt(-50, -40)), "+1", 18], [add(t, pt(-22, -18)), T.good + " +2", 21], [pt(t.x, t.y), T.perfect + " +3", 27]]) {
        steps.push(
          s.aimAndHop(penguin, p), A.call(() => s.popup(str, p, size)), A.wait(0.9),
          A.call(() => penguin.run(A.seq(A.fade(0, 0.2), A.call(() => { penguin.x = home.x; penguin.y = home.y; penguin.rot = 0; }), A.fade(1, 0.2)))),
          A.wait(0.5));
      }
      return A.seq(...steps);
    },
    fall(s) {
      s.addHearts(3);
      s.ice(-115, -55, 42);
      const next = s.ice(105, 40, 40), penguin = s.penguin(pt(-115, -55));
      penguin.basket.set(2, false);
      return A.seq(
        A.wait(0.6), s.aimAndHop(penguin, pt(-5, -5)), A.call(() => s.fall(penguin, 2)), A.wait(0.8),
        s.swim(penguin, next), A.wait(1.2));
    },
    bear(s) {
      s.addHearts(3);
      const start = pt(-120, -65);
      s.ice(start.x, start.y, 40);
      const bear = new Bear(), floe = s.ice(70, 40, 52, bear), safe = s.ice(-45, 80, 40), penguin = s.penguin(start);
      s.bear = { node: bear, target: penguin };
      const landing = add(floe, pt(-18, -14)), push = unit(sub(landing, floe)), out = add(floe, mul(push, 74));
      return A.seq(
        A.wait(0.8), s.aimAndHop(penguin, landing),
        A.call(() => {
          bear.swipe(push);
          penguin.jumping(true, 0.35);
          penguin.run(A.group(A.moveTo(out, 0.35, easeOut), A.seq(A.scale(1.3, 0.17), A.scale(1, 0.18))));
        }),
        A.wait(0.35), A.call(() => { penguin.jumping(false); s.fall(penguin, 2); }), A.wait(0.8),
        s.swim(penguin, safe), A.wait(1.2));
    },
    heart(s) {
      s.addHearts(2);
      s.ice(-110, -60, 44);
      const floe = s.ice(0, 50, 24), heart = floe.add(heartItem()), penguin = s.penguin(pt(-110, -60)), landing = pt(90, 50);
      floe.run(A.forever(A.seq(A.moveX(90, 1.6, easeInOut), A.moveX(0, 1.6, easeInOut))), "sway");
      return A.seq(
        A.call(() => { penguin.face(landing); penguin.aim(); s.showAim(pt(-110, -60), landing, 0.5); }), A.wait(1.15),
        A.call(() => { s.hideAim(); s.hop(penguin, landing); }), A.wait(0.45),
        A.call(() => {
          floe.stop("sway"); floe.x = landing.x; floe.y = landing.y;
          collectItem(heart); s.setLives(3); s.popup("+1 ♥", add(landing, pt(0, 14)), 24, P.heart);
        }),
        A.wait(1.6));
    },
    frost(s) {
      const start = s.ice(-115, -50, 46), middle = s.ice(5, 45, 40), far = s.ice(125, -25, 46), ices = [start, middle, far];
      const frost = middle.add(frostItem()), penguin = s.penguin(start);
      s.meltBar(far);
      return A.seq(
        A.call(() => { s.melting = [{ ice: start, rate: 0.16 }, { ice: far, rate: 0.16 }]; }), A.wait(0.6),
        s.aimAndHop(penguin, middle),
        A.call(() => {
          collectItem(frost); s.meltFactor = 0.35;
          s.popup(T.slow, add(middle, pt(0, 14)), 22, P.frost);
          for (const i of ices) i.frost.run(A.fade(1, 0.3));
        }),
        A.wait(3.2), A.call(() => { for (const i of ices) i.frost.run(A.fade(0, 1)); }),
        A.wait(1), A.call(() => { s.meltFactor = 1; }), A.wait(0.8));
    },
    trampoline(s) {
      const start = pt(-140, -80);
      s.ice(start.x, start.y, 34);
      const gate = s.ice(-70, -10, 40), far = s.ice(130, 70, 40), tramp = gate.add(new Trampoline()), penguin = s.penguin(start);
      const from = pt(gate.x, gate.y);
      return A.seq(
        A.wait(0.6), s.aimAndHop(penguin, gate), A.call(() => s.popup(T.long, add(from, pt(0, 14)), 22, P.reach)), A.wait(1),
        A.call(() => { penguin.aim(); penguin.face(far); s.showAim(from, lerpPt(from, far, 0.55), 0.6); }), A.wait(0.9),
        A.call(() => { s.aimColor = P.reach; s.showAim(from, far, 0.5, 0.55); }), A.wait(0.9),
        A.call(() => { s.hideAim(); tramp.bounce(); s.hop(penguin, far); }), A.wait(0.5),
        A.call(() => s.popup(T.level, pt(far.x, far.y - 18), 26)), A.wait(1.4));
    },
  };

  // ------------------------------------------------------------ sayfaya bağlama
  // <canvas data-lesson="hop">; birden çok ders boşlukla ayrılırsa her biri bir tur oynar. Yalnız görünen tuval çalışır.
  const views = [];
  for (const cv of document.querySelectorAll("canvas[data-lesson]")) {
    const names = cv.dataset.lesson.split(" ");
    const v = { cv, c: cv.getContext("2d"), scene: null, on: false, k: 0 };
    const make = (i) => {
      v.scene = new Scene(names[i]);
      if (names.length > 1) v.scene.restart = () => make((i + 1) % names.length);
    };
    make(0);
    v.replay = () => make(0);
    views.push(v);
  }
  const fit = (v) => {
    const k = (v.cv.clientWidth * Math.min(devicePixelRatio || 1, 2.5)) / W;
    if (!k || Math.abs(k - v.k) < 0.01) return;
    v.k = k;
    v.cv.width = Math.round(W * k); v.cv.height = Math.round(H * k);
  };
  let last = 0, running = false;
  function frame(now) {
    const dt = clamp((now - last) / 1000, 0, 1 / 30);
    last = now;
    let any = false;
    for (const v of views) {
      if (!v.on) continue;
      any = true;
      fit(v);
      v.scene.update(dt);
      v.scene.draw(v.c, v.k);
    }
    running = any;
    if (any) requestAnimationFrame(frame);
  }
  const start = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } };
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      const v = views.find((x) => x.cv === e.target);
      if (e.isIntersecting && !v.on) v.replay(); // oyundaki gibi: sayfa her göründüğünde baştan
      v.on = e.isIntersecting;
    }
    start();
  }, { threshold: 0.05 });
  for (const v of views) io.observe(v.cv);
})();
