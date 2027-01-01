"""The books typed from scans: what each one is, and the site's names for their
composers, talas, ragas and sections. Used by site.py."""

# code: the letters its new pages start with; index: its list page
BOOKS = {
    "sudhasagara": {
        "code": "HKS", "index": "sudhasagara", "kn": "ಹರಿದಾಸ ಕೀರ್ತನ ಸುಧಾಸಾಗರ, ತೃತೀಯ ತರಂಗ",
        "en": "Haridasa Kirtana Sudhasagara, vol. 3", "by_kn": "ಎನ್. ಚೆನ್ನಕೇಶವಯ್ಯ", "by": "N. Chennakeshavaiah", "year": 1974,
        "about": "songs of the Haridasas", "type": "Keerthanas", "language": "Kannada"},
    "navaratnamale": {
        "code": "NRM", "index": "navaratnamale", "kn": "ಶ್ರೀ ಪುರಂದರದಾಸರ ನವರತ್ನಮಾಲೆ",
        "en": "Sri Purandara Dasara Navaratnamale", "by_kn": "ಶ್ರೀ ಪುರಂದರದಾಸರ ನಾಲ್ಕನೆಯ ಶತಮಾನೋತ್ಸವ ಸಮಿತಿ",
        "by": "the Sri Purandara Dasa Fourth Centenary Committee", "year": 1964,
        "about": "songs of Purandara Dasa", "type": "Keerthanas", "language": "Kannada"},
    "gururaya": {
        "code": "GRK", "index": "gururaya", "kn": "ಅಭಿಜ್ಞಾನ ಗುರುರಾಯರ ಕೃತಿರತ್ನಮಾಲ",
        "en": "Abhijnana Gururayara Kritiratnamala", "by_kn": "ಆರ್. ಕೆ. ಸೂರ್ಯನಾರಾಯಣ", "by": "R. K. Suryanarayana", "year": 1994,
        "about": "compositions on Sri Raghavendra", "type": "Krithis", "language": "Sanskrit"},
    "sukriti": {
        "code": "SUK", "index": "sukriti", "kn": "ಸುಕೃತಿ", "en": "Sukriti", "by_kn": "ಮೈಸೂರು ಟಿ. ಚೌಡಯ್ಯ",
        "by": "Mysore T. Chowdiah", "year": 1977, "about": "compositions of Mysore T. Chowdiah",
        "type": "Krithis", "language": "Sanskrit"},
    "harapurisha": {
        "code": "HPR", "index": "harapurisha", "kn": "ಹರಪುರೀಶಾಂಕಿತ 72 ಜನಕರಾಗಗಳ ಕೃತಿಮಾಲಾ",
        "en": "Harapurishankita 72 Janaka Ragagala Kritimala", "by_kn": "ಆರ್. ಕೆ. ಸೂರ್ಯನಾರಾಯಣ", "by": "R. K. Suryanarayana", "year": 1994,
        "about": "krithis, one in each of the 72 melakarta ragas", "type": "Krithis", "language": "Sanskrit"},
    "navagraha": {
        "code": "NVG", "index": "navagraha", "kn": "ಹರಪುರೀಶಾಂಕಿತ ನವಗ್ರಹ ನವರತ್ನ ಮಾಲಿಕಾ",
        "en": "Harapurishankita Navagraha Navaratna Malika", "by_kn": "ಆರ್. ಕೆ. ಸೂರ್ಯನಾರಾಯಣ", "by": "R. K. Suryanarayana", "year": 1991,
        "about": "krithis on the nine planets", "type": "Krithis", "language": "Sanskrit"},
    "vasudeva3": {
        "code": "VKM", "index": "vasudeva_manjari_3", "kn": "ವಾಸುದೇವ ಕೀರ್ತನ ಮಂಜರಿ – 3",
        "en": "Vasudeva Kirtana Manjari – 3", "by_kn": "ಎಸ್. ಕೃಷ್ಣಮೂರ್ತಿ, ಎಂ. ಆರ್. ಶಂಕರಮೂರ್ತಿ",
        "by": "S. Krishnamurthy and M. R. Shankaramurthy", "year": 1991,
        "about": "compositions of Mysore Vasudevacharya", "type": "Krithis", "language": "Telugu"},
    "kovur": {
        "code": "KVP", "index": "kovur_pancharatna", "kn": "ಶ್ರೀ ತ್ಯಾಗರಾಜರ ಕೋವೂರು ಪಂಚರತ್ನ ಕೀರ್ತನೆಗಳು",
        "en": "Sri Tyagarajara Kovur Pancharatna Kirtanegalu", "by_kn": "ಎಂ. ಆರ್. ಶಂಕರಮೂರ್ತಿ", "by": "M. R. Shankaramurthy", "year": 1982,
        "about": "songs of Tyagaraja, the Kovur Pancharatna among them", "type": "Krithis", "language": "Telugu"},
    "navaratri": {
        "code": "NVK", "index": "navaratri_kirtanegalu", "kn": "ಶ್ರೀ ಸ್ವಾತಿ ತಿರುನಾಳರ ನವರಾತ್ರಿ ಕೀರ್ತನೆಗಳು",
        "en": "Sri Swati Tirunalara Navaratri Kirtanegalu", "by_kn": "ಶೆಮ್ಮಂಗುಡಿ ಶ್ರೀನಿವಾಸ ಅಯ್ಯರ್, ಎಂ. ಆರ್. ಶಂಕರಮೂರ್ತಿ", "by": "Semmangudi Srinivasa Iyer and M. R. Shankaramurthy", "year": 1978,
        "about": "songs of Swati Tirunal for Navaratri", "type": "Krithis", "language": "Sanskrit"},
    "swati2": {
        "code": "SWT", "index": "swati_kritigalu_2", "kn": "ಮಹಾರಾಜ ಶ್ರೀ ಸ್ವಾತಿ ತಿರುನಾಳರ ಕೃತಿಗಳು – ೨",
        "en": "Swati Tirunalara Kritigalu – 2", "by_kn": "ಶೆಮ್ಮಂಗುಡಿ ಶ್ರೀನಿವಾಸ ಐಯ್ಯರ್, ಎಂ. ಆರ್. ಶಂಕರಮೂರ್ತಿ", "by": "Semmangudi Srinivasa Iyer and M. R. Shankaramurthy", "year": 1987,
        "about": "songs of Swati Tirunal", "type": "Krithis", "language": "Sanskrit"},
    "bhaktisudha": {
        "code": "BSS", "index": "bhakti_sangita_sudha", "kn": "ಭಕ್ತಿ ಸಂಗೀತ ಸುಧಾ",
        "en": "Bhakti Sangita Sudha", "by_kn": "ಮತ್ತೂರು ಆರ್. ಶಂಕರಮೂರ್ತಿ", "by": "Mathur R. Shankaramurthy", "year": 1981,
        "about": "devotional songs", "type": "Keerthanas", "language": "Sanskrit"},
    "ramaratnam": {
        "code": "KSK", "index": "kriti_rachana_sangraha", "kn": "ಕರ್ನಾಟಕ ಸಂಗೀತ ಕೃತಿ ರಚನ ಸಂಗ್ರಹ",
        "en": "Karnataka Sangita Kriti Rachana Sangraha", "by_kn": "ಪ್ರೊ. ವಿ. ರಾಮರತ್ನಂ", "by": "Prof. V. Ramaratnam", "year": 1992,
        "about": "compositions of V. Ramaratnam", "type": "Krithis", "language": "Sanskrit"},
    "lakshmiramana": {
        "code": "LRK", "index": "lakshmiramana_kritimanjari", "kn": "ಲಕ್ಷ್ಮೀರಮಣ ಕೃತಿಮಂಜರಿ",
        "en": "Lakshmiramana Kritimanjari", "by_kn": "ಪ್ರೊ. ಆರ್. ಎನ್. ದೊರೆಸ್ವಾಮಿ", "by": "Prof. R. N. Doreswamy", "year": 1984,
        "about": "compositions of R. N. Doreswamy", "type": "Krithis", "language": "Kannada"},
    "mayuram": {
        "code": "MVS", "index": "mayuram_kirtanegalu", "kn": "ಸಂಸ್ಕೃತ ಕೀರ್ತನೆಗಳು, ದೇಶಭಕ್ತಿ ಗೀತೆಗಳು",
        "en": "Samskrita Kirtanegalu, Deshabhakti Gitegalu", "by_kn": "ಮಾಯೂರಂ ವಿಶ್ವನಾಥ ಶಾಸ್ತ್ರಿ; ಸಂ. ವಲ್ಲಭಂ ಕಲ್ಯಾಣಸುಂದರಂ", "by": "Mayuram Visvanatha Sastri, ed. Vallabham Kalyanasundaram", "year": 1980,
        "about": "compositions of Mayuram Visvanatha Sastri", "type": "Krithis", "language": "Sanskrit"},
    "visesha": {
        "code": "VKR", "index": "visesha_kritimale", "kn": "ವಿಶೇಷ ಕೃತಿಮಾಲೆ – ಭಾಗ ೧",
        "en": "Visesha Kritimale – Part 1", "by_kn": "ಬಳ್ಳಾರಿ ಎಂ. ಶೇಷಗಿರಿ ಆಚಾರ್", "by": "Bellary M. Sheshagiri Achar", "year": 1985,
        "about": "compositions of Bellary M. Sheshagiri Achar", "type": "Krithis", "language": "Kannada"},
    "meenakshisuta2": {
        "code": "MSK", "index": "meenakshisuta_2", "kn": "ಶ್ರೀ ಮೀನಾಕ್ಷಿಸುತ ಅವರ ಕೃತಿಗಳು – ೨",
        "en": "Sri Meenakshisuta avara Kritigalu – 2", "by_kn": "ಸಂ. ಆನಂದರಾಮ ಉಡುಪ", "by": "Anandarama Udupa (editor)", "year": 1993,
        "about": "compositions of Meenakshisuta (Nagaraja)", "type": "Krithis", "language": "Sanskrit"},
    "alapana": {
        "code": "RAP", "index": "raga_alapana_paddhati", "kn": "ರಾಗ ಆಲಾಪನ ಪದ್ಧತಿ, ತಾನ ಮತ್ತು ಪಲ್ಲವಿ",
        "en": "Raga Alapana Paddhati, Tana mattu Pallavi", "by_kn": "ಎನ್. ಚೆನ್ನಕೇಶವಯ್ಯ", "by": "N. Chennakeshavaiah", "year": 1976,
        "about": "songs by N. Chennakeshavaiah", "type": "Krithis", "language": "Sanskrit"},
    "todi": {
        "code": "TKT", "index": "tyagaraja_todi", "kn": "ಶ್ರೀ ತ್ಯಾಗರಾಜರ ಕೀರ್ತನೆಗಳು – ತೋಡಿ",
        "en": "Sri Tyagarajara Kirtanegalu – Todi", "by_kn": "ಸಂ. ಎಂ. ಆರ್. ಶಂಕರಮೂರ್ತಿ", "by": "M. R. Shankaramurthy (editor)", "year": 1983,
        "about": "songs of Tyagaraja in Todi", "type": "Krithis", "language": "Telugu"},
    "gitakusumanjali": {
        "code": "GKA", "index": "gita_kusumanjali", "kn": "ಗೀತಕುಸುಮಾಂಜಲಿ",
        "en": "Gita Kusumanjali", "by_kn": "ಎಚ್. ಯೋಗನರಸಿಂಹಂ", "by": "H. Yoganarasimham", "year": 1981,
        "about": "compositions of H. Yoganarasimham", "type": "Krithis", "language": "Sanskrit"},
    "sadashivarao": {
        "code": "SDR", "index": "sadasiva_rao", "kn": "ಮೈಸೂರು ಸದಾಶಿವ ರಾಯರ ರಚನೆಗಳು",
        "en": "Compositions of Mysore Sadasiva Rao", "by_kn": "ಸಂಗೀತ ಕಲಾಭಿವರ್ಧಿನೀ ಸಭಾ, ಮೈಸೂರು", "by": "the Sangeetha Kalabhivardhini Sabha, Mysore", "year": 1954,
        "about": "compositions of Mysore Sadasiva Rao", "type": "Krithis", "language": "Telugu"},
    "sheshanna": {
        "code": "VSH", "index": "veene_sheshanna", "kn": "ವೈಣಿಕ ಶಿಖಾಮಣಿ ವೀಣೆ ಶೇಷಣ್ಣನವರ ರಚನೆಗಳು",
        "en": "Compositions of Vainika Sikhamani Veene Sheshanna", "by_kn": "ಸಂಗೀತ ಕಲಾಭಿವರ್ಧಿನೀ ಸಭಾ, ಮೈಸೂರು", "by": "the Sangeetha Kalabhivardhini Sabha, Mysore", "year": 1965,
        "about": "swarajathis of Veene Sheshanna", "type": "Swarajathis", "language": ""},
    "omkara": {
        "code": "ONS", "index": "omkara_nadasudha", "kn": "ಓಂಕಾರ ನಾದಸುಧಾ",
        "en": "Omkara Nada Sudha", "by_kn": "ಸಿ. ಹೊನ್ನಪ್ಪ ಭಾಗವತರ್", "by": "C. Honnappa Bhagavatar", "year": 2015,
        "about": "compositions of C. Honnappa Bhagavatar", "type": "Krithis", "language": "Kannada"},
}
# versions learnt from a teacher, typed from handwritten sheets in the same way:
# a tab on the song page, but not a book with pages, a year and a list page.
# only the pathantara is the teacher's, so the lyrics are not headed with the name
LESSONS = {
    "pragalbh": {
        "code": "RSP", "kn": "ಪಾಠಾಂತರ: ವಿದ್ವಾನ್ ಆರ್. ಎಸ್. ಪ್ರಗಲ್ಭ್", "en": "Pathantara of Vid. R. S. Pragalbh",
        "by_kn": "ವಿದ್ವಾನ್ ಆರ್. ಎಸ್. ಪ್ರಗಲ್ಭ್", "by": "Vid. R. S. Pragalbh", "type": "Krithis", "language": "Telugu"},
}

