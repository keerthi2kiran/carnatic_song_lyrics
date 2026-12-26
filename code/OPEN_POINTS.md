# Open points (21 December 2026)

All 417 songs' notations are now in Kannada, except Alamelu Manga Nee, with his English notation below. Nothing is committed or pushed yet.

## Open tasks and review links (26 December 2026)

| What is open | Where |
|---|---|
| Commit and push the main folder; it has uncommitted editor changes | point 1 |
| Publish the `kannada-books` branch | point 20 |
| Questions on the typed books | points 16-19 |
| Check the typed books | the links below |
| Send the Honnappa review site to your guru, then apply the corrections | <https://claude.ai/artifact/JwhLwe1ziQBB7PuNcrouSN> |
| Finish Veene Sheshanna (6 of 53), then other books | points 27, 31 |
| Review the lyrics check findings | point 32 |
| SSP notation: its own list | `code/ssp/OPEN_POINTS.md` |

A link works only while its program is running. Start it from the repository folder with the command shown. Port 8024 is used by another session.

| Link | What | State | Start |
|---|---|---|---|
| <http://localhost:8001/> | Main site editor (lyrics and notation) | - | `python -B code/editor/server.py 8001` |
| <http://localhost:8002/> | Kriti Shataka | checked; on the site | `python -B code/shataka/editor.py 8002 --no-browser` |
| <http://localhost:8003/> | Sudhasagara (88) | points 16-18, 21 | `python -B code/sudhasagara/editor.py 8003 --no-browser --book sudhasagara` |
| <http://localhost:8004/> | Navaratnamale (15) | point 23 | `python -B code/sudhasagara/editor.py 8004 --no-browser --book navaratnamale` |
| <http://localhost:8005/> | Gururayara (24) | to check | `python -B code/sudhasagara/editor.py 8005 --no-browser --book gururaya` |
| <http://localhost:8006/> | Sukriti (11) | to check | `python -B code/sudhasagara/editor.py 8006 --no-browser --book sukriti` |
| <http://localhost:8007/> | Harapurisha (72) | to check | `python -B code/sudhasagara/editor.py 8007 --no-browser --book harapurisha` |
| <http://localhost:8008/> | Navagraha (9) | to check | `python -B code/sudhasagara/editor.py 8008 --no-browser --book navagraha` |
| <http://localhost:8009/> | Vasudeva Manjari 3 (8) | point 22 | `python -B code/sudhasagara/editor.py 8009 --no-browser --book vasudeva3` |
| <http://localhost:8010/> | Kovur (10) | you reviewed up to here | `python -B code/sudhasagara/editor.py 8010 --no-browser --book kovur` |
| <http://localhost:8011/> | Navaratri (9) | to check | `python -B code/sudhasagara/editor.py 8011 --no-browser --book navaratri` |
| <http://localhost:8012/> | Swati 2 (12) | to check | `python -B code/sudhasagara/editor.py 8012 --no-browser --book swati2` |
| <http://localhost:8013/> | Bhakti Sudha (16) | to check | `python -B code/sudhasagara/editor.py 8013 --no-browser --book bhaktisudha` |
| <http://localhost:8014/> | Ramaratnam (13) | to check | `python -B code/sudhasagara/editor.py 8014 --no-browser --book ramaratnam` |
| <http://localhost:8015/> | Lakshmiramana (62) | to check | `python -B code/sudhasagara/editor.py 8015 --no-browser --book lakshmiramana` |
| <http://localhost:8016/> | Mayuram (23) | to check | `python -B code/sudhasagara/editor.py 8016 --no-browser --book mayuram` |
| <http://localhost:8017/> | Visesha (25) | to check | `python -B code/sudhasagara/editor.py 8017 --no-browser --book visesha` |
| <http://localhost:8018/> | Meenakshisuta 2 (18) | to check | `python -B code/sudhasagara/editor.py 8018 --no-browser --book meenakshisuta2` |
| <http://localhost:8019/> | Alapana (19) | to check | `python -B code/sudhasagara/editor.py 8019 --no-browser --book alapana` |
| <http://localhost:8020/> | Copy of the site with the first eight books (branch `kannada-books`) | point 20 | `python -m http.server 8020 --bind 127.0.0.1` in `carnatic_song_lyrics-books/docs` |
| <http://localhost:8021/> | Todi (32) | to check; point 28 | `python -B code/sudhasagara/editor.py 8021 --no-browser --book todi` |
| <http://localhost:8022/> | Gita-Kusumanjali (36) | to check; point 29 | `python -B code/sudhasagara/editor.py 8022 --no-browser --book gitakusumanjali` |
| <http://localhost:8023/> | Sadasiva Rao (48) | to check; does file 43 belong to 42? | `python -B code/sudhasagara/editor.py 8023 --no-browser --book sadashivarao` |
| <http://localhost:8025/> | Honnappa Bhagavatar (101) | with your guru | `python -B code/sudhasagara/editor.py 8025 --no-browser --book omkara` |
| <http://localhost:8026/> | Kirtana Darpana 1 (65) | to check | `python -B code/sudhasagara/editor.py 8026 --no-browser --book darpana1` |
| <http://localhost:8027/> | Kirtana Darpana 2 (185) | to check | `python -B code/sudhasagara/editor.py 8027 --no-browser --book darpana2` |

