"use strict";
// The offline editor (see server.py). One tab for the lyrics, one per SSP
// piece and one per Shivkumar notation. Click a cell to change it in the box
// at the bottom right; each line shows below it as the site will show it.

const FILE = document.body.dataset.file;
const $ = (sel, el = document) => el.querySelector(sel);

function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "value") e.value = v;
    else if (v === true) e.setAttribute(k, "");
    else if (v !== false && v != null) e.setAttribute(k, v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) e.append(kid.nodeType ? kid : String(kid));
  return e;
}

const SWARAS = { s: "ಸ", r: "ರಿ", g: "ಗ", m: "ಮ", p: "ಪ", d: "ದ", n: "ನಿ",
                 S: "ಸಾ", R: "ರೀ", G: "ಗಾ", M: "ಮಾ", P: "ಪಾ", D: "ದಾ", N: "ನೀ" };
const who = $("#who");
who.value = localStorage.getItem("checker") || "";
who.addEventListener("input", () => localStorage.setItem("checker", who.value.trim()));
const today = () => new Date().toISOString().slice(0, 10);

function status(message, bad = false) {
  const s = $("#status");
  s.textContent = message;
  s.classList.toggle("bad", bad);
}

async function api(path, body) {
  const response = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" },
                                              body: JSON.stringify(body) } : {});
  const data = await response.json();
  if (!response.ok || data.error) throw new Error(data.error || response.statusText);
  return data;
}

// Same rule as checking.py: a section starts at a heading, or at the first
// line if that comes before any heading.
function sectionStarts(blocks) {
  const starts = [];
  blocks.forEach((b, i) => {
    if ("heading" in b || (!starts.length && ("line" in b || "notes" in b))) starts.push(i);
  });
  return starts;
}

function checkToggle(checks, key, onChange) {
  const box = h("input", { type: "checkbox" });
  box.checked = Boolean(checks[key]);
  const note = h("small", {});
  const show = () => { note.textContent = checks[key] ? `${checks[key].by} ${checks[key].on}` : ""; };
  show();
  box.addEventListener("change", () => {
    if (box.checked) {
      const by = who.value.trim();
      if (!by) {
        alert("ಮೊದಲು ಮೇಲೆ ನಿಮ್ಮ ಹೆಸರು ಬರೆಯಿರಿ.\nPlease write your name at the top first.");
        box.checked = false;
        who.focus();
        return;
      }
      checks[key] = { by, on: today() };
    } else {
      delete checks[key];
    }
    show();
    onChange();
  });
  return h("label", { class: "check", title: "ಈ ಭಾಗವನ್ನು ಮೂಲದೊಂದಿಗೆ ಹೋಲಿಸಿ ನೋಡಲಾಗಿದೆ / checked against the source" },
           box, "ಪರಿಶೀಲಿಸಲಾಗಿದೆ ✓", note);
}

// ---- tabs and panes -------------------------------------------------------

const panes = [];

function addPane(label, build) {
  const tab = h("button", { type: "button", role: "tab" }, label);
  const save = h("button", { type: "button", class: "save", disabled: true }, "ಉಳಿಸಿ / Save");
  const body = h("div", {});
  const el = h("section", { class: "pane", hidden: true }, h("div", { class: "pane-tools" }, save), body);
  const pane = { tab, el, body, dirty: false, save: null };
  pane.setDirty = (dirty) => {
    pane.dirty = dirty;
    tab.classList.toggle("dirty", dirty);
    save.disabled = !dirty;
  };
  save.addEventListener("click", async () => {
    save.disabled = true;
    status("ಉಳಿಸಲಾಗುತ್ತಿದೆ… / saving…");
    try {
      await pane.save();
      pane.setDirty(false);
      status(`ಉಳಿಸಲಾಗಿದೆ ${new Date().toLocaleTimeString()} — the page is rebuilt`);
    } catch (error) {
      save.disabled = false;
      status(`ಉಳಿಸಲಾಗಲಿಲ್ಲ / not saved: ${error.message}`, true);
    }
  });
  tab.addEventListener("click", () => show(pane));
  $("#tabs").append(tab);
  $("#panes").append(el);
  panes.push(pane);
  build(pane);
  return pane;
}

