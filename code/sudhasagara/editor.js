"use strict";
// The buttons of the pages made by editor.py, and the box to correct a line.
const $ = (sel, el = document) => el.querySelector(sel);
const two = $(".two"), scan = $(".scan img");
let box = null; // the open box: { el, dirty }

function status(text, bad) {
  const s = $("#status");
  s.textContent = text;
  s.classList.toggle("bad", Boolean(bad));
}

async function post(path, body) {
  let r;
  try {
    r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  } catch {
    throw new Error("ಸಂಪಾದಕ ನಿಂತಿದೆ / the editor is not running");
  }
  const data = await r.json();
  if (data.error) throw new Error(data.error);
  return data;
}

async function save(body) {
  try {
    await post("/save", { song: +two.dataset.song, ...body });
    sessionStorage.setItem("y", JSON.stringify([location.pathname, scrollY, scan.dataset.page]));
    box = null;
    location.reload();
  } catch (e) { status("ಉಳಿಸಲಿಲ್ಲ / not saved: " + e.message, true); }
}

// ---- the page of the book -------------------------------------------------
const turned = new Set(JSON.parse(localStorage.getItem("sudhasagara-turned") || "[]"));
async function showPage(p, force) {
  if (!scan || (scan.dataset.page === String(p) && !force)) return;
  scan.dataset.page = p;
  const im = new Image();
  im.src = `/page/${p}.png`;
  await im.decode();
  if (scan.dataset.page !== String(p)) return;
  if (!turned.has(+p)) { scan.src = im.src; return; }
  const c = document.createElement("canvas");
  c.width = im.height; c.height = im.width;
  const x = c.getContext("2d");
  x.translate(c.width, 0); x.rotate(Math.PI / 2); x.drawImage(im, 0, 0);
  scan.src = c.toDataURL();
}

// ---- correcting a line ----------------------------------------------------
// One button changes the note the cursor is on: tokens are divided by spaces.
const KEYS = [
  ["ತಾರ ˙", (t) => t.replace(/([srgmpdnSRGMPDN])(['’,]?)/, (_, a, o) => a + (o === "'" ? "" : "'"))],
  ["ಮಂದ್ರ .", (t) => t.replace(/([srgmpdnSRGMPDN])(['’,]?)/, (_, a, o) => a + (o === "," ? "" : ","))],
  ["ಹ್ರಸ್ವ/ದೀರ್ಘ", (t) => t.replace(/[srgmpdnSRGMPDN]/, (a) => (a === a.toLowerCase() ? a.toUpperCase() : a.toLowerCase()))],
  ["+ ೀ", (t) => t.replace(/(\}*)$/, " .$1")],
  ["ಅಳಿಸಿ / delete", (t) => t.replace(/[^{}]/g, "")],
];

function openBox(el) {
  const notes = Boolean(el.dataset.notes), area = document.createElement("textarea");
  const div = document.createElement("div"), shown = document.createElement("div"), keys = document.createElement("div");
  div.className = "ed"; keys.className = "keys";
  area.value = el.dataset.src; area.rows = notes ? 3 : 2; area.spellcheck = false;
  const b = (label, fn, cls = "") => {
    const x = document.createElement("button");
    x.type = "button"; x.textContent = label; x.className = cls;
    x.addEventListener("click", fn);
    return x;
  };
  let timer = 0, turn = 0;
  const draw = async () => {
    if (!notes) return;
    const mine = ++turn;
    try {
      const r = await post("/preview", { text: area.value });
      if (mine === turn) shown.innerHTML = r.html + `<div class="remark">${r.sums}</div>`;
    } catch (e) {
      if (mine === turn) { shown.textContent = e.message; }
    }
  };
  if (notes) for (const [label, fn] of KEYS) keys.append(b(label, () => {
    const v = area.value, at = area.selectionStart;
    const from = v.lastIndexOf(" ", at - 1) + 1, to = v.indexOf(" ", at) < 0 ? v.length : v.indexOf(" ", at);
    // the syllable after "=" is left as it is
    const [note, ...rest] = v.slice(from, to).split("=");
    const out = fn(rest.length ? note : v.slice(from, to));
    area.value = v.slice(0, from) + out + (rest.length && out ? "=" + rest.join("=") : "") + v.slice(to);
    area.focus(); area.setSelectionRange(from, from);
    box.dirty = true; draw();
  }));
  area.addEventListener("input", () => { box.dirty = true; clearTimeout(timer); timer = setTimeout(draw, 250); });
  const row = document.createElement("div");
  row.className = "do";
  row.append(b("✓ ಉಳಿಸಿ / Save", () => save({ do: "edit", no: +el.dataset.no, old: el.dataset.src, text: area.value, notes }), "yes"),
             b("ಬೇಡ / Cancel", closeBox));
  div.append(area, keys, shown, row);
  if (notes) {
    const d = document.createElement("details"), s = document.createElement("summary");
    s.textContent = "ಬರೆಯುವ ರೀತಿ / how to type";
    d.append(s, two.dataset.help); div.append(d);
  }
  el.append(div);
  box = { el: div, dirty: false };
  draw(); area.focus();
}

function closeBox() {
  if (box?.dirty && !confirm("ಉಳಿಸದ ತಿದ್ದುಪಡಿ ಬಿಡಬೇಕೆ? / Leave the change you have not saved?")) return false;
  box?.el.remove();
  box = null;
  return true;
}
addEventListener("beforeunload", (e) => { if (box?.dirty) e.preventDefault(); });

document.addEventListener("click", (e) => {
  const line = e.target.closest(".line");
  if (line) showPage(line.dataset.page);
  const b = e.target.closest("button[data-do]");
  if (!b) return;
  const d = b.dataset;
  if (d.do === "page") return void showPage(d.page);
  if (d.do === "turn") {
    const p = +scan.dataset.page;
    turned.has(p) ? turned.delete(p) : turned.add(p);
    localStorage.setItem("sudhasagara-turned", JSON.stringify([...turned]));
    return void showPage(p, true);
  }
  if (d.do === "next-open") {
    const all = [...document.querySelectorAll(".line.open")];
    const next = all.find((x) => x.getBoundingClientRect().top > innerHeight / 2) || all[0];
    if (next) { next.scrollIntoView({ block: "center" }); showPage(next.dataset.page); }
    return;
  }
  if (!closeBox()) return;
  const el = b.closest("[data-no]");
  if (d.do === "edit") return openBox(el);
  save(el ? { do: d.do, no: +el.dataset.no, old: el.dataset.src } : { do: d.do });
});

// ---- when the page opens --------------------------------------------------
const [path, y, page] = JSON.parse(sessionStorage.getItem("y") || "[]");
sessionStorage.removeItem("y");
if (path === location.pathname) {
  scrollTo(0, y);
  showPage(page, true);
  status("✓ ಉಳಿಸಿದೆ / saved");
} else if (scan) showPage(scan.dataset.page, true);

const only = $("#only-open");
if (only) {
  const apply = () => document.querySelectorAll(".list tr").forEach((tr) => { tr.hidden = only.checked && !tr.classList.contains("open"); });
  only.checked = localStorage.getItem("sudhasagara-only-open") === "1";
  only.addEventListener("change", () => { localStorage.setItem("sudhasagara-only-open", only.checked ? "1" : ""); apply(); });
  apply();
}
