// Notation page: search the songs that have a notation, as the home page does.
(function () {
  "use strict";

  var input = document.getElementById("nq");
  var status = document.getElementById("nstatus");
  var list = document.querySelector(".notated");
  var items = Array.prototype.slice.call(list.children);
  // The page may count compositions instead of songs.
  var one = list.dataset.one || "song", many = list.dataset.many || "songs";
  var byFile = new Map(), songs = [];
  items.forEach(function (li) { byFile.set(li.querySelector("a").getAttribute("href"), li); });

  function update() {
    if (!input.value.trim()) {
      items.forEach(function (li) { li.hidden = false; list.appendChild(li); });
      status.textContent = "";
      return;
    }
    var found = SongSearch.search(songs, input.value).items;
    items.forEach(function (li) { li.hidden = true; });
    found.forEach(function (hit) { hit.song.li.hidden = false; list.appendChild(hit.song.li); });
    status.textContent = found.length ? found.length + " " + (found.length === 1 ? one : many)
      : "No " + one + " with notation matches. Try fewer words.";
  }

  function ok(response) {
    if (!response.ok) throw new Error(response.status);
    return response.json();
  }

  // The search stays in the address, so Back returns to it and it can be shared.
  input.value = new URLSearchParams(location.search).get("q") || "";
  var timer;
  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      var q = input.value.trim();
      history.replaceState(null, "", q ? "?q=" + encodeURIComponent(q) : location.pathname);
      update();
    }, 150);
  });

  // songs.json and lyrics.json are in the same order.
  fetch("static/songs.json").then(ok).then(function (all) {
    var at = new Map();
    all.forEach(function (s, i) {
      var li = byFile.get(s.f);
      if (!li) return;
      at.set(i, songs.length);
      songs.push({ li: li, enTitle: SongSearch.key(s.t), altTitle: SongSearch.key(s.a), knTitle: SongSearch.key(s.k),
                   enRaga: SongSearch.key(s.r || ""), knRaga: SongSearch.key(s.rk || ""), enLyrics: "", knLyrics: "" });
    });
    if (input.value) update();
    return fetch("static/lyrics.json").then(ok).then(function (lyrics) {
      at.forEach(function (j, i) {
        songs[j].enLyrics = SongSearch.key(lyrics[i][0]);
        songs[j].knLyrics = SongSearch.key(lyrics[i][1]);
      });
      if (input.value) update();
    });
  }).catch(function () {
    status.textContent = "Search could not load; the full list is below.";
  });
})();
