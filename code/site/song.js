// Song page: the tabs of languages and sources, and text size, remembered across songs.
(function () {
  "use strict";
  var root = document.documentElement;
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
  var panels = Array.prototype.slice.call(document.querySelectorAll(".version"));

  function show(tab) {
    tabs.forEach(function (t) {
      t.setAttribute("aria-selected", String(t === tab));
      t.tabIndex = t === tab ? 0 : -1;
    });
    panels.forEach(function (p) { p.hidden = p.id !== tab.getAttribute("aria-controls"); });
  }

  // A link into the page (from a book's index) opens the tab that holds its target.
  function fromAddress() {
    var target = location.hash && document.getElementById(location.hash.slice(1));
    var panel = target && target.closest(".version");
    if (!panel) return false;
    show(document.getElementById(panel.getAttribute("aria-labelledby")));
    target.scrollIntoView();
    return true;
  }

  if (tabs.length) {
    document.querySelector(".versions").hidden = tabs.length < 2;
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () {
        show(tab);
        prefs.set("script", tab.dataset.lang);
      });
      tab.addEventListener("keydown", function (event) {
        var step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
        if (!step) return;
        var next = tabs[(i + step + tabs.length) % tabs.length];
        next.click();
        next.focus();
      });
    });
    // The language last chosen; Kannada to begin with.
    var saved = prefs.get("script");
    show(tabs.filter(function (t) { return t.dataset.lang === saved; })[0] || tabs[0]);
    fromAddress();
    addEventListener("hashchange", fromAddress);
  }

  document.querySelectorAll("[data-size]").forEach(function (b) {
    b.addEventListener("click", function () {
      var now = parseInt(getComputedStyle(root).getPropertyValue("--lyric-size"), 10) || 18;
      var next = Math.max(14, Math.min(32, now + 2 * Number(b.dataset.size)));
      root.style.setProperty("--lyric-size", next + "px");
      prefs.set("size", next);
    });
  });

  // Printing: the whole page (every tab and the meanings), or only the open tab
  // (its lyrics and notation, or its notation alone). The browser's own print command gives the whole page.
  var tools = document.querySelector(".bar .tools");
  var wanted = "all";       // "all", "tab" or "notation"
  var opened = [];

  addEventListener("beforeprint", function () {
    var onlyTab = wanted !== "all";
    document.body.classList.toggle("print-notation", wanted === "notation");
    document.body.classList.toggle("print-tab", onlyTab);
    document.body.classList.toggle("print-all", !onlyTab);
    panels.forEach(function (p) {
      var tab = document.getElementById(p.getAttribute("aria-labelledby"));
      p.dataset.title = panels.length > 1 && tab ? tab.textContent : "";
    });
    if (!onlyTab) {
      opened = Array.prototype.slice.call(document.querySelectorAll("main details:not([open])"));
      opened.forEach(function (d) { d.open = true; });
    }
  });
  addEventListener("afterprint", function () {
    document.body.classList.remove("print-tab", "print-all", "print-notation");
    opened.forEach(function (d) { d.open = false; });
    opened = [];
    wanted = "all";
  });

  function print(choice) {
    wanted = choice;
    window.print();
  }

  if (tools && window.HTMLDialogElement) {
    var dialog = document.createElement("dialog");
    dialog.className = "print-choice";
    dialog.innerHTML = '<form method="dialog"><h2><span lang="kn">ಮುದ್ರಿಸಿ</span> · Print</h2>' +
      '<button value="tab"></button><button value="notation"></button><button value="all">Whole page</button>' +
      '<button value="">Cancel</button></form>';
    document.body.appendChild(dialog);
    dialog.addEventListener("close", function () {
      var choice = dialog.returnValue;
      if (choice) setTimeout(function () { print(choice); }, 50);
    });

    var ask = function () {
      var tab = tabs.filter(function (t) { return t.getAttribute("aria-selected") === "true"; })[0];
      if (!tab) return print("all");
      var panel = document.getElementById(tab.getAttribute("aria-controls"));
      var notation = panel.querySelector(".notation");
      var lyrics = panel.querySelector(".lyrics");
      var what = notation && lyrics ? "lyrics and notation" : notation ? "notation" : "lyrics";
      var alone = dialog.querySelector('[value="notation"]');
      alone.hidden = !(notation && lyrics);
      alone.textContent = tab.textContent + " — notation only, without the lyrics";
      dialog.querySelector('[value="tab"]').textContent = tab.textContent + " — " + what + " only";
      dialog.returnValue = "";
      dialog.showModal();
    };

    var button = document.createElement("button");
    button.type = "button";
    button.textContent = "\u2399";
    button.title = "ಮುದ್ರಿಸಿ / Print";
    button.setAttribute("aria-label", "Print");
    button.addEventListener("click", ask);
    tools.insertBefore(button, tools.firstChild);
    addEventListener("keydown", function (event) {
      if ((event.ctrlKey || event.metaKey) && !event.shiftKey && event.key.toLowerCase() === "p") {
        event.preventDefault();
        ask();
      }
    });
  }

  // A way back to the search you came from, when there is one.
  var back = document.querySelector(".crumbs .back");
  var from = document.referrer.split("?");
  var home = new URL("index.html", location.href).href;
  if (back && history.length > 1 && from[1] && (from[0] === home || from[0] === home.replace(/index\.html$/, ""))) {
    back.hidden = false;
    back.addEventListener("click", function (event) {
      event.preventDefault();
      history.back();
    });
  }
})();
