"""Offline medicine display localization for English and Arabic.

The database keeps the original prescription text. These helpers only change
what is displayed, so switching back to English always shows the source text.
"""

from __future__ import annotations

import re
from typing import Any, Mapping


_KNOWN_MEDICINE_NAMES: dict[str, str] = {
    "donepezil": "دونيبيزيل",
    "memantine": "ميمانتين",
    "aspirin": "أسبرين",
    "vitamin d": "فيتامين د",
    "vitamin d3": "فيتامين د3",
    "vitamin b12": "فيتامين ب12",
    "omega 3": "أوميغا-3",
    "omega-3": "أوميغا-3",
    "paracetamol": "باراسيتامول",
    "acetaminophen": "أسيتامينوفين",
    "metformin": "ميتفورمين",
    "atorvastatin": "أتورفاستاتين",
    "amlodipine": "أملوديبين",
    "omeprazole": "أوميبرازول",
    "calcium": "كالسيوم",
    "iron": "حديد",
}

_EXACT_INSTRUCTION_TRANSLATIONS: dict[str, str] = {
    "take one capsule with dinner": "تناول كبسولة واحدة مع العشاء.",
    "take one capsule after dinner": "تناول كبسولة واحدة بعد العشاء.",
    "take one tablet with dinner": "تناول قرصًا واحدًا مع العشاء.",
    "take one tablet after dinner": "تناول قرصًا واحدًا بعد العشاء.",
    "take one tablet after breakfast": "تناول قرصًا واحدًا بعد الإفطار.",
    "take one tablet with breakfast": "تناول قرصًا واحدًا مع الإفطار.",
    "take once daily": "يؤخذ مرة واحدة يوميًا.",
    "take twice daily": "يؤخذ مرتين يوميًا.",
    "take as directed": "يؤخذ حسب إرشادات الطبيب.",
}

# Ordered longest-first so phrases are translated before individual words.
_INSTRUCTION_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("twice daily", "مرتين يوميًا"),
    ("once daily", "مرة واحدة يوميًا"),
    ("as directed", "حسب إرشادات الطبيب"),
    ("by mouth", "عن طريق الفم"),
    ("before bedtime", "قبل النوم"),
    ("at bedtime", "وقت النوم"),
    ("after breakfast", "بعد الإفطار"),
    ("with breakfast", "مع الإفطار"),
    ("after lunch", "بعد الغداء"),
    ("with lunch", "مع الغداء"),
    ("after dinner", "بعد العشاء"),
    ("with dinner", "مع العشاء"),
    ("one capsule", "كبسولة واحدة"),
    ("two capsules", "كبسولتين"),
    ("one tablet", "قرص واحد"),
    ("two tablets", "قرصين"),
    ("take", "تناول"),
    ("daily", "يوميًا"),
    ("morning", "صباحًا"),
    ("evening", "مساءً"),
    ("capsule", "كبسولة"),
    ("tablet", "قرص"),
    ("with", "مع"),
    ("after", "بعد"),
    ("before", "قبل"),
    ("food", "الطعام"),
    ("water", "الماء"),
)

_DOSAGE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    (r"\bmilligrams?\b", "مجم"),
    (r"\bmg\b", "مجم"),
    (r"\bmicrograms?\b", "ميكروجرام"),
    (r"\bmcg\b", "ميكروجرام"),
    (r"\bmillilit(?:er|re)s?\b", "مل"),
    (r"\bml\b", "مل"),
    (r"\binternational units?\b", "وحدة دولية"),
    (r"\biu\b", "وحدة دولية"),
    (r"\bcapsules?\b", "كبسولة"),
    (r"\btablets?\b", "قرص"),
    (r"\bdrops?\b", "نقط"),
    (r"\bsyrup\b", "شراب"),
)

_DIGRAPHS: tuple[tuple[str, str], ...] = (
    ("tion", "شن"),
    ("ph", "ف"),
    ("sh", "ش"),
    ("ch", "تش"),
    ("th", "ث"),
    ("kh", "خ"),
    ("gh", "غ"),
    ("qu", "ك"),
)

_CHAR_MAP: dict[str, str] = {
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
    "q": "ك",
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


def _normalize(value: object) -> str:
    text = str(value or "").strip().casefold()
    text = re.sub(r"[_/]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def _contains_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06ff]", text))


def _transliterate_word(word: str) -> str:
    """Return a readable Arabic approximation for an unknown Latin name."""

    if not word or not re.search(r"[A-Za-z]", word):
        return word

    lower = word.casefold()
    output: list[str] = []
    index = 0

    while index < len(lower):
        matched = False
        for source, target in _DIGRAPHS:
            if lower.startswith(source, index):
                output.append(target)
                index += len(source)
                matched = True
                break

        if matched:
            continue

        character = lower[index]
        output.append(_CHAR_MAP.get(character, character))
        index += 1

    result = "".join(output)
    result = re.sub(r"اا+", "ا", result)
    result = re.sub(r"يي+", "ي", result)
    result = re.sub(r"وو+", "و", result)
    return result


def _transliterate_name(name: str) -> str:
    pieces = re.findall(r"[A-Za-z]+|\d+|[-+./()]|\s+|[^A-Za-z\d\s]", name)
    return "".join(
        _transliterate_word(piece) if re.search(r"[A-Za-z]", piece) else piece
        for piece in pieces
    ).strip()


def localize_medicine_name(value: object, language: str = "en") -> str:
    """Translate or transliterate a medicine name for display only."""

    text = str(value or "").strip()
    if language != "ar" or not text or _contains_arabic(text):
        return text

    normalized = _normalize(text)
    known = _KNOWN_MEDICINE_NAMES.get(normalized)
    if known:
        return known

    # Also understand names whose separators differ, e.g. Omega 3 / Omega-3.
    separator_free = re.sub(r"[^a-z0-9]+", " ", normalized).strip()
    known = _KNOWN_MEDICINE_NAMES.get(separator_free)
    if known:
        return known

    return _transliterate_name(text)


def localize_medicine_dosage(value: object, language: str = "en") -> str:
    """Translate common dosage units while preserving numbers and strengths."""

    text = str(value or "").strip()
    if language != "ar" or not text or _contains_arabic(text):
        return text

    translated = text
    for pattern, replacement in _DOSAGE_REPLACEMENTS:
        translated = re.sub(pattern, replacement, translated, flags=re.IGNORECASE)

    translated = re.sub(r"\s+", " ", translated).strip()
    return translated


def localize_medicine_instructions(value: object, language: str = "en") -> str:
    """Translate common prescription instructions without changing stored text."""

    text = str(value or "").strip()
    if language != "ar" or not text or _contains_arabic(text):
        return text

    normalized = _normalize(text).rstrip(".")
    exact = _EXACT_INSTRUCTION_TRANSLATIONS.get(normalized)
    if exact:
        return exact

    translated = text
    for source, target in _INSTRUCTION_REPLACEMENTS:
        translated = re.sub(
            rf"\b{re.escape(source)}\b",
            target,
            translated,
            flags=re.IGNORECASE,
        )

    translated = re.sub(r"\s+", " ", translated).strip()
    return translated


def localize_medicine_record(
    medicine: Mapping[str, Any],
    language: str = "en",
) -> dict[str, Any]:
    """Return a display copy of a medicine row in the selected language."""

    localized = dict(medicine)
    localized["name"] = localize_medicine_name(medicine.get("name"), language)
    localized["dosage"] = localize_medicine_dosage(medicine.get("dosage"), language)
    localized["instructions"] = localize_medicine_instructions(
        medicine.get("instructions"), language
    )
    return localized
