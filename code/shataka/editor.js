"use strict";
// The buttons of the review pages (see editor.py), and the box to correct a
// line: click a swara (Shift+click: up to there), then use the buttons or keys.

const $ = (sel, el = document) => el.querySelector(sel);
let editing = null; // the open box: { dirty, close }

function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (v != null && v !== false) e.setAttribute(k, v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) e.append(kid);
  return e;
}

function status(text, bad = false) {
  const s = $("#status");
  if (!s) return;
  s.textContent = text;
  s.classList.toggle("bad", bad);
}

async function post(path, body) {
  let response;
  try {
    response = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  } catch {
    throw new Error("ಸಂಪಾದಕ ನಿಂತಿದೆ; editor.py ಮತ್ತೆ ಶುರು ಮಾಡಿ / the editor is not running, start editor.py again");
  }
  const data = await response.json();
  if (data.error) throw new Error(data.error);
  return data;
}

// Saves, then shows the page as it now is, at the same place.
let saving = false;
async function save(body) {
  if (saving) return;
  saving = true;
  status("ಉಳಿಸಲಾಗುತ್ತಿದೆ… / saving…");
  try {
    const { left } = await post("/save", { song: SONG.number, ...body });
    sessionStorage.setItem("after", JSON.stringify({ n: SONG.number, block: body.block, y: scrollY, left }));
    editing = null;
    location.reload();
  } catch (error) {
    saving = false;
    status("ಉಳಿಸಲಿಲ್ಲ / not saved: " + error.message, true);
  }
}

function mayLeave() {
  return !editing?.dirty || confirm("ಉಳಿಸದ ತಿದ್ದುಪಡಿ ಬಿಡಬೇಕೆ? / Leave the change you have not saved?");
}
addEventListener("beforeunload", (e) => { if (editing?.dirty) e.preventDefault(); });

function closeBox() {
  editing?.close();
  editing = null;
}

document.addEventListener("click", (e) => {
  const b = e.target.closest("button[data-do]");
  if (!b) return;
  const d = b.dataset;
  if (d.do === "next-open") return nextOpen();
  if (!mayLeave()) return;
  closeBox();
  if (d.do === "edit") return editLine(+d.block);
  if (d.do === "edit-scale") return editScale(d.which, b.closest(".scale-row"));
  if (d.do === "edit-lyric") return editLyric(b.closest(".lyric"));
  const body = { do: d.do };
  if (d.block) Object.assign(body, { block: +d.block, old: SONG.blocks[d.block].text });
  if (d.key) body.key = d.key;
  save(body);
});

// The next open point below the middle of the window, or the first one again.
function nextOpen() {
  const all = [...document.querySelectorAll("[data-open]")];
  const middle = (el) => { const r = el.getBoundingClientRect(); return (r.top + r.bottom) / 2; };
  const next = all.find((el) => middle(el) > innerHeight / 2 + 40) || all[0];
  next?.scrollIntoView({ block: "center" });
}

// ---- the box --------------------------------------------------------------

const LETTERS = { s: "ಸ", r: "ರಿ", g: "ಗ", m: "ಮ", p: "ಪ", d: "ಧ", n: "ನಿ",
                  S: "ಸಾ", R: "ರೀ", G: "ಗಾ", M: "ಮಾ", P: "ಪಾ", D: "ಧಾ", N: "ನೀ" };
const SWARA_KEYS = ["s", "r", "g", "m", "p", "d", "n"];
const isBar = (it) => "bar" in it;
const isLong = (it) => /^[A-Z]$/.test(it.s || "");
const units = (it) => (isLong(it) ? 2 : 1) / (it.u ? 2 : 1);
const bodyOf = (it) => (it.s ? it.s.toLowerCase() : it.dot ? "." : it.rest ? "x" : it.bar);