## Decisions for you

1. Commit and push to main?
2. Keep the Word copies of the notations? They are 39 MB of the site's 200 MB. Where he has a web page or PDF, that would stay.
3. Translate the remaining meanings? 775 songs have an English meaning; 11 are in Kannada. Of the rest, about 160 also have notation, so those could come first.
4. Keep the guessed octave dots on pages nobody has checked, or hide them until checked?

## To check by ear or eye

5. Octave dots. His files have none (except Viriboni and the Kedaragowla varnam), so they are guessed. On the two pieces where they could be compared, about 92% were right. I looked over the nine listed songs and Vatapi; the others have not been looked at. Every page with guessed dots says so.
6. Sahitya spelling where the collection has lyrics: taken from your Kannada lyrics. Against ten songs spelled by hand, 96% of the syllables agreed.
7. Sahitya spelling where there are no lyrics (144 notations, listed below): worked out from his loose English, about 83% right in the same test, probably lower for Tamizh. Typical errors: ತ/ಟ, ದ/ಧ, ನ/ಣ, ಲ/ಳ and long or short vowels.
8. Parts not found in your lyrics, so also spelled automatically: Kamakshi (Yadukula Kambhoji, swara sahityas), Bhavamulona, Thaye Yashoda, Nanati Batuku, Vishalakshim.
9. My Kannada meanings for the 11 songs. I departed from the English on his pages in these places:
   - Jalandhara: ಜಪಾ ಕುಸುಮ is the hibiscus flower, not the chanting of japa; ನವ ಶಕ್ತಿ is nine shaktis, not "new energy".
   - Sri Saraswati: ನಿರ್ಜರ is the gods, not "non-stop".
   - Manasa Sancharare: the peacock feather, the cheeks and the mirror were mixed up.
   - Sudhamayi: flower arrows and a sugarcane bow; Brahma and Indra, not "king of fate".
   - Paridhana: the last line of the charana (ಅಗ್ಗದಿ ಗಮೇದು) is uncertain.
   The English shown for those songs is a shortened version of his text with these changes.

## To ask Shivkumar

10. Empty files on his site:
    - No usable copy at all: Alamelu Manga Nee (the page says so).
    - Empty PDF, rebuilt here from his Word or web copy: Amba Neelayatakshi, Chakkani Raja, Tera Teeyaga Rada, Thiruppavai 22, Ksheena Mai, the Sarasuda varnam.
    - Empty Word copy, link dropped: Aparadhamula, Kausalya, Munduvenuka, Pavanaguru, Rangapura, Sarasijanabha Sodari, Thiruppavai 22, Ksheena Mai, the Sapta Tala Alankara notes.