function show(pane) {
  for (const p of panes) {
    p.el.hidden = p !== pane;
    p.tab.setAttribute("aria-selected", String(p === pane));
  }
  closeInspector();
}

window.addEventListener("beforeunload", (event) => {
  if (panes.some((p) => p.dirty)) event.preventDefault();
});

// ---- lyrics ---------------------------------------------------------------

function lyricsPane(pane, lyrics) {
  const checks = lyrics.checks || (lyrics.checks = {});
  const grid = h("div", { class: "lyr" });
  for (const [en, kn] of [["Pallavi", "ಪಲ್ಲವಿ"], ["Anupallavi", "ಅನುಪಲ್ಲವಿ"], ["Charanam", "ಚರಣ"]]) {
    grid.append(h("h3", {}, `${kn} / ${en}`));
    for (const column of [en + "_kannada", en]) {
      const kannada = column.endsWith("_kannada");
      const text = h("textarea", { lang: kannada ? "kn" : "en", spellcheck: "false",
                                   rows: Math.max(4, (lyrics.columns[column] || "").split("\n").length + 1) });
      text.value = lyrics.columns[column] || "";
      text.addEventListener("input", () => { lyrics.columns[column] = text.value; pane.setDirty(true); });
      grid.append(h("div", {}, h("div", { class: "blk-tools" }, kannada ? "ಕನ್ನಡ" : "English",
                                 checkToggle(checks, column, () => pane.setDirty(true))), text));
    }
  }
  pane.body.append(h("p", { class: "hint" }, "Saved to ", lyrics.source === "db" ? "songlyrics.db" : "notations.json",
                     ". ಚರಣಗಳ ನಡುವೆ ಒಂದು ಖಾಲಿ ಸಾಲು / a blank line between verses."), grid);
  pane.save = () => api("/_api/save", { kind: "lyrics", file: FILE, columns: lyrics.columns, checks });
}

// ---- notation -------------------------------------------------------------

let inspected = null;          // { editor, bi, ii }

function closeInspector() {
  inspected = null;
  $("#inspector").hidden = true;
  document.querySelectorAll(".chip.sel").forEach((c) => c.classList.remove("sel"));
}
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeInspector(); });

class NotationEditor {
  constructor(pane, kind, data, extra) {
    Object.assign(this, { pane, kind, data, extra, previews: [], chipRows: [], timer: null });
    this.list = h("div", {});
    if (kind === "ssp") {
      const pages = data.source.pages.map((page, n) =>
        h("img", { src: `/_api/pdf?id=${encodeURIComponent(data.id)}&n=${n}`, alt: `PDF page ${page}`, loading: "lazy" }));
      const pdf = h("div", { class: "pdf" });
      const zoom = h("button", { type: "button", onclick: () => pdf.classList.toggle("zoom") }, "🔍 ದೊಡ್ಡದು / zoom");
      pdf.append(h("div", { class: "pdf-tools" }, zoom), ...pages);
      pane.body.append(h("p", { class: "hint" }, `${data.id} · ${data.type} · ${data.tala} · ${data.composer} · `,
                           `PDF ${data.source.pdf} p. ${data.source.pages.join(", ")}`),
                       h("div", { class: "two" }, pdf, this.list));
    } else {
      pane.body.append(h("p", { class: "hint" }, `code/kannada/${extra.name}.json`), this.list);
    }
    pane.save = () => {
      const sent = JSON.parse(JSON.stringify(data));
      if (sent.checks && !Object.keys(sent.checks).length) delete sent.checks;
      return api("/_api/save", kind === "ssp" ? { kind, file: FILE, data: sent }
                                              : { kind, file: FILE, name: extra.name, data: sent });
    };
    this.render();
  }

  items(block) { return block.line || block.fix || block.notes || null; }

  verseKeys(block) {
    const n = Math.max(1, (block.verses || []).length);
    return Array.from({ length: n }, (_, i) => (i ? String(i + 1) : ""));
  }

