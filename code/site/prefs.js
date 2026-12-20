// Applied before the page paints: theme, text size and preferred script.
(function () {
  "use strict";
  var root = document.documentElement;
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
  };
  window.prefs = store;
  if (store.get("theme")) root.dataset.theme = store.get("theme");
  root.dataset.script = store.get("script") || "both";
  if (store.get("size")) root.style.setProperty("--lyric-size", store.get("size") + "px");

  document.addEventListener("click", function (event) {
    if (!event.target.closest("[data-theme-toggle]")) return;
    var dark = root.dataset.theme
      ? root.dataset.theme === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    store.set("theme", root.dataset.theme);
  });
})();
