"""Vietnamese diacritic-insensitive text normalization and food search ranking."""

import re
import unicodedata
from collections.abc import Sequence
from typing import Any


def _contains_at_word_start(needle: str, haystack: str) -> bool:
    return bool(re.search(rf"(?:^|[\s/()\-]){re.escape(needle)}", haystack))


def normalize_vi(text: str) -> str:
    """Lowercase, map đ/Đ -> d, strip combining diacritics, and collapse whitespace."""
    if not text:
        return ""
    replaced = text.replace("đ", "d").replace("Đ", "D")
    decomposed = unicodedata.normalize("NFD", replaced)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.lower().split())


def score_food_match(query: str, food: dict[str, Any]) -> int:
    """Return a deterministic relevance score (higher is better; 0 means no match).

    Matches diacritic-insensitively while adding a small diacritic-exact bonus so
    Vietnamese homographs (e.g., 'bơ' vs 'bò', 'dứa' vs 'dừa', 'cá' vs 'cà') never
    collide when the user supplies diacritics.
    """
    raw_q = " ".join(query.lower().split())
    q = normalize_vi(query)
    if not q:
        return 1
    raw_name_vi = " ".join(str(food.get("name_vi") or "").lower().split())
    raw_aliases = [" ".join(str(a).lower().split()) for a in food.get("aliases", [])]

    name_vi = normalize_vi(raw_name_vi)
    name_en = normalize_vi(str(food.get("name_en") or ""))
    aliases = [normalize_vi(a) for a in raw_aliases]

    # Exact diacritic matches MUST beat unaccented homographs (e.g., 'cơm cháy' vs 'cơm chay',
    # 'bơ' vs 'bò', 'dứa' vs 'dừa').
    if raw_name_vi == raw_q:
        return 120
    if any(a == raw_q for a in raw_aliases):
        return 112

    bonus = 0
    if raw_name_vi.startswith(raw_q):
        bonus = 4
    elif raw_q in raw_name_vi or any(raw_q in a for a in raw_aliases):
        bonus = 2

    if name_vi == q:
        return 100 + bonus
    if any(a == q for a in aliases):
        return 90 + bonus
    if name_vi.startswith(q):
        return 85 + bonus
    if _contains_at_word_start(q, name_vi):
        return 70 + bonus
    if any(a.startswith(q) for a in aliases):
        return 65 + bonus
    if any(_contains_at_word_start(q, a) for a in aliases):
        return 55 + bonus
    if name_en == q:
        return 75
    if name_en and _contains_at_word_start(q, name_en):
        return 50

    tokens = q.split()
    haystack = " ".join([name_vi, name_en, *aliases])
    if tokens and all(_contains_at_word_start(tok, haystack) for tok in tokens):
        return 40 + bonus

    # Prefix variety fallback ONLY for produce/drinks (e.g. 'Chuối tiêu' -> 'chuối')
    # so distinct protein dishes like 'cháo vịt' never collapse into 'cháo gà'.
    if food.get("category") in {"fruits", "drinks"} and len(raw_q.split()) >= 2:
        for alias in raw_aliases:
            if len(alias) >= 4 and raw_q.startswith(alias + " "):
                return 52
    return 0


def search_foods(
    query: str,
    foods: Sequence[dict[str, Any]],
    *,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Filter and rank food records using diacritic-insensitive matching."""
    scored: list[tuple[int, str, dict[str, Any]]] = []
    for food in foods:
        score = score_food_match(query, food)
        if score > 0:
            scored.append((score, str(food.get("name_vi") or ""), food))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [item[2] for item in scored[:limit]]
