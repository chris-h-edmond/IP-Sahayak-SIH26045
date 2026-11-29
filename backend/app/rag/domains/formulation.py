from dataclasses import dataclass


@dataclass
class FormulationFacts:
    formulation_name: str | None
    ingredients: list[str]
    botanical_names: list[str]
    proportions: list[str]
    dosage_form: str | None
    intended_use: str | None
    product_claims: str | None
    classical_reference: str | None
    manufacturing_details: str | None


def missing_information(facts: FormulationFacts) -> list[str]:
    fields = {
        "ingredients and proportions": bool(facts.ingredients) and bool(facts.proportions),
        "botanical names": bool(facts.botanical_names),
        "dosage form": bool(facts.dosage_form),
        "intended use": bool(facts.intended_use),
        "product claims": bool(facts.product_claims),
        "classical reference or basis": bool(facts.classical_reference),
        "manufacturing details": bool(facts.manufacturing_details),
    }
    return [label for label, present in fields.items() if not present]


def classification_query(facts: FormulationFacts) -> str:
    details = "; ".join(f"{key}: {value}" for key, value in facts.__dict__.items() if value)
    categories = "CLASSICAL_AYURVEDIC_MEDICINE, PATENT_OR_PROPRIETARY_AYURVEDIC_MEDICINE, NEW_OR_NON_CLASSICAL_DRUG, PHYTOPHARMACEUTICAL, AYURVEDA_AAHARA, COSMETIC, UNCERTAIN_INSUFFICIENT_INFORMATION"
    return (
        "Preliminary regulatory classification of this Ayurvedic product. Use only relevant retrieved evidence. "
        f"Select at most one preliminary category from: {categories}. Begin the answer with exactly `CATEGORY: <category>`; "
        "if evidence does not support a category, use CATEGORY: UNCERTAIN_INSUFFICIENT_INFORMATION. "
        "Explain key limits and missing evidence; do not issue a definitive or binding determination. " + details
    )
