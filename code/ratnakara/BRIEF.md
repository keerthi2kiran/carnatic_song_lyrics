# How to do one part
You translate one part of Shringy & Sharma's English edition of Sangita Ratnakara into Kannada, from page scans. Work from the repo root, g:\Keerthi\github\carnatic_song_lyrics.
`<S>` = C:/Users/Kavya/AppData/Local/Temp/claude/s/168174846259/scratchpad

1. Read code/ratnakara/RULES.md fully, then all of code/ratnakara/typed/1-3d.txt (approved model of style, level and format).
2. Read every page image of your part yourself with the Read tool, a few at a time, writing the file as you go. Zoom where small print, numbers or Devanagari is unclear. The books' footnotes are small: zoom in volume 2 as a habit.
3. Translate everything: verses, translation, every comment paragraph, every footnote, every table and notation. Do not shorten.
   Titles: `= ಅಧ್ಯಾಯ n: …` chapter, `== ಪ್ರಕರಣ n: Kannada name · Sanskrit title`, `== ಭಾಗ k: ಶ್ಲೋಕ a–b`. Chapters: 1 ಸ್ವರಗತಾಧ್ಯಾಯ, 2 ರಾಗವಿವೇಕಾಧ್ಯಾಯ, 3 ಪ್ರಕೀರ್ಣಕಾಧ್ಯಾಯ, 4 ಪ್ರಬಂಧಾಧ್ಯಾಯ.
4. Notation (prastaras, akshiptikas, alankaras): keep it exactly as printed, as G table rows, one cell per column, with the song syllables in their own row under the swaras. Give it once: where the book prints it both in Devanagari and in Roman, compare the two, settle differences by the scan and the Adyar text, and note a real difference in an M line. Long swaras as printed (ಸಾ, ರೀ, ಗಾ, ಮಾ, ಪಾ, ಧಾ, ನೀ). Mandra: dot in the Devanagari text ABOVE the letter (type ಸ̣), tara: vertical stroke above (type ಸ̇); check how your pages use the signs.
5. Volume 1 errata: <S>/v1/250R.png and 251L.png list the book's own corrections by page and line. Apply those for your pages silently.
6. Build (must be "checks clean"), run verses.py and settle every difference from the scan and the Adyar text. A difference that is only the saved text's slip needs no note.
7. (Compulsory; do not report before it is done.) Open the page images again and read your Kannada once more against the scan, page by page, for omissions, wrong numbers, dropped negatives and unnatural Kannada; fix what you find. Also check that no reference like [^3] sits in the wrong place.

Write only your own typed/<name>.txt and its built page. Do not touch the tools, other parts or these two files; no git; do not start other agents. Scratch files go in <S>/a-<name>/. Never send personal details to any website.

Report in English, in at most 12 lines: verse range covered, last page and topic, Q lines left open (each in one line), misprints corrected, anything unread. Be plain about anything not done or not checked.