LANGUAGES = {"Kannada": "ಕನ್ನಡ", "Sanskrit": "ಸಂಸ್ಕೃತ", "Telugu": "ತೆಲುಗು", "Hindi": "ಹಿಂದಿ",
             "Tamizh": "ತಮಿಳು", "": ""}
# where a song is not in its book's usual language ("": a tillana without sahitya)
LANGUAGE = {**{f"gururaya/{n}": "Kannada" for n in (5, 6, 8, 9, 10, 22, 23, 24)}, "sudhasagara/70": "Sanskrit",
            "sukriti/1": "Kannada", "sukriti/4": "Telugu", "sukriti/8": "", "sukriti/9": "", "sukriti/10": "",
            "vasudeva3/2": "Sanskrit", "vasudeva3/3": "Sanskrit", "vasudeva3/5": "Sanskrit"}
# the kind of a song, from the bracket after its title (None: the book's usual kind) or by number
KINDS = {"ವರ್ಣ": "Varnams", "ತಿಲ್ಲಾನ": "Thillanas", "ಜಾವಳಿ": "Javalis", "ಉಗಾಭೋಗ": "Ugabhogas", "ಸೂಳಾದಿ": "Suladis",
         "ಮಂಗಳ": None, "ಚತುರ್ ರಾಗಮಾಲಿಕಾ": None}
