import re


def detect_query_language(query: str, requested: str = "AUTO") -> str:
    if requested != "AUTO":
        return requested
    return "HINDI" if re.search(r"[\u0900-\u097f]", query) else "ENGLISH"


def detect_topic(query: str) -> str:
    q = query.casefold()
    # Resolve specific cross-cutting subjects before matching broad IP keywords
    # such as "patent" that may occur inside the same question.
    if any(word in q for word in ("traditional knowledge", "tkdl", "पारंपरिक ज्ञान")):
        return "TRADITIONAL_KNOWLEDGE"
    if any(word in q for word in ("benefit sharing", "benefit-sharing", "benefitsharing", "biodiversity", "biological resource", "nagoya", "जैव विविधता")):
        return "ABS"
    topics = {
        "PATENTS": ("patent", "पेटेंट", "invention"),
        "TRADEMARKS": ("trademark", "trade mark", "ट्रेडमार्क"),
        "GI": ("geographical indication", "gi tag", "भौगोलिक संकेत"),
        "COPYRIGHT": ("copyright", "कॉपीराइट"),
        "DESIGNS": ("design right", "industrial design", "डिज़ाइन"),
        "FORMULATION": ("formulation", "ayurveda aahara", "आयुर्वेद आहार", "ingredients"),
    }
    for topic, words in topics.items():
        if any(word in q for word in words):
            return topic
    return "GENERAL"


def is_in_scope(query: str) -> bool:
    terms = (
        "ip", "intellectual property", "patent", "trademark", "trade mark", "copyright", "design", "geographical indication",
        "ayur", "formulation", "medicine", "food", "fssai", "biodiversity", "benefit sharing", "benefit-sharing", "benefitsharing", "biological resource", "nagoya", "traditional knowledge",
        "plant variety", "legal", "law", "regulation", "treaty", "prior art", "pct", "trips", "madrid", "hague", "wipo", "tkdl", "abs",
        "पेटेंट", "आयुर्वेद", "जैव विविधता", "पारंपरिक ज्ञान",
    )
    folded = query.casefold()
    return any(term in folded for term in terms)


def detect_jurisdiction(query: str, requested: str = "AUTO") -> str:
    if requested != "AUTO":
        return requested
    folded = query.casefold()
    if any(term in folded for term in ("in india", "indian law", "india", "bharat", "भारत", "भारतीय", "भारत में")):
        return "INDIA"
    if any(term in folded for term in ("patents act", "trade marks act", "trademarks act", "biological diversity act", "biodiversity act", "designs act", "copyright act")):
        return "INDIA"
    if any(term in folded for term in ("international", "treaty", "pct", "trips", "nagoya protocol", "madrid protocol", "hague agreement", "wipo")):
        return "INTERNATIONAL"
    return "AUTO"