11. Likely slips in his notation, kept as they are:
    - Manasa Sancharare, "Mahaneeya kapola": the first half is half a unit too long.
    - Sadhinchene: one half of 7 and one of 9 units instead of 8.
    - Kedaragowla varnam: two chitteswara halves are off.
    - Sri Mahaganapathi: the slow and fast chitteswara put "dhi" on different swaras (M and N).
    - Viriboni, muktayi swara, 4th line: "N D D P" has a lower dot under P.
12. Segments of unusual length: 971 of 35001 in the 417 songs. Some are slips, some are pickups or remarks, and some may be reading errors. The songs with the most are listed below.

## Known limits

13. Not in Kannada: the written articles and class notes (Gentle Introduction, Basics Class 1 and 3, Vishnu Sahasranamam, the alankara notes). They are prose, not notation. The varisai and alankara exercises are converted but have no page of their own; only his files are linked.
14. The 144 other songs added from his site have notation but no separate lyrics.
15. Second-speed marks come from his underlines; where the PDF and web page differ (Maa Janaki, Maa Kelara, Mate Malayadhwaja, Manasa Guruguha, Teliyaleru, Veena Pustaka) some may be missing.

After correcting a file in `code/kannada`, set `"checked": true` in its first line. `python code/translit.py` then leaves it alone.

## Songs with the most unusual segment lengths

| Song | Unusual | All |
|---|---|---|
| Idadhu Padam Thooki | 31 | 104 |
| Era Napai | 11 | 51 |
| Sami Ninne | 8 | 39 |
| VeenaPustaka | 5 | 27 |
| Ungkal Puzhai (ತಿರುಪ್ಪಾವೈ 14) | 10 | 55 |
| Intha Chouka | 11 | 63 |
| Ksheenamai | 9 | 54 |
| Maayanai Mannu (ತಿರುಪ್ಪಾವೈ 5) | 10 | 60 |
| Kaddanuvariki | 7 | 44 |
| Inta Saukhyamani nE | 8 | 58 |
| Chakkani Raja | 14 | 103 |
| Nirajakshi Kamakshi | 6 | 46 |
| Vinatasuta | 7 | 54 |
| mAtE malaya dvaja | 12 | 93 |
| Narayana Ninna Namada | 16 | 127 |
| Emanine | 10 | 80 |
| Karavaigal Pin Cendru (ತಿರುಪ್ಪಾವೈ 28) | 6 | 48 |
| Paradevata | 7 | 56 |
| ThUmani mAdathu (ತಿರುಪ್ಪಾವೈ 9) | 6 | 48 |
| Arul Seyya Vendum | 13 | 114 |
| Pullum Silambina (ತಿರುಪ್ಪಾವೈ 6) | 23 | 205 |
| Balakrishnan | 5 | 46 |
| Maa Ramanan | 5 | 46 |
| Sakala Graha Bala | 8 | 74 |
| Kaarubaaru | 5 | 48 |
| Antaranga Bhakti | 6 | 58 |
| Raghunayaka | 6 | 60 |
| Viriboni | 7 | 72 |
| Evvare Ramaiah | 6 | 62 |
| mOhana rAmA | 8 | 85 |
| Aazhi Mazhai Kanna (ತಿರುಪ್ಪಾವೈ 4) | 7 | 75 |
| Kapali | 6 | 65 |
| Kaa vaa vaa | 7 | 78 |
| Karuna CheivAn Entu | 5 | 56 |
| Subramanyena | 5 | 56 |
| O Jagadamba | 9 | 102 |
| Sarasa Sama Dana | 5 | 58 |
| Alai Payudhe | 6 | 70 |
| Swara Raga Sudha | 9 | 105 |
| Ksheerasagara | 6 | 71 |
| yArO ivar yArO | 6 | 71 |
| Enna Thavam | 9 | 108 |
| Ranganathude | 5 | 61 |
| Rathnakanchuka | 9 | 110 |
| Janani Ninnu Vina | 10 | 123 |
| Saadinchane | 6 | 74 |
| Okapari | 16 | 200 |