function lineBox(start, { scale = false, cue = "", was = null, onSave, onClose }) {
  let items = structuredClone(start), at = 0, anchor = 0, cueText = cue;
  const undo = [], me = { dirty: false };
  const range = () => [Math.min(at, anchor), Math.max(at, anchor)];
  const timed = (list = items) => list.filter((it) => !isBar(it));   // arcs count these
  const notes = () => { const [a, z] = range(); return timed(items.slice(a, z + 1)); };

  function change(fn) {
    const before = JSON.stringify(items);
    fn();
    tidy();
    if (JSON.stringify(items) !== before) {
      undo.push(before);
      me.dirty = true;
      show();
    }
    draw();
  }

  // A bar is inside an underline if the same underline runs on both sides of it.
  function tidy() {
    let prev = null;
    items.forEach((it, i) => {
      if (isBar(it)) {
        const next = timed(items.slice(i))[0];
        if (prev?.u && next?.u && !next.sp) it.u = 1; else delete it.u;
      } else {
        if (it.sp && !(it.u && prev?.u)) delete it.sp;
        prev = it;
      }
    });
    const inside = (i) => Math.max(0, Math.min(i, items.length - 1));
    at = inside(at);
    anchor = inside(anchor);
  }

  function insert(what, i) {
    const it = what.startsWith("|") ? { bar: what } : what === "." ? { dot: 1 } : what === "x" ? { rest: 1 } : { s: what };
    if (!isBar(it)) {
      const before = timed(items.slice(0, i)), after = timed(items.slice(i))[0], t = before.length;
      before.forEach((x, k) => { if (x.arc && t < k + x.arc) x.arc += 1; });
      // inside an underline the new note is under it too
      if (before[t - 1]?.u && after?.u && !after.sp) it.u = 1;
    }
    items.splice(i, 0, it);
    at = anchor = i;
  }

  function remove(i) {
    const it = items[i];
    if (!isBar(it)) {
      const list = timed(), t = list.indexOf(it), next = list[t + 1];
      list.slice(0, t).forEach((x, k) => {
        if (x.arc && t < k + x.arc && --x.arc < 2) delete x.arc;
      });
      if (it.arc > 2 && next && !next.arc) next.arc = it.arc - 1;
      if (it.sp && next?.u) next.sp = 1;
    }
    items.splice(i, 1);
  }

  const setBody = (what) => change(() => {
    const it = items[at];
    if (!it) return insert(what, 0);
    if (isBar(it) || what.startsWith("|")) {
      if (isBar(it) && what.startsWith("|")) { it.bar = what; return; }
      const i = at;
      remove(i);
      return insert(what, i);
    }
    const long = isLong(it);
    delete it.s; delete it.dot; delete it.rest;
    if (what === ".") it.dot = 1;
    else if (what === "x") it.rest = 1;
    else it.s = long ? what.toUpperCase() : what;
    if (!it.s) { delete it.o; delete it.n; }
  });

  const toggle = (key, value) => change(() => {
    const list = notes().filter((it) => it.s), all = list.every((it) => it[key] === value);
    list.forEach((it) => { if (all) delete it[key]; else it[key] = value; });
  });
  const mark = (sign) => change(() => {
    const list = notes(), all = list.every((it) => it.g?.includes(sign));
    for (const it of list) {
      const g = (it.g || []).filter((x) => x !== sign);
      if (!all) g.push(sign);
      if (g.length) it.g = g; else delete it.g;
    }
  });
  const long = () => change(() => {
    const list = notes().filter((it) => it.s), all = list.every(isLong);
    list.forEach((it) => { it.s = all ? it.s.toLowerCase() : it.s.toUpperCase(); });
  });
  const underline = () => change(() => {
    const list = notes();
    if (!list.length) return;
    const all = timed(), first = all.indexOf(list[0]), next = all[first + list.length];
    const on = !list.every((it) => it.u);
    list.forEach((it) => { delete it.sp; if (on) it.u = 1; else delete it.u; });
    if (on) {
      if (all[first - 1]?.u) list[0].sp = 1;
      if (next?.u) next.sp = 1;
    }
  });
  const split = () => change(() => {
    const it = notes()[0];
    if (!it) return;
    if (it.sp) delete it.sp; else it.sp = 1;    // tidy() drops it where it means nothing
  });
  const arc = () => change(() => {
    const list = notes();
    if (list[0]?.arc) delete list[0].arc;
    else if (list.length > 1) list[0].arc = list.length;
  });
  // The chosen syllables one swara along, pushing those in the way, up to the
  // next swara without one.
  const shift = (by) => change(() => {
    const list = timed(), mine = notes();
    if (!mine.length) return;
    let first = list.indexOf(mine[0]), last = first + mine.length - 1;
    const pick = [first + by, last + by];
    if (by > 0) while (list[last + 1]?.w) last += 1;
    else while (list[first - 1]?.w) first -= 1;
    if (!list[by > 0 ? last + 1 : first - 1]) {
      status("ಜಾಗ ಇಲ್ಲ, ಸಾಲಿನ ತುದಿ / no room, the line ends here", true);
      return;
    }
    status("");
    const run = list.slice(first, last + 1), words = run.map((it) => it.w);
    run.forEach((it) => { delete it.w; });
    words.forEach((w, i) => { if (w) list[first + i + by].w = w; });
    anchor = items.indexOf(list[pick[0]]);
    at = items.indexOf(list[pick[1]]);
  });
  const drop = () => change(() => {
    const [a, z] = range();
    for (let i = z; i >= a; i--) if (items[i]) remove(i);
    at = anchor = a;
  });
  const back = () => {
    if (!undo.length) return;
    items = JSON.parse(undo.pop());
    me.dirty = undo.length > 0 || cueText !== cue;
    tidy();
    draw();
    show();
  };

  const strip = h("div", { class: "strip", tabindex: "0", "aria-label": "ಸ್ವರಗಳು / swaras" });
  const shown = h("div", { class: "shown" });
  const syllable = h("input", { "aria-label": "ಅಕ್ಷರ / syllable", lang: "kn", autocomplete: "off" });
  let before = null;     // the line when the syllable box was entered, for undo
  syllable.addEventListener("focus", () => { before = JSON.stringify(items); });
  syllable.addEventListener("input", () => {
    const it = items[at], w = syllable.value.replace(/\s+/g, "");
    if (!it || isBar(it)) return;
    if (before) { undo.push(before); before = null; }
    if (w) it.w = w; else delete it.w;
    me.dirty = true;
    draw(false);
    show();
  });
  syllable.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" || e.isComposing) return;
    e.preventDefault();       // on to the next swara
    const next = items.findIndex((it, i) => i > at && !isBar(it));
    if (next < 0) return;
    at = anchor = next;
    before = JSON.stringify(items);
    draw();
    syllable.select();
  });

  const lit = [];             // [button, when it is on]
  const btn = (label, title, fn, on) => {
    const b = h("button", { type: "button", title, onclick: () => { fn(); strip.focus({ preventScroll: true }); } }, label);
    if (on) lit.push([b, on]);
    return b;
  };
  const every = (test) => () => notes().length > 0 && notes().every(test);

  function draw(fill = true) {
    let sum = 0;
    const [a, z] = range();
    const cells = items.map((it, i) => {
      const onclick = (e) => { at = i; if (!e.shiftKey) anchor = i; draw(); strip.focus({ preventScroll: true }); };
      const cls = "k" + (i >= a && i <= z ? " sel" : "") + (it.sp ? " gap" : "");
      if (isBar(it)) {
        const n = scale || !sum ? "" : String(sum);
        sum = 0;
        return h("span", { class: cls + " bar", onclick }, h("span", { class: "gk" }),
                 h("b", { class: it.u ? "u" : "" }, it.bar === "||" ? "॥" : "।"), h("i", {}, n));
      }
      sum += units(it);
      const letter = it.s ? LETTERS[it.s] + (it.n ? "₀₁₂₃"[it.n] : "") : it.rest ? "×" : ".";
      const marks = (it.g || []).join("").replace("⌒", "←⌒").replace("ˇ", "∨") + (it.arc ? "⌒" + it.arc : "");
      return h("span", { class: cls, onclick }, h("span", { class: "gk" }, marks),
               h("b", { class: (it.o > 0 ? "o1" : it.o < 0 ? "m1" : "") + (it.u ? " u" : "") }, letter), h("i", {}, it.w || ""));
    });
    if (!scale && sum) cells.push(h("span", { class: "k bar" }, h("span", { class: "gk" }), h("b", {}, "\u00a0"), h("i", {}, String(sum))));
    strip.replaceChildren(...cells);
    const one = items[at];
    syllable.disabled = !one || isBar(one);
    if (fill) syllable.value = one?.w || "";
    for (const [b, on] of lit) b.classList.toggle("on", Boolean(on()));
  }

  let asked = 0;
  async function show() {
    const mine = ++asked;
    let got;
    try { got = await post("/preview", { items, scale, cue: cueText }); } catch (error) { got = { error }; }
    if (mine !== asked) return;
    if (got.error) shown.textContent = got.error.message;
    else shown.innerHTML = got.html;
  }

  const move = (by, keep) => {
    at = Math.max(0, Math.min(at + by, items.length - 1));
    if (!keep) anchor = at;
    draw();
  };
  strip.addEventListener("keydown", (e) => {
    const k = e.key;
    if ((e.ctrlKey || e.metaKey) && k.toLowerCase() === "z") { e.preventDefault(); return back(); }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const keys = { ArrowLeft: () => move(-1, e.shiftKey), ArrowRight: () => move(1, e.shiftKey), l: long, u: underline,
                   "'": () => toggle("o", 1), ",": () => toggle("o", -1), "~": () => mark("∼"),
                   Delete: drop, Backspace: drop, Enter: () => syllable.focus() };
    for (const w of [...SWARA_KEYS, "."]) keys[w] = () => setBody(w);
    if (!scale) for (const w of ["x", "|"]) keys[w] = () => setBody(w);
    if (!keys[k]) return;
    e.preventDefault();
    keys[k]();
  });

  const same = (what) => () => Boolean(items[at]) && bodyOf(items[at]) === what;
  const row = (...kids) => h("div", { class: "tools" }, ...kids.flat());
  const cueBox = h("input", { class: "cue", lang: "kn", "aria-label": "ಸಾಲಿನ ಕೊನೆಯ ಮಾತು / words after the line" });
  cueBox.value = cueText;
  cueBox.addEventListener("input", () => { cueText = cueBox.value; me.dirty = true; show(); });

  const box = h("div", { class: "ed" }, strip,
    row(SWARA_KEYS.map((k) => btn(LETTERS[k], `ಈ ಸ್ವರಕ್ಕೆ ಬದಲಿಸಿ / change to this swara (${k})`, () => setBody(k), same(k))),
        btn(".", "ಒಂದು ಮಾತ್ರೆ ಎಳೆ, ಪುಸ್ತಕದ ೀ / hold one unit (.)", () => setBody("."), same(".")),
        scale ? [] : [btn("×", "ವಿರಾಮ / rest (x)", () => setBody("x"), same("x")),
                      btn("।", "bar (|)", () => setBody("|"), same("|")),
                      btn("॥", "double bar", () => setBody("||"), same("||"))]),
    row(btn("ದೀರ್ಘ", "ಸ ↔ ಸಾ / short or long (l)", long, every(isLong)),
        btn("ತಾರ ˙", "ಮೇಲೆ ಚುಕ್ಕೆ / dot above (')", () => toggle("o", 1), every((it) => it.o > 0)),
        btn("ಮಂದ್ರ .", "ಕೆಳಗೆ ಚುಕ್ಕೆ / dot below (,)", () => toggle("o", -1), every((it) => it.o < 0)),
        scale ? [1, 2, 3].map((n) => btn("₀₁₂₃"[n], "ಸ್ವರಸ್ಥಾನ / which variety", () => toggle("n", n), every((it) => it.n === n)))
          : [btn("ಗೆರೆ", "ಆರಿಸಿದ ಸ್ವರಗಳ ಕೆಳಗೆ ಗೆರೆ / underline the chosen swaras (u)", underline, every((it) => it.u)),
             btn("ಗೆರೆ ಒಡೆ", "ಇಲ್ಲಿಂದ ಹೊಸ ಗೆರೆ, ಮತ್ತೆ ಒತ್ತಿದರೆ ಹಿಂದಿನದಕ್ಕೆ ಸೇರುತ್ತದೆ / a new underline from here; again to join it", split, () => notes()[0]?.sp),
             btn("ಕಮಾನು ⌒", "ಆರಿಸಿದ ಸ್ವರಗಳ ಮೇಲೆ, ಮತ್ತೆ ಒತ್ತಿದರೆ ಹೋಗುತ್ತದೆ / arc over the chosen swaras; again to remove", arc, () => notes()[0]?.arc),
             btn("←⌒", "ಹಿಂದಿನ ಸಾಲಿನಿಂದ ಬರುವ ಕಮಾನು / arc coming from the line before", () => mark("⌒"), every((it) => it.g?.includes("⌒"))),
             btn("∼", "ಕಂಪಿತ / kampita (~)", () => mark("∼"), every((it) => it.g?.includes("∼"))),
             btn("∨", "ಪುಸ್ತಕದ ˇ ಗುರುತು / the book's ˇ sign", () => mark("ˇ"), every((it) => it.g?.includes("ˇ")))]),
    row(btn("+ ಮುಂಚೆ", "ಮುಂಚೆ ಒಂದು ಸ್ವರ ಸೇರಿಸಿ / add a swara before", () => change(() => insert("s", range()[0]))),
        btn("+ ನಂತರ", "ನಂತರ ಒಂದು ಸ್ವರ ಸೇರಿಸಿ / add a swara after", () => change(() => insert("s", items.length ? range()[1] + 1 : 0))),
        btn("ಅಳಿಸಿ", "ಆರಿಸಿದ್ದನ್ನು ಅಳಿಸಿ / delete (Delete)", drop),
        btn("↶ ಹಿಂದಕ್ಕೆ", "undo (Ctrl+Z)", back)),
    scale ? null : row(h("span", {}, "ಅಕ್ಷರ"), syllable,
        btn("← ಅಕ್ಷರಗಳು", "ಆರಿಸಿದ ಅಕ್ಷರಗಳು ಒಂದು ಸ್ವರ ಎಡಕ್ಕೆ / the chosen syllables one swara left", () => shift(-1)),
        btn("ಅಕ್ಷರಗಳು →", "ಆರಿಸಿದ ಅಕ್ಷರಗಳು ಒಂದು ಸ್ವರ ಬಲಕ್ಕೆ / the chosen syllables one swara right", () => shift(1)),
        h("span", {}, "ಸಾಲಿನ ಕೊನೆಯ ಮಾತು"), cueBox),
    shown,
    h("div", { class: "do" },
      h("button", { type: "button", class: "yes", onclick: () => onSave(items, cueText) }, "✓ ಉಳಿಸಿ, ನೋಡಿ ಆಗಿದೆ / Save as checked"),
      h("button", { type: "button", onclick: () => { if (mayLeave()) closeBox(); } }, "ಬೇಡ / Cancel"),
      was && h("button", { type: "button", class: "undo", onclick: () => change(() => { items = structuredClone(was); }) }, "ಮೊದಲು ಇದ್ದಂತೆ / as first typed")),
    h("p", { class: "hint" }, "ಒಂದು ಸ್ವರವನ್ನು ಒತ್ತಿ; ಹಲವು ಬೇಕಾದರೆ Shift ಹಿಡಿದು ಕೊನೆಯದನ್ನು ಒತ್ತಿ. "
      + (scale ? "" : "ಕಂಬದ ಕೆಳಗಿನ ಅಂಕಿ ಆ ಭಾಗದ ಮಾತ್ರೆ. ") + "/ Click a swara; Shift+click another to choose all between."
      + (scale ? "" : " The number under a bar is the units before it.")));
  me.close = () => { box.remove(); onClose?.(); };
  editing = me;
  draw();
  show();
  return box;
}

