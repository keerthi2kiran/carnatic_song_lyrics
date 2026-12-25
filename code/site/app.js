// Home page: search box, combined filters, and the result list.
(function () {
  "use strict";

  var PAGE = 50;
  var wide = matchMedia("(min-width: 900px)");
  var FILTERS = [
    { id: "composer", field: "c", kn: "ck", all: "All composers" },
    { id: "type", field: "ty", kn: "tk", all: "All types" },
    { id: "raga", field: "r", kn: "rk", all: "All ragas" },
    { id: "tala", field: "tl", all: "All talas" },
    { id: "lang", field: "l", all: "All languages" }
  ];
  var $ = function (id) { return document.getElementById(id); };
  var songs = [], results = [], shown = 0, timer, showAll = false;

  function readUrl() {
    var params = new URLSearchParams(location.search);
    $("q").value = params.get("q") || "";
    showAll = params.has("all");
    FILTERS.forEach(function (f) { f.value = params.get(f.id) || ""; });
  }

  // Keeps the search in the address, so Back returns to it and it can be shared.
  function writeUrl() {
    var params = new URLSearchParams();
    if ($("q").value.trim()) params.set("q", $("q").value.trim());
    FILTERS.forEach(function (f) { if (f.value) params.set(f.id, f.value); });
    if (showAll && !params.toString()) params.set("all", "1");
    var text = params.toString();
    history.replaceState(history.state, "", text ? "?" + text : location.pathname);
  }

  // What a song has for a menu, [[English, Kannada]]: a song may have several ragas ("rs").
  function values(song, f) {
    if (f.id === "raga" && song.rs) return song.rs;
    return song[f.field] ? [[song[f.field], f.kn && song[f.kn]]] : [];
  }

  function passes(song, except) {
    return FILTERS.every(function (f) {
      return f === except || !f.value || values(song, f).some(function (v) { return v[0] === f.value; });
    });
  }

  // Each menu counts what would match given the search and the other menus.
  function fillMenus(matched) {
    FILTERS.forEach(function (f) {
      var counts = new Map(), kannada = new Map();
      matched.forEach(function (hit) {
        var counted = passes(hit.song, f);
        values(hit.song, f).forEach(function (v) {
          if (v[1]) kannada.set(v[0], v[1]);
          if (counted) counts.set(v[0], (counts.get(v[0]) || 0) + 1);
        });
      });
      if (f.value && !counts.has(f.value)) counts.set(f.value, 0);
      var select = $(f.id);
      select.textContent = "";
      select.add(new Option(f.all, ""));
      // Kannada first, and listed in Kannada order.
      var label = function (v) { return kannada.has(v) ? kannada.get(v) + " · " + v : v; };
      Array.from(counts.keys()).sort(function (a, b) { return label(a).localeCompare(label(b), "kn"); }).forEach(function (v) {
        select.add(new Option(label(v) + " (" + counts.get(v) + ")", v));
      });
      select.value = f.value;
      select.classList.toggle("active", !!f.value);
    });
  }

  function element(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function showMore() {
    var list = $("results");
    results.slice(shown, shown + PAGE).forEach(function (hit) {
      var s = hit.song;
      var link = element("a");
      link.href = s.f;
      link.appendChild(element("span", "name", s.t));
      if (s.k) link.appendChild(element("span", "name-kn", s.k));
      var meta = [s.ck || s.c, SongSearch.ragas(s).map(function (r) { return r[1] || r[0]; }).join(" / "), s.tl].filter(Boolean).join(" · ");
      link.appendChild(element("span", "meta", meta));
      if (s.n) {
        var badge = element("span", "has-notation", "ಸ್ವರಲಿಪಿ");
        badge.title = "Notation available";
        link.appendChild(badge);
      }
      if (s.v) {
        var video = element("span", "has-video", "ವೀಡಿಯೊ");
        video.title = "Video available";
        link.appendChild(video);
      }
      if (hit.inLyrics) link.appendChild(element("span", "tag", "found in lyrics"));
      var item = element("li");
      item.appendChild(link);
      list.appendChild(item);
    });
    shown = Math.min(shown + PAGE, results.length);
    $("more").hidden = shown >= results.length;
  }

  // With nothing asked for, show the browse sections; otherwise the results.
  function arrange() {
    var browsing = !showAll && !$("q").value.trim() && !FILTERS.some(function (f) { return f.value; });
    $("browse").hidden = !browsing;
    $("found").hidden = browsing;
    if (browsing) row.dispatchEvent(new Event("scroll"));
    showComposer(browsing ? "" : FILTERS[0].value);
  }

  function showComposer(name) {
    var any = false;
    document.querySelectorAll(".composer-panel").forEach(function (panel) {
      panel.hidden = panel.dataset.composer !== name;
      any = any || !panel.hidden;
      // Room for the text on a wide screen; folded away on a phone.
      var more = panel.querySelector("details");
      if (more && !panel.hidden) more.open = wide.matches;
    });
    document.body.classList.toggle("with-panel", any);
  }

  function update(keep) {
    arrange();
    var found = SongSearch.search(songs, $("q").value);
    results = found.items.filter(function (hit) { return passes(hit.song); });
    fillMenus(found.items);
    var count = results.length.toLocaleString() + (results.length === 1 ? " song" : " songs");
    $("status").textContent = !results.length ? "No songs match. Try fewer words or clear the filters."
      : found.fuzzy ? "No exact match. Closest: " + count : count;
    $("clear").hidden = false;
    $("results").textContent = "";
    shown = 0;
    showMore();
    while (shown < Math.min(keep || 0, results.length)) showMore();
  }

  function changed() {
    writeUrl();
    update();
  }

  function start(data) {
    songs = data;
    songs.forEach(function (s) {
      s.enTitle = SongSearch.key(s.t);
      s.altTitle = SongSearch.key(s.a);
      s.knTitle = SongSearch.key(s.k);
      s.enRaga = SongSearch.ragaKey(s, 0);
      s.knRaga = SongSearch.ragaKey(s, 1);
      s.enLyrics = s.knLyrics = "";
    });
    var saved = history.state || {};
    writeUrl();
    update(saved.shown);
    if (saved.scroll) window.scrollTo(0, saved.scroll);
    loadLyrics();
  }

  // lyrics.json is in the same order as songs.json.
  function loadLyrics() {
    fetch("static/lyrics.json").then(ok).then(function (all) {
      all.forEach(function (pair, i) {
        songs[i].enLyrics = SongSearch.key(pair[0]);
        songs[i].knLyrics = SongSearch.key(pair[1]);
      });
      if ($("q").value) update(shown);
    }).catch(function () {
      document.querySelector(".hint").textContent = "Lyrics could not be loaded; searching titles only.";
    });
  }

  function ok(response) {
    if (!response.ok) throw new Error(response.status);
    return response.json();
  }

  // Arrows for the composer row, for those without a touch screen.
  var row = document.querySelector(".composers.scroller");
  var prev = document.querySelector(".arrow.prev"), next = document.querySelector(".arrow.next");
  function arrows() {
    prev.hidden = row.scrollLeft < 5;
    next.hidden = row.scrollLeft + row.clientWidth > row.scrollWidth - 5;
  }
  [prev, next].forEach(function (button) {
    button.addEventListener("click", function () {
      row.scrollBy({ left: (button === next ? 0.8 : -0.8) * row.clientWidth, behavior: "smooth" });
    });
  });
  row.addEventListener("scroll", arrows, { passive: true });
  window.addEventListener("resize", arrows);

  readUrl();
  arrange();
  arrows();
  $("q").addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () { if (songs.length) changed(); }, 150);
  });
  FILTERS.forEach(function (f) {
    $(f.id).addEventListener("change", function () { f.value = this.value; changed(); });
  });
  $("clear").addEventListener("click", function () {
    $("q").value = "";
    showAll = false;
    FILTERS.forEach(function (f) { f.value = ""; });
    changed();
  });
  $("more").addEventListener("click", showMore);
  window.addEventListener("pagehide", function () {
    history.replaceState({ shown: shown, scroll: window.scrollY }, "");
  });

  fetch("static/songs.json").then(ok).then(start).catch(function () {
    $("status").textContent = "The song list could not be loaded. Please reload the page.";
  });
})();
