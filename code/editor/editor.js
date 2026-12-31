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
  pane.body.append(h("p", { class: "hint" }, "Saved to ", lyrics.source === "db" ? "songlyrics.db" : lyrics.source === "notation" ? "unsung/edited.json" : "notations.json",
                     ". ಚರಣಗಳ ನಡುವೆ ಒಂದು ಖಾಲಿ ಸಾಲು / a blank line between verses."), grid);
  pane.save = () => api("/_api/save", { kind: "lyrics", file: FILE, columns: lyrics.columns, checks });
}

// ---- notation -------------------------------------------------------------

// The selected cells: { editor, bi, ii (the cell last moved to), cells: Set of "bi,ii", anchor: [bi, ii] }.
// One cell opens all its fields; several show the batch buttons.
let inspected = null;

const KEYS_HINT = "Shift+click: ವ್ಯಾಪ್ತಿ / range · Ctrl+click: ಸೇರಿಸಿ, ತೆಗೆ / add, remove · " +
  "↑ ↓ ಸ್ಥಾಯಿ / octave · 1 2 3 ಕಾಲ / kaala · [ ] ಕಾಲ − + · " +
  "s r g m p d n ಸ್ವರ (Shift: ಸಾ ರೀ …) · ← → ಮುಂದಿನ ಕೋಶ (Shift: ಆಯ್ಕೆ ಹೆಚ್ಚಿಸಿ / extend) · " +
  "< > ಸಾಹಿತ್ಯ ಎಡಕ್ಕೆ, ಬಲಕ್ಕೆ / sahitya left, right";
const SWARA_KEYS = "srgmpdnSRGMPDN";

// Shivkumar's English swara for a new letter: "R" → "S", "ṙ" → "ṡ", "P ;" → "S ;".
// Upper or lower case is his speed, so it is kept; a cell with no letter
// takes the case of the nearest swara in the line.
const ENGLISH_SWARA = /^([srgmpdn])(\p{M}*)\s*([;,]?)\s*$/iu;
function englishSwara(old, letter, long, caseNear) {
  const m = ENGLISH_SWARA.exec((old || "").normalize("NFD"));
  const upper = m ? m[1] === m[1].toUpperCase() : caseNear();
  const mark = m ? m[2] : "";
  const tail = long ? ` ${(m && m[3]) || ";"}` : "";
  return ((upper ? letter.toUpperCase() : letter) + mark).normalize("NFC") + tail;
}
function nearCase(items, ii) {
  for (let d = 1; d < items.length; d++) {
    for (const j of [ii - d, ii + d]) {
      const m = items[j] && ENGLISH_SWARA.exec((items[j].e || "").normalize("NFD"));
      if (m) return m[1] === m[1].toUpperCase();
    }
  }
  return true;
}

function closeInspector() {
  inspected = null;
  $("#inspector").hidden = true;
  document.querySelectorAll(".chip.sel").forEach((c) => c.classList.remove("sel"));
}

