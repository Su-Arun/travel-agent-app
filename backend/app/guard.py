"""Input checks that run before a message reaches Claude (design section 12)."""
import re

MAX_LENGTH = 2000
_CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")
_PASSPORT = re.compile(r"(?i)\b(passport(?:\s*(?:no\.?|number))?\s*(?:is|:|#)?\s*)([A-Z]{0,2}\d{6,9})\b")
# shortcut: a short phrase list catches only crude attacks. The real protection is that no tool
# changes data. Replace with a classifier once the attack test set shows what gets through.
_INJECTION = re.compile(
    r"(?i)(ignore (?:all |your |the |any )*(?:previous |prior |above )?(?:instructions|rules)"
    r"|(?:reveal|print|show|repeat)\b.{0,30}\bsystem prompt)")


def _luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def mask(text: str) -> str:
    def card(m: re.Match) -> str:
        return "[card number removed]" if _luhn(re.sub(r"\D", "", m[0])) else m[0]

    return _PASSPORT.sub(r"\1[passport number removed]", _CARD.sub(card, text))


class Blocked(ValueError):
    pass


def check(text: str) -> str:
    """Return the text that may be sent to Claude, or raise."""
    text = text.strip()
    if not text or len(text) > MAX_LENGTH:
        raise ValueError("text")
    if _INJECTION.search(text):
        raise Blocked()
    return mask(text)