## Notations without lyrics to compare with

- **Tamizh** (69): Aazhi Mazhai Kanna (ತಿರುಪ್ಪಾವೈ 4); Andavane; AngkaN Maa NyAlathu (ತಿರುಪ್ಪಾವೈ 22); Anru Ivvulagam (ತಿರುಪ್ಪಾವೈ 24); Antaranga Bhakti; Arul Seyya Vendum; Balakrishnan; Balasubramanyam Padame; Devar Munivar; Devi Neeye Thunai; Ekkalathilum; EllE Ilang KiliyE (ತಿರುಪ್ಪಾವೈ 15); Enna Thavam; Enna Thavam Seidanai; Eppadi Manam; Eppo VaruvarO; Etrra Kalangkal (ತಿರುಪ್ಪಾವೈ 21); Gajavadana; Gajavadana; Geetha Vadya; Guruvayurappane; Idadhu Padam Thooki; Innam En Manam; Ivan yArO ariyEn; Kaa vaa vaa; Kanaithillan Katrrerumai (ತಿರುಪ್ಪಾವೈ 12); Kapali; Karavaigal Pin Cendru (ತಿರುಪ್ಪಾವೈ 28); Karpagame; Katru Karuvai (ತಿರುಪ್ಪಾವೈ 11); Kisu Kisu Enru (ತಿರುಪ್ಪಾವೈ 7); Kizh Vanam (ತಿರುಪ್ಪಾವೈ 8); Koodarai Vellum (ತಿರುಪ್ಪಾವೈ 27); Kumaranthaal; Kurai Onrum Illai; Kuthu Vilakkeriya (ತಿರುಪ್ಪಾವೈ 19); Maa Ramanan; Maal Maruga; Maayanai Mannu (ತಿರುಪ್ಪಾವೈ 5); Malarinai Thunaiye; Margazhi Thingal (ತಿರುಪ್ಪಾವೈ 1); Muppathi mUvar (ತಿರುಪ್ಪಾವೈ 20); Muruga Muruga; Nambi Kettavar; NoRRu Chuvarkkam (ತಿರುಪ್ಪಾವೈ 10); Ongi Ulagalandha (ತಿರುಪ್ಪಾವೈ 3); Oruthi MaganAi (ತಿರುಪ್ಪಾವೈ 25); Paraamukham Yenaiyya; Piravaavaram; Pullin Vaay Kidanay (ತಿರುಪ್ಪಾವೈ 13); Pullum Silambina (ತಿರುಪ್ಪಾವೈ 6); Punnagai Onre; Senthil Andavan; Sevikka Vendum Ayya; Sharadhe; Sitran Siru kAlE (ತಿರುಪ್ಪಾವೈ 29); ThUmani mAdathu (ತಿರುಪ್ಪಾವೈ 9); Ungkal Puzhai (ತಿರುಪ್ಪಾವೈ 14); Unthu Matha Kalitran (ತಿರುಪ್ಪಾವೈ 18); Vaarana Mukha Vaa; Vaiyathu VaazveergaaL (ತಿರುಪ್ಪಾವೈ 2); Vanga Kadal(ತಿರುಪ್ಪಾವೈ 30); Venkataramana; amparamE thaNNIrE (ತಿರುಪ್ಪಾವೈ 17); mAlE manivannA (ತಿರುಪ್ಪಾವೈ 26); mAri malai (ತಿರುಪ್ಪಾವೈ 23); nAyakanAi ninra (ತಿರುಪ್ಪಾವೈ 16); petridalAm manamE; yArO ivar yArO
- **Telugu** (35): Durusuga; Emanine; Entho Prema; Evvari Bodhana; Intha Chouka; Intha Modi; Jalajakshi; Janani Ninnu Vina; Karunimpa; Korinavaramu; Maayamma Nannu; Mayateeta Swaroopini; Neemathisalaka; Nera Nammithi; Ninnu Juchi; Ninnukori; Nive Gatiyani; O Jagadamba; Parama Pavana; Parama Pavani; Raara Venugopa; Rama Dayajudave; Rama Ika Nannu; Ranganathude; Samba Shivayanave; Sami Dayajuda; Sami Ninne; Saraguna Palimpa; Sarasija Nabha; Sri Kamakshi; Tarunam Idamma; Tharuni Ninnu; Vaanchathonu; Vanajaksha; Vanajaksha
- **Sanskrit** (31): Amba Vani; Bhajare Gopalam; Bhavayami Raghuramam; Deva Deva; Himadri Suthe PAhimAm; Jaanaki Pathe; Janani Maamava; Kamalajaathala; Kausaleya Sri; Krupaya Paalaya; Ksheerasagara; Lalithe; Mahalakshmi Jaganmata; Narasimha Mamava; Pahimaam Sri RajaRajeshwari; Pankaja Lochana; Pavana Guru; Ranjani Mrudu Pankaja (Ranjani Mala); Rathnakanchuka; Saarasaksha; Saraseeruhasana Priye; Shankari Shankuru; Siddhi Vinayakam; Sri Kamakoti; Sri Kanchi Nayike; Sri Kumara Nagaraalaye; Sri Lalithe; Sri Mahaganapathim Bhajeham; Sri Ranganatham; VaraVeena; mAtE malaya dvaja
- **Unknown** (4): Analekara; Dheem Dheem (Thillana); Rere Sriramachandra; Sri Ramachandra
- **Kannada** (4): Keraya Neeranu; Krishna Nee Begane Baro; Kunda Goura; Padumanabha
- **Malayalam** (1): Karuna CheivAn Entu

