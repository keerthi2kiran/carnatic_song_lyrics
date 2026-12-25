// Every page: the search box in the top bar suggests songs as you type.
// Enter, with nothing picked, opens the full results on the home page.
(function () {
  "use strict";
  var form = document.querySelector(".find");
  if (!form) return;
  var input = form.querySelector("input"), list = form.querySelector(".suggest");
  var songs, loading, picked = -1, timer;

  function load() {
    loading = loading || fetch("static/songs.json").then(function (response) {
      if (!response.ok) throw new Error(response.status);
      return response.json();
    }).then(function (all) {
      all.forEach(function (s) {
        s.enTitle = SongSearch.key(s.t);
        s.altTitle = SongSearch.key(s.a);
        s.knTitle = SongSearch.key(s.k);
        s.enRaga = SongSearch.ragaKey(s, 0);
        s.knRaga = SongSearch.ragaKey(s, 1);
        s.enLyrics = s.knLyrics = "";
      });
      songs = all;
      show();
    }).catch(function () { loading = null; });   // Enter still searches.
  }

  function row(href, name, detail, className) {
    var item = document.createElement("li"), link = document.createElement("a");
    link.href = href;
    link.textContent = name;
    if (className) link.className = className;
    if (detail) {
      var small = document.createElement("small");
      small.textContent = detail;
      link.appendChild(small);
    }
    item.appendChild(link);
    list.appendChild(item);
  }

  function show() {
    var text = input.value.trim();
    list.textContent = "";
    picked = -1;
    list.hidden = !text || !songs;
    if (list.hidden) return;
    SongSearch.search(songs, text).items.slice(0, 8).forEach(function (hit) {
      var s = hit.song;
      row(s.f, s.k ? s.k + " · " + s.t : s.t,
          [s.ck || s.c, SongSearch.ragas(s).map(function (r) { return r[1] || r[0]; }).join(" / ")].filter(Boolean).join(" · "));
    });
    row("index.html?q=" + encodeURIComponent(text), "All results, lyrics too ›", "", "every");
  }

  function mark(step) {
    var links = list.querySelectorAll("a");
    if (list.hidden || !links.length) return;
    picked = (picked + step + links.length + (picked < 0 && step < 0 ? 1 : 0)) % links.length;
    links.forEach(function (a, i) { a.setAttribute("aria-selected", String(i === picked)); });
    links[picked].scrollIntoView({ block: "nearest" });
  }

  input.addEventListener("focus", function () { load(); show(); });
  input.addEventListener("input", function () {
    load();
    clearTimeout(timer);
    timer = setTimeout(show, 120);
  });
  input.addEventListener("keydown", function (event) {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      mark(event.key === "ArrowDown" ? 1 : -1);
    } else if (event.key === "Escape") {
      list.hidden = true;
    }
  });
  form.addEventListener("submit", function (event) {
    var link = list.querySelector('[aria-selected="true"]');
    if (link && !list.hidden) {
      event.preventDefault();
      location.href = link.getAttribute("href");
    } else if (!input.value.trim()) {
      event.preventDefault();
    }
  });
  form.addEventListener("focusout", function (event) {
    if (!form.contains(event.relatedTarget)) list.hidden = true;
  });
  // Keep the list open while one of its links is being clicked.
  list.addEventListener("mousedown", function (event) { event.preventDefault(); });
})();
