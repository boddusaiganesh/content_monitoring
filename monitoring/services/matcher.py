import re


def compute_score(keyword_name: str, title: str, body: str) -> int:
    """
    Deterministic scoring:
      - Exact keyword match in title (whole word, case-insensitive) → 100
      - Partial keyword match in title (substring, case-insensitive) → 70
      - Keyword appears only in body (case-insensitive) → 40
      - No match → 0
    """
    kw = keyword_name.lower()
    title_lower = title.lower()
    body_lower = body.lower()

    if kw in title_lower:
        pattern = r'\b' + re.escape(kw) + r'\b'
        if re.search(pattern, title_lower):
            return 100
        else:
            return 70

    if kw in body_lower:
        return 40

    return 0