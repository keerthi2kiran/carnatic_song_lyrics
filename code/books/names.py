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
}
LANGUAGES = {"Kannada": "ಕನ್ನಡ", "Sanskrit": "ಸಂಸ್ಕೃತ", "Telugu": "ತೆಲುಗು", "": ""}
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
WORDS = {"ಪಲ್ಲವಿ": "Pallavi", "ಅನುಪಲ್ಲವಿ": "Anupallavi", "ಚರಣ": "Charanam", "ಸಮಷ್ಟಿ ಚರಣ": "Samashti Charanam",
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
    "sudhasagara": ("ಸುಧಾಸಾಗರ", "Sudhasagara"),
    "navaratnamale": ("ನವರತ್ನಮಾಲೆ", "Navaratnamale"),
    "gururaya": ("ಗುರುರಾಯರ ಕೃತಿ", "Gururayara"),
    "sukriti": ("ಸುಕೃತಿ", "Sukriti"),
    "harapurisha": ("ಹರಪುರೀಶ", "Harapurisha"),
    "navagraha": ("ನವಗ್ರಹ", "Navagraha"),
    "vasudeva3": ("ಮಂಜರಿ ೩", "Manjari 3"),
    "kovur": ("ಕೋವೂರು", "Kovur"),
}
