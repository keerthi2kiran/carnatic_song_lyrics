# Sangita Sampradaya Pradarshini: open points (21 December 2026)

349 compositions from the English web edition (Swami and Vidya Jayaraman) are in
Kannada with their gamakas. 215 of them are on existing song pages, below
Shivkumar's notation where there is one. The other 134 have new pages
(SSP_<id>_<name>.html), and all 349 are listed by mela on ssp.html. That page
also has the key to the symbols and is linked from notation.html. The site
builds with no broken links (25,316 local links checked). Nothing is committed
or pushed yet.

How it works: `python -B code/ssp/convert.py` reads the PDFs into
code/ssp/data/<id>.json (about 35 s), `python -B code/ssp/match.py` finds the
song pages (code/ssp/matches.json), and `python -B code/static.py` builds the
site. The PDFs stay outside the repo, in G:\Keerthi\carnatic_song_lyrics\SSP.

## Decisions for you

1. Commit and push?
2. Gitas, tanas and sancharis are left out, as you asked. The converter already
   reads them; remove SKIP_TYPES in convert.py to bring them in (about 400 more
   pieces, mostly tanas and sancharis without sahitya).
3. Credit: each piece names the 1904 book, the English web edition and its
   authors, the PDF and the page. It has no link, because I don't know the
   edition's web address. Add one if you want, and ask the authors whether they
   are happy with this use.
4. 15.27.2 (rāma rāma kali, rāmakali): the page heading says Subbarāma
   Dīkṣita, but the book's outline gives Muttusvāmi Dīkṣita. I put it on the
   Dikshitar page rAma_rAma_kali.html. Keep it there?

## Not yet checked by hand

5. No piece is marked "checked". The program checks every page, but nobody
   has compared them with the book yet, so each page says so. To check and
   correct, run `python -B code/editor/server.py` and open
   http://localhost:8001/: every song page gets an edit button, and the
   editor shows the PDF page beside the notation. Tick each section once it
   matches the book; when all are ticked the note on the page goes away. A
   piece saved there is marked "edited" and the converter never redoes it.
   `python -B code/ssp/compare.py <id>` still makes a side-by-side picture.
   I compared these by eye: 29.9.2 (Vatapi), 22.19.3, 15.22.3 and 29.16.1.