TYPE = {**{f"navaratnamale/{n}": "Geethams" for n in (1, 2, 3, 4)}, "navaratnamale/14": "Ugabhogas",
        **{f"sukriti/{n}": "Thillanas" for n in (8, 9, 10)}}

COMPOSERS = {
    "ಶ್ರೀ ರಾಘವೇಂದ್ರಸ್ವಾಮಿಗಳು": ("Raghavendra Swami", "ರಾಘವೇಂದ್ರ ಸ್ವಾಮಿಗಳು"),
    "ಶ್ರೀ ವಿಜಯದಾಸರು": ("Vijaya Dasa", "ವಿಜಯ ದಾಸರು"), "ಶ್ರೀ ಗೋಪಾಲದಾಸರು": ("Gopala Dasa", "ಗೋಪಾಲ ದಾಸರು"),
    "ಶ್ರೀ ಜಗನ್ನಾಥದಾಸರು": ("Jagannatha Dasa", "ಜಗನ್ನಾಥ ದಾಸರು"),
    "ಶ್ರೀ ಅಚಲಾನಂದದಾಸರು": ("Achalananda Dasa", "ಅಚಲಾನಂದ ದಾಸರು"), "ಅಚಲಾನಂದದಾಸರು": ("Achalananda Dasa", "ಅಚಲಾನಂದ ದಾಸರು"),
    "ಶ್ರೀ ಪ್ರಸನ್ನವೆಂಕಟರಾಯರು": ("Prasanna Venkataraya", "ಪ್ರಸನ್ನ ವೆಂಕಟರಾಯರು"),
    "ಶ್ರೀ ವ್ಯಾಸತತ್ವಜ್ಞರು": ("Vyasa Tattvajna", "ವ್ಯಾಸ ತತ್ವಜ್ಞರು"),
    "ಮಹಾಭಕ್ತೆ ಶ್ರೀಮತಿ ಗಿರಿಯಮ್ಮ": ("Helavanakatte Giriyamma", "ಹೆಳವನಕಟ್ಟೆ ಗಿರಿಯಮ್ಮ"),
    "ಶ್ರೀ ವ್ಯಾಸ ವಿಠಲರು": ("Vyasa Vittala", "ವ್ಯಾಸ ವಿಠಲರು"),
    "ಶ್ರೀ ವೇಣುಗೋಪಾಲ ವಿಠಲರು": ("Venugopala Vittala", "ವೇಣುಗೋಪಾಲ ವಿಠಲರು"),
    "ಗುರುಗೋಪಾಲವಿಠಲರು": ("Guru Gopala Vittala", "ಗುರು ಗೋಪಾಲ ವಿಠಲರು"),
    "ವರದಗೋಪಾಲವಿಠಲರು": ("Varada Gopala Vittala", "ವರದ ಗೋಪಾಲ ವಿಠಲರು"),
    "ಪ್ರಾಣೇಶವಿಠಲರು": ("Pranesha Vittala", "ಪ್ರಾಣೇಶ ವಿಠಲರು"), "ಶ್ರೀದವಿಠಲರು": ("Srida Vittala", "ಶ್ರೀದ ವಿಠಲರು"),
    "ಸುರಪುರದ ಆನಂದದಾಸರು": ("Surapurada Ananda Dasa", "ಸುರಪುರದ ಆನಂದ ದಾಸರು"),
    "ಭಾಗ್ಯನಿಧಿವಿಠಲರು": ("Bhagyanidhi Vittala", "ಭಾಗ್ಯನಿಧಿ ವಿಠಲರು"), "ವೆಂಕಟೇಶವಿಠಲರು": ("Venkatesha Vittala", "ವೆಂಕಟೇಶ ವಿಠಲರು"),
    "ಸಿರಿವೆಂಕಟವಿಠಲರು": ("Siri Venkata Vittala", "ಸಿರಿ ವೆಂಕಟ ವಿಠಲರು"), "ಶ್ರೀಪತಿವಿಠಲರು": ("Sripati Vittala", "ಶ್ರೀಪತಿ ವಿಠಲರು"),
    "ಜಯವಿಠಲರು ಅಥವಾ ಸಿರಿಜಯವಿಠಲರು": ("Jaya Vittala", "ಜಯ ವಿಠಲರು"), "ಗುರುಜಯವಿಠಲರು": ("Guru Jaya Vittala", "ಗುರು ಜಯ ವಿಠಲರು"),
    "ವೇಣುಗೋಪಾಲ": ("Venugopala", "ವೇಣುಗೋಪಾಲ"), "ಬಾಗೇಪಲ್ಲಿದಾಸರು": ("Bagepalli Dasa", "ಬಾಗೇಪಲ್ಲಿ ದಾಸರು"),
    "ಶ್ರೀಪಾದರಾಯರು": ("Sripadaraya", "ಶ್ರೀಪಾದರಾಯರು"), "ವ್ಯಾಸರಾಯರು": ("Vyasaraya", "ವ್ಯಾಸರಾಯರು"),
    "ಪುರಂದರದಾಸರು": ("Purandara Dasa", "ಪುರಂದರ ದಾಸರು"),
    "ಆರ್. ಕೆ. ಸೂರ್ಯನಾರಾಯಣ": ("R. K. Suryanarayana", "ಆರ್. ಕೆ. ಸೂರ್ಯನಾರಾಯಣ"),
    "ಮೈಸೂರು ಟಿ. ಚೌಡಯ್ಯ": ("Mysore T. Chowdiah", "ಮೈಸೂರು ಟಿ. ಚೌಡಯ್ಯ"), "ವ್ಯಾಸ": ("Vyasa", "ವ್ಯಾಸ"),
    "ಮೈಸೂರು ವಾಸುದೇವಾಚಾರ್ಯ": ("Mysore Vasudevacharya", "ಮೈಸೂರು ವಾಸುದೇವಾಚಾರ್ಯ"), "ತ್ಯಾಗರಾಜ": ("Tyagaraja", "ತ್ಯಾಗರಾಜ"),
}

