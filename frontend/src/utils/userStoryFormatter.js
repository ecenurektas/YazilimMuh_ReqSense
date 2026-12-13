const VOWELS = new Set([
  "a",
  "e",
  "ı",
  "i",
  "o",
  "ö",
  "u",
  "ü",
  "A",
  "E",
  "I",
  "İ",
  "O",
  "Ö",
  "U",
  "Ü",
]);

export function normalizeStoryGoal(goal) {
  if (!goal) return "";
  return goal
    .trim()
    .replace(/[.;,]+$/, "")
    .replace(/\s+istiyorum$/i, "")
    .trim();
}

export function normalizeStoryBenefit(benefit) {
  if (!benefit) return "";
  const cleaned = benefit
    .trim()
    .replace(/[.;,]+$/, "")
    .replace(/^böylece\s+/i, "")
    .trim();
  if (!cleaned) return "";

  const lower = cleaned.toLocaleLowerCase("tr-TR");

  if (lower.endsWith("mamak") && cleaned.length > 5) {
    return cleaned.slice(0, -2);
  }
  if (lower.endsWith("memek") && cleaned.length > 5) {
    return cleaned.slice(0, -2);
  }
  if (lower.endsWith("abilmek") && cleaned.length > 7) {
    return `${cleaned.slice(0, -3)}irim`;
  }
  if (lower.endsWith("ebilmek") && cleaned.length > 7) {
    return `${cleaned.slice(0, -3)}irim`;
  }
  if (
    /(?:^|\s)(?:etmek|gitmek|kaydetmek|kaybetmek|reddetmek|halletmek|keşfetmek|hissetmek|devretmek|nakletmek|bahsetmek|seyretmek|affetmek)$/.test(
      lower
    )
  ) {
    return `${cleaned.slice(0, -4)}debilirim`;
  }
  if (lower.endsWith("mak") && cleaned.length > 3) {
    const stem = cleaned.slice(0, -3);
    const connector = VOWELS.has(stem[stem.length - 1]) ? "y" : "";
    return `${stem}${connector}abilirim`;
  }
  if (lower.endsWith("mek") && cleaned.length > 3) {
    const stem = cleaned.slice(0, -3);
    const connector = VOWELS.has(stem[stem.length - 1]) ? "y" : "";
    return `${stem}${connector}ebilirim`;
  }

  return cleaned;
}

export function normalizeStoryRole(role) {
  if (!role) return "";
  return role
    .trim()
    .replace(/^bir\s+/i, "")
    .replace(/\s+olarak$/i, "")
    .trim();
}
