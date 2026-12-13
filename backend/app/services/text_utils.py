"""Kullanıcı hikâyesi (User Story) Türkçe dilbilgisi normalizasyon yardımcıları."""

import re

_VOWELS = set("aeıioöuüAEIİOÖUÜ")


def normalize_story_goal(goal: str) -> str:
    """'Bir [rol] olarak, [goal] istiyorum' şablonu için hedef metnini temizler."""
    cleaned = goal.strip().rstrip(".;,")
    cleaned = re.sub(r"\s+istiyorum$", "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned


def normalize_story_benefit(benefit: str) -> str:
    """'böylece [benefit].' şablonunda mastar (-mak/-mek) ile biten ifadeleri çekimli fiile dönüştürür."""
    cleaned = benefit.strip().rstrip(".;,")
    cleaned = re.sub(r"^böylece\s+", "", cleaned, flags=re.IGNORECASE).strip()
    if not cleaned:
        return cleaned

    lower = cleaned.casefold()

    # Olumsuz mastar: -mamak -> -mam, -memek -> -mem (ör. zaman kaybetmemek -> zaman kaybetmem)
    if lower.endswith("mamak") and len(cleaned) > 5:
        return cleaned[:-2]
    if lower.endswith("memek") and len(cleaned) > 5:
        return cleaned[:-2]

    # Yeterlilik mastarı: -abilmek -> -abilirim, -ebilmek -> -ebilirim
    if lower.endswith("abilmek") and len(cleaned) > 7:
        return cleaned[:-3] + "irim"
    if lower.endswith("ebilmek") and len(cleaned) > 7:
        return cleaned[:-3] + "irim"

    # Yardımcı fiil ve birleşik etmek/gitmek yumuşaması (t -> d)
    if re.search(
        r"(?:^|\s)(?:etmek|gitmek|kaydetmek|kaybetmek|reddetmek|halletmek|keşfetmek|hissetmek|devretmek|nakletmek|bahsetmek|seyretmek|affetmek)$",
        lower,
    ):
        return cleaned[:-4] + "debilirim"

    # Standart mastar: -mak -> -(y)abilirim, -mek -> -(y)ebilirim
    if lower.endswith("mak") and len(cleaned) > 3:
        stem = cleaned[:-3]
        connector = "y" if stem[-1] in _VOWELS else ""
        return f"{stem}{connector}abilirim"

    if lower.endswith("mek") and len(cleaned) > 3:
        stem = cleaned[:-3]
        connector = "y" if stem[-1] in _VOWELS else ""
        return f"{stem}{connector}ebilirim"

    return cleaned


def format_user_story_sentence(role: str, goal: str, benefit: str) -> str:
    """Kullanıcı hikâyesini doğal Türkçe tam cümle olarak biçimlendirir."""
    clean_role = re.sub(r"^bir\s+", "", role.strip(), flags=re.IGNORECASE)
    clean_role = re.sub(r"\s+olarak$", "", clean_role, flags=re.IGNORECASE).strip()
    clean_goal = normalize_story_goal(goal)
    clean_benefit = normalize_story_benefit(benefit)
    return (
        f"Bir {clean_role} olarak, {clean_goal} istiyorum; "
        f"böylece {clean_benefit}."
    )