  changed(bi, rebuild = false) {
    this.pane.setDirty(true);
    if (rebuild) this.render();
    else if (bi != null && this.chipRows[bi]) this.fillChips(bi);
    this.schedulePreview();
  }

  render() {
    const { data, kind } = this;
    this.list.replaceChildren();
    this.previews = [];
    this.chipRows = [];
    const starts = sectionStarts(data.blocks);
    data.checks = data.checks || {};
    data.blocks.forEach((block, bi) => {
      const box = h("div", { class: "blk" });
      const tools = h("div", { class: "blk-tools" });
      const section = starts.indexOf(bi);
      const move = (step) => {
        const to = bi + step;
        if (to < 0 || to >= data.blocks.length) return;
        [data.blocks[bi], data.blocks[to]] = [data.blocks[to], data.blocks[bi]];
        this.changed(null, true);
      };
      const remove = () => {
        if (!confirm("ಈ ಸಾಲನ್ನು ಅಳಿಸಬೇಕೆ? / Delete this block?")) return;
        data.blocks.splice(bi, 1);
        closeInspector();
        this.changed(null, true);
      };
      const addLine = () => {
        const line = kind === "ssp" ? { page: block.page || data.source.pages[0], line: [{ s: "s" }] }
                                    : { label: "", notes: [{ s: "ಸ", e: "s" }] };
        data.blocks.splice(bi + 1, 0, line);
        this.changed(null, true);
      };
      const addHeading = () => {
        const name = prompt("ಶೀರ್ಷಿಕೆ / heading (e.g. caraṇam)");
        if (!name) return;
        data.blocks.splice(bi + 1, 0, kind === "ssp" ? { heading: name } : { heading: name, heading_en: name });
        this.changed(null, true);
      };
      const buttons = [h("button", { type: "button", title: "move up", onclick: () => move(-1) }, "↑"),
                       h("button", { type: "button", title: "move down", onclick: () => move(1) }, "↓"),
                       h("button", { type: "button", onclick: addLine }, "+ ಸಾಲು"),
                       h("button", { type: "button", onclick: addHeading }, "+ ಶೀರ್ಷಿಕೆ"),
                       h("button", { type: "button", onclick: remove }, "ಅಳಿಸಿ")];
      if ("heading" in block) {
        const input = h("input", { class: "heading", value: block.heading, lang: kind === "ssp" ? "en" : "kn" });
        input.addEventListener("input", () => { block.heading = input.value; this.changed(bi); });
        tools.append(input);
        if (kind === "shiv") {
          const english = h("input", { class: "heading", value: block.heading_en || "", lang: "en" });
          english.addEventListener("input", () => { block.heading_en = english.value; this.changed(bi); });
          tools.append(english);
        }
        tools.append(...buttons);
      } else if ("note" in block) {
        const input = h("input", { class: "heading", value: block.note, style: "width:100%" });
        input.addEventListener("input", () => { block.note = input.value; this.changed(bi); });
        tools.append("ಟಿಪ್ಪಣಿ:", input);
      } else if ("errata" in block) {
        tools.append(`✍ ${block.errata} SSP (1904)`);
      } else if (this.items(block)) {
        if (kind === "ssp" && "line" in block) {
          const verses = h("input", { value: (block.verses || []).join(","), title: "verse labels, comma separated" });
          verses.addEventListener("change", () => {
            const labels = verses.value.split(",").map((v) => v.trim());
            if (labels.length > 1) block.verses = labels; else delete block.verses;
            this.changed(null, true);
          });
          tools.append(`ಸಾಲು ${bi}`, h("span", {}, " ಚರಣಗಳು:"), verses);
        } else if (kind === "shiv") {
          const label = h("input", { value: block.label || "", title: "line label" });
          label.addEventListener("input", () => { block.label = label.value; this.changed(bi); });
          tools.append("ಸಾಲು", label);
        }
        tools.append(...buttons);
      }
      if (section >= 0) {
        tools.append(checkToggle(data.checks, String(section), () => this.changed(null)));
      }
      box.append(tools);
      if (this.items(block)) {
        const row = h("div", { class: "chips" });
        this.chipRows[bi] = row;
        box.append(row);
        this.fillChips(bi);
      }
      const preview = h("div", { class: "prev" });
      this.previews[bi] = preview;
      box.append(preview);
      this.list.append(box);
    });
    this.schedulePreview(0);
  }

