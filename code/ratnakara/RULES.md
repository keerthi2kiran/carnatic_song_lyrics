# ಸಂಗೀತರತ್ನಾಕರ: rules for translating

Source: Shringy & Sharma's English edition, 2 volumes, poor scans. Each part goes to `typed/<chapter>-<section><part>.txt`,
is built with `python -B code/ratnakara/build.py <name>` (must say "checks clean"), and makes `review/<name>.html`.
Approved model of style and level: `typed/1-3d.txt` (technical), `typed/1-2a.txt` (philosophical). Read one before starting.

## What goes in
- Everything on the page, in order: Sanskrit verses, translation, all comments, all footnotes, all tables and charts. No summarising, no skipping.
- Read the page IMAGES. The PDF's text layer is garbage. Ignore handwritten marks and underlines. Zoom wherever a letter is unsure.
- Never guess: text that cannot be read or is cut off is `[…]` with a Q line. Never invent a verse, note or number.
- Just follow the book. No global corrections; settle each place by itself.

## Line marks (one item per line)
- `=` chapter title, `==` section title / part line; `@ Kannada | Sanskrit` part heading
- `# (n) Kannada title | Sanskrit title | ಶ್ಲೋಕ a–b | 98R 99L` scan halves (sheet number + L/R)
- `V` one verse, halves split by ` / `, ending `॥39॥`; a half verse alone ends with `।`
- `T` translation, `C` comment paragraph, `S` small heading, `L` list item, `G` table row (cells split by `|`, first row = header)
- `N1` … footnotes of that `#` section, renumbered from 1; the text refers to them as `[^1]`. ` | ` in a note = new paragraph
- `Q` only for OPEN doubts (for experts). `M` for a settled correction of the book's misprint, or where the English differs from the Sanskrit. Anything another source settles gets no Q.
- `X` a plain explanation of our own: rarely, only where the text is unclear to an ordinary reader

## Language
- Plain, natural literary Kannada as in the models; not word for word English, not heavy Sanskrit. "about X" is ‘X ಬಗ್ಗೆ’, not ‘X ಅನ್ನು ಹೇಳುವ’.
- Prefer plain active forms: ವಿವರಿಸಿದೆ, ಹೇಳುತ್ತಾರೆ, ಪಡೆಯುತ್ತಾರೆ; use -ಲಾಗಿದೆ / -ಲಾಗುತ್ತದೆ sparingly.
- Where English and Sanskrit differ, follow the Sanskrit, with an M line. Words the Sanskrit leaves unsaid go in ( ).
- Verse numbers in translation: (39ಪೂ), (39ಉ), (44ಉ–46ಪೂ); quarters: "31, ಎರಡನೆಯ ಪಾದದಿಂದ–35, ಮೊದಲ ಪಾದ". The book's a-b / c-d become ಪೂ / ಉ.
- Commentators: K = ‘ಕ’ (Kallinatha), S = ‘ಸಿಂ’ (Simhabhupala). K. R. = ಕೆ.ಆರ್. = ಕುನ್ಹನ್ ರಾಜಾ.
- English technical words may follow the Kannada in brackets in Roman. Titles of English books stay in Roman; Sanskrit titles in Kannada in ‘ ’.
- jiva is masculine: ಜೀವನು, ಜೀವರು, with ಅವರು/-ತ್ತಾರೆ; its genitive is typed `ಜೀವನ*`.
- Authors are ಅವನು for the ancients (ಶಾರ್ಙ್ಗದೇವನು, ಮತಂಗನು, ಭರತನು), ಅವರು for modern scholars.

## Spelling
- Nasal before a stop or ಶ ಷ ಸ ಹ inside a word is ಂ (ಅಂಗ, ಪಂಚಮ, ಅಂಶ); not ನ್ನ, ಮ್ಮ, ನ್ಮ; ಶಾರ್ಙ್ಗ stays. Do not join words so that a nasal meets a stop: put a space.
- One consonant after ರ್ (ಮಾರ್ಗ, ಸರ್ವ; not ರ್ಮ್ಮ). Verses end in -ಮ್ as printed.
- Arabic digits everywhere. Avagraha ಽ joined to the word. Commas in verses as printed. Keep ಕ್ರುಷ್ಟ.
- ಶ್ರುತಿ, never ಶೃತಿ. No Devanagari letters left (।  ॥ are fine).

