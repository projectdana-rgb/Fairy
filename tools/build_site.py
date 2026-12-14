#!/usr/bin/env python3
"""Build the static reading site for «Сказки Молодого Туда».

The first book is read from the DOCX files in ~/Downloads; the spring and
summer books are read from the plain-text sources in tools/. The text is
cleaned of layout artefacts, split into chapters and rendered as static HTML.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
SITE_BASE = os.environ.get("SITE_BASE", "/Fairy").rstrip("/")
DOCX = {
    "ru": Path.home() / "Downloads" / "Макет на печать (1).docx",
    "en": Path.home() / "Downloads" / "English Version.docx",
    "fr": Path.home() / "Downloads" / "_Франц.docx",
    "es": Path.home() / "Downloads" / "Versión en Español.docx",
}

FR_CH3_PRELUDE = ROOT / "tools" / "fr_chapitre3_debut.txt"
METRIKA_CONFIG = ROOT / "tools" / "metrika.json"
PUBLISHER_URL = "https://ridero.ru/author/din_diana_8nfuk/"
ILLUSTRATION_LAYOUT = json.loads(
    (ROOT / "tools" / "illustration_layout.json").read_text(encoding="utf-8")
)
ILLUSTRATION_DIR = SITE / "assets" / "illustrations"

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

UI = {
    "ru": {
        "html_lang": "ru",
        "lang_native": "Русский",
        "lang_short": "RU",
        "series": "Сказки Молодого Туда",
        "book": "Книга первая",
        "start": "Начать читать",
        "contents": "Оглавление",
        "language": "Язык",
        "back_home": "К серии",
        "back_book": "К книге",
        "prev": "Предыдущая глава",
        "next": "Следующая глава",
        "end": "Конец первой книги",
        "end_note": "Продолжение — «Весна в Молодом Туде».",
        "minutes": "мин чтения",
        "chapter": "Глава",
        "chapters": "глав",
        "font_down": "Уменьшить шрифт",
        "font_up": "Увеличить шрифт",
        "theme": "Сменить тему",
        "controls": "Настройки чтения",
        "about": "О книге",
        "books": "Книги серии",
        "coming_soon": "Скоро",
        "choose": "Выберите язык",
        "spanish_soon": "Испанская версия готовится.",
        "copyright": "© Сказки Молодого Туда",
        "read": "Читать",
        "to_book": "К книге",
        "home": "На главную",
        "buy": "Купить на Ridero",
        "buy_title": "Страница Дианы Дин на сайте издательства Ridero",
        "cover_alt": "Обложка книги «{title}»",
    },
    "en": {
        "html_lang": "en",
        "lang_native": "English",
        "lang_short": "EN",
        "series": "Tales of Molodoy Tud",
        "book": "Book One",
        "start": "Start reading",
        "contents": "Contents",
        "language": "Language",
        "back_home": "The series",
        "back_book": "The book",
        "prev": "Previous chapter",
        "next": "Next chapter",
        "end": "The end of the first book",
        "end_note": "The story continues in “Spring in Molodoy Tud”.",
        "minutes": "min read",
        "chapter": "Chapter",
        "chapters": "chapters",
        "font_down": "Smaller text",
        "font_up": "Larger text",
        "theme": "Change theme",
        "controls": "Reading settings",
        "about": "About the book",
        "books": "Books in the series",
        "coming_soon": "Coming soon",
        "choose": "Choose your language",
        "spanish_soon": "The Spanish edition is in preparation.",
        "copyright": "© Tales of Molodoy Tud",
        "read": "Read",
        "to_book": "The book",
        "home": "Home",
        "buy": "Buy on Ridero",
        "buy_title": "Diana Din’s page on the Ridero publisher’s website",
        "cover_alt": "Cover of the book “{title}”",
    },
    "fr": {
        "html_lang": "fr",
        "lang_native": "Français",
        "lang_short": "FR",
        "series": "Les Contes de Molodoy Tud",
        "book": "Livre premier",
        "start": "Commencer la lecture",
        "contents": "Sommaire",
        "language": "Langue",
        "back_home": "La série",
        "back_book": "Le livre",
        "prev": "Chapitre précédent",
        "next": "Chapitre suivant",
        "end": "Fin du premier livre",
        "end_note": "Le deuxième livre arrive bientôt.",
        "minutes": "min de lecture",
        "chapter": "Chapitre",
        "chapters": "chapitres",
        "font_down": "Réduire le texte",
        "font_up": "Agrandir le texte",
        "theme": "Changer le thème",
        "controls": "Réglages de lecture",
        "about": "À propos du livre",
        "books": "Livres de la série",
        "coming_soon": "Bientôt",
        "choose": "Choisissez votre langue",
        "spanish_soon": "L’édition espagnole est en préparation.",
        "copyright": "© Les Contes de Molodoy Tud",
        "read": "Lire",
        "to_book": "Le livre",
        "home": "Accueil",
        "buy": "Acheter sur Ridero",
        "buy_title": "La page de Diana Din sur le site de l’éditeur Ridero",
        "cover_alt": "Couverture du livre « {title} »",
    },
    "es": {
        "html_lang": "es",
        "lang_native": "Español",
        "lang_short": "ES",
        "series": "Cuentos de Molodói Tud",
        "book": "Libro primero",
        "start": "Empezar a leer",
        "contents": "Índice",
        "language": "Idioma",
        "back_home": "La serie",
        "back_book": "El libro",
        "prev": "Capítulo anterior",
        "next": "Capítulo siguiente",
        "end": "Fin del primer libro",
        "end_note": "El segundo libro llegará pronto.",
        "minutes": "min de lectura",
        "chapter": "Capítulo",
        "chapters": "capítulos",
        "font_down": "Texto más pequeño",
        "font_up": "Texto más grande",
        "theme": "Cambiar tema",
        "controls": "Ajustes de lectura",
        "about": "Sobre el libro",
        "books": "Libros de la serie",
        "coming_soon": "Próximamente",
        "choose": "Elige tu idioma",
        "spanish_soon": "La edición española está en preparación.",
        "copyright": "© Cuentos de Molodói Tud",
        "read": "Leer",
        "to_book": "El libro",
        "home": "Inicio",
        "buy": "Comprar en Ridero",
        "buy_title": "La página de Diana Din en la web de la editorial Ridero",
        "cover_alt": "Portada del libro « {title} »",
    },
}

BOOKS = {
    "ru": {
        "slug": "kniga-1",
        "title": "Как Новый год пришёл в Молодой Туд",
        "description": (
            "Первая книга серии: от первого холода до большой весенней воды, "
            "от Зяблика до Серой угрозы. История о том, что зима не страшна, "
            "если рядом кто-то есть."
        ),
        "chapters": [
            ("predislovie", "Предисловие", "Предисловие", None, False),
            ("osen-v-molodom-tude", "Осень в Молодом Туде", "Осень в Молодом Туде", 1, False),
            ("zyablik", "Зяблик", "Зяблик", 2, False),
            ("ryzhie-shtanishki", "Рыжие штанишки", "Рыжие штанишки", 3, False),
            ("tonkiy-led", "Тонкий лёд", "Тонкий лёд", 4, False),
            ("silki", "Силки", "Силки", 5, False),
            ("novyy-god", "Новый год в Молодом Туде", "Новый год в Молодом Туде", 6, False),
            ("pismo-s-severa", "Письмо с Севера", "Письмо с Севера", 7, False),
            ("seraya-ugroza", "Серая угроза", "# Серая угроза", 8, False),
        ],
    },
    "en": {
        "slug": "book-1",
        "title": "How the New Year Came to Molodoy Tud",
        "description": (
            "The first book in the series: from the first frost to the great spring flood, "
            "from the Chaffinch to the Grey Threat. A story about how winter is not "
            "frightening when someone is beside you."
        ),
        "chapters": [
            ("foreword", "Foreword", "Foreword", None, False),
            ("autumn-in-molodoy-tud", "Autumn in Molodoy Tud", "Autumn in Molodoy Tud", 1, False),
            ("the-chaffinch", "The Chaffinch", "The Chaffinch", 2, False),
            ("the-little-red-trousers", "The Little Red Trousers", "The Little Red Trousers", 3, False),
            ("thin-ice", "Thin Ice", "Thin Ice", 4, False),
            ("the-trap", "The Trap", "The Trap", 5, False),
            ("new-year-in-molodoy-tud", "New Year in Molodoy Tud", "New Year in Molodoy Tud", 6, False),
            ("a-letter-from-the-north", "A Letter from the North", "A Letter from the North", 7, False),
            ("the-grey-threat", "The Grey Threat", "The Grey Threat", 8, False),
        ],
    },
    "fr": {
        "slug": "livre-1",
        "title": "Comment le Nouvel An est arrivé à Molodoy Tud",
        "description": (
            "Le premier livre de la série : du premier gel à la grande crue printanière, "
            "du Pinson à la Menace grise. Une histoire qui rappelle que l’hiver n’est pas "
            "effrayant quand quelqu’un est près de vous."
        ),
        "chapters": [
            ("preface", "Préface", "Préface", None, False),
            ("automne-a-molodoy-tud", "L’automne à Molodoy Tud", "L'automne à Molodoy Tud", 1, False),
            ("le-pinson", "Le Pinson", "Le Pinson", 2, False),
            ("les-culottes-rouges", "Les Culottes rouges", "— Et s'ils rient encore ?", 3, True),
            ("la-glace-fragile", "La Glace fragile", "Chapitre quatre. La Glace fragile", 4, False),
            ("les-pieges", "Les Pièges", "Chapitre cinq. Les Pièges", 5, False),
            ("le-nouvel-an", "Le Nouvel An à Molodoy Tud", "Chapitre six. Le Nouvel An à Molodoy Tud", 6, False),
            ("une-lettre-du-nord", "Une lettre du Nord", "Chapitre sept. Une lettre du Nord", 7, False),
            ("la-menace-grise", "La Menace grise", "Chapitre huit. La Menace grise", 8, False),
        ],
    },
    "es": {
        "slug": "libro-1",
        "title": "Cómo el Año Nuevo llegó a Molodói Tud",
        "description": (
            "El primer libro de la serie: desde la primera helada hasta la gran crecida "
            "de primavera, desde el Pinzón hasta la Amenaza gris. Una historia sobre cómo "
            "el invierno no da miedo cuando alguien está a tu lado."
        ),
        "chapters": [
            ("prologo", "Prólogo", "Prólogo", None, False),
            ("el-otono-en-molodoi-tud", "El otoño en Molodói Tud", "El otoño en Molodói Tud", 1, False),
            ("el-pinzon", "El pinzón", "El pinzón", 2, False),
            ("los-pantalones-rojos", "Los pantalones rojos", "Capítulo tres. Los pantalones rojos", 3, False),
            ("el-hielo-fino", "El hielo fino", "Capítulo cuatro. El hielo fino", 4, False),
            ("las-trampas", "Las trampas", "Capítulo cinco. Las trampas", 5, False),
            ("el-ano-nuevo-en-molodoi-tud", "El Año Nuevo en Molodói Tud", "Capítulo seis. El Año Nuevo en Molodói Tud", 6, False),
            ("una-carta-del-norte", "Una carta del Norte", "Capítulo siete. Una carta del Norte", 7, False),
            ("la-amenaza-gris", "La amenaza gris", "Capítulo ocho. La amenaza gris", 8, False),
        ],
    },
}

# The second book is assembled from the chapter texts in chapters/ and kept in
# tools/spring/ so the site can be rebuilt without the working DOCX files.
SPRING = {
    "ru": {
        "slug": "vesna-v-molodom-tude",
        "title": "Весна в Молодом Туде",
        "kicker": "Книга вторая",
        "description": (
            "Вторая книга серии: мартовская капель и первая рыбалка, пробуждение "
            "медведя, большая вода и майская гроза. Весна в Молодом Туде — это "
            "время, когда река возвращается в свои берега, а друзья — друг к другу."
        ),
        "cover": "cover-spring-1085.jpg",
        "cover_small": "cover-spring-800.jpg",
        "cover_micro": "cover-spring-480.jpg",
        "cover_alt": (
            "Обложка книги «Весна в Молодом Туде»: выдрики на мостках у Тудовки, "
            "кораблики из коры и одуванчики"
        ),
        "end": "Конец второй книги",
        "end_note": "А дальше будет лето.",
        "chapters": [
            ("kapel", "Капель", "01-kapel.txt", ["09-1.jpg", "09-2.jpg"]),
            ("probuzhdenie-medvedya", "Пробуждение медведя", "02-probuzhdenie-medvedya.txt", ["10-1.jpg"]),
            ("bolshaya-voda", "Большая вода", "03-bolshaya-voda.txt", ["11-1.jpg", "11-2.jpg"]),
            ("mayskaya-groza", "Майская гроза", "04-mayskaya-groza.txt", ["12-1.jpg", "12-2.jpg"]),
        ],
    },
    "en": {
        "slug": "spring-in-molodoy-tud",
        "title": "Spring in Molodoy Tud",
        "kicker": "Book Two",
        "description": (
            "The second book of the series: the March thaw and the first fishing trip, "
            "the waking of the Bear, the great water and the May storm. Spring in "
            "Molodoy Tud is the time when the river returns to its banks, and friends "
            "return to one another."
        ),
        "cover": "cover-spring-1085.jpg",
        "cover_small": "cover-spring-800.jpg",
        "cover_micro": "cover-spring-480.jpg",
        "cover_alt": (
            "Cover of the book “Spring in Molodoy Tud”: young otters on the landing "
            "stage by the Tudovka, bark boats and dandelions"
        ),
        "end": "The end of the second book",
        "end_note": "And summer will come next.",
        "chapters": [
            ("the-drip-of-spring", "The Drip of Spring", "01-kapel.txt", ["09-1.jpg", "09-2.jpg"]),
            ("the-bears-awakening", "The Bear’s Awakening", "02-probuzhdenie-medvedya.txt", ["10-1.jpg"]),
            ("the-great-water", "The Great Water", "03-bolshaya-voda.txt", ["11-1.jpg", "11-2.jpg"]),
            ("the-may-storm", "The May Storm", "04-mayskaya-groza.txt", ["12-1.jpg", "12-2.jpg"]),
        ],
    },
    "fr": {
        "slug": "le-printemps-a-molodoy-tud",
        "title": "Le Printemps à Molodoy Tud",
        "kicker": "Livre deux",
        "description": (
            "Le deuxième livre de la série : le dégel de mars et la première partie "
            "de pêche, le réveil de l’Ours, la grande crue et l’orage de mai. Le "
            "printemps à Molodoy Tud, c’est le temps où la rivière revient dans son "
            "lit et où les amis se retrouvent."
        ),
        "cover": "cover-spring-1085.jpg",
        "cover_small": "cover-spring-800.jpg",
        "cover_micro": "cover-spring-480.jpg",
        "cover_alt": (
            "Couverture du livre « Le Printemps à Molodoy Tud » : de jeunes loutres "
            "sur le ponton au bord de la Tudovka, des bateaux en écorce et des "
            "pissenlits"
        ),
        "end": "Fin du deuxième livre",
        "end_note": "Et l’été viendra ensuite.",
        "chapters": [
            ("le-degel", "Le Dégel", "01-kapel.txt", ["09-1.jpg", "09-2.jpg"]),
            ("le-reveil-de-lours", "Le Réveil de l’Ours", "02-probuzhdenie-medvedya.txt", ["10-1.jpg"]),
            ("les-grandes-eaux", "Les Grandes Eaux", "03-bolshaya-voda.txt", ["11-1.jpg", "11-2.jpg"]),
            ("lorage-de-mai", "L’Orage de mai", "04-mayskaya-groza.txt", ["12-1.jpg", "12-2.jpg"]),
        ],
    },
    "es": {
        "slug": "la-primavera-en-molodoi-tud",
        "title": "La Primavera en Molodói Tud",
        "kicker": "Libro dos",
        "description": (
            "El segundo libro de la serie: el deshielo de marzo y la primera parte "
            "de pesca, el despertar del Oso, la gran crecida y la tormenta de mayo. "
            "La primavera en Molodói Tud, es el tiempo en que el río vuelve a su "
            "lecho y los amigos se encuentran."
        ),
        "cover": "cover-spring-1085.jpg",
        "cover_small": "cover-spring-800.jpg",
        "cover_micro": "cover-spring-480.jpg",
        "cover_alt": (
            "Portada del libro « La Primavera en Molodói Tud »: jóvenes nutrias "
            "en el pontón al borde de la Tudovka, botes de corteza y diente de león"
        ),
        "end": "Fin del segundo libro",
        "end_note": "Y el verano llegará después.",
        "chapters": [
            ("el-deshielo", "El Deshielo", "01-kapel.txt", ["09-1.jpg", "09-2.jpg"]),
            ("el-despertar-del-oso", "El Despertar del Oso", "02-probuzhdenie-medvedya.txt", ["10-1.jpg"]),
            ("las-grandes-aguas", "Las Grandes Aguas", "03-bolshaya-voda.txt", ["11-1.jpg", "11-2.jpg"]),
            ("la-tempestad-de-mayo", "La Tempestad de mayo", "04-mayskaya-groza.txt", ["12-1.jpg", "12-2.jpg"]),
        ],
    },
}

# The third book is assembled from the summer chapters in chapters/ and kept in
# tools/summer/ so the site can be rebuilt without the working DOCX files.
SUMMER = {
    "ru": {
        "slug": "leto-v-molodom-tude",
        "title": "Лето в Молодом Туде",
        "kicker": "Книга третья",
        "description": (
            "Третья книга серии: Солнцестояние, грибная поляна, медвежья "
            "пасека и последний день лета. Лето в Молодом Туде — это время, "
            "когда лес звенит от света и тепла, а друзья собираются под старой "
            "липой."
        ),
        "cover": "cover-summer-1085.jpg",
        "cover_small": "cover-summer-800.jpg",
        "cover_micro": "cover-summer-480.jpg",
        "cover_width": 1085,
        "cover_height": 1187,
        "cover_alt": (
            "Обложка книги «Лето в Молодом Туде»: Медведь играет на банджо "
            "под старой липой, рядом Выдрик, Бобрик, Пуф, Энни и Мурка, "
            "а на высоком берегу видна церковь"
        ),
        "end": "Конец третьей книги",
        "end_note": "А дальше будет осень.",
        "chapters": [
            ("solntsye", "Солнцестояние", "01-solntsye.txt", ["13-1.jpg", "13-2.jpg"]),
            ("grybnaya-polyana", "Грибная поляна", "02-grybnaya-polyana.txt", ["14-1.jpg", "14-2.jpg"]),
            ("medvezhya-paseka", "Медвежья пасека", "03-medvezhya-paseka.txt", ["15-1.jpg", "15-3.jpg"]),
            ("posledniy-den-leta", "Последний день лета", "04-posledniy-den-leta.txt", ["16-1.jpg", "16-2.jpg"]),
        ],
        # Slugs that readers may still have in bookmarks after a chapter rename.
        "retired": {
            "samyy-dlinnyy-den": "solntsye",
            "ryzhaya-polyana": "grybnaya-polyana",
        },
    },
}

SUMMER_ILLUSTRATION_LAYOUT = {
    "ru": {
        "solntsye": [
            ("13-1.jpg", "Из-за поворота дороги показалась Мурка"),
            ("13-2.jpg", "К вечеру солнце опустилось ниже к лесу"),
        ],
        "grybnaya-polyana": [
            ("14-1.jpg", "Это следы кабана"),
            ("14-2.jpg", "Сестрёнки лет девяти и десяти"),
        ],
        "medvezhya-paseka": [
            ("15-1.jpg", "Видишь, как стараются?"),
            ("15-3.jpg", "Соты во всех двадцати домиках светились"),
        ],
        "posledniy-den-leta": [
            ("16-1.jpg", "Выдрик и Бобрик сидели на мостках"),
            ("16-2.jpg", "Кукушка улыбнулась им, подхватила свои чемоданчики"),
        ],
    },
}

SPRING_DIR = ROOT / "tools" / "spring"
SPRING_ASSETS = "spring"
SUMMER_DIR = ROOT / "tools" / "summer"
SUMMER_ASSETS = "summer"

LANG_ORDER = ["ru", "en", "fr", "es"]
LANG_LABELS = {
    "ru": ("Русский", "RU", "Как Новый год пришёл в Молодой Туд"),
    "en": ("English", "EN", "How the New Year Came to Molodoy Tud"),
    "fr": ("Français", "FR", "Comment le Nouvel An est arrivé à Molodoy Tud"),
    "es": ("Español", "ES", "Cómo el Año Nuevo llegó a Molodói Tud"),
}


def normalize(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u200b", "").replace("\ufeff", "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


CONTRACTIONS = {
    "aren't": "are not",
    "can't": "cannot",
    "couldn't": "could not",
    "daren't": "dare not",
    "didn't": "did not",
    "doesn't": "does not",
    "don't": "do not",
    "hadn't": "had not",
    "hasn't": "has not",
    "haven't": "have not",
    "isn't": "is not",
    "mayn't": "may not",
    "mightn't": "might not",
    "mustn't": "must not",
    "needn't": "need not",
    "oughtn't": "ought not",
    "shan't": "shall not",
    "shouldn't": "should not",
    "wasn't": "was not",
    "weren't": "were not",
    "won't": "will not",
    "wouldn't": "would not",
    "i'm": "i am",
    "you're": "you are",
    "he's": "he is",
    "she's": "she is",
    "it's": "it is",
    "we're": "we are",
    "they're": "they are",
    "that's": "that is",
    "there's": "there is",
    "here's": "here is",
    "what's": "what is",
    "who's": "who is",
    "where's": "where is",
    "when's": "when is",
    "why's": "why is",
    "how's": "how is",
    "let's": "let us",
    "i'll": "i will",
    "you'll": "you will",
    "he'll": "he will",
    "she'll": "she will",
    "it'll": "it will",
    "we'll": "we will",
    "they'll": "they will",
    "there'll": "there will",
    "that'll": "that will",
    "i've": "i have",
    "you've": "you have",
    "we've": "we have",
    "they've": "they have",
    "i'd": "i would",
    "you'd": "you would",
    "he'd": "he would",
    "she'd": "she would",
    "we'd": "we would",
    "they'd": "they would",
}
CONTRACTION_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in sorted(CONTRACTIONS, key=len, reverse=True)) + r")\b",
    re.I,
)


def expand_contraction(match: re.Match) -> str:
    word = match.group(0)
    expanded = CONTRACTIONS[word.lower()]
    if word[0].isupper():
        expanded = expanded[0].upper() + expanded[1:]
    return expanded


def normalize_english(text: str) -> str:
    """Bring the supplied English text into the series' house style.

    The translation arrives with contractions, a few inconsistent character
    spellings and occasional spacing artefacts. The narrative voice of the
    series does not use contractions, and the locked names use Otterling,
    Tuk and Mr Otter.
    """
    text = text.replace("’", "'")
    text = re.sub(r"\bHe's got\b", "He has", text)
    text = re.sub(r"\bhe's got\b", "he has", text)
    text = re.sub(r"\bShe's got\b", "She has", text)
    text = re.sub(r"\bshe's got\b", "she has", text)
    text = re.sub(r"\bIt's got\b", "It has", text)
    text = re.sub(r"\bit's got\b", "it has", text)
    text = re.sub(r"\bMr\.", "Mr", text)
    text = re.sub(r"\bTuck\b", "Tuk", text)
    text = re.sub(r"\bLittle Otterling\b", "Otterling", text)
    text = re.sub(r"\bLittle Otter\b", "Otterling", text)
    text = text.replace("cozi downer", "cosy down comforter")
    text = text.replace(
        "The Beavers had been already, eaten their breakfast, and got straight to work.",
        "The Beavers had already eaten their breakfast and got straight to work.",
    )
    text = text.replace(
        "The mistress herself sat on the porch and grooming",
        "The mistress herself sat on the porch grooming",
    )
    text = text.replace("MrCOtter", "Mr Otter")
    text = re.sub(r"\bourHome\b", "our home", text)
    text = text.replace("“he is freezing,”", "“He is freezing,”")
    text = text.replace(
        "and a damp, penetrating cold water, rose from the water.",
        "and a damp, penetrating cold rose from the water.",
    )
    text = text.replace("It was not yet five pm", "It was not yet five in the afternoon")
    text = text.replace(
        "and scent of burning birchwood drifted",
        "and the scent of burning birchwood drifted",
    )
    text = re.sub(r"\bSparrowville\b", "Sparrovill", text)
    text = text.replace("Mr and Ms Otter", "Mr Otter and Mama Otter")
    text = re.sub(r"\bMs Otter\b", "Mama Otter", text)
    text = re.sub(r"\bMother\b", "Mama Otter", text)
    text = re.sub(r"\bDad\b", "Papa", text)
    text = text.replace("Will not you", "Will you not")
    text = text.replace("did not he", "did he not")
    text = text.replace("The chaffinch", "The Chaffinch")
    text = text.replace("its little feet", "his little feet")
    text = text.replace("it whispered", "he whispered")
    text = text.replace("looked at it, not knowing", "looked at him, not knowing")
    text = text.replace("The Count studied it", "The Count studied him")
    text = text.replace("“A chaffinch?”", "“A Chaffinch?”")
    text = text.replace("The Chaffinch could not do either.", "The Chaffinch could do neither.")
    text = text.replace("Duck Captain", "Captain Duck")
    text = text.replace("“he is freezing,”", "“He is freezing,”")
    text = CONTRACTION_RE.sub(expand_contraction, text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"([.!?])(?=[A-ZÀ-Þ])", r"\1 ", text)
    text = re.sub(r",(?=[A-Za-zÀ-ÿ])", ", ", text)
    text = re.sub(r"“\s+", "“", text)
    text = re.sub(r"\s+”", "”", text)
    text = re.sub(r"(^|[\s([{—–])'", r"\1‘", text)
    text = text.replace("'", "’")
    return text


def normalize_spanish(text: str) -> str:
    """Clean the small spacing artefacts in the Spanish DOCX."""
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"([.!?])(?=[A-ZÁÉÍÓÚÜÑ])", r"\1 ", text)
    text = re.sub(r",(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])", ", ", text)
    return text


def inline_html(text: str) -> str:
    """Escape a run and apply the very small amount of Markdown used in the docs."""
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text, flags=re.S)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text, flags=re.S)
    return text


def read_paragraphs(path: Path, lang: str) -> list[dict]:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))

    paragraphs = []
    for p in root.findall(".//w:body/w:p", NS):
        style = ""
        ppr = p.find("w:pPr", NS)
        if ppr is not None:
            ps = ppr.find("w:pStyle", NS)
            if ps is not None:
                style = ps.get(f"{{{NS['w']}}}val", "")

        pieces = []
        plain = []
        for r in p.findall(".//w:r", NS):
            rpr = r.find("w:rPr", NS)
            italic = rpr is not None and rpr.find("w:i", NS) is not None
            bold = rpr is not None and rpr.find("w:b", NS) is not None

            rbuf = []
            for child in list(r):
                tag = child.tag.split("}")[-1]
                if tag == "t":
                    rbuf.append(child.text or "")
                elif tag == "br":
                    rbuf.append("\n")
                elif tag == "tab":
                    rbuf.append(" ")
            rtext = normalize("".join(rbuf))
            if not rtext:
                continue
            if lang == "en":
                rtext = normalize_english(rtext)
            elif lang == "es":
                rtext = normalize_spanish(rtext)
            plain.append(rtext)
            h = inline_html(rtext)
            if italic:
                h = f"<em>{h}</em>"
            if bold:
                h = f"<strong>{h}</strong>"
            pieces.append(h)

        text = normalize("".join(plain))
        if not text:
            continue
        para_html = "".join(pieces).replace("\n", "<br>")
        if lang == "en":
            para_html = para_html.replace("ourHome", "our home")
            para_html = para_html.replace("“he is freezing,”", "“He is freezing,”")
            para_html = para_html.replace("Will not you", "Will you not")
            para_html = para_html.replace("did not he", "did he not")
            para_html = re.sub(r"\s+([,.;:!?])", r"\1", para_html)
        elif lang == "es":
            para_html = re.sub(r"\s+([,.;:!?])", r"\1", para_html)
        paragraphs.append({
            "text": text,
            "html": para_html,
            "style": style,
        })
    return paragraphs


ARTIFACTS = {
    "Макет на печать",
    "English Version",
    "Frances",
    "Versión en Español",
    "Chapter Three",
    "***",
    "* * *",
}

NOTE_RE = re.compile(r"^\*?\(.*\)\*?$", re.S)
PAGE_RE = re.compile(r"^\d+$")


def is_noise(text: str) -> bool:
    if not text:
        return True
    if text in ARTIFACTS:
        return True
    if NOTE_RE.match(text):
        return True
    if PAGE_RE.match(text):
        return True
    return False


def extract_book(lang: str) -> list[dict]:
    paras = read_paragraphs(DOCX[lang], lang)
    chapters_meta = BOOKS[lang]["chapters"]

    starts = []
    cursor = 0
    for _, _, marker, _, _ in chapters_meta:
        found = None
        for i in range(cursor, len(paras)):
            if normalize(paras[i]["text"]) == normalize(marker):
                found = i
                break
        if found is None:
            raise SystemExit(f"{lang}: chapter marker not found: {marker!r}")
        starts.append(found)
        cursor = found + 1

    result = []
    for n, (slug, title, _, number, include_marker) in enumerate(chapters_meta):
        start = starts[n] + (0 if include_marker else 1)
        end = starts[n + 1] if n + 1 < len(starts) else len(paras)
        body = [p for p in paras[start:end] if not is_noise(p["text"])]

        if lang == "fr" and slug == "les-culottes-rouges" and FR_CH3_PRELUDE.exists():
            prelude = [
                part.strip()
                for part in FR_CH3_PRELUDE.read_text(encoding="utf-8").split("\n\n")
                if part.strip()
            ]
            body = [{"text": part, "html": inline_html(part)} for part in prelude] + body

        # Drop a leading chapter-number label if one survived.
        while body and re.fullmatch(r"(Chapter|Chapitre|Capítulo)\s+\w+", body[0]["text"], re.I):
            body.pop(0)

        cursor = 0
        for image, anchor in ILLUSTRATION_LAYOUT.get(lang, {}).get(slug, []):
            found = None
            for i in range(cursor, len(body)):
                if anchor in body[i]["text"]:
                    found = i
                    break
            if found is None:
                raise SystemExit(f"{lang}/{slug}: illustration anchor not found: {anchor!r}")
            body.insert(found + 1, {
                "text": "",
                "html": illustration_html(lang, image, title),
            })
            cursor = found + 2

        words = re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿĀ-žА-Яа-яЁё]+", " ".join(p["text"] for p in body))
        result.append({
            "slug": slug,
            "title": title,
            "number": number,
            "html": [p["html"] for p in body],
            "words": len(words),
        })
    return result


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def asset_version(path: Path) -> int:
    return int(path.stat().st_mtime) if path.exists() else 0


ILLUSTRATION_ALT = {
    "ru": "Иллюстрация к главе «{title}»",
    "en": "Illustration for the chapter “{title}”",
    "fr": "Illustration du chapitre « {title} »",
    "es": "Ilustración del capítulo « {title} »",
}


def jpeg_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9):
            i += 2
            continue
        length = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + length
    return None


def illustration_html(
    lang: str,
    image: str,
    chapter_title: str,
    subdir: str = "illustrations",
) -> str:
    path = ILLUSTRATION_DIR.parent / subdir / image
    size = jpeg_size(path)
    dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
    alt = ILLUSTRATION_ALT[lang].format(title=chapter_title)
    return (
        f'<figure class="illustration">'
        f'<img src="/assets/{subdir}/{image}"{dims} alt="{esc(alt)}" '
        f'loading="lazy" decoding="async">'
        f'</figure>'
    )


METRIKA_TEMPLATE = """  <!-- Yandex.Metrika counter -->
  <script type="text/javascript">
    (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
    m[i].l=1*new Date();
    for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
    k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
    (window, document, "script", "https://mc.yandex.ru/metrika/tag.js", "ym");
    ym(__COUNTER__, "init", {clickmap:true, trackLinks:true, accurateTrackBounce:true});
  </script>
  <noscript><div><img src="https://mc.yandex.ru/watch/__COUNTER__" style="position:absolute; left:-9999px;" alt=""></div></noscript>
  <!-- /Yandex.Metrika counter -->
"""


def metrika_counter() -> str:
    try:
        data = json.loads(METRIKA_CONFIG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    counter = str(data.get("counter", "")).strip()
    return counter if re.fullmatch(r"\d{6,12}", counter) else ""


def metrika_snippet() -> str:
    counter = metrika_counter()
    if not counter:
        return ""
    return METRIKA_TEMPLATE.replace("__COUNTER__", counter)


def head(
    *,
    lang: str,
    page_title: str,
    description: str,
    alternates: dict[str, str] | None = None,
    og_type: str = "website",
    extra_class: str = "",
) -> str:
    alternates = alternates or {}
    alt_tags = "\n".join(
        f'  <link rel="alternate" hreflang="{code}" href="{href}">'
        for code, href in alternates.items()
    )
    return f"""<!doctype html>
<html lang="{UI[lang]["html_lang"]}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#081628">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="/assets/cover-1085.jpg">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Literata:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/site.css?v={asset_version(SITE / 'assets' / 'site.css')}">
{alt_tags}
{metrika_snippet()}</head>
<body class="{extra_class}">
"""


def language_switch(lang: str, current_index: int | None = None) -> str:
    bits = []
    for code in LANG_ORDER:
        label, short, title = LANG_LABELS[code]
        if current_index is None:
            href = f'/{code}/{BOOKS[code]["slug"]}/'
        else:
            ch = BOOKS[code]["chapters"][current_index]
            href = f'/{code}/{BOOKS[code]["slug"]}/{ch[0]}/'
        active = " is-active" if code == lang else ""
        bits.append(
            f'<a class="lang-pill{active}" href="{href}" hreflang="{code}" lang="{code}" '
            f'title="{esc(title)}">{short}<span class="sr-only"> {esc(label)}</span></a>'
        )
    return f'<nav class="lang-switch" aria-label="{esc(UI[lang]["language"])}">' + "".join(bits) + "</nav>"


def header(
    lang: str,
    *,
    book_href: str,
    back_label: str,
    current_index: int | None = None,
) -> str:
    ui = UI[lang]
    return f"""<header class="topbar">
  <a class="brand" href="/" aria-label="{esc(ui["series"])} — {esc(ui["home"])}">
    <span class="brand-mark" aria-hidden="true">✦</span>
    <span class="brand-text">{esc(ui["series"])}</span>
  </a>
  <div class="topbar-actions">
    <a class="topbar-link" href="{book_href}">{esc(back_label)}</a>
    {language_switch(lang, current_index)}
  </div>
</header>
"""


def footer(lang: str) -> str:
    ui = UI[lang]
    return f"""<footer class="site-footer">
  <span>{esc(ui["copyright"])}</span>
  <span class="footer-dot" aria-hidden="true">✦</span>
  <a href="/">{esc(ui["home"])}</a>
</footer>
</body>
</html>
"""


def buy_button(lang: str) -> str:
    ui = UI[lang]
    return (
        f'<a class="button button-buy" href="{PUBLISHER_URL}" '
        f'target="_blank" rel="noopener noreferrer" '
        f'title="{esc(ui["buy_title"])}">{esc(ui["buy"])}'
        f'<span class="button-icon" aria-hidden="true">↗</span></a>'
    )


def reading_time(words: int, lang: str) -> str:
    minutes = max(1, round(words / 180))
    return f"{minutes} {UI[lang]['minutes']}"


def chapter_label(ch: dict, lang: str) -> str:
    if ch["number"] is None:
        return UI[lang]["chapter"] if False else ""
    return f'{UI[lang]["chapter"]} {ch["number"]}'


def render_home() -> str:
    lang = "ru"
    ui = UI[lang]
    alternates = {
        "ru": "/ru/kniga-1/",
        "en": "/en/book-1/",
        "fr": "/fr/livre-1/",
        "es": "/es/libro-1/",
    }
    annotation = (
        "Серия сказок о Молодом Туде — это книги о временах года, где каждая глава "
        "открывает новый сезон: от уютных зимних вечеров до светлых летних ночей. "
        "Это тёплая история о маленьком выдрёнке и его лесных соседях, которая учит "
        "любить природу и ценить дружбу."
    )
    page = head(
        lang=lang,
        page_title="Сказки Молодого Туда — три книги о реке Тудовке",
        description=annotation,
        alternates=alternates,
        extra_class="home-page",
    )
    winter = BOOKS["ru"]
    spring = SPRING["ru"]
    summer = SUMMER["ru"]
    tiles = [
        {
            "href": f"/ru/{winter['slug']}/",
            "cover": "/assets/cover-800.jpg",
            "cover_small": "/assets/cover-480.jpg",
            "alt": (
                "Обложка книги «Как Новый год пришёл в Молодой Туд»: "
                "папа-выдра и Выдрик у окна, янтарный камешек, падающая звезда "
                "и Ледяной медведь"
            ),
            "kicker": "Книга первая",
            "title": winter["title"],
            "lead": winter["description"],
            "meta": "Русский · English · Français · Español",
            "eager": True,
        },
        {
            "href": f"/ru/{spring['slug']}/",
            "cover": "/assets/spring/cover-spring-800.jpg",
            "cover_small": "/assets/spring/cover-spring-480.jpg",
            "alt": spring["cover_alt"],
            "kicker": "Книга вторая",
            "title": spring["title"],
            "lead": spring["description"],
            "meta": "Русский · English · Français · Español",
            "eager": False,
        },
        {
            "href": f"/ru/{summer['slug']}/",
            "cover": "/assets/summer/cover-summer-800.jpg",
            "cover_small": "/assets/summer/cover-summer-480.jpg",
            "alt": summer["cover_alt"],
            "kicker": summer["kicker"],
            "title": summer["title"],
            "lead": summer["description"],
            "meta": "Русский",
            "eager": False,
        },
    ]
    tiles_html = []
    for t in tiles:
        loading = 'loading="eager"' if t["eager"] else 'loading="lazy"'
        tiles_html.append(
            f'<a class="book-tile" href="{t["href"]}">'
            f'<span class="book-tile-cover">'
            f'<img src="{t["cover"]}" srcset="{t["cover_small"]} 480w, {t["cover"]} 800w" '
            f'sizes="(max-width: 620px) 84vw, (max-width: 920px) 420px, 30vw" '
            f'width="800" height="1000" alt="{esc(t["alt"])}" {loading} decoding="async">'
            f'</span>'
            f'<span class="book-tile-body">'
            f'<span class="book-tile-kicker">{esc(t["kicker"])}</span>'
            f'<h2 class="book-tile-title">{esc(t["title"])}</h2>'
            f'<span class="book-tile-lead">{esc(t["lead"])}</span>'
            f'<span class="book-tile-meta">{esc(t["meta"])}</span>'
            f'<span class="book-tile-cta">Читать <span aria-hidden="true">→</span></span>'
            f'</span>'
            f'</a>'
        )
    page += f"""
<main>
  <section class="home-hero">
    <p class="eyebrow">Литературный сайт серии</p>
    <h1>Сказки Молодого Туда</h1>
    <p class="lead">{esc(annotation)}</p>
    <div class="home-buy">
      {buy_button("ru")}
    </div>
  </section>

  <section class="books-spread" aria-label="Книги серии">
    <p class="author-line">Диана Дин</p>
    {''.join(tiles_html)}
  </section>
</main>
{footer(lang)}"""
    return page


def render_book(lang: str, chapters: list[dict]) -> str:
    ui = UI[lang]
    meta = BOOKS[lang]
    book_url = f"/{lang}/{meta['slug']}/"
    cover_alt = ui["cover_alt"].format(title=meta["title"])
    first = chapters[0]
    alternates = {
        code: f"/{code}/{BOOKS[code]['slug']}/"
        for code in ("ru", "en", "fr", "es")
    }
    toc = []
    for i, ch in enumerate(chapters):
        label = chapter_label(ch, lang)
        toc.append(
            f'<li>'
            f'<a class="toc-item" href="{book_url}{ch["slug"]}/">'
            f'<span class="toc-number">{f"{ch["number"]:02d}" if ch["number"] is not None else "✦"}</span>'
            f'<span class="toc-body"><span class="toc-title">{esc(ch["title"])}</span>'
            f'<span class="toc-meta">{esc(label or ui["book"])} · {reading_time(ch["words"], lang)}</span></span>'
            f'<span class="toc-arrow" aria-hidden="true">→</span>'
            f'</a></li>'
        )
    page = head(
        lang=lang,
        page_title=f"{meta['title']} — {ui['series']}",
        description=meta["description"],
        alternates=alternates,
        og_type="book",
        extra_class="book-page",
    )
    page += header(lang, book_href="/", back_label=ui["back_home"])
    page += f"""
<main class="book-wrap">
  <section class="book-hero">
    <div class="book-cover">
      <picture>
        <source media="(max-width: 640px)" srcset="/assets/cover-800.jpg">
        <source media="(max-width: 1000px)" srcset="/assets/cover-800.jpg">
        <img src="/assets/cover-1085.jpg" width="1085" height="1449"
             alt="{esc(cover_alt)}">
      </picture>
    </div>
    <div class="book-intro">
      <p class="eyebrow">{esc(ui["series"])}</p>
      <p class="book-kicker">{esc(ui["book"])}</p>
      <h1>{esc(meta["title"])}</h1>
      <p class="lead">{esc(meta["description"])}</p>
      <div class="book-actions">
        <a class="button button-primary" href="{book_url}{first['slug']}/">{esc(ui["start"])}</a>
        <a class="button button-ghost" href="#contents">{esc(ui["contents"])}</a>
        {buy_button(lang) if lang == "ru" else ""}
      </div>
      <div class="book-facts">
        <span>{len(chapters) - 1} {esc(ui["chapters"])}</span>
        <span>·</span>
        <span>{reading_time(sum(ch['words'] for ch in chapters), lang)}</span>
      </div>
    </div>
  </section>

  <section class="contents-section" id="contents">
    <div class="section-heading">
      <p class="eyebrow">{esc(ui["book"])}</p>
      <h2>{esc(ui["contents"])}</h2>
    </div>
    <ol class="toc">
      {''.join(toc)}
    </ol>
  </section>

  <section class="end-note">
    <span class="end-star" aria-hidden="true">✦</span>
    <p>{esc(ui["end"])}. {esc(ui["end_note"])}</p>
  </section>
</main>
{footer(lang)}"""
    return page


def render_chapter(lang: str, chapters: list[dict], index: int) -> str:
    ui = UI[lang]
    meta = BOOKS[lang]
    ch = chapters[index]
    book_url = f"/{lang}/{meta['slug']}/"
    chapter_url = f"{book_url}{ch['slug']}/"
    prev_ch = chapters[index - 1] if index > 0 else None
    next_ch = chapters[index + 1] if index + 1 < len(chapters) else None
    alternates = {
        code: f"/{code}/{BOOKS[code]['slug']}/{BOOKS[code]['chapters'][index][0]}/"
        for code in ("ru", "en", "fr", "es")
    }
    page = head(
        lang=lang,
        page_title=f"{ch['title']} — {meta['title']}",
        description=f"{ch['title']}. {meta['description']}",
        alternates=alternates,
        og_type="article",
        extra_class="chapter-page",
    )
    page += header(lang, book_href=book_url, back_label=ui["back_book"], current_index=index)
    page += """
<div class="progress" aria-hidden="true"><span id="progress-bar"></span></div>
"""
    page += f"""
<main class="reader-wrap">
  <article class="reader">
    <header class="chapter-header">
      <a class="chapter-book-link" href="{book_url}">{esc(meta["title"])}</a>
      <p class="eyebrow">{esc(chapter_label(ch, lang)) if ch["number"] is not None else esc(ui["book"])}</p>
      <h1>{esc(ch["title"])}</h1>
      <p class="chapter-meta">{reading_time(ch["words"], lang)}</p>
    </header>
    <div class="reader-controls" aria-label="{esc(ui["controls"])}">
      <button type="button" data-action="font-down"><span aria-hidden="true">A−</span><span class="sr-only">{esc(ui["font_down"])}</span></button>
      <button type="button" data-action="font-up"><span aria-hidden="true">A+</span><span class="sr-only">{esc(ui["font_up"])}</span></button>
      <button type="button" data-action="theme"><span aria-hidden="true">◐</span><span class="sr-only">{esc(ui["theme"])}</span></button>
    </div>
    <div class="prose">
      {''.join(render_chapter_paragraphs(ch))}
    </div>
    <nav class="chapter-nav" aria-label="Chapter navigation">
"""
    if prev_ch:
        page += f'<a class="chapter-nav-link prev" href="{book_url}{prev_ch["slug"]}/"><span>{esc(ui["prev"])}</span><strong>{esc(prev_ch["title"])}</strong></a>'
    else:
        page += f'<a class="chapter-nav-link prev" href="{book_url}"><span>{esc(ui["back_book"])}</span><strong>{esc(ui["contents"])}</strong></a>'
    if next_ch:
        page += f'<a class="chapter-nav-link next" href="{book_url}{next_ch["slug"]}/"><span>{esc(ui["next"])}</span><strong>{esc(next_ch["title"])}</strong></a>'
    else:
        page += f'<a class="chapter-nav-link next" href="{book_url}"><span>{esc(ui["end"])}</span><strong>{esc(ui["end_note"])}</strong></a>'
    page += """
    </nav>
  </article>
</main>
"""
    if not next_ch:
        continuation = ""
        if lang in SPRING:
            continuation = (
                f'\n  <a class="button button-ghost" href="/{lang}/{SPRING[lang]["slug"]}/">'
                f'{esc(SPRING[lang]["title"])}</a>'
            )
        page += f"""
<section class="book-end-card">
  <span class="end-star" aria-hidden="true">✦</span>
  <p class="eyebrow">{esc(ui["end"])}</p>
  <h2>{esc(ui["end_note"])}</h2>
  <a class="button button-primary" href="{book_url}">{esc(ui["to_book"])}</a>
  {continuation}
</section>
"""
    page += f'<script src="/assets/site.js?v={asset_version(SITE / "assets" / "site.js")}"></script>\n'
    page += footer(lang)
    return page


def render_chapter_paragraphs(ch: dict) -> list[str]:
    out = []
    for i, para in enumerate(ch["html"]):
        if para.startswith("<figure") or para.startswith('<p class="verse"'):
            out.append(para)
            continue
        cls = []
        text = re.sub(r"<[^>]+>", "", para)
        if text.startswith(("—", "–", "“", "«")):
            cls.append("dialogue")
        if i == 0 and not text.startswith(("—", "–", "“", "«")):
            cls.append("dropcap")
        if cls:
            out.append(f'<p class="{" ".join(cls)}">{para}</p>')
        else:
            out.append(f"<p>{para}</p>")
    return out


def ru_glava(n: int) -> str:
    n10, n100 = n % 10, n % 100
    if n10 == 1 and n100 != 11:
        return "глава"
    if 2 <= n10 <= 4 and not 12 <= n100 <= 14:
        return "главы"
    return "глав"


def extract_text_book(
    lang: str,
    meta: dict,
    source_dir: Path,
    assets_subdir: str,
    illustration_layout: dict[str, list[tuple[str, str]]] | None = None,
) -> list[dict]:
    chapters = []
    for slug, title, source, images in meta["chapters"]:
        raw = (source_dir / lang / source).read_text(encoding="utf-8")
        blocks: list = []
        verse: list[str] = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                if verse:
                    blocks.append(verse)
                    verse = []
                continue
            if line.startswith("|"):
                verse.append(line[1:].strip())
                continue
            if verse:
                blocks.append(verse)
                verse = []
            blocks.append(line)
        if verse:
            blocks.append(verse)

        html_blocks = []
        for block in blocks:
            if isinstance(block, list):
                poetry = "<br>".join(inline_html(line) for line in block)
                html_blocks.append(f'<p class="verse">{poetry}</p>')
            else:
                html_blocks.append(inline_html(block))

        with_images = []
        if illustration_layout:
            insert_after: dict[int, list[str]] = {}
            for image, anchor in illustration_layout.get(slug, []):
                found = None
                for i, block in enumerate(html_blocks):
                    if anchor in re.sub(r"<[^>]+>", "", block):
                        found = i
                        break
                if found is None:
                    raise SystemExit(
                        f"{lang}/{slug}: illustration anchor not found: {anchor!r}"
                    )
                insert_after.setdefault(found, []).append(image)
            for i, block in enumerate(html_blocks):
                with_images.append(block)
                for image in insert_after.get(i, []):
                    with_images.append(
                        illustration_html(lang, image, title, assets_subdir)
                    )
        else:
            first_anchor = 0
            for i, block in enumerate(html_blocks):
                plain_len = len(re.sub(r"<[^>]+>", "", block))
                if plain_len >= 200:
                    first_anchor = i
                    break
            for i, block in enumerate(html_blocks):
                with_images.append(block)
                if i == first_anchor and images:
                    with_images.append(
                        illustration_html(lang, images[0], title, assets_subdir)
                    )
            if len(images) > 1:
                with_images.append(
                    illustration_html(lang, images[1], title, assets_subdir)
                )

        words_text = " ".join(
            " ".join(block) if isinstance(block, list) else block for block in blocks
        )
        words = re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿĀ-žА-Яа-яЁё]+", words_text)
        chapters.append({
            "slug": slug,
            "title": title,
            "html": with_images,
            "words": len(words),
        })
    return chapters


def extract_spring(lang: str) -> list[dict]:
    return extract_text_book(lang, SPRING[lang], SPRING_DIR, SPRING_ASSETS)


def extract_summer(lang: str) -> list[dict]:
    return extract_text_book(
        lang,
        SUMMER[lang],
        SUMMER_DIR,
        SUMMER_ASSETS,
        SUMMER_ILLUSTRATION_LAYOUT.get(lang, {}),
    )


def spring_cover_html(meta: dict) -> str:
    return (
        f'<picture>\n'
        f'        <source media="(max-width: 640px)" '
        f'srcset="/assets/{SPRING_ASSETS}/{meta["cover_micro"]}">\n'
        f'        <source media="(max-width: 1000px)" '
        f'srcset="/assets/{SPRING_ASSETS}/{meta["cover_small"]}">\n'
        f'        <img src="/assets/{SPRING_ASSETS}/{meta["cover"]}" '
        f'width="1085" height="1356" alt="{esc(meta["cover_alt"])}">\n'
        f'      </picture>'
    )


def summer_cover_html(meta: dict) -> str:
    return (
        f'<picture>\n'
        f'        <source media="(max-width: 640px)" '
        f'srcset="/assets/{SUMMER_ASSETS}/{meta["cover_micro"]}">\n'
        f'        <source media="(max-width: 1000px)" '
        f'srcset="/assets/{SUMMER_ASSETS}/{meta["cover_small"]}">\n'
        f'        <img src="/assets/{SUMMER_ASSETS}/{meta["cover"]}" '
        f'width="{meta["cover_width"]}" height="{meta["cover_height"]}" '
        f'alt="{esc(meta["cover_alt"])}">\n'
        f'      </picture>'
    )


def language_switch_spring(lang: str) -> str:
    bits = []
    for code in LANG_ORDER:
        label, short, _ = LANG_LABELS[code]
        if code in SPRING:
            href = f'/{code}/{SPRING[code]["slug"]}/'
            active = " is-active" if code == lang else ""
            bits.append(
                f'<a class="lang-pill{active}" href="{href}" hreflang="{code}" lang="{code}" '
                f'title="{esc(SPRING[code]["title"])}">{short}'
                f'<span class="sr-only"> {esc(label)}</span></a>'
            )
        else:
            bits.append(
                f'<span class="lang-pill is-disabled" lang="{code}" '
                f'title="{esc(label)} — {esc(UI[lang]["coming_soon"])}">{short}'
                f'<span class="sr-only"> {esc(label)}</span></span>'
            )
    return (
        f'<nav class="lang-switch" aria-label="{esc(UI[lang]["language"])}">'
        + "".join(bits)
        + "</nav>"
    )


def header_spring(lang: str, *, book_href: str, back_label: str) -> str:
    ui = UI[lang]
    return f"""<header class="topbar">
  <a class="brand" href="/" aria-label="{esc(ui["series"])} — {esc(ui["home"])}">
    <span class="brand-mark" aria-hidden="true">✦</span>
    <span class="brand-text">{esc(ui["series"])}</span>
  </a>
  <div class="topbar-actions">
    <a class="topbar-link" href="{book_href}">{esc(back_label)}</a>
    {language_switch_spring(lang)}
  </div>
</header>
"""


def spring_alternates(index: int | None = None) -> dict[str, str]:
    out = {}
    for code, meta in SPRING.items():
        suffix = "" if index is None else f'{meta["chapters"][index][0]}/'
        out[code] = f"/{code}/{meta['slug']}/{suffix}"
    return out


def language_switch_summer(lang: str) -> str:
    bits = []
    for code in LANG_ORDER:
        label, short, _ = LANG_LABELS[code]
        if code in SUMMER:
            href = f'/{code}/{SUMMER[code]["slug"]}/'
            active = " is-active" if code == lang else ""
            bits.append(
                f'<a class="lang-pill{active}" href="{href}" hreflang="{code}" lang="{code}" '
                f'title="{esc(SUMMER[code]["title"])}">{short}'
                f'<span class="sr-only"> {esc(label)}</span></a>'
            )
        else:
            bits.append(
                f'<span class="lang-pill is-disabled" lang="{code}" '
                f'title="{esc(label)} — {esc(UI[lang]["coming_soon"])}">{short}'
                f'<span class="sr-only"> {esc(label)}</span></span>'
            )
    return (
        f'<nav class="lang-switch" aria-label="{esc(UI[lang]["language"])}">'
        + "".join(bits)
        + "</nav>"
    )


def header_summer(lang: str, *, book_href: str, back_label: str) -> str:
    ui = UI[lang]
    return f"""<header class="topbar">
  <a class="brand" href="/" aria-label="{esc(ui["series"])} — {esc(ui["home"])}">
    <span class="brand-mark" aria-hidden="true">✦</span>
    <span class="brand-text">{esc(ui["series"])}</span>
  </a>
  <div class="topbar-actions">
    <a class="topbar-link" href="{book_href}">{esc(back_label)}</a>
    {language_switch_summer(lang)}
  </div>
</header>
"""


def summer_alternates(index: int | None = None) -> dict[str, str]:
    out = {}
    for code, meta in SUMMER.items():
        suffix = "" if index is None else f'{meta["chapters"][index][0]}/'
        out[code] = f"/{code}/{meta['slug']}/{suffix}"
    return out


def render_spring_book(lang: str, chapters: list[dict]) -> str:
    ui = UI[lang]
    meta = SPRING[lang]
    book_url = f"/{lang}/{meta['slug']}/"
    first = chapters[0]
    count_label = ru_glava(len(chapters)) if lang == "ru" else ui["chapters"]
    toc = []
    for ch in chapters:
        toc.append(
            f'<li>'
            f'<a class="toc-item" href="{book_url}{ch["slug"]}/">'
            f'<span class="toc-number">✦</span>'
            f'<span class="toc-body"><span class="toc-title">{esc(ch["title"])}</span>'
            f'<span class="toc-meta">{esc(meta["kicker"])} · {reading_time(ch["words"], lang)}</span></span>'
            f'<span class="toc-arrow" aria-hidden="true">→</span>'
            f'</a></li>'
        )
    page = head(
        lang=lang,
        page_title=f"{meta['title']} — {ui['series']}",
        description=meta["description"],
        alternates=spring_alternates(),
        og_type="book",
        extra_class="book-page",
    )
    page += header_spring(lang, book_href="/", back_label=ui["back_home"])
    page += f"""
<main class="book-wrap">
  <section class="book-hero">
    <div class="book-cover">
      {spring_cover_html(meta)}
    </div>
    <div class="book-intro">
      <p class="eyebrow">{esc(ui["series"])}</p>
      <p class="book-kicker">{esc(meta["kicker"])}</p>
      <h1>{esc(meta["title"])}</h1>
      <p class="lead">{esc(meta["description"])}</p>
      <div class="book-actions">
        <a class="button button-primary" href="{book_url}{first['slug']}/">{esc(ui["start"])}</a>
        <a class="button button-ghost" href="#contents">{esc(ui["contents"])}</a>
      </div>
      <div class="book-facts">
        <span>{len(chapters)} {esc(count_label)}</span>
        <span>·</span>
        <span>{reading_time(sum(ch['words'] for ch in chapters), lang)}</span>
      </div>
    </div>
  </section>

  <section class="contents-section" id="contents">
    <div class="section-heading">
      <p class="eyebrow">{esc(meta["kicker"])}</p>
      <h2>{esc(ui["contents"])}</h2>
    </div>
    <ol class="toc">
      {''.join(toc)}
    </ol>
  </section>

  <section class="end-note">
    <span class="end-star" aria-hidden="true">✦</span>
    <p>{esc(meta["end"])}. {esc(meta["end_note"])}</p>
  </section>
</main>
{footer(lang)}"""
    return page


def render_spring_chapter(lang: str, chapters: list[dict], index: int) -> str:
    ui = UI[lang]
    meta = SPRING[lang]
    ch = chapters[index]
    book_url = f"/{lang}/{meta['slug']}/"
    prev_ch = chapters[index - 1] if index > 0 else None
    next_ch = chapters[index + 1] if index + 1 < len(chapters) else None
    page = head(
        lang=lang,
        page_title=f"{ch['title']} — {meta['title']}",
        description=f"{ch['title']}. {meta['description']}",
        alternates=spring_alternates(index),
        og_type="article",
        extra_class="chapter-page",
    )
    page += header_spring(lang, book_href=book_url, back_label=ui["back_book"])
    page += """
<div class="progress" aria-hidden="true"><span id="progress-bar"></span></div>
"""
    page += f"""
<main class="reader-wrap">
  <article class="reader">
    <header class="chapter-header">
      <a class="chapter-book-link" href="{book_url}">{esc(meta["title"])}</a>
      <p class="eyebrow">{esc(meta["kicker"])}</p>
      <h1>{esc(ch["title"])}</h1>
      <p class="chapter-meta">{reading_time(ch["words"], lang)}</p>
    </header>
    <div class="reader-controls" aria-label="{esc(ui["controls"])}">
      <button type="button" data-action="font-down"><span aria-hidden="true">A−</span><span class="sr-only">{esc(ui["font_down"])}</span></button>
      <button type="button" data-action="font-up"><span aria-hidden="true">A+</span><span class="sr-only">{esc(ui["font_up"])}</span></button>
      <button type="button" data-action="theme"><span aria-hidden="true">◐</span><span class="sr-only">{esc(ui["theme"])}</span></button>
    </div>
    <div class="prose">
      {''.join(render_chapter_paragraphs(ch))}
    </div>
    <nav class="chapter-nav" aria-label="Chapter navigation">
"""
    if prev_ch:
        page += f'<a class="chapter-nav-link prev" href="{book_url}{prev_ch["slug"]}/"><span>{esc(ui["prev"])}</span><strong>{esc(prev_ch["title"])}</strong></a>'
    else:
        page += f'<a class="chapter-nav-link prev" href="{book_url}"><span>{esc(ui["back_book"])}</span><strong>{esc(ui["contents"])}</strong></a>'
    if next_ch:
        page += f'<a class="chapter-nav-link next" href="{book_url}{next_ch["slug"]}/"><span>{esc(ui["next"])}</span><strong>{esc(next_ch["title"])}</strong></a>'
    else:
        page += f'<a class="chapter-nav-link next" href="{book_url}"><span>{esc(meta["end"])}</span><strong>{esc(meta["end_note"])}</strong></a>'
    page += """
    </nav>
  </article>
</main>
"""
    if not next_ch:
        continuation = ""
        if lang in SUMMER:
            continuation = (
                f'<a class="button button-ghost" href="/{lang}/{SUMMER[lang]["slug"]}/">'
                f'{esc(SUMMER[lang]["title"])}</a>'
            )
        page += f"""
<section class="book-end-card">
  <span class="end-star" aria-hidden="true">✦</span>
  <p class="eyebrow">{esc(meta["end"])}</p>
  <h2>{esc(meta["end_note"])}</h2>
  <a class="button button-primary" href="{book_url}">{esc(ui["to_book"])}</a>
  {continuation}
</section>
"""
    page += f'<script src="/assets/site.js?v={asset_version(SITE / "assets" / "site.js")}"></script>\n'
    page += footer(lang)
    return page


def render_summer_book(lang: str, chapters: list[dict]) -> str:
    ui = UI[lang]
    meta = SUMMER[lang]
    book_url = f"/{lang}/{meta['slug']}/"
    first = chapters[0]
    count_label = ru_glava(len(chapters)) if lang == "ru" else ui["chapters"]
    toc = []
    for ch in chapters:
        toc.append(
            f'<li>'
            f'<a class="toc-item" href="{book_url}{ch["slug"]}/">'
            f'<span class="toc-number">✦</span>'
            f'<span class="toc-body"><span class="toc-title">{esc(ch["title"])}</span>'
            f'<span class="toc-meta">{esc(meta["kicker"])} · {reading_time(ch["words"], lang)}</span></span>'
            f'<span class="toc-arrow" aria-hidden="true">→</span>'
            f'</a></li>'
        )
    page = head(
        lang=lang,
        page_title=f"{meta['title']} — {ui['series']}",
        description=meta["description"],
        alternates=summer_alternates(),
        og_type="book",
        extra_class="book-page",
    )
    page += header_summer(lang, book_href="/", back_label=ui["back_home"])
    page += f"""
<main class="book-wrap">
  <section class="book-hero">
    <div class="book-cover">
      {summer_cover_html(meta)}
    </div>
    <div class="book-intro">
      <p class="eyebrow">{esc(ui["series"])}</p>
      <p class="book-kicker">{esc(meta["kicker"])}</p>
      <h1>{esc(meta["title"])}</h1>
      <p class="lead">{esc(meta["description"])}</p>
      <div class="book-actions">
        <a class="button button-primary" href="{book_url}{first['slug']}/">{esc(ui["start"])}</a>
        <a class="button button-ghost" href="#contents">{esc(ui["contents"])}</a>
      </div>
      <div class="book-facts">
        <span>{len(chapters)} {esc(count_label)}</span>
        <span>·</span>
        <span>{reading_time(sum(ch['words'] for ch in chapters), lang)}</span>
      </div>
    </div>
  </section>

  <section class="contents-section" id="contents">
    <div class="section-heading">
      <p class="eyebrow">{esc(meta["kicker"])}</p>
      <h2>{esc(ui["contents"])}</h2>
    </div>
    <ol class="toc">
      {''.join(toc)}
    </ol>
  </section>

  <section class="end-note">
    <span class="end-star" aria-hidden="true">✦</span>
    <p>{esc(meta["end"])}. {esc(meta["end_note"])}</p>
  </section>
</main>
{footer(lang)}"""
    return page


def render_summer_chapter(lang: str, chapters: list[dict], index: int) -> str:
    ui = UI[lang]
    meta = SUMMER[lang]
    ch = chapters[index]
    book_url = f"/{lang}/{meta['slug']}/"
    prev_ch = chapters[index - 1] if index > 0 else None
    next_ch = chapters[index + 1] if index + 1 < len(chapters) else None
    page = head(
        lang=lang,
        page_title=f"{ch['title']} — {meta['title']}",
        description=f"{ch['title']}. {meta['description']}",
        alternates=summer_alternates(index),
        og_type="article",
        extra_class="chapter-page",
    )
    page += header_summer(lang, book_href=book_url, back_label=ui["back_book"])
    page += """
<div class="progress" aria-hidden="true"><span id="progress-bar"></span></div>
"""
    page += f"""
<main class="reader-wrap">
  <article class="reader">
    <header class="chapter-header">
      <a class="chapter-book-link" href="{book_url}">{esc(meta["title"])}</a>
      <p class="eyebrow">{esc(meta["kicker"])}</p>
      <h1>{esc(ch["title"])}</h1>
      <p class="chapter-meta">{reading_time(ch["words"], lang)}</p>
    </header>
    <div class="reader-controls" aria-label="{esc(ui["controls"])}">
      <button type="button" data-action="font-down"><span aria-hidden="true">A−</span><span class="sr-only">{esc(ui["font_down"])}</span></button>
      <button type="button" data-action="font-up"><span aria-hidden="true">A+</span><span class="sr-only">{esc(ui["font_up"])}</span></button>
      <button type="button" data-action="theme"><span aria-hidden="true">◐</span><span class="sr-only">{esc(ui["theme"])}</span></button>
    </div>
    <div class="prose">
      {''.join(render_chapter_paragraphs(ch))}
    </div>
    <nav class="chapter-nav" aria-label="Chapter navigation">
"""
    if prev_ch:
        page += f'<a class="chapter-nav-link prev" href="{book_url}{prev_ch["slug"]}/"><span>{esc(ui["prev"])}</span><strong>{esc(prev_ch["title"])}</strong></a>'
    else:
        page += f'<a class="chapter-nav-link prev" href="{book_url}"><span>{esc(ui["back_book"])}</span><strong>{esc(ui["contents"])}</strong></a>'
    if next_ch:
        page += f'<a class="chapter-nav-link next" href="{book_url}{next_ch["slug"]}/"><span>{esc(ui["next"])}</span><strong>{esc(next_ch["title"])}</strong></a>'
    else:
        page += f'<a class="chapter-nav-link next" href="{book_url}"><span>{esc(meta["end"])}</span><strong>{esc(meta["end_note"])}</strong></a>'
    page += """
    </nav>
  </article>
</main>
"""
    if not next_ch:
        page += f"""
<section class="book-end-card">
  <span class="end-star" aria-hidden="true">✦</span>
  <p class="eyebrow">{esc(meta["end"])}</p>
  <h2>{esc(meta["end_note"])}</h2>
  <a class="button button-primary" href="{book_url}">{esc(ui["to_book"])}</a>
</section>
"""
    page += f'<script src="/assets/site.js?v={asset_version(SITE / "assets" / "site.js")}"></script>\n'
    page += footer(lang)
    return page


def render_spanish_redirect() -> str:
    return """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="0; url=/es/libro-1/">
  <link rel="canonical" href="/es/libro-1/">
  <title>Español — Cuentos de Molodói Tud</title>
</head>
<body>
  <p><a href="/es/libro-1/">Ir al libro en español</a></p>
</body>
</html>
"""


def write_page(path: Path, content: str) -> None:
    if SITE_BASE:
        content = content.replace('href="/', f'href="{SITE_BASE}/')
        content = content.replace('src="/', f'src="{SITE_BASE}/')
        content = content.replace('srcset="/', f'srcset="{SITE_BASE}/')
        content = content.replace('content="/assets/', f'content="{SITE_BASE}/assets/')
        content = content.replace('url=/', f'url={SITE_BASE}/')
        content = re.sub(r'(?<![\w/])/assets/', f'{SITE_BASE}/assets/', content)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def render_redirect(title: str, book_title: str, rel_target: str) -> str:
    """A small page that keeps an old chapter URL working after a rename."""
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex, follow">
  <meta http-equiv="refresh" content="0; url={rel_target}">
  <link rel="canonical" href="{rel_target}">
  <title>{esc(title)} — {esc(book_title)}</title>
</head>
<body>
  <p>Эта страница переехала: <a href="{rel_target}">{esc(title)}</a>.</p>
</body>
</html>
"""


def settle_book_dir(
    book_dir: Path, chapters: list[dict], retired: dict[str, str], book_title: str
) -> None:
    """Drop chapter folders that no longer exist and keep old slugs as redirects."""
    keep = {ch["slug"] for ch in chapters} | set(retired)
    if book_dir.is_dir():
        for child in sorted(book_dir.iterdir()):
            if child.is_dir() and child.name not in keep:
                shutil.rmtree(child)
    if not retired:
        return
    titles = {ch["slug"]: ch["title"] for ch in chapters}
    rel_dir = book_dir.relative_to(SITE).as_posix()
    for old_slug, new_slug in retired.items():
        rel_target = f"/{rel_dir}/{new_slug}/"
        write_page(
            book_dir / old_slug / "index.html",
            render_redirect(titles.get(new_slug, new_slug), book_title, rel_target),
        )


def main() -> None:
    SITE.mkdir(exist_ok=True)
    all_chapters = {lang: extract_book(lang) for lang in BOOKS}
    spring_chapters = {lang: extract_spring(lang) for lang in SPRING}
    summer_chapters = {lang: extract_summer(lang) for lang in SUMMER}

    write_page(SITE / "index.html", render_home())
    for lang, chapters in all_chapters.items():
        book_slug = BOOKS[lang]["slug"]
        book_dir = SITE / lang / book_slug
        write_page(book_dir / "index.html", render_book(lang, chapters))
        for index, ch in enumerate(chapters):
            write_page(book_dir / ch["slug"] / "index.html", render_chapter(lang, chapters, index))
        settle_book_dir(book_dir, chapters, {}, BOOKS[lang]["title"])
    for lang, chapters in spring_chapters.items():
        book_dir = SITE / lang / SPRING[lang]["slug"]
        write_page(book_dir / "index.html", render_spring_book(lang, chapters))
        for index, ch in enumerate(chapters):
            write_page(book_dir / ch["slug"] / "index.html", render_spring_chapter(lang, chapters, index))
        settle_book_dir(book_dir, chapters, {}, SPRING[lang]["title"])
    for lang, chapters in summer_chapters.items():
        book_dir = SITE / lang / SUMMER[lang]["slug"]
        write_page(book_dir / "index.html", render_summer_book(lang, chapters))
        for index, ch in enumerate(chapters):
            write_page(book_dir / ch["slug"] / "index.html", render_summer_chapter(lang, chapters, index))
        settle_book_dir(
            book_dir, chapters, SUMMER[lang].get("retired", {}), SUMMER[lang]["title"]
        )
    write_page(SITE / "es" / "index.html", render_spanish_redirect())

    print("Built site:")
    for lang, chapters in all_chapters.items():
        total = sum(ch["words"] for ch in chapters)
        print(f"  {lang}: {len(chapters)} sections, {total} words")
    for lang, chapters in spring_chapters.items():
        total = sum(ch["words"] for ch in chapters)
        print(f"  {lang} (spring): {len(chapters)} sections, {total} words")
    for lang, chapters in summer_chapters.items():
        total = sum(ch["words"] for ch in chapters)
        print(f"  {lang} (summer): {len(chapters)} sections, {total} words")
    print(f"  output: {SITE}")


if __name__ == "__main__":
    main()
