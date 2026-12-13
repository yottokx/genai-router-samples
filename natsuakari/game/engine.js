/* 夏灯 -なつあかり- ノベルエンジン
 * data/script.js（tools/build_script.py が scenario/*.txt から作る）を読んで動かす。
 * file:// でもそのまま動く（fetch を使わない）。
 */
(() => {
  "use strict";
  const SCRIPT = window.GAME_SCRIPT;
  const META = window.GAME_META;
  const CMDS = SCRIPT.cmds;
  const LABELS = SCRIPT.labels;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const SAVE_KEY = "natsuakari_save_v1";
  const GLOBAL_KEY = "natsuakari_global_v1";
  const CONFIG_KEY = "natsuakari_config_v1";
  const ELDERS = new Set(["haru", "genzo"]);

  const path = {
    bg: id => `img/bg/${id}.webp`, cg: id => `img/cg/${id}.webp`, chara: (c, e) => `img/chara/${c}_${e}.webp`,
    bgm: id => `audio/bgm/${id}.mp3`, amb: id => `audio/amb/${id}.mp3`, se: id => `audio/se/${id}.mp3`,
    voice: id => `audio/voice/${id}.mp3`, song: id => `audio/song/${id}.mp3`,
  };
  const imgSrc = ref => { const [k, id] = ref.split(":"); return k === "bg" ? path.bg(id) : path.cg(id); };

  // ------------------------------------------------------------ 保存データ
  const load = (k, d) => { try { return Object.assign(d, JSON.parse(localStorage.getItem(k) || "{}")); } catch { return d; } };
  const store = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { console.warn(e); } };
  const G = load(GLOBAL_KEY, { vars: {}, read: {}, cg: {}, bgm: {}, end: {} });
  const CFG = load(CONFIG_KEY, { bgm: 0.55, se: 0.7, voice: 0.95, textSpeed: 40, autoWait: 1.2, skipUnread: false, voiceStop: true });
  let saveGlobal = () => store(GLOBAL_KEY, G);
  const saveConfig = () => store(CONFIG_KEY, CFG);
  const readBits = (() => {
    // 既読は、命令の番号の集合を 36 進の文字列で持つ
    const set = new Set((G.readList || "").split(",").filter(Boolean).map(s => parseInt(s, 36)));
    let dirty = false;
    setInterval(() => { if (dirty) { G.readList = [...set].map(n => n.toString(36)).join(","); saveGlobal(); dirty = false; } }, 3000);
    return { has: i => set.has(i), add: i => { if (!set.has(i)) { set.add(i); dirty = true; } } };
  })();

  // ------------------------------------------------------------ 画面の拡大縮小
  const stage = $("#stage");
  function fit() {
    const s = Math.min(innerWidth / 1280, innerHeight / 720);
    stage.style.transformOrigin = "50% 50%";
    stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  }
  addEventListener("resize", fit); fit();

  // ------------------------------------------------------------ 音
  class Channel {
    constructor(kind, loop) { this.kind = kind; this.loop = loop; this.el = null; this.id = null; this.base = 1; }
    vol() { return this.kind === "bgm" ? CFG.bgm : this.kind === "voice" ? CFG.voice : CFG.se; }
    play(id, src, { fade = 1200, base = 1 } = {}) {
      if (this.id === id && this.el && !this.el.paused) return;
      this.stop(fade);
      if (!id) return;
      const el = new Audio(src);
      el.loop = this.loop; el.volume = 0; this.base = base;
      el.play().catch(() => {});
      this.el = el; this.id = id;
      fadeTo(el, this.vol() * base, fade);
    }
    stop(fade = 800) {
      const el = this.el; this.el = null; this.id = null;
      if (el) fadeTo(el, 0, fade).then(() => { el.pause(); el.src = ""; });
    }
    refresh() { if (this.el) this.el.volume = clamp(this.vol() * this.base); }
  }
  const clamp = v => Math.max(0, Math.min(1, v));
  function fadeTo(el, to, ms) {
    return new Promise(res => {
      if (el._fade) clearInterval(el._fade);
      if (ms <= 0) { el.volume = clamp(to); return res(); }
      const from = el.volume, t0 = performance.now();
      el._fade = setInterval(() => {
        const k = Math.min(1, (performance.now() - t0) / ms);
        el.volume = clamp(from + (to - from) * k);
        if (k >= 1) { clearInterval(el._fade); el._fade = null; res(); }
      }, 30);
    });
  }
  const bgm = new Channel("bgm", true), amb = new Channel("se", true), voice = new Channel("voice", false);
  function playBgm(id, fade) {
    if (!id || id === "stop") { bgm.stop(fade ?? 1500); return; }
    if (id.startsWith("song:")) bgm.play(id, path.song(id.slice(5)), { fade: fade ?? 500 });
    else bgm.play(id, path.bgm(id), { fade: fade ?? 1500 });
    if (!G.bgm[id]) { G.bgm[id] = 1; saveGlobal(); }
  }
  function playSe(id) {
    if (state.skipping) return;
    const el = new Audio(path.se(id)); el.volume = clamp(CFG.se); el.play().catch(() => {});
  }
  function playVoice(id) {
    if (!id) return;
    voice.stop(0);
    const el = new Audio(path.voice(id)); el.volume = clamp(CFG.voice);
    el.play().catch(() => {});
    voice.el = el; voice.id = id;
  }
  const voicePlaying = () => voice.el && !voice.el.paused && !voice.el.ended;

  // ------------------------------------------------------------ 先読み
  const imgCache = new Map();
  function preloadImg(src) {
    if (imgCache.has(src)) return imgCache.get(src);
    const p = new Promise(res => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = src; });
    imgCache.set(src, p);
    if (imgCache.size > 120) imgCache.delete(imgCache.keys().next().value);
    return p;
  }
  function preloadAhead(pc) {
    for (let i = pc; i < Math.min(CMDS.length, pc + 25); i++) {
      const c = CMDS[i];
      if (c.t === "bg" && !["black", "white"].includes(c.id)) preloadImg(path.bg(c.id));
      else if (c.t === "cg") preloadImg(path.cg(c.id));
      else if (c.t === "show") preloadImg(path.chara(c.ch, c.ex));
      else if (c.t === "say" && c.ex && SPRITE_CHARS.has(c.ch)) preloadImg(path.chara(c.ch, c.ex));
    }
  }
  const SPRITE_CHARS = new Set(["kaho", "shiori", "akari", "haru", "genzo"]);

  // ------------------------------------------------------------ 状態
  const state = {
    pc: 0, vars: {}, bg: "black", cg: null, sprites: {}, bgm: null, amb: null,
    auto: false, skipping: false, ctrlSkip: false, running: false, uiHidden: false, inMenu: false, cancel: 0,
  };
  let snapshot = null;          // いま表示している行のセーブ用の状態
  let backlog = [];
  let advanceResolve = null;    // クリック待ちの解決
  let typing = null;            // 文字送りの状態

  const V = () => new Proxy(state.vars, { get: (t, k) => (k in t ? t[k] : 0) });
  const GV = () => new Proxy(G.vars, { get: (t, k) => (k in t ? t[k] : 0) });
  function compile(expr) {
    const js = expr.replace(/(?<![.\w])(g\.)?([A-Za-z_]\w*)/g, (m, gp, name) => {
      if (["true", "false", "null"].includes(name)) return m;
      return gp ? `G.${name}` : `V.${name}`;
    });
    return new Function("V", "G", `return (${js});`);
  }
  const evalExpr = expr => { try { return compile(expr)(V(), GV()); } catch (e) { console.error("expr", expr, e); return 0; } };

  // ------------------------------------------------------------ 描画
  const layerBg = $("#layer-bg"), layerCg = $("#layer-cg"), layerSp = $("#layer-sprites"), layerFx = $("#layer-fx");
  const textbox = $("#textbox"), nameEl = $("#namebox"), textEl = $("#text"), nextMark = $("#next-mark");

  const FX_DUR = { fade: 600, cut: 0, slow: 1600, white: 900, black: 900 };
  async function setImage(layer, src, fx, color) {
    const dur = state.skipping ? 0 : (FX_DUR[fx] ?? 600);
    let el;
    if (color) { el = document.createElement("div"); el.className = "color"; el.style.background = color; }
    else {
      await preloadImg(src);
      el = document.createElement("img"); el.src = src; el.draggable = false;
    }
    if ((fx === "white" || fx === "black") && dur) {
      const cov = document.createElement("div"); cov.className = "cover"; cov.style.background = fx === "white" ? "#fff" : "#000";
      cov.style.setProperty("--dur", dur / 2 + "ms"); cov.classList.add("fade-in"); layerFx.appendChild(cov);
      await sleep(dur / 2);
      layer.replaceChildren(el);
      cov.classList.remove("fade-in"); cov.classList.add("fade-out");
      await sleep(dur / 2); cov.remove();
      return;
    }
    if (dur) { el.style.setProperty("--dur", dur + "ms"); el.classList.add("fade-in"); }
    layer.appendChild(el);
    if (dur) await sleep(dur);
    while (layer.children.length > 1) layer.firstChild.remove();
  }
  async function showBg(id, fx) {
    state.bg = id; state.cg = null;
    clearSprites(fx === "cut" || state.skipping);
    const color = id === "black" ? "#000" : id === "white" ? "#fff" : null;
    const p = setImage(layerBg, color ? null : path.bg(id), fx, color);
    if (layerCg.children.length) {
      const old = [...layerCg.children];
      if (state.skipping || fx === "cut") old.forEach(e => e.remove());
      else old.forEach(e => { e.style.setProperty("--dur", "600ms"); e.classList.add("fade-out"); setTimeout(() => e.remove(), 620); });
    }
    await p;
  }
  async function showCg(id, fx) {
    state.cg = id;
    clearSprites(false);
    if (!G.cg[id]) { G.cg[id] = 1; saveGlobal(); }
    await setImage(layerCg, path.cg(id), fx);
  }
  const POS = { left: 26, center: 50, right: 74 };
  function spriteEl(ch) { return layerSp.querySelector(`[data-ch="${ch}"]`); }
  async function showSprite(ch, ex, pos, ghost) {
    const src = path.chara(ch, ex);
    await preloadImg(src);
    const s = state.sprites[ch] = { ex, pos: pos || (state.sprites[ch]?.pos) || "center", ghost: !!ghost };
    let old = spriteEl(ch);
    const im = document.createElement("img");
    im.src = src; im.className = "sprite" + (ELDERS.has(ch) ? " elder" : "") + (s.ghost ? " ghost" : "");
    im.dataset.ch = ch; im.style.left = POS[s.pos] + "%"; im.draggable = false;
    if (old) {
      old.style.left = POS[s.pos] + "%";
      im.style.opacity = 0; layerSp.appendChild(im);
      requestAnimationFrame(() => { im.style.opacity = ""; });
      old.removeAttribute("data-ch");
      setTimeout(() => old.remove(), state.skipping ? 0 : 260);
    } else {
      im.style.opacity = 0; layerSp.appendChild(im);
      requestAnimationFrame(() => requestAnimationFrame(() => { im.style.opacity = ""; }));
    }
  }
  function hideSprite(ch) {
    const list = ch === "all" ? Object.keys(state.sprites) : [ch];
    for (const c of list) {
      delete state.sprites[c];
      const el = spriteEl(c);
      if (el) { el.removeAttribute("data-ch"); el.style.opacity = 0; setTimeout(() => el.remove(), state.skipping ? 0 : 400); }
    }
  }
  function clearSprites(instant) {
    state.sprites = {};
    for (const el of [...layerSp.children]) { el.style.opacity = 0; setTimeout(() => el.remove(), instant ? 0 : 400); }
  }
  async function effect(kind) {
    if (state.skipping) return;
    if (kind === "shake") { stage.classList.remove("shake"); void stage.offsetWidth; stage.classList.add("shake"); await sleep(500); stage.classList.remove("shake"); }
    else if (kind === "flash") { const f = document.createElement("div"); f.className = "flash"; layerFx.appendChild(f); await sleep(700); f.remove(); }
  }
  async function chapter(text) {
    if (state.skipping) return;
    textbox.classList.add("hidden");
    const el = $("#chapter"); el.firstElementChild.textContent = text;
    el.classList.remove("hidden");
    const span = el.firstElementChild; span.style.animation = "none"; void span.offsetWidth; span.style.animation = "";
    await waitOrClick(2600);
    el.classList.add("hidden");
  }

  // ------------------------------------------------------------ 文字表示
  function showText(name, text) {
    textbox.classList.remove("hidden");
    nameEl.textContent = name || "";
    textEl.textContent = "";
    nextMark.classList.remove("on");
    const chars = [...text];
    const speed = state.skipping ? 0 : CFG.textSpeed;
    if (!speed || speed >= 100) { textEl.textContent = text; nextMark.classList.add("on"); typing = null; return Promise.resolve(); }
    const interval = Math.max(4, 110 - speed);
    return new Promise(res => {
      let i = 0;
      const frag = document.createDocumentFragment();
      const spans = chars.map(c => { const s = document.createElement("span"); s.className = "ch"; s.textContent = c; s.style.animationPlayState = "paused"; s.hidden = true; frag.appendChild(s); return s; });
      textEl.appendChild(frag);
      const t = setInterval(() => {
        if (i >= spans.length) return finish();
        spans[i].hidden = false; spans[i].style.animationPlayState = "running"; i++;
      }, interval);
      const finish = () => {
        clearInterval(t); spans.forEach(s => { s.hidden = false; s.style.animation = "none"; s.style.opacity = 1; });
        nextMark.classList.add("on"); typing = null; res();
      };
      typing = { finish };
    });
  }

  // ------------------------------------------------------------ 入力待ち
  function waitClick() { return new Promise(res => { advanceResolve = res; }); }
  function waitOrClick(ms) {
    return new Promise(res => {
      const t = setTimeout(() => { advanceResolve = null; res(); }, ms);
      advanceResolve = () => { clearTimeout(t); res(); };
    });
  }
  function userAdvance() {
    if (state.inMenu) return;
    if (state.uiHidden) { setUiHidden(false); return; }
    if (typing) { typing.finish(); return; }
    if (state.auto) { setAuto(false); return; }
    if (state.skipping) { setSkip(false); return; }
    if (advanceResolve) { const r = advanceResolve; advanceResolve = null; r(); }
  }

  async function waitAfterText(c) {
    // クリック・オート・スキップのどれかで次へ。キャンセルされたら false
    const my = state.cancel;
    while (my === state.cancel) {
      if (isSkipping(c)) { if (typing) typing.finish(); await sleep(35); return true; }
      const r = await new Promise(res => {
        let done = false, readyAt = null;
        const finish = v => { if (done) return; done = true; clearInterval(iv); if (advanceResolve === onClick) advanceResolve = null; res(v); };
        const onClick = () => finish("click");
        advanceResolve = onClick;
        const iv = setInterval(() => {
          if (my !== state.cancel) return finish("cancel");
          if (isSkipping(c)) return finish("mode");
          if (state.auto && !state.inMenu) {
            if (typing || voicePlaying()) { readyAt = null; return; }
            if (readyAt === null) readyAt = performance.now() + CFG.autoWait * 1000 + (c.voice ? 0 : c.text.length * 40);
            if (performance.now() >= readyAt) finish("auto");
          } else readyAt = null;
        }, 100);
      });
      if (r === "cancel") return false;
      if (r === "click" || r === "auto") return true;
    }
    return false;
  }
  const isSkipping = c => (state.skipping || state.ctrlSkip) && (CFG.skipUnread || readBits.has(c.__i));

  // ------------------------------------------------------------ 実行
  function snapshotNow() {
    return JSON.parse(JSON.stringify({ pc: state.pc, vars: state.vars, bg: state.bg, cg: state.cg, sprites: state.sprites, bgm: state.bgm, amb: state.amb }));
  }
  CMDS.forEach((c, i) => { c.__i = i; });

  async function run(fromPc) {
    const myCancel = ++state.cancel;
    state.pc = fromPc; state.running = true;
    while (state.pc < CMDS.length) {
      if (myCancel !== state.cancel) return;
      const c = CMDS[state.pc];
      if (state.pc % 10 === 0) preloadAhead(state.pc);
      let next = state.pc + 1;
      switch (c.t) {
        case "label": break;
        case "eof": next = CMDS.length; break;
        case "bg": await showBg(c.id, c.fx); break;
        case "cg": await showCg(c.id, c.fx); break;
        case "show": await showSprite(c.ch, c.ex, c.pos, c.ghost); break;
        case "hide": hideSprite(c.ch); break;
        case "bgm": state.bgm = c.id === "stop" ? null : c.id; playBgm(c.id); break;
        case "amb": state.amb = c.id === "stop" ? null : c.id; if (c.id === "stop") amb.stop(1500); else amb.play(c.id, path.amb(c.id), { fade: 1500, base: 0.8 }); break;
        case "se": playSe(c.id); break;
        case "wait": if (!isSkipping(c) && !state.skipping) await waitOrClick(c.sec * 1000); break;
        case "effect": await effect(c.kind); break;
        case "chapter": await chapter(c.text); break;
        case "set": evalExpr(c.expr.includes("=") ? c.expr : c.expr); break;
        case "jump": next = LABELS[c.to]; break;
        case "if": if (evalExpr(c.cond)) next = LABELS[c.to]; break;
        case "say": case "text": {
          if (c.t === "say" && c.ex && state.sprites[c.ch]) await showSprite(c.ch, c.ex, state.sprites[c.ch].pos, state.sprites[c.ch].ghost);
          snapshot = snapshotNow();
          snapshot.text = c.text; snapshot.name = c.t === "say" ? c.name : "";
          voice.stop(0);
          if (c.voice && !isSkipping(c) && !state.skipping) playVoice(c.voice);
          backlog.push({ name: c.t === "say" ? c.name : "", text: c.text, voice: c.voice || null });
          if (backlog.length > 400) backlog.shift();
          await showText(c.t === "say" ? c.name : "", c.text);
          const ok = await waitAfterText(c);
          if (!ok || myCancel !== state.cancel) return;
          readBits.add(c.__i);
          if (CFG.voiceStop) voice.stop(120);
          break;
        }
        case "choice": {
          setSkip(false); state.ctrlSkip = false;
          snapshot = snapshotNow(); snapshot.text = "（選択肢）"; snapshot.name = "";
          const to = await choose(c);
          if (myCancel !== state.cancel) return;
          next = LABELS[to];
          break;
        }
        case "op": await playMovie("op"); break;
        case "credits": await playMovie("ed"); break;
        case "ending": await ending(c.id); return;
        case "title": await goTitle(); return;
        default: console.warn("unknown", c);
      }
      if (myCancel !== state.cancel) return;
      state.pc = next;
    }
    await goTitle();
  }

  function choose(c) {
    const box = $("#choices");
    box.replaceChildren();
    return new Promise(res => {
      for (const o of c.opts) {
        if (o.if && !evalExpr(o.if)) continue;
        const b = document.createElement("button");
        b.textContent = o.text;
        const key = `${c.__i}:${o.to}`;
        if (G.read["c" + key]) b.classList.add("read");
        b.onclick = ev => {
          ev.stopPropagation();
          G.read["c" + key] = 1; saveGlobal();
          for (const s of o.set) evalExpr(s);
          backlog.push({ name: "", text: "▶ " + o.text, voice: null });
          box.classList.add("hidden");
          res(o.to);
        };
        box.appendChild(b);
      }
      box.classList.remove("hidden");
    });
  }

  async function ending(id) {
    setAuto(false); setSkip(false);
    G.end[id] = 1; G.vars["end_" + id] = 1;
    if (id.startsWith("kaho")) G.vars.clear_kaho = 1;
    if (id.startsWith("shiori")) G.vars.clear_shiori = 1;
    saveGlobal();
    const e = META.endings.find(x => x.id === id) || { label: "END", name: id };
    textbox.classList.add("hidden");
    await sleep(800);
    const card = $("#ending-card");
    card.querySelector(".end-label").textContent = e.label;
    card.querySelector(".end-name").textContent = `「${e.name}」`;
    card.classList.remove("hidden");
    await waitOrClick(6000);
    card.classList.add("hidden");
    await goTitle();
  }

  // ------------------------------------------------------------ ムービー（OP・ED）
  async function playMovie(kind) {
    setSkip(false); state.ctrlSkip = false;
    const movie = $("#movie");
    const imgs = movie.querySelector(".movie-imgs"); imgs.replaceChildren();
    const logo = movie.querySelector(".movie-logo"), credit = movie.querySelector(".movie-credit");
    const roll = movie.querySelector(".roll-inner");
    movie.classList.toggle("ed", kind === "ed");
    movie.classList.remove("hidden"); textbox.classList.add("hidden");
    logo.classList.remove("on"); credit.classList.remove("on");
    movie.querySelector(".movie-skip").style.display = (kind === "ed" && !G.end.true) ? "none" : "";
    bgm.stop(600); amb.stop(600); state.bgm = null; state.amb = null;
    const song = new Audio(path.song(kind));
    song.volume = clamp(CFG.bgm * 1.25);
    const dur = await new Promise(res => {
      song.addEventListener("loadedmetadata", () => res(song.duration || (kind === "op" ? 105 : 225)), { once: true });
      song.addEventListener("error", () => res(kind === "op" ? 20 : 30), { once: true });
      setTimeout(() => res(song.duration || (kind === "op" ? 105 : 225)), 4000);
    });
    if (!G.bgm["song:" + kind]) { G.bgm["song:" + kind] = 1; saveGlobal(); }
    song.play().catch(() => {});
    const list = kind === "op" ? META.opImages : META.edImages;
    for (const r of list) preloadImg(imgSrc(r));
    let stopped = false;
    const timers = [];
    const per = (dur - 4) / list.length;
    list.forEach((r, i) => {
      timers.push(setTimeout(() => {
        const im = document.createElement("img"); im.src = imgSrc(r);
        const z = i % 2 ? [1.12, 1.0] : [1.0, 1.12];
        im.style.setProperty("--dur", (per + 1.2) + "s");
        im.style.setProperty("--s0", z[0]); im.style.setProperty("--s1", z[1]);
        im.style.setProperty("--x0", (i % 3 - 1) * 1.5 + "%"); im.style.setProperty("--x1", (1 - i % 3) * 1.5 + "%");
        im.className = "on"; imgs.appendChild(im);
        setTimeout(() => im.remove(), (per + 1.5) * 1000);
      }, (1 + i * per) * 1000));
    });
    if (kind === "op") {
      timers.push(setTimeout(() => logo.classList.add("on"), Math.max(0, (dur * 0.62)) * 1000));
      credit.textContent = "主題歌「夏灯」";
      timers.push(setTimeout(() => credit.classList.add("on"), 3000));
      timers.push(setTimeout(() => credit.classList.remove("on"), 9000));
    } else {
      roll.replaceChildren();
      const add = (cls, t) => { const d = document.createElement("div"); d.className = cls; d.textContent = t; roll.appendChild(d); };
      add("r-t", "夏灯"); add("r-h", "― なつあかり ―");
      add("r-h", "エンディングテーマ"); add("r-n", "「灯台の歌」");
      const ly = document.createElement("div"); ly.className = "r-l"; ly.innerHTML = META.edLyrics.map(l => l ? escapeHtml(l) : "&nbsp;").join("<br>"); roll.appendChild(ly);
      for (const [h, n] of META.staff) { add("r-h", h); const d = document.createElement("div"); d.className = "r-n"; d.innerHTML = escapeHtml(n).replace(/\n/g, "<br>"); roll.appendChild(d); }
      add("r-h", " "); add("r-t", "Thank you for playing");
      requestAnimationFrame(() => {
        const h = roll.scrollHeight + 720;
        roll.animate([{ transform: "translateY(0)" }, { transform: `translateY(-${h}px)` }], { duration: (dur - 2) * 1000, easing: "linear", fill: "forwards" });
      });
    }
    await new Promise(res => {
      const end = () => { if (stopped) return; stopped = true; res(); };
      song.addEventListener("ended", end, { once: true });
      timers.push(setTimeout(end, (dur + 1) * 1000));
      movie.onclick = ev => { ev.stopPropagation(); if (kind === "ed" && !G.end.true) return; end(); };
    });
    timers.forEach(clearTimeout);
    await fadeTo(song, 0, 1200); song.pause();
    movie.classList.add("hidden"); movie.onclick = null;
    imgs.replaceChildren(); roll.getAnimations().forEach(a => a.cancel());
  }
  const escapeHtml = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  // ------------------------------------------------------------ オート・スキップ・UI
  const modeEl = $("#mode-indicator");
  function updateMode() {
    modeEl.textContent = state.auto ? "AUTO" : (state.skipping || state.ctrlSkip) ? "SKIP ▶▶" : "";
    $("#quickmenu [data-act=auto]").classList.toggle("on", state.auto);
    $("#quickmenu [data-act=skip]").classList.toggle("on", state.skipping);
  }
  function setAuto(v) { state.auto = v; if (v) state.skipping = false; updateMode(); if (v && advanceResolve && !typing) { /* 待ちの中で拾う */ } }
  function setSkip(v) { state.skipping = v; if (v) state.auto = false; updateMode(); if (v && typing) typing.finish(); }
  function setUiHidden(v) { state.uiHidden = v; textbox.classList.toggle("noui", v); }

  // ------------------------------------------------------------ セーブ・ロード
  const saves = () => load(SAVE_KEY, {});
  function doSave(slot) {
    if (!snapshot) return;
    const all = saves();
    all[slot] = { ...snapshot, date: new Date().toLocaleString("ja-JP"), thumb: snapshot.cg ? path.cg(snapshot.cg) : (["black", "white"].includes(snapshot.bg) ? "" : path.bg(snapshot.bg)) };
    store(SAVE_KEY, all);
  }
  async function doLoad(slot) {
    const s = saves()[slot];
    if (!s) return false;
    await restore(s);
    return true;
  }
  async function restore(s) {
    state.cancel++;
    closePanel(); hideTitle();
    $("#choices").classList.add("hidden");
    setAuto(false); setSkip(false); state.ctrlSkip = false;
    state.vars = s.vars || {};
    backlog = [];
    layerSp.replaceChildren(); layerCg.replaceChildren(); layerBg.replaceChildren();
    state.skipping = true;
    await showBg(s.bg, "cut");
    if (s.cg) await showCg(s.cg, "cut");
    for (const [ch, sp] of Object.entries(s.sprites || {})) await showSprite(ch, sp.ex, sp.pos, sp.ghost);
    state.skipping = false;
    state.bgm = s.bgm; state.amb = s.amb;
    playBgm(s.bgm || "stop", 600);
    if (s.amb) amb.play(s.amb, path.amb(s.amb), { fade: 800, base: 0.8 }); else amb.stop(400);
    run(s.pc);
  }

  // ------------------------------------------------------------ パネル
  const panel = $("#panel");
  function openPanel(title, body) {
    state.inMenu = true;
    panel.querySelector("h2").textContent = title;
    const b = panel.querySelector(".panel-body"); b.replaceChildren(body);
    panel.classList.remove("hidden");
    b.scrollTop = 0;
    return b;
  }
  function closePanel() {
    const wasOpen = !panel.classList.contains("hidden");
    panel.classList.add("hidden"); state.inMenu = false; musicStopPreview();
    if (wasOpen && !titleEl.classList.contains("hidden") && !bgm.id) playBgm("title", 800);
  }
  panel.querySelector(".panel-close").onclick = ev => { ev.stopPropagation(); closePanel(); };
  const h = (tag, attrs = {}, ...kids) => {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) { if (k.startsWith("on")) el[k] = v; else if (k === "class") el.className = v; else if (k === "style") el.style.cssText = v; else el.setAttribute(k, v); }
    for (const k of kids) el.append(k);
    return el;
  };
  function confirmBox(msg) {
    return new Promise(res => {
      const box = $("#confirm"); box.querySelector("p").textContent = msg; box.classList.remove("hidden");
      $$("button", box).forEach(b => { b.onclick = ev => { ev.stopPropagation(); box.classList.add("hidden"); res(b.dataset.v === "1"); }; });
    });
  }

  function slotsPanel(mode) {
    const all = saves();
    const grid = h("div", { class: "slots" });
    for (let i = 1; i <= 18; i++) {
      const s = all[i];
      const btn = h("button", { class: "slot", onclick: async ev => {
        ev.stopPropagation();
        if (mode === "save") {
          if (s && !(await confirmBox(`スロット${i}に上書きしますか？`))) return;
          doSave(i); slotsPanel("save");
        } else if (s) { await doLoad(i); }
      } },
        h("div", { class: "thumb", style: s && s.thumb ? `background-image:url(${s.thumb})` : "" }),
        h("div", { class: "info" }, h("b", {}, `No.${String(i).padStart(2, "0")}  ${s ? s.date : "―― 空き ――"}`), s ? `${s.name ? s.name + "「" : ""}${(s.text || "").slice(0, 38)}${s.name ? "」" : ""}` : ""));
      grid.appendChild(btn);
    }
    openPanel(mode === "save" ? "セーブ" : "ロード", grid);
  }

  function logPanel() {
    const wrap = h("div");
    for (const e of backlog) {
      const row = h("div", { class: "log-entry" }, h("div", { class: "who" }, e.name || ""), h("div", { class: "what" }, e.text));
      if (e.voice) row.append(h("button", { class: "vbtn", title: "ボイスを再生", onclick: ev => { ev.stopPropagation(); playVoice(e.voice); } }, "▶"));
      wrap.appendChild(row);
    }
    const body = openPanel("ログ", wrap);
    body.scrollTop = body.scrollHeight;
  }

  function configPanel() {
    const row = (label, input, val) => h("div", { class: "cfg-row" }, h("label", {}, label), input, val || "");
    const slider = (key, min, max, step, fmt, after) => {
      const val = h("span", { class: "val" }, fmt(CFG[key]));
      const inp = h("input", { type: "range", min, max, step, value: CFG[key] });
      inp.oninput = () => { CFG[key] = parseFloat(inp.value); val.textContent = fmt(CFG[key]); saveConfig(); after && after(); };
      inp.onclick = ev => ev.stopPropagation();
      return [inp, val];
    };
    const toggle = (key, a, b) => {
      const wrap = h("div", { class: "opt" });
      const mk = (v, t) => { const bt = h("button", { class: CFG[key] === v ? "on" : "", onclick: ev => { ev.stopPropagation(); CFG[key] = v; saveConfig(); $$("button", wrap).forEach(x => x.classList.toggle("on", x === bt)); } }, t); return bt; };
      wrap.append(mk(true, a), mk(false, b));
      return wrap;
    };
    const pct = v => Math.round(v * 100) + "%";
    const refresh = () => { bgm.refresh(); amb.refresh(); voice.refresh(); };
    const body = h("div");
    body.append(
      row("BGM 音量", ...slider("bgm", 0, 1, 0.05, pct, refresh)),
      row("効果音 音量", ...slider("se", 0, 1, 0.05, pct, refresh)),
      row("ボイス 音量", ...slider("voice", 0, 1, 0.05, pct, refresh)),
      row("文字の速さ", ...slider("textSpeed", 0, 100, 5, v => v >= 100 ? "瞬間" : String(v))),
      row("オートの待ち時間", ...slider("autoWait", 0.3, 4, 0.1, v => v.toFixed(1) + "秒")),
      row("スキップ", toggle("skipUnread", "未読も飛ばす", "既読だけ")),
      row("クリックでボイスを", toggle("voiceStop", "止める", "止めない")),
      row("画面", h("div", { class: "opt" }, h("button", { onclick: ev => { ev.stopPropagation(); if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(() => {}); } }, "フルスクリーン切り替え"))),
      row("データ", h("div", { class: "opt" }, h("button", { onclick: async ev => { ev.stopPropagation(); if (await confirmBox("既読・ギャラリー・エンディングの記録をすべて消しますか？")) { localStorage.removeItem(GLOBAL_KEY); location.reload(); } } }, "記録を消す")))
    );
    openPanel("設定", body);
  }

  function galleryPanel() {
    const grid = h("div", { class: "gallery" });
    const ids = (window.GAME_CG_LIST || []);
    for (const id of ids) {
      const open = !!G.cg[id];
      grid.appendChild(h("div", { class: "g" + (open ? "" : " locked"), style: open ? `background-image:url(${path.cg(id)})` : "", onclick: ev => {
        ev.stopPropagation(); if (!open) return;
        const v = $("#viewer"); v.style.backgroundImage = `url(${path.cg(id)})`; v.classList.remove("hidden");
        v.onclick = e2 => { e2.stopPropagation(); v.classList.add("hidden"); };
      } }, open ? "" : "？"));
    }
    const n = ids.filter(id => G.cg[id]).length;
    openPanel(`ギャラリー  ${n} / ${ids.length}`, grid);
  }

  let preview = null;
  function musicStopPreview() { if (preview) { fadeTo(preview, 0, 400).then(() => preview && preview.pause()); preview = null; } }
  function musicPanel() {
    const list = h("div", { class: "tracks" });
    bgm.stop(500);
    META.music.forEach((m, i) => {
      const open = !!G.bgm[m.id];
      const row = h("div", { class: "track" + (open ? "" : " locked"), onclick: ev => {
        ev.stopPropagation(); if (!open) return;
        const was = row.classList.contains("playing");
        musicStopPreview(); $$(".track", list).forEach(t => t.classList.remove("playing"));
        if (was) return;
        const src = m.id.startsWith("song:") ? path.song(m.id.slice(5)) : path.bgm(m.id);
        preview = new Audio(src); preview.loop = !m.id.startsWith("song:"); preview.volume = clamp(CFG.bgm * 1.1); preview.play().catch(() => {});
        row.classList.add("playing");
      } }, h("span", { class: "no" }, String(i + 1).padStart(2, "0")), h("span", { class: "ttl" }, open ? m.title : "？？？"), h("span", { class: "desc" }, open ? m.desc : ""));
      list.appendChild(row);
    });
    openPanel("ミュージック", list);
  }

  function endingsPanel() {
    const list = h("div", { class: "endings" });
    for (const e of META.endings) {
      const open = !!G.end[e.id];
      list.appendChild(h("div", { class: "ending" + (open ? "" : " locked") }, h("span", { class: "k" }, e.label), h("span", { class: "n" }, open ? `「${e.name}」` : "？？？？？")));
    }
    const n = META.endings.filter(e => G.end[e.id]).length;
    if (G.vars.clear_kaho && G.vars.clear_shiori && !G.end.true) list.appendChild(h("p", { style: "color:var(--amber);margin-top:20px;letter-spacing:.1em" }, "4日目の夜に、新しい選択肢が現れるようになりました。"));
    openPanel(`エンディング  ${n} / ${META.endings.length}`, list);
  }

  function aboutPanel() {
    const d = h("div", { class: "about" });
    for (const [k, v, links] of META.staff) {
      d.append(h("h3", {}, k));
      const p = h("div"); p.innerHTML = escapeHtml(v).replace(/\n/g, "<br>");
      for (const [label, url] of links || []) {
        p.append(h("span", { class: "about-sep" }, "・"), h("a", { href: url, target: "_blank", rel: "noopener" }, label));
      }
      d.append(p);
    }
    d.append(h("h3", {}, "遊び方"));
    const p = h("div"); p.innerHTML = "クリック / Enter / Space：次へ　　Ctrl（押している間）：スキップ　　A：オート<br>右クリック：テキスト枠を隠す　　ホイール上 / L：ログ　　Esc：メニューを閉じる<br>セーブは画面右下のメニューから。ブラウザのこのページの保存領域に記録されます。";
    d.append(p);
    if (META.licenses) {
      d.append(h("h2", { class: "about-sec" }, "ライセンス"));
      for (const [k, html] of META.licenses) { d.append(h("h3", {}, k)); const q = h("div"); q.innerHTML = html; d.append(q); }
    }
    openPanel("クレジット", d);
  }

  // ------------------------------------------------------------ タイトル
  const titleEl = $("#title");
  function hideTitle() { titleEl.classList.add("hidden"); }
  async function goTitle() {
    state.cancel++;
    setAuto(false); setSkip(false); state.ctrlSkip = false;
    voice.stop(300); amb.stop(800);
    textbox.classList.add("hidden"); $("#choices").classList.add("hidden");
    layerSp.replaceChildren(); layerCg.replaceChildren(); layerBg.replaceChildren();
    snapshot = null;
    titleEl.querySelector(".title-bg").style.backgroundImage = `url(${G.end.true ? path.cg("cg_true_end") : path.bg("lighthouse_dusk")})`;
    titleEl.classList.remove("hidden");
    const all = saves();
    titleEl.querySelector("[data-act=continue]").disabled = !Object.keys(all).some(k => k !== "q");
    titleEl.querySelector("[data-act=qload]").disabled = !all.q;
    const n = META.endings.filter(e => G.end[e.id]).length;
    titleEl.querySelector(".title-progress").textContent = n ? `エンディング ${n} / ${META.endings.length}` : "";
    playBgm("title", 1500);
  }
  titleEl.addEventListener("click", async ev => {
    const b = ev.target.closest("button"); if (!b) return;
    ev.stopPropagation();
    const act = b.dataset.act;
    if (act === "start") {
      hideTitle(); bgm.stop(1200); state.vars = {}; backlog = [];
      await sleep(600);
      run(LABELS.start);
    } else if (act === "continue") slotsPanel("load");
    else if (act === "qload") { if (saves().q) await doLoad("q"); }
    else if (act === "gallery") galleryPanel();
    else if (act === "music") musicPanel();
    else if (act === "endings") endingsPanel();
    else if (act === "config") configPanel();
    else if (act === "about") aboutPanel();
  });

  // ------------------------------------------------------------ クイックメニュー
  $("#quickmenu").addEventListener("click", async ev => {
    const b = ev.target.closest("button"); if (!b) return;
    ev.stopPropagation();
    const act = b.dataset.act;
    if (act === "log") logPanel();
    else if (act === "auto") setAuto(!state.auto);
    else if (act === "skip") setSkip(!state.skipping);
    else if (act === "qsave") { doSave("q"); flashMsg("クイックセーブしました"); }
    else if (act === "qload") { if (saves().q) await doLoad("q"); else flashMsg("クイックセーブがありません"); }
    else if (act === "save") slotsPanel("save");
    else if (act === "load") slotsPanel("load");
    else if (act === "config") configPanel();
    else if (act === "hide") setUiHidden(true);
    else if (act === "title") { if (await confirmBox("タイトルに戻りますか？")) goTitle(); }
  });
  function flashMsg(t) { modeEl.textContent = t; setTimeout(updateMode, 1500); }

  // ------------------------------------------------------------ 入力
  stage.addEventListener("click", ev => {
    if (!titleEl.classList.contains("hidden") || !$("#movie").classList.contains("hidden")) return;
    if (!$("#choices").classList.contains("hidden")) return;
    userAdvance();
  });
  stage.addEventListener("contextmenu", ev => {
    ev.preventDefault();
    if (state.inMenu) { closePanel(); return; }
    if (titleEl.classList.contains("hidden") && snapshot) setUiHidden(!state.uiHidden);
  });
  stage.addEventListener("wheel", ev => {
    if (state.inMenu || !titleEl.classList.contains("hidden") || !snapshot) return;
    if (ev.deltaY < 0) logPanel();
  }, { passive: true });
  addEventListener("keydown", ev => {
    if (ev.key === "Control") { if (!state.inMenu && snapshot) { state.ctrlSkip = true; updateMode(); if (typing) typing.finish(); } return; }
    if (ev.key === "Escape") { if (state.inMenu) closePanel(); else if (!$("#viewer").classList.contains("hidden")) $("#viewer").classList.add("hidden"); return; }
    if (state.inMenu || !titleEl.classList.contains("hidden")) return;
    if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); if ($("#choices").classList.contains("hidden")) userAdvance(); }
    else if (ev.key === "a" || ev.key === "A") setAuto(!state.auto);
    else if (ev.key === "l" || ev.key === "L") { if (snapshot) logPanel(); }
  });
  addEventListener("keyup", ev => { if (ev.key === "Control") { state.ctrlSkip = false; updateMode(); } });
  addEventListener("blur", () => { state.ctrlSkip = false; updateMode(); });

  // ------------------------------------------------------------ 起動
  $("#boot").addEventListener("click", ev => {
    ev.stopPropagation();
    $("#boot").remove();
    const jump = new URLSearchParams(location.search).get("label");
    if (jump && LABELS[jump] != null) { hideTitle(); run(LABELS[jump]); }
    else goTitle();
  }, { once: true });
  preloadImg(path.bg("lighthouse_dusk"));

  // テスト用：window.NV から状態を見られる
  window.NV = { state, G, CFG, LABELS, run, goTitle, get snapshot() { return snapshot; }, get backlog() { return backlog; } };
})();
