// Home page: search box, combined filters, and the result list.
(function () {
  "use strict";

  var PAGE = 50;
  var FILTERS = [
    { id: "composer", field: "c", all: "All composers" },
    { id: "raga", field: "r", all: "All ragas" },
    { id: "tala", field: "tl", all: "All talas" },
    { id: "lang", field: "l", all: "All languages" }
  ];
  var $ = function (id) { return document.getElementById(id); };
  var songs = [], results = [], shown = 0, timer;

  function readUrl() {
    var params = new URLSearchParams(location.search);
    $("q").value = params.get("q") || "";
    FILTERS.forEach(function (f) { f.value = params.get(f.id) || ""; });
  }

  // Keeps the search in the address, so Back returns to it and it can be shared.
  function writeUrl() {
    var params = new URLSearchParams();
    if ($("q").value.trim()) params.set("q", $("q").value.trim());
    FILTERS.forEach(function (f) { if (f.value) params.set(f.id, f.value); });
    var text = params.toString();
    history.replaceState(history.state, "", text ? "?" + text : location.pathname);
  }

  function passes(song, except) {
    return FILTERS.every(function (f) {
      return f === except || !f.value || song[f.field] === f.value;
    });
  }

  // Each menu counts what would match given the search and the other menus.
  function fillMenus(matched) {
    FILTERS.forEach(function (f) {
      var counts = new Map();
      matched.forEach(function (hit) {
        var v = hit.song[f.field];
        if (v && passes(hit.song, f)) counts.set(v, (counts.get(v) || 0) + 1);
      });
      if (f.value && !counts.has(f.value)) counts.set(f.value, 0);
      var select = $(f.id);
      select.textContent = "";
      select.add(new Option(f.all, ""));
      Array.from(counts.keys()).sort(function (a, b) { return a.localeCompare(b); }).forEach(function (v) {
        select.add(new Option(v + " (" + counts.get(v) + ")", v));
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
      var meta = [s.c, s.r, s.tl].filter(Boolean).join(" · ");
      link.appendChild(element("span", "meta", meta));
      if (hit.inLyrics) link.appendChild(element("span", "tag", "found in lyrics"));
      var item = element("li");
      item.appendChild(link);
      list.appendChild(item);
    });
    shown = Math.min(shown + PAGE, results.length);
    $("more").hidden = shown >= results.length;
  }

  function update(keep) {
    var found = SongSearch.search(songs, $("q").value);
    results = found.items.filter(function (hit) { return passes(hit.song); });
    fillMenus(found.items);
    var count = results.length.toLocaleString() + (results.length === 1 ? " song" : " songs");
    $("status").textContent = !results.length ? "No songs match. Try fewer words or clear the filters."
      : found.fuzzy ? "No exact match. Closest: " + count : count;
    $("clear").hidden = !($("q").value || FILTERS.some(function (f) { return f.value; }));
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
      s.enLyrics = s.knLyrics = "";
    });
    var saved = history.state || {};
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

  readUrl();
  $("q").addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(changed, 150);
  });
  FILTERS.forEach(function (f) {
    $(f.id).addEventListener("change", function () { f.value = this.value; changed(); });
  });
  $("clear").addEventListener("click", function () {
    $("q").value = "";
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
