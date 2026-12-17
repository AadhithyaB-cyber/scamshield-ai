"""Undo common scammer disguises: C0ngratulati0ns, f.r.e.e, fr@nk, etc."""
import re
import unicodedata

LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})
INNER = {"!": "i", "|": "l", "+": "t"}
SPACED = re.compile(r"(?<![A-Za-z])(?:[A-Za-z][.\-_*]){2,}[A-Za-z](?![A-Za-z])")


def _word(w: str) -> str:
    if re.search(r"https?://|www\.|\.(com|in|xyz|top|net|org)\b", w, re.I):
        return w
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", w):
        return w
    w = re.sub(r"(?<=[A-Za-z])[!|+](?=[A-Za-z])", lambda m: INNER[m.group()], w)
    core = w.rstrip("!.,?;:")
    if re.fullmatch(r"(rs\.?)?[\d,.]+(k|am|pm|st|nd|rd|th)?", core, re.I):
        return w
    if sum(c.isalpha() for c in core) >= 2:
        return core.translate(LEET) + w[len(core):]
    return w


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = re.sub("[\u200b-\u200f\ufeff]", "", text)
    text = SPACED.sub(lambda m: re.sub(r"[.\-_*]", "", m.group()), text)
    return " ".join(_word(w) for w in text.split()).lower()