  chipFace(block, it) {
    let swara = "", cls = "chip", gamaka = "", lines = "", sung = "";
    if (this.kind === "shiv") {
      if ("bar" in it) { swara = it.bar; cls += " bar"; }
      else {
        swara = it.s + (it.o === 1 ? "′" : it.o === -1 ? "‚" : "");
        lines = "_".repeat(it.u || 0);
        if (it.g) cls += " group";
        sung = it.w || "";
      }
      return { cls, gamaka, swara, lines, sung };
    }
    if ("s" in it) {
      const octave = it.o > 0 ? "′".repeat(it.o) : it.o < 0 ? "‚".repeat(-it.o) : "";
      swara = (it.pre || "") + (it.acc || "") + (it.jh ? `(${SWARAS[it.jh]})` : "") + SWARAS[it.s] + octave;
      if (it.podi) cls += " podi";
    } else if ("dot" in it) swara = "·";
    else if ("bar" in it) { swara = (it.bar === "||" ? "‖" : "|") + (it.repeat ? "⁞" : ""); cls += " bar"; }
    else if ("tie" in it) swara = "⁐";
    else if ("brace" in it) swara = { open: "↗", close: "↖" }[it.brace] || it.brace;
    else if ("label" in it) swara = it.label;
    else if ("fix" in it) swara = "✍" + it.fix;
    else if ("mark" in it) swara = { segno: "𝄋", "hook-up": "⌐", "hook-down": "¬" }[it.mark] || it.mark;
    else swara = it.x || "?";
    gamaka = (it.g || []).map((g) => (g === "fermata" ? "𝄐" : g)).join(" ");
    lines = "_".repeat(it.u || 0) + (it.sp ? "¦" : "");
    sung = this.verseKeys(block).map((k) => it["kn" + k] || it["w" + k] || "").join(" | ").replace(/^( \| )+$/, "");
    return { cls, gamaka, swara, lines, sung };
  }

  fillChips(bi) {
    const block = this.data.blocks[bi];
    const row = this.chipRows[bi];
    row.replaceChildren();
    this.items(block).forEach((it, ii) => {
      const face = this.chipFace(block, it);
      const selected = inspected && inspected.editor === this && inspected.bi === bi && inspected.ii === ii;
      const chip = h("span", { class: face.cls + (selected ? " sel" : ""), tabindex: "0", title: JSON.stringify(it) },
                     h("span", { class: "g" }, face.gamaka), h("span", { class: "s" }, face.swara),
                     h("span", { class: "u" }, face.lines), h("span", { class: "w" }, face.sung));
      const open = () => this.inspect(bi, ii);
      chip.addEventListener("click", open);
      chip.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
      row.append(chip);
    });
  }

  schedulePreview(delay = 350) {
    clearTimeout(this.timer);
    this.timer = setTimeout(async () => {
      try {
        const result = await api("/_api/preview", { kind: this.kind, data: this.data, name: this.extra && this.extra.name });
        result.kn.forEach((html, i) => {
          if (!this.previews[i]) return;
          const english = result.en && result.en[i] ? `<div class="en" lang="en">${result.en[i]}</div>` : "";
          this.previews[i].innerHTML = `<div class="written" lang="kn">${html}</div>${english}`;
        });
      } catch (error) {
        status(`preview: ${error.message}`, true);
      }
    }, delay);
  }

  // ---- the inspector ----