TALAS = {
    "ಆದಿ": "Adi", "ಮಿಶ್ರ ಛಾಪು": "Misra Chapu", "ಖಂಡ ಛಾಪು": "Khanda Chapu", "ಛಾಪು": "Chapu", "ಚತುರಶ್ರ ರೂಪಕ": "Rupakam",
    "ರೂಪಕ": "Rupakam", "ಸಂಕೀರ್ಣ ರೂಪಕ": "Sankirna Rupakam", "ಚತುರಶ್ರ ಏಕ": "Chatusra Ekam", "ಮಿಶ್ರ ಏಕ": "Misra Ekam",
    "ಏಕ (ತಿಶ್ರ ನಡೆ)": "Ekam (Tisra Nadai)", "ದೇಶಾದಿ": "Desadi", "ಚತುರಶ್ರ ಧ್ರುವ": "Dhruvam", "ಚತುರಶ್ರ ಮಠ್ಯ": "Mathya",
    "ರಗಣ ಮಠ್ಯ": "Ragana Mathya", "ಖಂಡ ರಗಣ ಮಠ್ಯ": "Khanda Ragana Mathya", "ಮಿಶ್ರ ಝಂಪೆ": "Jhampa",
    "ಚತುರಶ್ರ ಝಂಪೆ": "Chatusra Jhampa", "ಸಂಕೀರ್ಣ ಝಂಪೆ": "Sankirna Jhampa", "ತಿಶ್ರ ಝಂಪೆ": "Tisra Jhampa",
    "ತ್ರ್ಯಶ್ರ ತ್ರಿಪುಟ": "Triputa", "ತಿಶ್ರ ತ್ರಿಪುಟ": "Triputa", "ತಿಸ್ರ ತ್ರಿಪುಟ": "Triputa", "ಖಂಡ ತ್ರಿಪುಟ": "Khanda Triputa",
    "ಮಿಶ್ರ ತ್ರಿಪುಟ": "Misra Triputa", "ಖಂಡ ಅಟ": "Ata", "ಚಂಪಕ": "Champaka",
    "ಆದಿ (ತಿಶ್ರ ನಡೆ)": "Adi (Tisra Nadai)", "ಆದಿ (ಖಂಡ ನಡೆ)": "Adi (Khanda Nadai)", "ಆದಿ (ಮಿಶ್ರ ನಡೆ)": "Adi (Misra Nadai)",
    "ಆದಿ (ಸಂಕೀರ್ಣ ನಡೆ)": "Adi (Sankirna Nadai)"}

# the site's spelling of each raga; a name the site does not have yet is written in the same way
RAGAS = dict(p.strip().split("=") for p in """
ಭೈರವಿ=Bhairavi;ಸುರಟಿ=Surati;ಸುರುಟಿ=Surati;ತೋಡಿ=Thodi;ಹನುಮತೋಡಿ=Thodi;ಆನಂದಭೈರವಿ=Ananda Bhairavi;ಆನಂದ ಭೈರವಿ=Ananda Bhairavi
ಆಹಿರಿ=Ahiri;ದ್ವಿಜಾವಂತಿ=Dwijavanti;ಮುಖಾರಿ=Mukhari;ಶಂಕರಾಭರಣ=Sankarabharanam;ಕಾಂಭೋಜಿ=Kambhoji;ಕಾಂಬೋಧಿ=Kambhoji
ನಾಟ=Nata;ಸಾವೇರಿ=Saveri;ಬಿಲಹರಿ=Bilahari;ಮೋಹನ=Mohanam;ಮಧ್ಯಮಾವತಿ=Madhyamavati;ಆರಭಿ=Arabhi;ಪಂತುವರಾಳಿ=Pantuvarali
ಮಣಿರಂಗು=Manirangu;ಮಣಿರಂಗ್=Manirangu;ಧನ್ಯಾಸಿ=Dhanyasi;ಎರುಕಲ ಕಾಂಭೋಜಿ=Erukalakambhoji;ಸಾರಂಗ=Saranga
ಪುನ್ನಾಗವರಾಳಿ=Punnagavarali;ಬೆಹಾಗ್=Behag;ಬೇಹಾಗ್=Behag;ಕಾನಡಾ=Kanada;ಕಾನಡ=Kanada;ಕಲ್ಯಾಣಿ=Kalyani;ನಾಟಕುರಂಜಿ=Nata Kuranji
ಕಾಶಿರಾಮಕ್ರಿಯಾ=Kasi Ramakriya;ಹುಸೇನಿ=Huseni;ಮಲಹರಿ=Malahari;ಯದುಕುಲಕಾಂಭೋಜಿ=Yadukula Kambhoji;ಅಠಾಣ=Athana;ಹಂಸನಾದ=Hamsanadam
ಮಲಯಮಾರುತ=Malayamarutam;ಮನೋರಂಜನಿ=Manoranjani;ಚಕ್ರವಾಕ=Chakravakam;ಶ್ರೀರಂಜನಿ=Sri Ranjani;ಮನೋಹರಿ=Manohari
ಶುದ್ಧ ಧನ್ಯಾಸಿ=Suddha Dhanyasi;ಗೌಳ=Gaula;ಶಹನ=Sahana;ಜಂಜೂಟಿ=Janjooti;ಜಂಜೋಟಿ=Janjooti;ಜುಂಜೋಟಿ=Janjooti;ಝುಂಝೂಟಿ=Janjooti
ಝುಂಝೋಟಿ=Janjooti;ಹಿಂದೋಳ=Hindolam;ಸಾಮ=Sama;ಮಾನವತಿ=Manavathi;ರೇವತಿ=Revati;ಸಾಳಗ ಭೈರವಿ=Salagabhairavi;ಹಂಸಾನಂದಿ=Hamsanandi
ಹಮೀರ್ ಕಲ್ಯಾಣಿ=Hamir Kalyani;ಕೀರವಾಣಿ=Keeravani;ಕನಕಾಂಗಿ=Kanakangi;ನಾಟಕಪ್ರಿಯ=Natakapriya;ಕೋಕಿಲಪ್ರಿಯ=Kokila Priya
ರೂಪವತಿ=Roopavathi;ವಕುಳಾಭರಣ=Vakulabharanam;ಮಾಯಾಮಾಳವಗೌಳ=Mayamalava Gaula;ಸೂರ್ಯಕಾಂತ=Suryakantam;ಝಂಕಾರಧ್ವನಿ=Jhankara Dhvani
ರತ್ನಾಂಗಿ=Ratnangi;ಖರಹರಪ್ರಿಯ=Kharaharapriya;ಗೌರೀಮನೋಹರಿ=Gauri Manohari;ಗೌರಿಮನೋಹರಿ=Gauri Manohari;ಮಾರರಂಜನಿ=Maara Ranjani
ಚಾರುಕೇಶಿ=Charukesi;ಸರಸಾಂಗಿ=Sarasangi;ಹರಿಕಾಂಭೋಜಿ=Hari Kambhoji;ಗಾನಮೂರ್ತಿ=Ganamurti;ನಾಗಾನಂದಿನಿ=Naganandini
ಗಾಂಗೇಯಭೂಷಣಿ=Gangeya Bhushani;ಶೂಲಿನಿ=Soolini;ಚಲನಾಟ=Chalanata;ವನಸ್ಪತಿ=Vanaspathi;ನವನೀತ=Navaneetam;ಭವಪ್ರಿಯ=Bhava Priya
ಶುಭಪಂತುವರಾಳಿ=Subhapantuvarali;ಷಡ್ವಿಧಮಾರ್ಗಿಣಿ=Shadvidhamargini;ರಾಮಪ್ರಿಯ=Ramapriya;ಶ್ಯಾಮಲಾಂಗಿ=Syamalangi
ಷಣ್ಮುಖಪ್ರಿಯ=Shanmukhapriya;ಸಿಂಹೇಂದ್ರ ಮಧ್ಯಮ=Simhendra Madhyamam;ಹೇಮವತಿ=Hemavathi;ಧರ್ಮವತಿ=Dharmavati;ಕಾಂತಾಮಣಿ=Kanthamani
ಲತಾಂಗಿ=Lathangi;ವಾಚಸ್ಪತಿ=Vachaspati;ರಸಿಕಪ್ರಿಯ=Rasikapriya;ಧೇನುಕ=Dhenuka;ವಸಂತ=Vasanta;ವರಾಳಿ=Varali;ಕೇದಾರ ಗೌಳ=Kedara Gaula
ಕೇದಾರಗೌಳ=Kedara Gaula;ಕೇತಾರಗೌಳ=Kedara Gaula;ಖಮಾಸ್=Khamas;ಕಮಾಚ್=Khamas;ಕೋಕಿಲಧ್ವನಿ=Kokila Dhvani;ಶುದ್ಧ ಸಾವೇರಿ=Suddha Saveri
ಕನ್ನಡ=Kannada;ಬಂಗಾಳ=Bangala;ಸುಪೋಷಿಣಿ=Suposhini;ಹಿಂದುಸ್ಥಾನಿ ಕಾಪಿ=Hindustani Kapi;ಹಿಂದೂಸ್ಥಾನಿ ಕಾಪಿ=Hindustani Kapi
ಪೂರ್ವಕಲ್ಯಾಣಿ=Purvikalyani;ರಾಗಮಾಲಿಕೆ=Ragamalika;ಭೂಪಾಳಿ=Bhupalam;ಪ್ರಾಚೀನದೇವಗಾಂಧಾರಿ=Prachina Devagandhari
ನಾದನಾಮಕ್ರಿಯೆ=Nadanamakriya;ಶ್ರೀರಾಗ=Sri;ಶ್ರೀ=Sri;ಕೇದಾರ=Kedaram;ಗಾಯಕಪ್ರಿಯ=Gayakapriya;ಹಾಟಕಾಂಬರಿ=Hatakambari
ನಠಭೈರವಿ=Natabhairavi;ವರುಣಪ್ರಿಯ=Varunapriya;ಯಾಗಪ್ರಿಯ=Yagapriya;ರಾಗವರ್ಧಿನಿ=Ragavardhini;ವಾಗಧೀಶ್ವರಿ=Vagadishwari
ಸಾಲಗ=Salagam;ಜಲಾರ್ಣವ=Jalarnavam;ಝಾಲವರಾಳಿ=Jhalavarali;ಪಾವನಿ=Pavani;ರಘುಪ್ರಿಯ=Raghupriya;ಗವಾಂಬೋಧಿ=Gavambodhi
ಸುವರ್ಣಾಂಗಿ=Suvarnangi;ದಿವ್ಯಮಣಿ=Divyamani;ಧವಳಾಂಬರಿ=Dhavalambari;ನಾಮನಾರಾಯಣಿ=Namanarayani;ಗಮನಶ್ರಮ=Gamanasrama
ವಿಶ್ವಂಭರಿ=Visvambhari;ತಾನರೂಪಿ=Tanarupi;ನೀತಿಮತಿ=Nitimati;ರಿಷಭಪ್ರಿಯ=Rishabha Priya;ಚಿತ್ರಾಂಬರಿ=Chitrambari
ಸುಚರಿತ್ರ=Sucharitra;ಜ್ಯೋತಿ ಸ್ವರೂಪಿಣಿ=Jyotisvarupini;ಧಾತುವರ್ಧಿನಿ=Dhatuvardhini;ಸೇನಾವತಿ=Senavati
ನಾಸಿಕಾಭೂಷಿಣಿ=Nasika Bhushani;ಕೋಸಲ=Kosalam;ಭೌಳಿ=Bhauli;ಚಿತ್ತರಂಜಿನಿ=Chittaranjani;ಸಿಂಧುಭೈರವಿ=Sindhu Bhairavi
ನೀಲಾಂಬರಿ=Neelambari""".strip().replace("\n", ";").split(";"))