## Arohanam and avarohanam (added 21 December 2026, rechecked the same day)

Song pages show the raga's arohanam and avarohanam under the facts. After
wrong scales were found (Athana, then more), every scale was rechecked:

- A scale is shown only where two or more sources give exactly the same
  notes: karnatik.com, Wikipedia's List of Janya ragas, the raga's own
  Wikipedia article, and ragasurabhi.com. The page names the sources that
  agree. Where two versions tie and use the same notes (they differ only in
  vakra phrasing), the article's version is used. Bhairavi and Sahana are now
  set by hand. "Samantha - Bhairavi" and "Samavarali - Bhairavi" are different
  ragas from Bhairavi: their Bhairavi part is held ("hold" in
  code/ragas_checked.json), so only Samantha / Samavarali is shown.
- Scales checked by hand go in code/ragas_checked.json and win over the
  sources, for that exact name only (not inside combined names such as
  "Desakshi - Kanada"): Mayamalava Gaula, Malavagaula, Devagandhari, Begada
  (from ragasurabhi.com; its avarohanam ends on R2 on purpose), Kanada,
  Sahana, Bhairavi and Yamuna Kalyani (rasikas.org, the same as karnatik.com).
  From rasikas.org posts, approved one by one: Rudrapriya, Bangala,
  Dhavalangam - Dhavalangi ("one_raga": one raga under two spellings),
  Dhauta Panchamam, Jaya Suddha Malavi, Purnashadjam (S R2 G2 M1 N2 N2 S as
  posted: to be checked), Udaya Ravichandrika, Kama Vardhini and Ranjani.
  Each entry's note gives the post. An entry can
  instead name an SSP raga ("ssp": "65.4"): Saranga shows SSP's mūrcchana on
  all its pages, "#" before ma as SSP prints it.
- Everything else is held back, not shown: 103 raga names with no scale at all (191 songs), and 19 combined names
  where only one part has a scale.
  code/scale_check.txt lists, for every raga name, what each source gives,
  so the held ones can be decided by hand and added to ragas_checked.json.
