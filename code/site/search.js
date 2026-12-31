// Spelling-tolerant matching. Text and query go through the same folding, so
// "sangeetha" finds "saMgIta" and "sobhane" finds "śōbhānē".
(function (root) {
  "use strict";

  var KANNADA = /[\u0c80-\u0cff]/;
  // Long vowels and their short forms are treated alike.
  var KN_SHORT = { "ಆ": "ಅ", "ಈ": "ಇ", "ಊ": "ಉ", "ಏ": "ಎ", "ಓ": "ಒ",
                   "ಾ": "", "ೀ": "ಿ", "ೂ": "ು", "ೇ": "ೆ", "ೋ": "ೊ" };

  function foldLatin(text) {
    return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
      .replace(/[^a-z]+/g, " ")
      .replace(/ee/g, "i").replace(/oo/g, "u")
      .replace(/w/g, "v").replace(/z/g, "s").replace(/q/g, "k")
      .replace(/ch/g, "c")
      .replace(/([bcdgjkpst])h/g, "$1")
      .replace(/([a-z])\1+/g, "$1")
      .replace(/m(?=[bcdgjkpstv])/g, "n")            // anusvara
      .replace(/([bcdgkmnpstv])r[iu]/g, "$1r")       // ṛ: kRShNa / krishna
      .trim();
  }

  function foldKannada(text) {
    return text.replace(/[\u200c\u200d]/g, "")
      .replace(/[ಆಈಊಏಓಾೀೂೇೋ]/g, function (c) { return KN_SHORT[c]; })
      .replace(/[ಙಞಣನಮ]್(?=[ಕ-ಘಚ-ಝಟ-ಢತ-ಧಪ-ಭ])/g, "ಂ")      // ನನ್ದ, ನಂದ
      .replace(/[^\u0c80-\u0cff]+/g, " ")
      .trim();
  }

  // As code/sung.py joins the syllables under the swaras: a vowel that only
  // repeats the one before it is not written again.
  function joinedKey(text) {
    text = text.replace(/\s+/g, "");
    if (!KANNADA.test(text)) return key(text);
    return key(text).replace(/([ಅಕ-ಹೞಱ])ಅ+/g, "$1").replace(/([ಇಐಿೈ])ಇ+/g, "$1")
      .replace(/([ಉಔುೌ])ಉ+/g, "$1").replace(/([ಎೆ])ಎ+/g, "$1").replace(/([ಒೊ])ಒ+/g, "$1");
  }

  function fold(text) {
    return KANNADA.test(text) ? foldKannada(text) : foldLatin(text);
  }

  // Spaces are ignored when matching: "guruguha" and "guru guha" are the same.
  function key(text) {
    return fold(text).replace(/ /g, "");
  }

  // Fewest edits needed to find `pattern` anywhere inside `text`.
  function distance(pattern, text) {
    var n = pattern.length, column = [], i, j;
    for (i = 0; i <= n; i++) column[i] = i;
    var best = n;
    for (j = 0; j < text.length; j++) {
      var diagonal = 0;
      for (i = 1; i <= n; i++) {
        var above = column[i];
        column[i] = Math.min(diagonal + (pattern[i - 1] === text[j] ? 0 : 1), above + 1, column[i - 1] + 1);
        diagonal = above;
      }
      if (column[n] < best) best = column[n];
    }
    return best;
  }

  // Every raga of a song in songs.json, [[English, Kannada]].
  function ragas(song) {
    return song.rs || (song.r ? [[song.r, song.rk]] : []);
  }

  // Their search keys, "|" between them; which: 0 English, 1 Kannada.
  function ragaKey(song, which) {
    return ragas(song).map(function (r) { return key(r[which] || ""); }).join("|");
  }

  // One of the ragas, as typed or close to it: "valachi" finds Valaji.
  function isRaga(query, keys) {
    return keys.split("|").some(function (raga) { return isOneRaga(query, raga); });
  }

  function isOneRaga(query, raga) {
    if (!raga || query.typed < 3) return false;
    if (raga.indexOf(query.key) === 0) return true;
    if (query.key.length < 5 || Math.abs(raga.length - query.key.length) > 1) return false;
    return distance(query.key, raga) <= (query.key.length >= 8 ? 2 : 1);
  }

  // Lower score is a better match; -1 means no match.
  function score(query, song) {
    var titles = query.kannada ? [song.knTitle] : [song.enTitle, song.altTitle];
    var lyrics = query.kannada ? song.knLyrics : song.enLyrics;
    var sung = (query.kannada ? song.knSung : song.enSung) || "";
    var raga = query.kannada ? song.knRaga : song.enRaga;
    var i, at, best = -1;
    for (i = 0; i < titles.length; i++) {
      at = titles[i].indexOf(query.key);
      if (at === 0) return titles[i] === query.key ? 0 : 1;
      if (at > 0) best = 2;
    }
    if (best > 0) return best;
    var all = function (hay) {
      return query.words.every(function (w) { return hay.indexOf(w) !== -1; });
    };
    // A title with its raga: "jalandhara valaji".
    if (all(titles.join(" ") + " " + raga)) return 3;
    if (isRaga(query, raga)) return 3.5;
    // Kannada packs more sound into each character, so shorter words count.
    if (!(lyrics || sung) || query.typed < (query.kannada ? 2 : 3)) return -1;
    if (lyrics.indexOf(query.key) !== -1) return 4;
    if (sung.indexOf(query.joined) !== -1) return 4;
    // Otherwise every word must appear somewhere in the title or lyrics.
    if (query.words.length > 1 && all(titles.join(" ") + " " + lyrics + " " + sung)) return 5;
    return -1;
  }

  function parse(text) {
    var folded = fold(text);
    return { kannada: KANNADA.test(text), key: folded.replace(/ /g, ""), words: folded.split(" "), joined: joinedKey(text),
             typed: text.replace(/\s/g, "").length };
  }

  // Returns { items: [{song, inLyrics}], fuzzy: bool }.
  function search(songs, text) {
    var query = parse(text);
    if (!query.key) return { items: songs.map(function (s) { return { song: s }; }), fuzzy: false };
    var hits = [];
    songs.forEach(function (song, order) {
      var s = score(query, song);
      if (s >= 0) hits.push({ song: song, score: s, order: order, inLyrics: s >= 4 });
    });
    var fuzzy = false;
    if (!hits.length && query.key.length >= 4) {
      var allowed = query.key.length >= 8 ? 2 : 1;
      songs.forEach(function (song, order) {
        var d = query.kannada ? distance(query.key, song.knTitle)
          : Math.min(distance(query.key, song.enTitle), distance(query.key, song.altTitle));
        if (d <= allowed) hits.push({ song: song, score: d, order: order });
      });
      fuzzy = hits.length > 0;
    }
    hits.sort(function (a, b) { return a.score - b.score || a.order - b.order; });
    return { items: hits, fuzzy: fuzzy };
  }

  // One song of lyrics.json: [English, Kannada], then the same for the words
  // under the swaras, where the lyrics do not have them.
  function addLyrics(song, texts) {
    song.enLyrics = key(texts[0]);
    song.knLyrics = key(texts[1]);
    song.enSung = joinedKey(texts[2] || "");
    song.knSung = joinedKey(texts[3] || "");
  }

  root.SongSearch = { addLyrics: addLyrics, fold: fold, key: key, search: search, distance: distance, ragas: ragas, ragaKey: ragaKey };
})(this);
