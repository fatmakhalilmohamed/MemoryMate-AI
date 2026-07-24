"""Localization helpers for known-person names and relationships."""

from __future__ import annotations

import re


KNOWN_ARABIC_NAMES = {
    "hossam": "حسام",
    "hossam hassan": "حسام حسن",
    "ibrahim": "إبراهيم",
    "ibrahim hassan": "إبراهيم حسن",
    "ahmed": "أحمد",
    "ahmed hassan": "أحمد حسن",
    "mohamed": "محمد",
    "mohammed": "محمد",
    "mahmoud": "محمود",
    "mostafa": "مصطفى",
    "mustafa": "مصطفى",
    "youssef": "يوسف",
    "yousef": "يوسف",
    "fatma": "فاطمة",
    "fatima": "فاطمة",
    "sara": "سارة",
    "sarah": "سارة",
    "mariam": "مريم",
    "maryam": "مريم",
    "omar": "عمر",
    "ali": "علي",
    "khaled": "خالد",
    "khalid": "خالد",
    "nour": "نور",
    "noor": "نور",
}


RELATIONSHIP_TRANSLATIONS = {
    "brother": "أخوك",
    "my brother": "أخوك",
    "older brother": "أخوك الأكبر",
    "younger brother": "أخوك الأصغر",

    "sister": "أختك",
    "my sister": "أختك",
    "older sister": "أختك الكبرى",
    "younger sister": "أختك الصغرى",

    "father": "والدك",
    "my father": "والدك",
    "dad": "والدك",

    "mother": "والدتك",
    "my mother": "والدتك",
    "mom": "والدتك",
    "mum": "والدتك",

    "wife": "زوجتك",
    "my wife": "زوجتك",

    "husband": "زوجك",
    "my husband": "زوجك",

    "son": "ابنك",
    "my son": "ابنك",

    "daughter": "بنتك",
    "my daughter": "بنتك",

    "friend": "صديقك",
    "my friend": "صديقك",

    "male friend": "صديقك",
    "female friend": "صديقتك",

    "uncle": "عمك",
    "my uncle": "عمك",

    "aunt": "عمتك",
    "my aunt": "عمتك",

    "grandfather": "جدك",
    "grandmother": "جدتك",

    "cousin": "قريبك",
    "caregiver": "مقدم الرعاية",
    "doctor": "طبيبك",
    "nurse": "الممرّض المسؤول عنك",
}


LATIN_TO_ARABIC_PATTERNS = (
    ("sh", "ش"),
    ("kh", "خ"),
    ("gh", "غ"),
    ("th", "ث"),
    ("dh", "ذ"),
    ("ch", "تش"),
    ("ph", "ف"),
    ("oo", "و"),
    ("ou", "و"),
    ("ee", "ي"),
    ("ea", "ي"),
    ("ai", "ي"),
    ("ay", "ي"),
)


LATIN_TO_ARABIC_LETTERS = {
    "a": "ا",
    "b": "ب",
    "c": "ك",
    "d": "د",
    "e": "ي",
    "f": "ف",
    "g": "ج",
    "h": "ه",
    "i": "ي",
    "j": "ج",
    "k": "ك",
    "l": "ل",
    "m": "م",
    "n": "ن",
    "o": "و",
    "p": "ب",
    "q": "ق",
    "r": "ر",
    "s": "س",
    "t": "ت",
    "u": "و",
    "v": "ف",
    "w": "و",
    "x": "كس",
    "y": "ي",
    "z": "ز",
}


def _contains_arabic(text: str) -> bool:
    """Return True when the text already contains Arabic letters."""

    return bool(
        re.search(
            r"[\u0600-\u06FF]",
            text,
        )
    )


def _normalize_english(value: object) -> str:
    """Normalize an English value for dictionary lookup."""

    return " ".join(
        str(value or "")
        .strip()
        .casefold()
        .split()
    )


def transliterate_name_to_arabic(
    name: object,
) -> str:
    """Convert a Latin-written name to approximate Arabic spelling."""

    original_name = str(name or "").strip()

    if not original_name:
        return ""

    if _contains_arabic(original_name):
        return original_name

    normalized_name = _normalize_english(
        original_name
    )

    if normalized_name in KNOWN_ARABIC_NAMES:
        return KNOWN_ARABIC_NAMES[
            normalized_name
        ]

    words = normalized_name.split()
    arabic_words: list[str] = []

    for word in words:
        if word in KNOWN_ARABIC_NAMES:
            arabic_words.append(
                KNOWN_ARABIC_NAMES[word]
            )
            continue

        converted_word = word

        for latin, arabic in LATIN_TO_ARABIC_PATTERNS:
            converted_word = converted_word.replace(
                latin,
                arabic,
            )

        result: list[str] = []

        for character in converted_word:
            if _contains_arabic(character):
                result.append(character)
            elif character in LATIN_TO_ARABIC_LETTERS:
                result.append(
                    LATIN_TO_ARABIC_LETTERS[
                        character
                    ]
                )
            else:
                result.append(character)

        arabic_words.append(
            "".join(result)
        )

    return " ".join(arabic_words)


def localize_person_name(
    name: object,
    language: str,
) -> str:
    """Return the person's name in the selected interface language."""

    text = str(name or "").strip()

    if language != "ar":
        return text

    return transliterate_name_to_arabic(
        text
    )


def localize_relationship(
    relationship: object,
    language: str,
) -> str:
    """Return a natural relationship description."""

    text = str(relationship or "").strip()

    if language != "ar":
        return text

    if _contains_arabic(text):
        return text

    normalized = _normalize_english(text)

    return RELATIONSHIP_TRANSLATIONS.get(
        normalized,
        text,
    )
FEMALE_RELATIONSHIPS = {
    "wife",
    "my wife",
    "sister",
    "my sister",
    "older sister",
    "younger sister",
    "daughter",
    "my daughter",
    "mother",
    "my mother",
    "mom",
    "mum",
    "aunt",
    "my aunt",
    "grandmother",
    "female friend",
}


def is_female_relationship(
    relationship: object,
) -> bool:
    """Return True when the relationship refers to a female person."""

    normalized = _normalize_english(
        relationship
    )

    return normalized in FEMALE_RELATIONSHIPS