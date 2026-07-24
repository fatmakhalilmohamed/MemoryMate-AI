"""Quick tests for dynamic medicine localization."""

from services.medicine_localization_service import (
    localize_medicine_dosage,
    localize_medicine_instructions,
    localize_medicine_name,
    localize_medicine_record,
)


def main() -> None:
    assert localize_medicine_name("Omega-3", "ar") == "أوميغا-3"
    assert localize_medicine_name("Omega-3", "en") == "Omega-3"
    assert localize_medicine_name("Vitamin D3", "ar") == "فيتامين د3"

    dosage = localize_medicine_dosage("1000 mg capsule", "ar")
    assert "1000" in dosage
    assert "مجم" in dosage
    assert "كبسولة" in dosage

    instructions = localize_medicine_instructions(
        "Take one capsule with dinner.", "ar"
    )
    assert instructions == "تناول كبسولة واحدة مع العشاء."

    localized = localize_medicine_record(
        {
            "name": "Omega-3",
            "dosage": "1000 mg capsule",
            "instructions": "Take one capsule with dinner.",
        },
        "ar",
    )
    assert localized["name"] == "أوميغا-3"
    assert "مجم" in localized["dosage"]
    assert localized["instructions"] == "تناول كبسولة واحدة مع العشاء."

    print("MEDICINE AUTO LOCALIZATION TEST PASSED")


if __name__ == "__main__":
    main()
