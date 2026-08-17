from re import sub

SIGNALS = {
    "demand": {
        "improving": ("demand remains strong", "demand is strong", "increased demand", "demand growth"),
        "weakening": ("weaker demand", "demand declined", "softening demand", "demand weakness"),
        "stable": ("stable demand", "demand remained stable"),
    },
    "guidance": {
        "raised": ("raise our outlook", "raised guidance", "increase our outlook"),
        "lowered": ("lowered guidance", "reduce our outlook", "lower our outlook"),
        "maintained": ("reaffirm our outlook", "maintained guidance", "unchanged outlook"),
    },
    "capex": {
        "increasing": ("capital expenditures to increase", "increased capital expenditures", "capex increase"),
        "decreasing": ("capital expenditures to decrease", "reduced capital expenditures", "capex reduction"),
        "stable": ("capital expenditures remain", "stable capital expenditures"),
    },
    "margin_outlook": {
        "improving": ("margin expansion", "margins to improve", "improved gross margin"),
        "weakening": ("margin pressure", "margins to decline", "lower gross margin"),
        "stable": ("stable margins", "margins remain stable"),
    },
    "backlog": {
        "increasing": ("record backlog", "backlog increased", "growing backlog"),
        "decreasing": ("backlog declined", "lower backlog"),
        "stable": ("backlog remained", "stable backlog"),
    },
}

GROWTH_TERMS = ("growth driver", "driven by", "growth was attributable", "benefit from")
RISK_TERMS = ("risk factor", "adversely affect", "material risk", "uncertainty")


def _clean(value: str) -> str:
    return sub(r"\s+", " ", sub(r"<[^>]+>", " ", value)).lower()


def _excerpt(text: str, phrase: str, radius: int = 130) -> str:
    index = text.find(phrase)
    start = max(0, index - radius)
    end = min(len(text), index + len(phrase) + radius)
    return text[start:end].strip()


def analyze_management_commentary(documents: tuple[dict, ...]) -> dict:
    result = {
        "guidance": "unknown",
        "demand": "unknown",
        "capex": "unknown",
        "marginOutlook": "unknown",
        "backlog": "unknown",
        "growthDrivers": [],
        "risks": [],
        "confidence": 0.0,
        "sources": [],
    }
    matches = 0
    for document in documents:
        text = _clean(document.get("text", ""))
        source_url = document.get("url")
        for field, options in SIGNALS.items():
            output_field = "marginOutlook" if field == "margin_outlook" else field
            if result[output_field] != "unknown":
                continue
            found = next(
                ((value, phrase) for value, phrases in options.items() for phrase in phrases if phrase in text),
                None,
            )
            if found:
                value, phrase = found
                result[output_field] = value
                result["sources"].append({"field": output_field, "url": source_url, "excerpt": _excerpt(text, phrase)})
                matches += 1
        for phrase in GROWTH_TERMS:
            if phrase in text and len(result["growthDrivers"]) < 3:
                result["growthDrivers"].append(_excerpt(text, phrase))
                result["sources"].append({"field": "growthDrivers", "url": source_url, "excerpt": _excerpt(text, phrase)})
                break
        for phrase in RISK_TERMS:
            if phrase in text and len(result["risks"]) < 3:
                result["risks"].append(_excerpt(text, phrase))
                result["sources"].append({"field": "risks", "url": source_url, "excerpt": _excerpt(text, phrase)})
                break
    result["confidence"] = round(min(0.9, matches / len(SIGNALS) * 0.85), 2)
    return result