# the words of the section headings
WORDS = {"ಪಲ್ಲವಿ": "Pallavi", "ಅನುಪಲ್ಲವಿ": "Anupallavi", "ಚರಣ": "Charanam", "ಸಮಷ್ಟಿ ಚರಣ": "Samashti Charanam", "ಶೇಷ ಚರಣ": "Sesha Charanam",
         "ಸಮಷ್ಠಿ ಚರಣ": "Samashti Charanam", "ಚಿಟ್ಟೆಸ್ವರ": "Chittaswara", "ಚಿಟ್ಟೆಸ್ವರ ಸಾಹಿತ್ಯ": "Chittaswara Sahitya",
         "ಎತ್ತುಗಡೆ ಸ್ವರ": "Ettugade Swara", "ಎತ್ತುಗಡೆಸ್ವರ": "Ettugade Swara", "ಎತ್ತುಗಡೆ ಸ್ವರಗಳು": "Ettugade Swaras",
         "ಉಗಾಭೋಗ": "Ugabhoga", "ಮಂಗಳ": "Mangalam", "ಗೀತೆ": "Geetham", "ಸಾಹಿತ್ಯ": "Sahitya",
         "ಅನುಪಲ್ಲವಿಯಂತೆ": "Sung like the anupallavi", "ಚತುರಶ್ರನಡೆಯಲ್ಲಿ ಹಾಡಿಕೊಳ್ಳಿ": "to be sung in chatusra nadai",
         "ಜತೆ": "Jate", "ಚತುರಶ್ರಜಾತಿ": "Chatusra", "ತಿಶ್ರ ನಡೆ": "Tisra Nadai", "ಖಂಡ ನಡೆ": "Khanda Nadai",
         "ಮಿಶ್ರ ನಡೆ": "Misra Nadai", "ಸಂಕೀರ್ಣ ನಡೆ": "Sankirna Nadai",
         "ರೂಪಕ": "Rupakam", "ಮಠ್ಯ": "Mathya", "ಧ್ರುವ": "Dhruvam", "ತ್ರಿಪುಟ": "Triputa", "ತ್ರಿಪುಟೆ": "Triputa", "ಏಕ": "Ekam",
         "ಅಟ": "Ata", "ಆದಿ": "Adi", "ಝಂಪೆ": "Jhampa", "ಮಿಶ್ರಝಂಪೆ": "Misra Jhampa", "ರಗಣಮಠ್ಯ": "Ragana Mathya", "ಖಂಡಜಾತಿ": "Khanda"}

