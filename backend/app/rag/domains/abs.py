def scope_prompt(question: str, jurisdiction: str) -> str:
    return f"ABS question. Distinguish binding Indian legislation and regulations from guidance and Nagoya Protocol text. Jurisdiction={jurisdiction}. {question}"