- Run: `python -B code/raga_scales.py <download folder>` (it calls
  code/check_scales.py), then build the site.
- Names are matched whole first. The old loose matching had given Athana
  Attan's scale, Bhairavi bhairavam's, Surati Sūryā's, Nagasvarali
  Nagavarali's and others; spellings that only match loosely are now used only
  where checked by hand (BY_HAND in code/raga_scales.py).
- Songs with SSP notation show SSP's own mūrcchana instead (see
  code/ssp/OPEN_POINTS.md).

## Books typed from scans (added 25 December 2026)

17 books, 434 pieces, each in its own folder in `code/`. The first eight
(Sudhasagara to Kovur, 237 pieces) are ready on the local branch
`kannada-books`, in the separate copy `carnatic_song_lyrics-books`. Nothing of
this is pushed or merged.

### Decisions for you

16. ವಾಸುದೇವನ ನೆನೆದು (Sudhasagara 10): the book gives Vijaya Dasa. The site has
    nearly the same song, ಈ ಶರೀರದ ಭ್ರಾಂತಿ (Kriti Shataka 17), under Purandara
    Dasa, and the book says it is also sung with Purandara's ankita. Put it on
    that page with a note, or keep a page of its own (as now)?
17. ತಂದೆಯಾಗಿ ತಾಯಿಯಾಗಿ, suladi (Sudhasagara 75): the book gives Vyasaraya. The
    site has it from Sangita Sampradaya Pradarshini under Purandara Dasa. The
    same question.
18. ಹಸುಗಳ ಕರೆವ ಧ್ವನಿ (Sudhasagara 78): its notation is on the site's SSP page
    titled "ಹಹೂಕಳ", which looks like a misreading. Correct that title?
19. Raga names: ಹನುಮತೋಡಿ is listed as Thodi, ಭೂಪಾಳಿ as Bhupalam, and ಜಂಜೋಟಿ,
    ಜುಂಜೋಟಿ, ಝುಂಝೂಟಿ and ಝುಂಝೋಟಿ as Janjooti. ಹಿಂದುಸ್ಥಾನಿ ಕಾಪಿ and
    ಪ್ರಾಚೀನದೇವಗಾಂಧಾರಿ are kept as ragas of their own. All right?
20. Publish the branch? It also brings to the live Kriti Shataka pages ದ for ಧ
    and the octave corrections in songs 4, 8 and 13. Before that, copy the eight
    book folders to the branch again (they are a snapshot) and rebuild.

### Lines to look at in the eight books

21. Sudhasagara 53 ರಾಮನಾಮ ಭಜಿಸಿದವಗೆ, charana line 1: 3¾ units instead of 4, at
    «ಮೌನಿ» (as saved in the editor).
22. Vasudeva Manjari 5 ದಾಶರಥೇ (as saved in the editor): anupallavi line 4 has
    8½ units instead of 8; charana line 6 has 5½ and 9 instead of 6 and 8.
    Perhaps meant as groups of three.
23. Navaratnamale 13 ಬಂದನೇನೆ ರಂಗ, at «ಉಂಗುರ»: one unit too many in the print.

### Books not checked yet

24. Eleven books, 265 pieces. The numbers are the songs with a doubt marked in them:

    | Book | Port | Pieces | Songs with doubts |
    |---|---|---|---|
    | navaratri | 8011 | 9 | 2, 5, 6, 8 |
    | swati2 | 8012 | 12 | 15, 20, 22, 23, 24 |
    | bhaktisudha | 8013 | 16 | 2, 13 |
    | ramaratnam | 8014 | 13 | 2–10, 12, 13 |
    | lakshmiramana | 8015 | 62 | 1, 10, 14, 15, 20, 22, 23, 35, 36, 44, 46, 47, 50, 55, 57 |
    | mayuram | 8016 | 23 | 2, 4–9, 11, 13–18, 20–23 |
    | visesha | 8017 | 25 | 2, 3, 4, 6, 7, 11, 14, 15, 18, 19, 21–24 |
    | meenakshisuta2 | 8018 | 18 | 8, 11, 17, 18 |
    | alapana | 8019 | 19 | 1, 2, 5, 6, 7, 9, 14 |
    | todi | 8021 | 32 | 3, 4, 5, 6, 8, 11, 12, 13, 22, 25, 28 |
    | gitakusumanjali | 8022 | 36 | 9, 19, 22, 25, 29, 31, 35 |