// Keys act on the selected cells, but not while typing in a box.
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { closeInspector(); return; }
  if (!inspected || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest && e.target.closest("input, select, textarea")) return;
  const ed = inspected.editor;
  if (e.key === "ArrowUp") ed.octave(1);
  else if (e.key === "ArrowDown") ed.octave(-1);
  else if (e.key === "ArrowLeft") ed.moveFocus(-1, e.shiftKey);
  else if (e.key === "ArrowRight") ed.moveFocus(1, e.shiftKey);
  else if (e.key === "1" || e.key === "2" || e.key === "3") ed.kaala(0, Number(e.key) - 1);
  else if (e.key === "[") ed.kaala(-1);
  else if (e.key === "]") ed.kaala(1);
  else if (e.key.length === 1 && SWARA_KEYS.includes(e.key)) ed.swara(e.key);
  else if (e.key === "<" || e.key === ",") ed.shiftSahitya(-1);
  else if (e.key === ">" || e.key === ".") ed.shiftSahitya(1);
  else return;
  e.preventDefault();
});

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
    pane.body.prepend(h("p", { class: "hint keys" }, "⌨ ", KEYS_HINT,
                        kind === "shiv" ? " · ಸ್ವರ: ಕನ್ನಡ ಮತ್ತು English ಎರಡೂ · ಕಾಲ: ಕನ್ನಡ ಮಾತ್ರ" : ""));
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
    } else if ("dot" in it) swara = it.dot === 1 ? "·" : String(it.dot);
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
      const selected = inspected && inspected.editor === this && inspected.cells.has(`${bi},${ii}`);
      const chip = h("span", { class: face.cls + (selected ? " sel" : ""), tabindex: "0", title: JSON.stringify(it) },
                     h("span", { class: "g" }, face.gamaka), h("span", { class: "s" }, face.swara),
                     h("span", { class: "u" }, face.lines), h("span", { class: "w" }, face.sung));
      const open = () => this.inspect(bi, ii);
      chip.addEventListener("click", (e) => this.pick(bi, ii, e));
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

  // ---- selecting several cells ----

  // Every cell of the notation, in order: [bi, ii].
  order() {
    const out = [];
    this.data.blocks.forEach((block, bi) => {
      const items = this.items(block);
      if (items) items.forEach((_, ii) => out.push([bi, ii]));
    });
    return out;
  }

  range(from, to) {
    const all = this.order();
    const at = (c) => all.findIndex(([b, i]) => b === c[0] && i === c[1]);
    const [lo, hi] = [at(from), at(to)].sort((a, b) => a - b);
    return new Set(all.slice(lo, hi + 1).map((c) => c.join(",")));
  }

  // A click: alone it selects one cell; Shift adds the range from the first
  // cell selected, Ctrl (⌘) adds or takes away one cell.
  pick(bi, ii, e) {
    const mine = inspected && inspected.editor === this;
    if (mine && e.shiftKey) this.selectCells(this.range(inspected.anchor, [bi, ii]), inspected.anchor, [bi, ii]);
    else if (mine && (e.ctrlKey || e.metaKey)) {
      const cells = new Set(inspected.cells);
      const key = `${bi},${ii}`;
      if (cells.has(key) && cells.size > 1) cells.delete(key); else cells.add(key);
      this.selectCells(cells, inspected.anchor, [bi, ii]);
    } else this.inspect(bi, ii);
  }

  selectCells(cells, anchor, focus) {
    if (cells.size === 1) {
      const [b, i] = [...cells][0].split(",").map(Number);
      this.inspect(b, i);
      inspected.anchor = anchor;
      return;
    }
    inspected = { editor: this, bi: focus[0], ii: focus[1], cells, anchor };
    this.markSelection();
    this.showBatch();
  }

  markSelection() {
    document.querySelectorAll(".chip.sel").forEach((c) => c.classList.remove("sel"));
    for (const key of inspected.cells) {
      const [b, i] = key.split(",").map(Number);
      const chip = this.chipRows[b] && this.chipRows[b].children[i];
      if (chip) chip.classList.add("sel");
    }
  }

  // ← →: the next cell; with Shift the selection grows or shrinks to it.
  moveFocus(step, extend) {
    const all = this.order();
    const here = all.findIndex(([b, i]) => b === inspected.bi && i === inspected.ii);
    const next = all[here + step];
    if (!next) return;
    if (extend) this.selectCells(this.range(inspected.anchor, next), inspected.anchor, next);
    else this.inspect(next[0], next[1]);
    const chip = this.chipRows[next[0]] && this.chipRows[next[0]].children[next[1]];
    if (chip) chip.scrollIntoView({ block: "nearest" });
  }

  showBatch() {
    const box = $("#inspector");
    box.hidden = false;
    box.replaceChildren();
    const button = (label, title, fn) => h("button", { type: "button", title, onclick: fn }, label);
    box.append(h("h4", {}, `${inspected.cells.size} ಕೋಶಗಳು / cells`,
                 h("button", { type: "button", onclick: closeInspector, title: "close (Esc)" }, "✕")));
    this.field(box, "ಸ್ಥಾಯಿ / octave", h("div", { class: "gms" },
      button("▲ ಮೇಲೆ", "↑", () => this.octave(1)), button("▼ ಕೆಳಗೆ", "↓", () => this.octave(-1))));
    this.field(box, "ಕಾಲ / kaala", h("div", { class: "gms" },
      button("1", "1", () => this.kaala(0, 0)), button("2", "2", () => this.kaala(0, 1)), button("3", "3", () => this.kaala(0, 2)),
      button("− ಕಾಲ", "[", () => this.kaala(-1)), button("+ ಕಾಲ", "]", () => this.kaala(1))));
    this.sahityaButtons(box);
    box.append(h("p", { class: "hint" }, KEYS_HINT));
  }

  // ---- changes to every selected cell ----

  isSwara(it) { return this.kind === "ssp" ? "s" in it : !("bar" in it) && it.s !== "-"; }

  hasKaala(it) { return this.kind === "ssp" ? "s" in it || "dot" in it : !("bar" in it); }

  // fn(cell) changes the cell and says whether it did.
  apply(fn) {
    const touched = new Set();
    for (const key of inspected.cells) {
      const [bi, ii] = key.split(",").map(Number);
      const items = this.items(this.data.blocks[bi]);
      if (items && items[ii] && fn(items[ii], items, ii)) touched.add(bi);
    }
    this.refresh(touched);
  }

  // After a change to the selected cells: redraw their lines and the box.
  refresh(touched) {
    if (!touched.size) return;
    this.pane.setDirty(true);
    for (const bi of touched) this.fillChips(bi);
    this.schedulePreview();
    if (inspected.cells.size === 1) {
      const anchor = inspected.anchor;
      this.inspect(inspected.bi, inspected.ii);
      inspected.anchor = anchor;
    } else {
      this.markSelection();
      this.showBatch();
    }
  }

  octave(step) {
    const [lo, hi] = this.kind === "ssp" ? [-2, 2] : [-1, 1];
    this.apply((it) => {
      if (!this.isSwara(it)) return false;
      const o = Math.max(lo, Math.min(hi, (it.o || 0) + step));
      if (o === (it.o || 0)) return false;
      this.setOrDelete(it, "o", o);
      return true;
    });
  }

  // kaala(step) moves each cell a kaala faster or slower; kaala(0, n) sets it:
  // 0 lines for the first kaala, 1 for the second, 2 for the third. For
  // Shivkumar's notations only the Kannada changes.
  kaala(step, to = null) {
    const hi = this.kind === "ssp" ? 4 : 3;
    this.apply((it) => {
      if (!this.hasKaala(it)) return false;
      const now = it.u || 0;
      const u = to == null ? Math.max(0, Math.min(hi, now + step)) : to;
      if (u === now) return false;
      this.setOrDelete(it, "u", u);
      return true;
    });
  }

  // s r g m p d n: that swara, short; with Shift long (ಸಾ ರೀ …). For
  // Shivkumar's notations the English changes too: the same letter, keeping
  // its case and octave dot; long adds " ;" (or keeps the "," or ";" there).
  swara(key) {
    if (this.kind === "ssp") {
      this.apply((it) => {
        if (!("s" in it) || it.s === key) return false;
        it.s = key;
        return true;
      });
      return;
    }
    const kannada = SWARAS[key];
    const long = key !== key.toLowerCase();
    this.apply((it, items, ii) => {
      if ("bar" in it) return false;
      const e = englishSwara(it.e, key.toLowerCase(), long, () => nearCase(items, ii));
      if (it.s === kannada && it.e === e) return false;
      it.s = kannada;
      it.e = e;
      return true;
    });
  }

  // ---- moving the sahitya ----

  // Each lane is the fields of one line of sahitya, moved together: in SSP the
  // IAST and its Kannada for each verse; in Shivkumar's notations the Kannada
  // and (unless "ಕನ್ನಡ ಮಾತ್ರ" is ticked) his English.
  lanes(block) {
    if (this.kind === "ssp") return this.verseKeys(block).map((k) => ["w" + k, "kn" + k]);
    return localStorage.getItem("shiftKannadaOnly") === "1" ? [["w"]] : [["w"], ["ew"]];
  }

  isSlot(it) { return !("bar" in it) && (this.kind === "shiv" || "s" in it || "dot" in it); }

  // shiftSahitya(±1): the syllables of the selected cells move one cell left or
  // right in their line. One cell selected moves the syllables from it up to
  // the next hold, which takes up the move (or to the end of the line). A hold
  // ("-" or nothing) fills the place left behind. A syllable is never lost: it
  // may only move onto a hold, else nothing moves.
  shiftSahitya(step) {
    const byBlock = new Map();
    for (const key of inspected.cells) {
      const [bi, ii] = key.split(",").map(Number);
      if (!byBlock.has(bi)) byBlock.set(bi, []);
      byBlock.get(bi).push(ii);
    }
    const get = (it, fields) => fields.map((f) => it[f]);
    const put = (it, fields, vals) => fields.forEach((f, n) => (vals[n] == null ? delete it[f] : (it[f] = vals[n])));
    const hold = (vals) => vals.every((v) => v == null || v === "" || v === "-");
    const plan = [];          // [cell, fields, values] to write once all is known to fit
    for (const [bi, chosen] of byBlock) {
      const block = this.data.blocks[bi];
      const items = this.items(block);
      const slots = items.map((_, i) => i).filter((i) => this.isSlot(items[i]));
      const picked = slots.filter((i) => chosen.includes(i)).map((i) => slots.indexOf(i));
      if (!picked.length) continue;
      for (const fields of this.lanes(block)) {
        let at = picked;
        if (inspected.cells.size === 1) {
          let end = at[0] + 1;
          while (end < slots.length - 1 && !hold(get(items[slots[end]], fields))) end++;
          at = slots.slice(at[0], end + 1).map((_, n) => at[0] + n);
        }
        const cells = at.map((n) => items[slots[n]]);
        const edge = step > 0 ? items[slots[at[at.length - 1] + 1]] : items[slots[at[0] - 1]];
        const vals = cells.map((it) => get(it, fields));
        if (vals.every(hold)) continue;
        const leaving = step > 0 ? vals[vals.length - 1] : vals[0];
        let filler = leaving;
        if (!hold(leaving)) {
          if (!edge || !hold(get(edge, fields))) {
            status(`ಸಾಲು ${bi}: ${step > 0 ? "ಬಲಕ್ಕೆ" : "ಎಡಕ್ಕೆ"} ಜಾಗವಿಲ್ಲ — the syllable "${leaving.find((v) => v) || ""}" ` +
                   `would land on another syllable or leave the line; nothing moved`, true);
            return;
          }
          filler = get(edge, fields);
          plan.push([edge, fields, leaving]);
        }
        const moved = step > 0 ? [filler, ...vals.slice(0, -1)] : [...vals.slice(1), filler];
        cells.forEach((it, n) => plan.push([it, fields, moved[n]]));
      }
      plan.touched = (plan.touched || new Set()).add(bi);
    }
    for (const [it, fields, vals] of plan) put(it, fields, vals);
    status(plan.length ? `ಸಾಹಿತ್ಯ ${step > 0 ? "ಬಲಕ್ಕೆ →" : "← ಎಡಕ್ಕೆ"}` : "ಸಾಹಿತ್ಯವಿಲ್ಲ / no sahitya here");
    this.refresh(plan.length ? plan.touched : new Set());
  }

  sahityaButtons(box) {
    const button = (label, title, fn) => h("button", { type: "button", title, onclick: fn }, label);
    const row = h("div", { class: "gms" },
      button("← ಎಡಕ್ಕೆ", "<", () => this.shiftSahitya(-1)), button("ಬಲಕ್ಕೆ →", ">", () => this.shiftSahitya(1)));
    if (this.kind === "shiv") {
      const only = h("input", { type: "checkbox", checked: localStorage.getItem("shiftKannadaOnly") === "1",
                                onchange: (e) => localStorage.setItem("shiftKannadaOnly", e.target.checked ? "1" : "0") });
      row.append(h("label", { title: "English sahitya stays where it is" }, only, " ಕನ್ನಡ ಮಾತ್ರ"));
    }
    this.field(box, "ಸಾಹಿತ್ಯ ಸರಿಸಿ", row);
  }

  // ---- the inspector ----

  inspect(bi, ii) {
    inspected = { editor: this, bi, ii, cells: new Set([`${bi},${ii}`]), anchor: [bi, ii] };
    this.markSelection();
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
    this.sahityaButtons(box);
    box.append(h("p", { class: "hint" }, KEYS_HINT));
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

// The page title, Kannada and English: ✎ opens two boxes; saving writes
// code/curation.json and rebuilds the page.
function titleEditor(song) {
  const shown = $("#title");
  const kn = h("input", { lang: "kn", value: song.title_kn || "", placeholder: "ಕನ್ನಡ ಶೀರ್ಷಿಕೆ", style: "width:16em" });
  const en = h("input", { lang: "en", value: song.title, placeholder: "English title", style: "width:16em" });
  const form = h("span", { class: "title-form", hidden: true });
  const show = () => { shown.textContent = `${song.title_kn || ""} ${song.title}`; };
  const save = async () => {
    status("ಉಳಿಸಲಾಗುತ್ತಿದೆ… / saving…");
    try {
      await api("/_api/save", { kind: "title", file: FILE, title: en.value, title_kn: kn.value });
      song.title = en.value.trim();
      song.title_kn = kn.value.trim();
      show();
      form.hidden = true;
      shown.hidden = edit.hidden = false;
      status(`ಶೀರ್ಷಿಕೆ ಉಳಿಸಲಾಗಿದೆ — the page is rebuilt; lists and search change at the next full build`);
    } catch (error) {
      status(error.message, true);
    }
  };
  const cancel = () => {
    kn.value = song.title_kn || "";
    en.value = song.title;
    form.hidden = true;
    shown.hidden = edit.hidden = false;
  };
  for (const box of [kn, en]) box.addEventListener("keydown", (e) => {
    if (e.key === "Enter") save();
    if (e.key === "Escape") { e.stopPropagation(); cancel(); }
  });
  form.append(kn, en, h("button", { type: "button", onclick: save }, "ಉಳಿಸಿ / Save"),
              h("button", { type: "button", onclick: cancel }, "ರದ್ದು / Cancel"));
  const edit = h("button", { type: "button", title: "ಶೀರ್ಷಿಕೆ ಬದಲಿಸಿ / change the title",
                             onclick: () => { form.hidden = false; shown.hidden = edit.hidden = true; kn.focus(); } }, "✎");
  shown.after(edit, form);
  show();
}

// The ragas of the song: dasara padas are sung in many, so more can be added.
// "+" takes a raga of the site from the list, or a new one as "ಕಲ್ಯಾಣಿ · Kalyani".
function ragaEditor(song) {
  const label = (r) => [r.name_kn, r.name].filter(Boolean).join(" · ");
  const known = new Map(song.raga_names.map(([name, name_kn]) => [label({ name, name_kn }), { name, name_kn }]));
  const box = h("span", { class: "ragas" });
  const send = async (added) => {
    status("ಉಳಿಸಲಾಗುತ್ತಿದೆ… / saving…");
    try {
      song.ragas = (await api("/_api/save", { kind: "ragas", file: FILE, ragas: added })).ragas;
      status("ರಾಗಗಳನ್ನು ಉಳಿಸಲಾಗಿದೆ — the page is rebuilt; lists and search change at the next full build");
      show();
    } catch (error) {
      status(error.message, true);
    }
  };
  const show = () => {
    const added = song.ragas.filter((r) => r.added);
    const input = h("input", { list: "raga-names", placeholder: "ಇನ್ನೊಂದು ರಾಗ / another raga", "aria-label": "Add a raga" });
    const add = () => {
      const text = input.value.trim();
      if (!text) return;
      const parts = text.split("·").map((s) => s.trim());
      const kannada = (s) => /[\u0c80-\u0cff]/.test(s);
      const raga = known.get(text) || { name: parts.find((s) => !kannada(s)) || "", name_kn: parts.find(kannada) || "" };
      send([...added, raga]);
    };
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") add(); e.stopPropagation(); });
    box.textContent = "";
    box.append("ರಾಗ: ", ...song.ragas.map((r) => {
      const chip = h("span", { class: "raga" }, label(r));
      if (r.added) chip.append(h("button", { type: "button", title: "ತೆಗೆಯಿರಿ / remove",
                                             onclick: () => send(added.filter((other) => other !== r)) }, "×"));
      return chip;
    }), input, h("button", { type: "button", onclick: add }, "+ ರಾಗ ಸೇರಿಸಿ / Add"));
  };
  const list = h("datalist", { id: "raga-names" });
  for (const name of known.keys()) list.append(h("option", { value: name }));
  document.body.append(list);
  $(".ed-bar").append(box);
  show();
}

// YouTube videos of the song: paste the link, and who sings if known.
function videoEditor(song) {
  const box = h("span", { class: "ragas" });
  const send = async (videos) => {
    status("ಉಳಿಸಲಾಗುತ್ತಿದೆ… / saving…");
    try {
      song.videos = (await api("/_api/save", { kind: "videos", file: FILE, videos })).videos;
      status("ವೀಡಿಯೊಗಳನ್ನು ಉಳಿಸಲಾಗಿದೆ — the page is rebuilt; lists and search change at the next full build");
      show();
    } catch (error) {
      status(error.message, true);
    }
  };
  const show = () => {
    const url = h("input", { type: "url", placeholder: "YouTube link", "aria-label": "YouTube link" });
    const by = h("input", { placeholder: "ಹಾಡಿದವರು / singer", "aria-label": "Singer" });
    const add = () => { if (url.value.trim()) send([...song.videos, { url: url.value, by: by.value }]); };
    for (const input of [url, by]) input.addEventListener("keydown", (e) => { if (e.key === "Enter") add(); e.stopPropagation(); });
    box.textContent = "";
    box.append("ವೀಡಿಯೊ: ", ...song.videos.map((v) => h("span", { class: "raga" },
      h("a", { href: v.url, target: "_blank", rel: "noopener" }, v.by || v.url.split("v=")[1]),
      h("button", { type: "button", title: "ತೆಗೆಯಿರಿ / remove", onclick: () => send(song.videos.filter((o) => o !== v)) }, "×"))),
      url, by, h("button", { type: "button", onclick: add }, "+ ವೀಡಿಯೊ ಸೇರಿಸಿ / Add"));
  };
  $(".ed-bar").append(box);
  show();
}

(async () => {
  try {
    const song = await api(`/_api/song?f=${encodeURIComponent(FILE)}`);
    titleEditor(song);
    ragaEditor(song);
    videoEditor(song);
    let first = null;
    for (const data of song.ssp) {
      const book = data.source.book === "MRM" ? "ಮೇಳ ರಾಗಮಾಲಿಕೆ" :
        data.source.book === "BMK" ? "ಬಾಹತ್ತರ ಮೇಳಕರ್ತಾ" :
        data.source.book === "PAP" ? "ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು" : "ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ";
      const pane = addPane(`${book} ${data.id}`, (p) => { p.editor = new NotationEditor(p, "ssp", data, song); });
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
    else status("ಈ ಪುಟದಲ್ಲಿ ಸಂಪಾದಿಸುವುದಕ್ಕೆ ಏನೂ ಇಲ್ಲ / nothing to edit on this page");
    // #pane,block,cell opens that cell (for testing: #0,1,2).
    const at = location.hash.slice(1).split(",").map(Number);
    if (at.length === 3 && panes[at[0]] && panes[at[0]].editor) {
      show(panes[at[0]]);
      panes[at[0]].editor.inspect(at[1], at[2]);
    }
  } catch (error) {
    status(error.message, true);
  }
})();