  inspect(bi, ii) {
    inspected = { editor: this, bi, ii };
    document.querySelectorAll(".chip.sel").forEach((c) => c.classList.remove("sel"));
    const chip = this.chipRows[bi] && this.chipRows[bi].children[ii];
    if (chip) chip.classList.add("sel");
    const box = $("#inspector");
    box.hidden = false;
    box.replaceChildren();
    const block = this.data.blocks[bi];
    const items = this.items(block);
    const it = items[ii];
    const update = () => this.changed(bi);
    box.append(h("h4", {}, `ಸಾಲು ${bi} · ಕೋಶ ${ii + 1}/${items.length}`,
                 h("button", { type: "button", onclick: closeInspector, title: "close (Esc)" }, "✕")));
    if (this.kind === "ssp") this.sspFields(box, block, it, update, bi, ii);
    else this.shivFields(box, block, it, update, bi, ii);

    const blank = () => (this.kind === "ssp" ? { s: it.s || "s" } : { s: "ಸ", e: "s" });
    const act = (label, fn) => h("button", { type: "button", onclick: () => { fn(); this.changed(bi); this.inspect(bi, inspected.ii); } }, label);
    box.append(h("div", { class: "acts" },
      act("◀ ಹಿಂದೆ ಸೇರಿಸಿ", () => { items.splice(ii, 0, blank()); }),
      act("ಮುಂದೆ ಸೇರಿಸಿ ▶", () => { items.splice(ii + 1, 0, blank()); inspected.ii = ii + 1; }),
      act("ನಕಲು", () => { items.splice(ii + 1, 0, JSON.parse(JSON.stringify(it))); inspected.ii = ii + 1; }),
      act("← ಸರಿಸಿ", () => { if (ii > 0) { [items[ii - 1], items[ii]] = [items[ii], items[ii - 1]]; inspected.ii = ii - 1; } }),
      act("ಸರಿಸಿ →", () => { if (ii < items.length - 1) { [items[ii + 1], items[ii]] = [items[ii], items[ii + 1]]; inspected.ii = ii + 1; } }),
      h("button", { type: "button", onclick: () => {
        if (items.length === 1) { alert("ಸಾಲಿನ ಕೊನೆಯ ಕೋಶ / the last cell of a line: delete the line instead"); return; }
        items.splice(ii, 1);
        this.changed(bi);
        this.inspect(bi, Math.min(ii, items.length - 1));
      } }, "ಅಳಿಸಿ")));
  }

  field(box, label, control) {
    box.append(h("div", { class: "row" }, h("span", {}, label), control));
  }

  select(options, value, onchange) {
    const s = h("select", {}, options.map(([v, text]) => h("option", { value: v }, text)));
    s.value = value == null ? "" : String(value);
    s.addEventListener("change", () => onchange(s.value));
    return s;
  }

  text(value, oninput, lang) {
    const t = h("input", { type: "text", value: value || "", lang: lang || null });
    t.addEventListener("input", () => oninput(t.value));
    return t;
  }

  tick(value, onchange) {
    const c = h("input", { type: "checkbox" });
    c.checked = Boolean(value);
    c.addEventListener("change", () => onchange(c.checked));
    return c;
  }

  setOrDelete(it, key, value) {
    if (value === "" || value === false || value == null || value === 0) delete it[key];
    else it[key] = value;
  }