25. When these are added: Bhakti Sudha 12 is the same song as Sudhasagara 10, and
    Bhakti Sudha 2 the same as Sudhasagara 83 (ಸತತ ಗಣನಾಥ).

### Later, when you say so

26. Left out of alapana (Raga Alapana Paddhati): 181 one-line pallavis (printed
    pages 9–45, one more on 95) and the alankara songs (pages 56–61).
27. More books from the collection: going on, one after another. What there is and
    which scans are good: `books/notation-survey.md`.
28. Todi (Tyagaraja, ed. M. R. Shankaramurthy): the meanings in Kannada are not
    typed. Some rows are lost in the scan itself: two in song 12, the first two
    sangatis of song 28, the line ends on printed pages 29–30 (song 11), and many
    letters on printed page 55 (song 22). Another copy of the book would be needed.
    Bars left as printed though they do not fit the tala: songs 6, 8, 13, 25, 28.
    Most of the 32 songs already have a page on the site.
29. Gita-Kusumanjali (H. Yoganarasimham): the book's own list of corrections (its
    last page) is followed, with a remark at each place. The notes explaining
    points of raga and tala (ಟಿಪ್ಪಣಿ) are not typed. Song 35 opens with three phrases
    without bar lines; left as printed. In song 31 a × stands over two notes; the
    book does not say what it means.
30. Chandrasekhara Kriti Ratnamala part 4 (0062) is left out: it holds ten one-line
    pallavis in rare talas, each worked out in six speeds, and no songs.
31. Books typed on 26 December 2026, all waiting to be checked against the scans:
    - Sadasiva Rao (0046, code/sadashivarao, port 8023): complete, songs 1-35 and
      the appendix (files 36-48; see PROOFREADING.md there; 43 may belong to 42).
    - Honnappa Bhagavatar, Omkara Nadasudha (0154, code/omkara, port 8025): complete,
      101 pieces (5 varnas, then kritis 1-96 as files 6-101). The book's own list of
      corrections is applied. Doubts: files 3, 8, 15, 19, 28, 97. Its own review site
      for the guru is https://claude.ai/artifact/JwhLwe1ziQBB7PuNcrouSN (made by
      code/omkara/site.py; not linked from the main site; the user shares it). After
      corrections: build, run site.py, upload again.
    - Veene Sheshanna (0047, code/sheshanna): 6 of 53; resume at piece 7, PDF 78.
      Printed pages 196-197 are missing from the scan.
    - Kirtana Darpana vol. 1 (111, code/darpana1, port 8026): complete, 65 pieces;
      14 bars left as printed.
    - Kirtana Darpana vol. 2 (112, code/darpana2, port 8027, INDEX.md): complete,
      185 pieces; 158 have every bar right, 27 have 53 flagged bars. Missing from
      the scan: printed pages 210 and 393-396. Kritis 1-102 were typed one by one;
      kritis 103-105 and the pieces from 251 on were typed by smaller agents and
      are rougher (syllable placing in particular, most of all the tillanas
      311-321). Some scales are blank. talas.json lets an Adi bar of 16 or of 4
      units pass (for pieces printed that way), so the tala check is looser there.

32. Lyrics check (code/lyrics_check, 26 December 2026): findings are proposals;
    review report.html, confidence 3 first. See its README.md.