6. What the program reported (ids are in each file's "check" field):
   - two syllables under one swara: 97 pieces. This is usually a long word
     printed whole, such as a bold mudra. It is shown under the first swara,
     as printed.
   - text the program could not place: 28 pieces. These are stray digits, *,
     # and single letters (ā, vā, ul…), mostly footnote marks; they are shown
     greyed in the line. Pieces: 8.0.5, 8.2.2, 15.8.2, 15.11.3, 15.11.4,
     15.24.2, 15.30.1, 15.30.3, 20.1.3, 20.3.9, 20.9.9, 20.9.11, 20.14.2,
     28.1.3, 28.8.3, 28.8.5, 28.12.4, 28.13.3, 28.13.5, 28.14.3, 28.16.3,
     29.0.3, 29.10.5, 36.0.8, 43.0.3, 51.0.4, 53.0.3, 65.0.3.
   - a gamaka with no swara under it: 15.14.2, 20.4.3, 20.9.10, 20.14.3,
     29.0.6.
   - a kaala line under no swara: 20.3.3, 22.10.4, 22.11.3.
7. Timing: 1,419 of 6,068 lines do not add up to the usual length for their
   tala. The pieces I checked are printed that way in the book, so this is
   only a guide for where to look.

## Spelling and titles

8. Swaras and sahitya are converted letter for letter from IAST. So the
   Kannada follows the English edition, not the usual spelling:
   - ṅk becomes ಙ್ಕ and ñc becomes ಞ್ಚ, where ಂಕ and ಂಚ are more usual.
   - Where the English prints n before a consonant, it stays ನ್: the
     headings' "prabandham" becomes ಪ್ರಬನ್ಧಮ್. The sahitya mostly has ṁ
     (aṁbā), which becomes ಂ.
   - A ṁ printed as its own syllable joins the syllable before it ("li ṁ"
     ಲಿಂ, "tha ṁ" ಥಂ); a "-" between them does not stop it ("dā - ṁ"
     ದಾಂ). A further ṁ, or one with no vowel before it, becomes a dot
     ("ga ṁ ṁ" ಗಂ, ·). A syllable starting with ṁ gives it to the syllable
     before. 1,417 ṁ were joined and 478 became dots.
   - A syllable that is only a consonant takes the vowel printed after it
     ("b ṙṁ" ಬೃಂ, 13 places).
   - A lone m, or a word ending in m, stays ಮ್.
   - These three rules change the Kannada only; the IAST stays as printed.
   - ṙ is read as ṛ (ೃ).
   - Accents the scheme does not have (ḣ, ṡ, ȧ, ụ, ỵ, ŕ) become the plain
     letter.
9. Titles come from the book's outline, matched against the sahitya. 39 are
   not sure; their spelling should be checked (titles marked "title_unsure"
   in the data). Examples: 20.9.5 'aryam abhayambam', 29.9.1
   'caṁdaseyaḷaruṁa', 53.0.3 'ninikori', 65.2.6 'vanajaksi', 66.1.1
   'ānaṁdāmṙtakarṣaniṇ'. On a matched page the site's title is shown, not
   this one.
10. 11 pieces have no name (mostly prabandhams). They are titled by type and
    raga, e.g. "Prabandham (Gaula)".
11. Composer names on the new pages are mapped to one spelling each, e.g.
    Kumāra Eṭṭappa and Kumāra Eṭṭēndra both become Kumara Ettendra Maharaja.
    "pūrvīkas", "pūrvācāryas" and "prācīna padam" become Traditional. The
    list is COMPOSERS in code/ssp/site.py.

## As printed, meaning not known

12. The book's hooked uprights (shown as a line with a hook and a dot) are
    drawn as printed. I could not find what they mean in the key.
13. "·" (one held akshara) and the ↗ … ↖ braces are shown as printed.
14. The errata at the end of some pieces (✍ marks) are shown as printed, under
    their own heading. They are not applied to the notation.

## Mūrcchana (added 21 December 2026)

Pages with SSP notation show the raga's mūrcchana (ārōhaṇa and avarōhaṇa) as
SSP prints it, in place of the scale from karnatik.com or Wikipedia.
`python -B code/ssp/murcchana.py` reads all 188 from the PDFs into
code/ssp/murcchana.json; the 118 ragas of the pieces on the site are all there.

- They are shown exactly as printed, so some have no tara dot where one is
  meant (mēḷa 1 kanakāmbari: "S ♭r m p ♭d S"), and long swaras stay long.
- The book misprints some labels ("āōhaṇa", "ōhaṇa", "avaōhaṇa"); the reader
  allows for them.
- Seven ragas have a second ārōhaṇa or avarōhaṇa later, in the prose (lists of
  prayōgas); only the first, the one in the mūrcchana box, is used.
- "#" before a swara (mēḷa 43 gīrvāṇi) is kept as printed.

## Notes, dedications and English plurals (added 22 December 2026)

- Notes the PDF reader had cut down to their last word are back, in Kannada,
  with the English as printed beside the IAST: 65.1.4 (the three kālas in the
  fourth svara), 22.9.2 (maṇipravāḷa) and 15.4.2 (the kīrtana on Eṭṭappa
  Mahārāja). They are "note" blocks in code/ssp/data.
- Dedications are shown in English as printed ("lang": "en" on the heading):
  28.12.7, 29.12.4 (their lost lines put back) and 28.7.3 (the Ode, which had
  been read onto the end of 28.7.2).
- English plurals in headings are written as Kannada words (code/ssp/kannada.py,
  WORDS): kālas ಕಾಲಗಳು, svarams ಸ್ವರಗಳು, sāhityas ಸಾಹಿತ್ಯಗಳು, caraṇams ಚರಣಗಳು;
  jatisvaram is ಜತಿಸ್ವರ.
- 29.17.2: the last caraṇam line of page 356 (verses 1–3, "sa va ni gra ha …")
  was not read; only stray "." headings were left, now removed. The line is
  still missing.