# The tab of each book on a song page.
TAB_NAMES = {
    "pragalbh": ("ಪ್ರಗಲ್ಭ್", "Pragalbh"),
    "sudhasagara": ("ಸುಧಾಸಾಗರ", "Sudhasagara"),
    "navaratnamale": ("ನವರತ್ನಮಾಲೆ", "Navaratnamale"),
    "gururaya": ("ಗುರುರಾಯರ ಕೃತಿ", "Gururayara"),
    "sukriti": ("ಸುಕೃತಿ", "Sukriti"),
    "harapurisha": ("ಹರಪುರೀಶ", "Harapurisha"),
    "navagraha": ("ನವಗ್ರಹ", "Navagraha"),
    "vasudeva3": ("ಮಂಜರಿ ೩", "Manjari 3"),
    "kovur": ("ಕೋವೂರು", "Kovur"),
    "navaratri": ("ನವರಾತ್ರಿ", "Navaratri"),
    "swati2": ("ಸ್ವಾತಿ ೨", "Swati 2"),
    "bhaktisudha": ("ಭಕ್ತಿ ಸುಧಾ", "Bhakti Sudha"),
    "ramaratnam": ("ರಾಮರತ್ನಂ", "Ramaratnam"),
    "lakshmiramana": ("ಲಕ್ಷ್ಮೀರಮಣ", "Lakshmiramana"),
    "mayuram": ("ಮಾಯೂರಂ", "Mayuram"),
    "visesha": ("ವಿಶೇಷ", "Visesha"),
    "meenakshisuta2": ("ಮೀನಾಕ್ಷಿಸುತ", "Meenakshisuta"),
    "alapana": ("ಆಲಾಪನ", "Alapana"),
    "todi": ("ತೋಡಿ", "Todi"),
    "gitakusumanjali": ("ಕುಸುಮಾಂಜಲಿ", "Kusumanjali"),
    "sadashivarao": ("ಸದಾಶಿವ ರಾವ್", "Sadasiva Rao"),
    "sheshanna": ("ಶೇಷಣ್ಣ", "Sheshanna"),
    "omkara": ("ಓಂಕಾರ", "Omkara"),
}