// The line's scan is moved above the box, at full width, while it is open.
function editLine(number) {
  const b = SONG.blocks[number], row = $("#b" + number), cell = $(".read", row), scan = $(".scan", row), img = $("img", scan);
  const hide = [...cell.children].filter((e) => !e.classList.contains("doubt-text"));
  const box = lineBox(b.line, {
    cue: b.cue, was: b.was,
    onSave: (items, cue) => save({ do: "edit", block: number, old: b.text, items, cue }),
    onClose: () => {
      hide.forEach((e) => { e.style.display = ""; });
      scan.append(img);
      scan.style.display = "";
      cell.colSpan = 1;
      row.classList.remove("editing");
    },
  });
  hide.forEach((e) => { e.style.display = "none"; });
  scan.style.display = "none";
  cell.colSpan = 2;
  cell.prepend(img);
  cell.append(box);
  row.classList.add("editing");
  $(".strip", box).focus({ preventScroll: true });
  row.scrollIntoView({ block: "nearest" });
}

function editScale(which, row) {
  const { line, text } = SONG.scales[which];
  const box = lineBox(line, { scale: true, onSave: (items) => save({ do: "scale", which, old: text, items }) });
  row.after(box);
  $(".strip", box).focus({ preventScroll: true });
}

function editLyric(div) {
  const heading = div.dataset.heading, text = h("textarea", { lang: "kn", spellcheck: "false", "aria-label": heading });
  text.value = SONG.lyrics[heading].map((v) => v.join("\n")).join("\n\n");
  text.rows = text.value.split("\n").length + 1;
  const box = h("div", { class: "ed" }, h("b", {}, heading), text,
    h("p", { class: "hint" }, "ಚರಣಗಳ ನಡುವೆ ಒಂದು ಖಾಲಿ ಸಾಲು / an empty line between verses"),
    h("div", { class: "do" },
      h("button", { type: "button", class: "yes", onclick: () => save({ do: "lyric", heading, text: text.value }) }, "✓ ಉಳಿಸಿ / Save"),
      h("button", { type: "button", onclick: () => { if (mayLeave()) closeBox(); } }, "ಬೇಡ / Cancel")));
  editing = { dirty: false, close: () => box.remove() };
  text.addEventListener("input", () => { editing.dirty = true; });
  div.after(box);
  text.focus();
}

// ---- when the page opens --------------------------------------------------

const after = JSON.parse(sessionStorage.getItem("after") || "null");
sessionStorage.removeItem("after");
if (after && typeof SONG !== "undefined" && after.n === SONG.number) {
  scrollTo(0, after.y);
  if (after.block != null) $("#b" + after.block)?.scrollIntoView({ block: "nearest" });
  status("✓ ಉಳಿಸಿದೆ / saved" + (after.left ? ` (⚠ ${after.left})` : ""));
}

const only = $("#only-open");
if (only) {
  const apply = () => document.querySelectorAll(".list tr").forEach((tr) => {
    tr.hidden = only.checked && Boolean($("td", tr)) && !tr.classList.contains("doubt");
  });
  only.checked = localStorage.getItem("shataka-only-open") === "1";
  only.addEventListener("change", () => { localStorage.setItem("shataka-only-open", only.checked ? "1" : ""); apply(); });
  apply();
}