  sspFields(box, block, it, update, bi, ii) {
    const kinds = [["note", "ಸ್ವರ / swara"], ["dot", "· ಕಾಲ"], ["bar", "| ಆವರ್ತ"], ["tie", "⁐"], ["brace", "↗ ↖ { }"],
                   ["label", "1. 2."], ["x", "ಪಠ್ಯ / text"], ["mark", "𝄋 / hook"], ["fix", "✍"]];
    const kindOf = (x) => ("s" in x ? "note" : kinds.map((k) => k[0]).find((k) => k in x) || "x");
    const kind = kindOf(it);
    this.field(box, "ಬಗೆ / kind", this.select(kinds, kind, (k) => {
      const keep = {};
      for (const key of Object.keys(it)) if (/^(w|kn|b)\d*$/.test(key) || key === "u" || key === "g") keep[key] = it[key];
      for (const key of Object.keys(it)) delete it[key];
      Object.assign(it, { note: { s: "s" }, dot: { dot: 1 }, bar: { bar: "|" }, tie: { tie: 1 }, brace: { brace: "open" },
                          label: { label: "1." }, x: { x: "" }, mark: { mark: "segno" }, fix: { fix: "" } }[k]);
      if (k === "note" || k === "dot") Object.assign(it, keep);
      update();
      this.inspect(bi, ii);
    }));
    const set = (key) => (v) => { this.setOrDelete(it, key, v); update(); };
    const num = (key) => (v) => { this.setOrDelete(it, key, Number(v)); update(); };
    if (kind === "note") {
      this.field(box, "ಸ್ವರ", this.select(Object.entries(SWARAS).map(([k, v]) => [k, `${v}  (${k})`]), it.s, set("s")));
      this.field(box, "ಸ್ಥಾಯಿ / octave", this.select([["-2", "ಅನುಮಂದ್ರ (..)"], ["-1", "ಮಂದ್ರ (.)"], ["", "ಮಧ್ಯ"],
                                                     ["1", "ತಾರ (˙)"], ["2", "ಅತಿತಾರ (¨)"]], it.o, num("o")));
      this.field(box, "ಪೊಡಿ / podi", this.tick(it.podi, (v) => { this.setOrDelete(it, "podi", v ? 1 : 0); update(); }));
      this.field(box, "ಮುಂದೆ / before", this.select([["", "—"], ["/", "/ ಏತ್ರಜಾರು"], ["\\", "\\ ಇಱಕ್ಕಜಾರು"]], it.pre, set("pre")));
      this.field(box, "♮ ♭", this.select([["", "—"], ["♮", "♮"], ["♭", "♭"]], it.acc, set("acc")));
      this.field(box, "ಝಂಟ / jhanta", this.select([["", "—"], ...Object.entries(SWARAS).slice(0, 7)], it.jh, set("jh")));
    }
    if (kind === "note" || kind === "dot") {
      this.field(box, "ಕಾಲ ಗೆರೆ / lines", this.select([["", "0"], ["1", "1 _"], ["2", "2 ="], ["3", "3"], ["4", "4"]], it.u, num("u")));
      this.field(box, "ಗೆರೆ ಮುರಿ / new line at", this.select([["", "—"], ["1", "1"], ["2", "2"], ["3", "3"]], it.sp, num("sp")));
      const gms = h("div", { class: "gms" });
      for (const g of [...this.extra.gamakas, "fermata"]) {
        const on = (it.g || []).includes(g);
        gms.append(h("button", { type: "button", "aria-pressed": String(on), title: g, onclick: () => {
          const list = (it.g || []).filter((x) => x !== g);
          if (!on) list.push(g);
          this.setOrDelete(it, "g", list.length ? list : null);
          update();
          this.inspect(bi, ii);
        } }, g === "fermata" ? "𝄐" : g));
      }
      this.field(box, "ಗಮಕ / gamaka", gms);
      for (const k of this.verseKeys(block)) {
        const n = k ? ` ${k}` : "";
        this.field(box, `ಸಾಹಿತ್ಯ${n} (IAST)`, this.text(it["w" + k], set("w" + k), "en"));
        const kannada = this.text(it["kn" + k], set("kn" + k), "kn");
        kannada.placeholder = "ಸ್ವಯಂ / automatic";
        this.field(box, `ಕನ್ನಡ${n} (ತಿದ್ದುಪಡಿ)`, kannada);
        this.field(box, `ಮುದ್ರೆ${n} / bold`, this.tick(it["b" + k], (v) => { this.setOrDelete(it, "b" + k, v ? 1 : 0); update(); }));
      }
    } else if (kind === "bar") {
      this.field(box, "ಗೆರೆ", this.select([["|", "|"], ["||", "‖"]], it.bar, set("bar")));
      this.field(box, "ಪುನರಾವರ್ತನೆ / repeat", this.tick(it.repeat, (v) => { this.setOrDelete(it, "repeat", v ? 1 : 0); update(); }));
    } else if (kind === "brace") {
      this.field(box, "ಕಂಸ", this.select([["open", "↗"], ["close", "↖"], ["{", "{"], ["}", "}"]], it.brace, set("brace")));
    } else if (kind === "mark") {
      this.field(box, "ಚಿಹ್ನೆ", this.select([["segno", "𝄋 segno"], ["hook-up", "hook up"], ["hook-down", "hook down"]], it.mark, set("mark")));
    } else if (kind === "label" || kind === "x" || kind === "fix") {
      this.field(box, "ಪಠ್ಯ / text", this.text(it[kind], (v) => { it[kind] = v; update(); }));
    }
  }