# the fourteen books added later
LANGUAGE.update(dict.fromkeys(['swati2/22', 'bhaktisudha/5', 'bhaktisudha/6', 'bhaktisudha/10', 'ramaratnam/11', 'ramaratnam/13', 'lakshmiramana/2', 'lakshmiramana/3', 'lakshmiramana/4', 'lakshmiramana/5', 'lakshmiramana/6', 'lakshmiramana/7', 'lakshmiramana/8', 'lakshmiramana/13', 'lakshmiramana/21', 'lakshmiramana/30', 'mayuram/1', 'visesha/1', 'visesha/2', 'visesha/3', 'visesha/4', 'visesha/5', 'visesha/6', 'visesha/7', 'visesha/23', 'visesha/24', 'gitakusumanjali/2', 'gitakusumanjali/3', 'gitakusumanjali/6', 'gitakusumanjali/8', 'gitakusumanjali/14', 'gitakusumanjali/31', 'gitakusumanjali/32'], "Telugu"))
LANGUAGE.update(dict.fromkeys(['bhaktisudha/2', 'bhaktisudha/3', 'bhaktisudha/4', 'bhaktisudha/12', 'bhaktisudha/15', 'bhaktisudha/16', 'ramaratnam/1', 'ramaratnam/5', 'ramaratnam/9', 'meenakshisuta2/13', 'meenakshisuta2/14', 'meenakshisuta2/16', 'meenakshisuta2/17', 'alapana/13', 'alapana/15', 'alapana/16', 'alapana/17', 'gitakusumanjali/10', 'gitakusumanjali/16', 'gitakusumanjali/19', 'gitakusumanjali/22', 'gitakusumanjali/24', 'gitakusumanjali/33', 'gitakusumanjali/34'], "Kannada"))
LANGUAGE.update(dict.fromkeys(['lakshmiramana/11', 'lakshmiramana/12', 'lakshmiramana/14', 'lakshmiramana/15', 'lakshmiramana/16', 'lakshmiramana/17', 'lakshmiramana/18', 'lakshmiramana/25', 'lakshmiramana/26', 'lakshmiramana/27', 'lakshmiramana/28', 'lakshmiramana/29', 'lakshmiramana/31', 'lakshmiramana/32', 'lakshmiramana/38', 'lakshmiramana/39', 'lakshmiramana/41', 'lakshmiramana/42', 'lakshmiramana/46', 'lakshmiramana/47', 'visesha/14', 'visesha/15', 'visesha/16', 'visesha/17', 'visesha/18', 'visesha/19', 'visesha/20', 'visesha/21', 'visesha/22', 'sadashivarao/1', 'sadashivarao/3', 'sadashivarao/6', 'sadashivarao/10', 'sadashivarao/11', 'sadashivarao/17', 'sadashivarao/21', 'sadashivarao/30', 'sadashivarao/34', 'sadashivarao/38', 'sadashivarao/39', 'sadashivarao/41', 'sadashivarao/46'], "Sanskrit"))
LANGUAGE.update(dict.fromkeys(['swati2/24', 'bhaktisudha/13', 'lakshmiramana/44', 'lakshmiramana/45'], "Hindi"))
LANGUAGE.update(dict.fromkeys(['bhaktisudha/14'], "Tamizh"))
LANGUAGE.update(dict.fromkeys(['lakshmiramana/1', 'lakshmiramana/48', 'lakshmiramana/49', 'lakshmiramana/50', 'lakshmiramana/51', 'lakshmiramana/52', 'lakshmiramana/53', 'lakshmiramana/54', 'lakshmiramana/55', 'lakshmiramana/56', 'lakshmiramana/57', 'lakshmiramana/58', 'lakshmiramana/59', 'lakshmiramana/60', 'lakshmiramana/61', 'lakshmiramana/62', 'alapana/12', 'gitakusumanjali/26', 'gitakusumanjali/27', 'gitakusumanjali/28', 'gitakusumanjali/29', 'gitakusumanjali/30', 'omkara/91'], ""))
TYPE.update(dict.fromkeys(['lakshmiramana/4', 'lakshmiramana/5', 'lakshmiramana/6', 'lakshmiramana/7', 'lakshmiramana/8', 'alapana/1', 'alapana/13', 'gitakusumanjali/2', 'gitakusumanjali/3', 'gitakusumanjali/4', 'gitakusumanjali/5', 'gitakusumanjali/6', 'sadashivarao/2', 'omkara/1', 'omkara/2', 'omkara/3', 'omkara/4', 'omkara/5'], "Varnams"))
TYPE.update(dict.fromkeys(['lakshmiramana/1', 'alapana/12'], "Jathiswarams"))
TYPE.update(dict.fromkeys(['lakshmiramana/48', 'lakshmiramana/49', 'lakshmiramana/50', 'lakshmiramana/51', 'lakshmiramana/52', 'lakshmiramana/53', 'lakshmiramana/54', 'lakshmiramana/55', 'lakshmiramana/56', 'lakshmiramana/57', 'lakshmiramana/58', 'lakshmiramana/59', 'lakshmiramana/60', 'lakshmiramana/61', 'alapana/14', 'gitakusumanjali/26', 'gitakusumanjali/27', 'gitakusumanjali/28', 'gitakusumanjali/29', 'gitakusumanjali/30', 'sadashivarao/31', 'omkara/91'], "Thillanas"))
TYPE.update(dict.fromkeys(['bhaktisudha/1'], "Bhajans"))
TYPE.update(dict.fromkeys(['bhaktisudha/14'], "Pasurams"))
KINDS.update({"ತಾನವರ್ಣ": "Varnams", "ಭಜನ್": "Bhajans"})
COMPOSERS.update({'ಸ್ವಾತಿ ತಿರುನಾಳ್': ('Swati Tirunal', 'ಸ್ವಾತಿ ತಿರುನಾಳ್'), 'ನಾಮಾವಳಿ': ('Traditional', 'ಪೂರ್ವೀಕಸ್'), 'ತ್ಯಾಗರಾಜರು': ('Tyagaraja', 'ತ್ಯಾಗರಾಜ'), 'ಜಯದೇವಕವಿ': ('Jayadeva', 'ಜಯದೇವ'), 'ವಿಜಯದಾಸರು': ('Vijaya Dasa', 'ವಿಜಯ ದಾಸರು'), 'ಆಂಡಾಳ್': ('Andal', 'ಆಂಡಾಳ್'), 'ಅಕ್ಕಮಹಾದೇವಿ': ('Akka Mahadevi', 'ಅಕ್ಕಮಹಾದೇವಿ'), 'ಜಗನ್ನಾಥದಾಸರು': ('Jagannatha Dasa', 'ಜಗನ್ನಾಥ ದಾಸರು'), 'ಕನಕದಾಸರು': ('Kanaka Dasa', 'ಕನಕ ದಾಸರು'), 'ತಾಳ್ಳಪಾಕ್ಕಂ ಅನ್ನಮಾಚಾರ್ಯ': ('Annamacharya', 'ಅನ್ನಮಾಚಾರ್ಯ'), 'ಭದ್ರಾಚಲಂ ರಾಮದಾಸರು': ('Bhadrachala Ramadasu', 'ಭದ್ರಾಚಲ ರಾಮದಾಸ'), 'ಸದಾಶಿವ ಬ್ರಹ್ಮೇಂದ್ರರು': ('Sadasiva Brahmendra', 'ಸದಾಶಿವ ಬ್ರಹ್ಮೇಂದ್ರ'), 'ರಾಜಾ ಎಸ್. ಗುರುರಾಜಾಚಾರ್ಯ': ('Raja S. Gururajacharya', 'ರಾಜಾ ಎಸ್. ಗುರುರಾಜಾಚಾರ್ಯ'), 'ನಾರಾಯಣ ತೀರ್ಥರು': ('Narayana Tertha', 'ನಾರಾಯಣ ತೀರ್ಥ'), 'ವಿ. ರಾಮರತ್ನಂ': ('V. Ramaratnam', 'ವಿ. ರಾಮರತ್ನಂ'), 'ಆರ್. ಎನ್. ದೊರೆಸ್ವಾಮಿ': ('R. N. Doreswamy', 'ಆರ್. ಎನ್. ದೊರೆಸ್ವಾಮಿ'), 'ಮಾಯೂರಂ ವಿಶ್ವನಾಥ ಶಾಸ್ತ್ರಿ': ('Mayuram Visvanatha Sastri', 'ಮಾಯೂರಂ ವಿಶ್ವನಾಥ ಶಾಸ್ತ್ರಿ'), 'ಬಳ್ಳಾರಿ ಎಂ. ಶೇಷಗಿರಿ ಆಚಾರ್': ('Bellary M. Sheshagiri Achar', 'ಬಳ್ಳಾರಿ ಎಂ. ಶೇಷಗಿರಿ ಆಚಾರ್'), 'ಮೀನಾಕ್ಷಿಸುತ (ನಾಗರಾಜ)': ('Meenakshisuta', 'ಮೀನಾಕ್ಷಿಸುತ'), 'ಎನ್. ಚೆನ್ನಕೇಶವಯ್ಯ': ('N. Chennakeshavaiah', 'ಎನ್. ಚೆನ್ನಕೇಶವಯ್ಯ'), 'ಎಚ್. ಯೋಗನರಸಿಂಹಂ': ('H. Yoganarasimham', 'ಎಚ್. ಯೋಗನರಸಿಂಹಂ'), 'ಮೈಸೂರು ಸದಾಶಿವ ರಾವ್': ('Mysore Sadasiva Rao', 'ಮೈಸೂರು ಸದಾಶಿವ ರಾವ್'), 'ವೀಣೆ ಶೇಷಣ್ಣ': ('Veene Sheshanna', 'ವೀಣೆ ಶೇಷಣ್ಣ'), 'ಸಿ. ಹೊನ್ನಪ್ಪ ಭಾಗವತರ್': ('C. Honnappa Bhagavatar', 'ಸಿ. ಹೊನ್ನಪ್ಪ ಭಾಗವತರ್')})
TALAS.update({'ಮಿಶ್ರ ಲಘು': 'Misra Laghu', 'ಆದಿ (ತಿಶ್ರನಡೆ)': 'Adi (Tisra Nadai)', 'ಆದಿ (ತಿಶ್ರ)': 'Adi (Tisra Nadai)', 'ಆದಿ (ತ್ರ್ಯಶ್ರ ನಡೆ)': 'Adi (Tisra Nadai)', 'ಮಠ್ಯ (ಖಂಡ ಜಾತಿ)': 'Khanda Mathya', 'ಮಠ್ಯ (ಚತುರಶ್ರ ಜಾತಿ)': 'Mathya', 'ಝಂಪೆ (ಚತುರಶ್ರ ಜಾತಿ)': 'Chatusra Jhampa', 'ಝಂಪೆ (ಮಿಶ್ರ ಜಾತಿ)': 'Jhampa', 'ಅಟ್ಟ (ಖಂಡ ಜಾತಿ)': 'Ata', 'ಖಂಡ ಅಟ್ಟ': 'Ata', 'ತ್ರಿಪುಟ (ಖಂಡ ಜಾತಿ)': 'Khanda Triputa', 'ತ್ರಿಪುಟ': 'Triputa', 'ತ್ರಿಶ್ರ ತ್ರಿಪುಟ': 'Triputa', 'ಏಕ': 'Ekam', 'ಚತುರಶ್ರ ತ್ರಿಪುಟ': 'Adi', 'ಮಧ್ಯಾದಿ': 'Madhyadi', 'ಚೌತಾಳ': 'Chautal', 'ಝಂಪ': 'Jhampa', 'ಮುದ್ರಿತವಿಲ್ಲ': ''})
RAGAS.update({'ಶುದ್ಧಸಾವೇರಿ': 'Suddha Saveri', 'ನಾಟ್ಟಕುರಿಂಜಿ': 'Nata Kuranji', 'ಸೈಂಧವಿ': 'Saindhavi', 'ಹಂಸಧ್ವನಿ': 'Hamsadhwani', 'ಬೃಂದಾವನ ಸಾರಂಗ': 'Brindavana Saranga', 'ಬೃಂದಾವನಸಾರಂಗ': 'Brindavana Saranga', 'ಕಲ್ಯಾಣವಸಂತ': 'Kalyana Vasantam', 'ಶಿವರಂಜಿನಿ': 'Shivaranjani', 'ಜಂಝೋಟಿ': 'Janjooti', 'ಕುಂತಲವರಾಳಿ': 'Kunthalavarali', 'ಸಾಳಗಭೈರವಿ': 'Salagabhairavi', 'ಸಾಲಗಭೈರವಿ': 'Salagabhairavi', 'ಪೂರ್ವಿಕಲ್ಯಾಣಿ': 'Purvikalyani', 'ಅಭೇರಿ': 'Abheri', 'ಆಭೇರಿ': 'Abheri', 'ಅಭೋಗಿ': 'Abhogi', 'ಆಭೋಗಿ': 'Abhogi', 'ರೀತಿಗೌಳ': 'Reeti Gaula', 'ಸುನಾದ ವಿನೋದಿನಿ': 'Sunadavinodini', 'ಸುನಾದವಿನೋದಿನಿ': 'Sunadavinodini', 'ಸರಸ್ವತಿ': 'Saraswati', 'ಕಾಮವರ್ಧಿನಿ': 'Kamavardhini', 'ಕಾಮವರ್ಧನಿ': 'Kamavardhini', 'ರಂಜನಿ': 'Ranjani', 'ರಂಜಿನಿ': 'Ranjani', 'ಸಹಾನ': 'Sahana', 'ಶಹನೆ': 'Sahana', 'ದೇವಮನೋಹರಿ': 'Devamanohari', 'ಉದಯರವಿಚಂದ್ರಿಕೆ': 'Udayaravichandrika', 'ಉದಯರವಿಚಂದ್ರಿಕಾ': 'Udayaravichandrika', 'ಕನ್ನಡಗೌಳ': 'Kannada Gaula', 'ಮೋಹನಕಲ್ಯಾಣಿ': 'Mohana Kalyani', 'ಮೋಹನ ಕಲ್ಯಾಣಿ': 'Mohana Kalyani', 'ಚಂದ್ರಕೋಸ್': 'Chandrakauns', 'ಚಂದ್ರಕೌಂಸ್': 'Chandrakauns', 'ನವರಸಕನ್ನಡ': 'Navarasa Kannada', 'ತಿಲಂಗ್': 'Tilang', 'ಪೀಲು': 'Pilu', 'ಯಮುನ್ ಕಲ್ಯಾಣಿ': 'Yamuna Kalyani', 'ಯಮುನಾಕಲ್ಯಾಣಿ': 'Yamuna Kalyani', 'ಯಮುನಾ ಕಲ್ಯಾಣಿ': 'Yamuna Kalyani', 'ಬಾಗೇಶ್ವರಿ': 'Bageshri', 'ಕದನಕುತೂಹಲ': 'Kadanakutuhalam', 'ಕದನ ಕುತೂಹಲ': 'Kadanakutuhalam', 'ಕರ್ನಾಟಕ ಬೇಹಾಗ್': 'Karnataka Behag', 'ನಾಗಸ್ವರಾವಳಿ': 'Nagaswaravali', 'ಕಾಪಿ': 'Kapi', 'ಮಾಂಡ್': 'Mand', 'ಜೋನ್\u200cಪುರಿ': 'Jonpuri', 'ಸಿಂಧು ಭೈರವಿ': 'Sindhu Bhairavi', 'ಕುಂತಲಾ': 'Kuntalam', 'ನಾಯಕಿ': 'Nayaki', 'ಸಿಂಧುಗೌರಿ': 'Sindhu Gauri', 'ಜಗನ್ಮೋಹಿನಿ': 'Jaganmohini', 'ಸರಸಾನನ': 'Sarasanana', 'ಮಧುವಂತಿ': 'Madhuvanti', 'ಶ್ರೀ ಚಿಂತಾಮಣಿ': 'Sri Chintamani', 'ಹ್ಲಾದಿನಿ': 'Hladini', 'ಬೇಗಡೆ': 'Begada', 'ವಿಜಯನಾಗರಿ': 'Vijayanagari', 'ಅಠಾಣಾ': 'Athana', 'ಶೇಷನಾದ': 'Sheshanada', 'ವಲಜಿ': 'Valaji', 'ನಾದವರಾಂಗಿಣಿ': 'Nadavarangini', 'ಕೋಲಾಹಲ': 'Kolahalam', 'ಭಾನುಧನ್ಯಾಸಿ': 'Bhanu Dhanyasi', 'ಗಗನಮೋಹಿನಿ': 'Gaganamohini', 'ಹಿಂದೋಲ': 'Hindolam', 'ಪ್ರಣವಾಕಾರಿ': 'Pranavakari', 'ಕುಂತಲಕುಸುಮಾವಳಿ': 'Kuntalakusumavali', 'ಅಮೃತವರ್ಷಿಣಿ': 'Amrutavarshini', 'ಲತಾಂತಪ್ರಿಯ': 'Latantapriya', 'ಕಮಾಸ್': 'Khamas', 'ಬಲಹಂಸ': 'Balahamsa', 'ಧನ್ಯಾಶಿ': 'Dhanyasi', 'ದೇವಗಾಂಧಾರಿ': 'Devagandhari', 'ಗಂಭೀರನಾಟ': 'Gambhira Nata', 'ಗಂಭೀರ ನಾಟ': 'Gambhira Nata', 'ಪುನ್ನಾಗತೋಡಿ': 'Punnaga Thodi', 'ಭೈರವೀ': 'Bhairavi', 'ಪೂರ್ಣಷಡ್ಜ': 'Purnashadjam', 'ಕಮಲಾಮನೋಹರಿ': 'Kamala Manohari', 'ಕರ್ಣಾಟಕ ಕಾಪಿ': 'Karnataka Kapi', 'ಓಂಕಾರ': 'Omkara', 'ತಿಲಕ್ ಕಾಮೋದ್': 'Tilak Kamod', 'ನಳಿನಕಾಂತಿ': 'Nalinakanthi', 'ಬಹುದಾರಿ': 'Bahudari', 'ದರ್ಬಾರು': 'Darbaru', 'ಕಾಂಬೋಜಿ': 'Kambhoji', 'ನಟಭೈರವಿ': 'Natabhairavi', 'ಶುದ್ಧ ತೋಡಿ': 'Suddha Thodi', 'ಹಿಂದುಸ್ತಾನಿ ಕಾಪಿ': 'Hindustani Kapi', 'ಶಿವಪ್ರಿಯ': 'Shivapriya', 'ದೇವರಂಜಿ': 'Devaranji', 'ಹಮೀರ ಕಲ್ಯಾಣಿ': 'Hamir Kalyani', 'ಹಿತಪ್ರಿಯ': 'Hitapriya', 'ಸ್ತೋತ್ರಪ್ರಿಯ': 'Stotrapriya', 'ರತ್ನಕಾಂತಿ': 'Ratnakanti', 'ಭಾರತಿ': 'Bharati', 'ನಾರಾಯಣಿ': 'Narayani', 'ಕದರಮು': 'Kadaramu', 'ಸಿಂಹೇಂದ್ರಮಧ್ಯಮ': 'Simhendra Madhyamam', 'ಸ್ತುತಿಪ್ರಿಯ': 'Stutipriya', 'ದೇಶಿ ತೋಡಿ': 'Desiya Thodi', 'ದರ್ಬಾರಿ ಕಾನಡ': 'Darbari Kanada', 'ಕನ್ನಡ ಬಂಗಾಳ': 'Kannada Bangala', 'ದೇಶ್': 'Desh', 'ನೇಪಾಳಗೌಳ': 'Nepalagaula', 'ಮಿಶ್ರಮಾಂಡ್': 'Misra Mand', 'ಗುರುಪ್ರಿಯ': 'Gurupriya', 'ತಾಂಡವಂ': 'Tandavam', 'ಮುದ್ರಿತವಿಲ್ಲ': ''})
