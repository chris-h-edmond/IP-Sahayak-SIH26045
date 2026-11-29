def scope_prompt(question: str, jurisdiction: str) -> str:
    return ("Traditional knowledge question. Do not claim access to restricted TKDL material. "
            "Discuss only publicly available retrieved evidence and the relevant patent provision. "
            f"Jurisdiction={jurisdiction}. {question}")
