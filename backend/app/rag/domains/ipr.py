IPR_CATEGORIES = ("PATENTS", "TRADEMARKS", "GEOGRAPHICAL_INDICATIONS", "COPYRIGHT", "INDUSTRIAL_DESIGNS", "TRADE_SECRETS", "PLANT_VARIETIES")


def scope_prompt(question: str, jurisdiction: str) -> str:
    return f"IPR question. Keep Indian law distinct from international instruments. Jurisdiction={jurisdiction}. {question}"