  shivFields(box, block, it, update, bi, ii) {
    const isBar = "bar" in it;
    const set = (key) => (v) => { this.setOrDelete(it, key, v); update(); };
    const num = (key) => (v) => { this.setOrDelete(it, key, Number(v)); update(); };
    this.field(box, "ಬಗೆ / kind", this.select([["note", "ಸ್ವರ / swara"], ["bar", "| ಆವರ್ತ"]], isBar ? "bar" : "note", (k) => {
      for (const key of Object.keys(it)) delete it[key];
      Object.assign(it, k === "bar" ? { bar: "|", e: "|", s: "|" } : { s: "ಸ", e: "s" });
      update();
      this.inspect(bi, ii);
    }));
    if (isBar) {
      this.field(box, "ಗೆರೆ", this.select([["|", "|"], ["||", "||"]], it.bar, (v) => { it.bar = v; it.s = v; it.e = v; update(); }));
      return;
    }
    this.field(box, "ಸ್ವರ (ಕನ್ನಡ)", this.text(it.s, set("s"), "kn"));
    this.field(box, "swara (English)", this.text(it.e, set("e"), "en"));
    this.field(box, "ಸ್ಥಾಯಿ / octave", this.select([["-1", "ಮಂದ್ರ (.)"], ["", "ಮಧ್ಯ"], ["1", "ತಾರ (˙)"]], it.o, num("o")));
    this.field(box, "ಕಾಲ (ಕನ್ನಡ)", this.select([["", "0"], ["1", "1 _"], ["2", "2 ="], ["3", "3"]], it.u, num("u")));
    this.field(box, "kaala (English)", this.select([["", "0"], ["1", "1"], ["2", "2"], ["3", "3"]], it.eu, num("eu")));
    this.field(box, "ಗುಂಪಿನ ಆರಂಭ / group starts", this.tick(it.g, (v) => { this.setOrDelete(it, "g", v ? 1 : 0); update(); }));
    this.field(box, "ಸಾಹಿತ್ಯ (ಕನ್ನಡ)", this.text(it.w, set("w"), "kn"));
    this.field(box, "sahitya (English)", this.text(it.ew, set("ew"), "en"));
  }
}

// ---- start ----------------------------------------------------------------

(async () => {
  try {
    const song = await api(`/_api/song?f=${encodeURIComponent(FILE)}`);
    $("#title").textContent = `${song.title_kn || ""} ${song.title}`;
    let first = null;
    for (const data of song.ssp) {
      const pane = addPane(`ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ ${data.id}`, (p) => { p.editor = new NotationEditor(p, "ssp", data, song); });
      first = first || pane;
    }
    for (const n of song.shiv) {
      const label = song.ssp.length ? "ಪಾಠಾಂತರ" : "ಸ್ವರಲಿಪಿ";
      const pane = addPane(`${label}: ${n.name}`, (p) => { p.editor = new NotationEditor(p, "shiv", n.data, { name: n.name, gamakas: [] }); });
      first = first || pane;
    }
    if (song.lyrics) {
      const pane = addPane("ಸಾಹಿತ್ಯ / Lyrics", (p) => lyricsPane(p, song.lyrics));
      first = first || pane;
    }
    if (first) show(first);
    // #pane,block,cell opens that cell (for testing: #0,1,2).
    const at = location.hash.slice(1).split(",").map(Number);
    if (at.length === 3 && panes[at[0]] && panes[at[0]].editor) {
      show(panes[at[0]]);
      panes[at[0]].editor.inspect(at[1], at[2]);
    }
    else status("ಈ ಪುಟದಲ್ಲಿ ಸಂಪಾದಿಸುವುದಕ್ಕೆ ಏನೂ ಇಲ್ಲ / nothing to edit on this page");
  } catch (error) {
    status(error.message, true);
  }
})();