## Terms
grama ಗ್ರಾಮ · murchana ಮೂರ್ಛನಾ · krama ಕ್ರಮ · tana ತಾನ · kutatana ಕೂಟತಾನ · shuddhatana ಶುದ್ಧತಾನ · prastara ಪ್ರಸ್ತಾರ · khandameru ಖಂಡಮೇರು ·
nashta/uddishta ನಷ್ಟ/ಉದ್ದಿಷ್ಟ · sadharana ಸಾಧಾರಣ · varna ವರ್ಣ · alamkara ಅಲಂಕಾರ · jati ಜಾತಿ · graha ಗ್ರಹ · amsha ಅಂಶ · nyasa ನ್ಯಾಸ ·
apanyasa ಅಪನ್ಯಾಸ · sannyasa ಸಂನ್ಯಾಸ · vinyasa ವಿನ್ಯಾಸ · alpatva/bahutva ಅಲ್ಪತ್ವ/ಬಹುತ್ವ · shadava/audava ಷಾಡವ/ಔಡುವ (as the verse has it) ·
giti ಗೀತಿ · kapala ಕಪಾಲ · kambala ಕಂಬಲ · resonance ಅನುರಣನ · pitch ಎತ್ತರ · register ಸ್ಥಾಯಿ · heptad ಸಪ್ತಕ · interval ಅಂತರ/ಸ್ವರಾಂತರ ·
tonic ಮೂಲಸ್ವರ · consonance ಸಂವಾದ · dissonance ವಿವಾದ · overlapping (of notes) ಸಾಧಾರಣ · note ಸ್ವರ · melody ರಾಗರೂಪ/ಸ್ವರಾವಳಿ · composer ವಾಗ್ಗೇಯಕಾರ ·
text (of a song) ಸಾಹಿತ್ಯ/ಪದ · tempo ಲಯ · time-measure ತಾಲ · author ಗ್ರಂಥಕರ್ತ · text (the book) ಮೂಲ/ಗ್ರಂಥ
Swara letters in tables: ಸ ರಿ ಗ ಮ ಪ ಧ ನಿ. Mandra = dot below in the book, tara = line/dot above: type ಸ̣ (U+0323) for mandra and ಸ̇ (U+0307) for tara, after the vowel sign (ಸಾ̣); the page draws them as dots.
kala (phrase, line of a prastara) in running text ಕಲೆ, ಕಲೆಯ, ಕಲೆಗಳು; alankara phrase tables have the header ಕಲೆ 1 | ಕಲೆ 2 …

