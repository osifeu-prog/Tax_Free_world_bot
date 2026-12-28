import html
import re

def format_ai_response(text: str) -> str:
    """Gemini speaks Markdown, the bot speaks HTML."""
    out = html.escape(text or "")
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out, flags=re.S)
    out = re.sub(r"^#{1,6}\s*", "", out, flags=re.M)
    return out.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")
