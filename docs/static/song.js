// Song page: script choice and text size, remembered across songs.
(function () {
  "use strict";
  var root = document.documentElement;
  var buttons = document.querySelectorAll("[data-script]:not(html)");

  // Hide the script chooser when a song has only one script.
  if (!document.querySelector(".lyrics.kn") || !document.querySelector(".lyrics.en")) {
    document.querySelector(".scripts").hidden = true;
    document.body.classList.add("one-script");
  }

  function mark() {
    buttons.forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.script === root.dataset.script));
    });
  }

  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      root.dataset.script = b.dataset.script;
      prefs.set("script", b.dataset.script);
      mark();
    });
  });

  document.querySelectorAll("[data-size]").forEach(function (b) {
    b.addEventListener("click", function () {
      var now = parseInt(getComputedStyle(root).getPropertyValue("--lyric-size"), 10) || 18;
      var next = Math.max(14, Math.min(32, now + 2 * Number(b.dataset.size)));
      root.style.setProperty("--lyric-size", next + "px");
      prefs.set("size", next);
    });
  });

  // "All songs" goes back to the search you came from, when there is one.
  document.querySelector(".back").addEventListener("click", function (event) {
    var from = document.referrer.split("?")[0];
    var home = new URL("index.html", location.href).href;
    if (history.length > 1 && (from === home || from === home.replace(/index\.html$/, ""))) {
      event.preventDefault();
      history.back();
    }
  });

  mark();
})();