## Checking
1. Build: "checks clean". 2. Verses against the saved Sanskrit (which repeats some of this book's slips) and the Adyar edition.
3. Read the prose once more against the scan, looking for lines left out, wrong numbers and negatives.

## Tools (run from the repo root)
- Page images: 3x PNGs, one per half sheet, `<S>/v1/108L.png`, `<S>/v2/016R.png`. An even printed page n is the L half, the odd page n+1 the R half of the same sheet.
  Vol 1: even n up to 196 = sheet 28+n/2; pages 198-201 are MISSING from the scan; even n from 202 = sheet 26+n/2.
  Vol 2: even n up to 14 = sheet 16+n/2 (page 1 = 016R); one sheet is scanned twice there; even n from 16 = sheet 17+n/2. Always confirm by the number printed on the page.
- `python -B code/ratnakara/tools/zoom.py <out.png> <vol> 108L:.4:.7` zooms into a strip.
- `python -B code/ratnakara/tools/verses.py <name>` compares the verses with the saved Sanskrit.
- `python -B code/ratnakara/tools/adyar.py <vol> <page>…` prints the Adyar text (OCR, with slips), for doubtful places and for what the commentators really say.

## Division of work
A part owns every topic (`#`) whose heading begins on its pages, and follows its last topic to the end even past its last page. Text on its first page that belongs to an earlier topic is left to the part before.
A page range given as reaching a section's end includes the colophon (ಇತಿ …) if the book prints one, typed as a V line; if it prints none, add none.

Spell the scholar Nijenhuis ನೈಯೆನ್‌ಹೌಸ್ everywhere.

Chapter 2 (raga) terms, as in 2-1: ಗ್ರಾಮರಾಗ, ಉಪರಾಗ, ರಾಗ, ಭಾಷಾ, ವಿಭಾಷಾ, ಅಂತರಭಾಷಾ (plural -ಗಳು), ಜನಕರಾಗ; ಗೀತಿ: ಶುದ್ಧಾ, ಭಿನ್ನಾ, ಗೌಡೀ, ವೇಸರಾ, ಸಾಧಾರಣೀ; raga classes ಶುದ್ಧ, ಭಿನ್ನ, ಗೌಡ, ವೇಸರ, ಸಾಧಾರಣ; ಓಹಾಟೀ, ಗಮಕ, ಕಂಪಿತ, ವರ್ಣ, ಸ್ಥಾಯಿ, ಆಲಾಪ.
Raga names drop the final -ಮ್; bhasha names keep the long ending (ಸೌವೀರೀ, ಮಾಲವವೇಸರೀ). ಟಕ್ಕ, ಬೋಟ್ಟ, ಷಾಡವ, ಷಡ್ಜಕೈಶಿಕ, ಭಮ್ಮಾಣಪಂಚಮ, ಪ್ರೇಂಖಕ (= ಹಿಂದೋಲ).

Mandra and tara marks in volume 2 (notation in alapa, karana, vartani, aksiptika). A round dot = mandra (U+0323), an upright stroke = tara (U+0307). On the worn scan a dot over the ā-stroke easily looks like a stroke: NEVER take tara as the default. Decide in this order:
1. a shape that is clear at high zoom (tools/zoom.py; compare with an anusvara dot in the song text of the same page);
2. Kallinatha's words in the Adyar edition, and what the verse says (ಮಂದ್ರಭೂರಿ, ತಾರಷಡ್ಜಗ್ರಹ …);
3. the saved Sanskrit text, which writes mandra as anusvara (सां, also hidden in sandhi: माम्पां, गाङ्गां) and tara as an apostrophe (सा').
Run `python -B -X utf8 tools/marks.py <part>`: it lists every swara whose mark differs from the saved text. Look at each on the scan and settle it. Passages it can't match well (few swaras "matched") must be compared by eye. When the scan is unclear and 2 is silent, follow the saved text. No general Q line about unclear marks; an M line only where a clear print differs from the other sources.

## Worn swara letters (volume 2)
In worn print स (left hook lost) looks like म, and sometimes like ग; the first letters read were wrong in this way. After typing any alapa, karana, rupaka or akshiptika run `python -B -X utf8 code/ratnakara/tools/marks.py <part> letters`. It lists every swara that differs from the saved text. Look at each place on the scan at 3x zoom or more:
- the scan clearly shows our letter: keep it (the book's reading);
- the scan clearly shows the saved letter: correct ours;
- the letter is worn and could be either: follow the saved text (check the Adyar text too if they may differ), without a note.
Real differences between the book and the saved text go in one short M line per raga, not one each. The tool can align to a wrong passage (long unmatched runs): then compare by eye with the right place in tools/saved-sanskrit.txt.

## Chapters 3 and 4
Titles: `= ಅಧ್ಯಾಯ 3: ಪ್ರಕೀರ್ಣಕಾಧ್ಯಾಯ` or `= ಅಧ್ಯಾಯ 4: ಪ್ರಬಂಧಾಧ್ಯಾಯ`, then `== ಭಾಗ k: ಶ್ಲೋಕ a–b` (a=1, b=2 …). Give a `== ಪ್ರಕರಣ` line only if the book itself divides the chapter into numbered sections.
Terms: vaggeyakara ವಾಗ್ಗೇಯಕಾರ · gandharva ಗಾಂಧರ್ವ · gana ಗಾನ · marga/deshi ಮಾರ್ಗ/ದೇಶೀ · gayana/gayani ಗಾಯನ/ಗಾಯನೀ · shabda (voice) ಶಬ್ದ · sharira ಶಾರೀರ · gamaka ಗಮಕ · sthaya ಸ್ಥಾಯ (plural ಸ್ಥಾಯಗಳು; not ಸ್ಥಾಯಿ) · alapti ಆಲಪ್ತಿ · ragalapti ರಾಗಾಲಪ್ತಿ · rupakalapti ರೂಪಕಾಲಪ್ತಿ · vrinda ವೃಂದ ·
prabandha ಪ್ರಬಂಧ · dhatu ಧಾತು · udgraha ಉದ್‌ಗ್ರಾಹ · melapaka ಮೇಲಾಪಕ · dhruva ಧ್ರುವ · antara ಅಂತರ · abhoga ಆಭೋಗ · anga (svara, biruda, pada, tena/tenaka, pata, tala) ಅಂಗ (ಸ್ವರ, ಬಿರುದ, ಪದ, ತೇನಕ, ಪಾಟ, ತಾಲ) · jati (of prabandhas: medini …) ಜಾತಿ (ಮೇದಿನೀ, ಆನಂದಿನೀ, ದೀಪನೀ, ಭಾವನೀ, ತಾರಾವಲೀ) · suda ಸೂಡ · ali ಆಲಿ · viprakirna ವಿಪ್ರಕೀರ್ಣ · salagasuda ಸಾಲಗಸೂಡ ·
Names of talas, prabandhas and metres drop the final -ಮ್ in running text. Prabandha names follow the Sanskrit (ಏಲಾ, ಕರಣ, ಢೆಂಕೀ, ವರ್ತನೀ, ಝೋಂಬಡ, ಲಂಭ, ರಾಸ, ಏಕತಾಲೀ). Metre and metrical feet (gana: ಮಗಣ …), laghu ಲಘು, guru ಗುರು, druta ದ್ರುತ, pluta ಪ್ಲುತ.

- *S. Rāj* in the footnotes is the book ‘ಸಂಗೀತರಾಜ’ (of Kumbha), never a person; *S.R.* is ಸಂಗೀತರತ್ನಾಕರ.
