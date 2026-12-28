"""When the AI answers: free text only in private, explicit call anywhere."""

_EXPLICIT_WORDS = ("שאל", "יוסלס")

def _explicit(text: str) -> bool:
    if text == "/ai" or text.startswith(("/ai ", "/ai@")):
        return True
    for word in _EXPLICIT_WORDS:
        if text == word or text.startswith((word + " ", word + ":")):
            return True
    return False

def is_ai_trigger(text, chat_type) -> bool:
    if not text:
        return False
    t = text.strip()
    if _explicit(t):
        return True
    if t.startswith("/"):
        return False
    return chat_type == "private" and len(t) > 10

def clean_ai_text(text: str) -> str:
    t = (text or "").strip()
    if t.startswith("/ai"):
        rest = t[3:].lstrip()
        if rest.startswith("@"):
            rest = rest.split(maxsplit=1)[1] if " " in rest else ""
        return rest.strip()
    for word in _EXPLICIT_WORDS:
        if t == word:
            return ""
        if t.startswith((word + " ", word + ":")):
            return t[len(word):].lstrip(" :").strip()
    return t
