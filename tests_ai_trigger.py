from bot.ai_trigger import is_ai_trigger, clean_ai_text

def test_free_text_private_only():
    assert is_ai_trigger("שאלה ארוכה מספיק כאן", "private")
    assert not is_ai_trigger("שאלה ארוכה מספיק כאן", "supergroup")
    assert not is_ai_trigger("שאלה ארוכה מספיק כאן", "channel")

def test_explicit_call_anywhere():
    assert is_ai_trigger("שאל איך חוסכים?", "supergroup")
    assert is_ai_trigger("/ai מה זה TON", "group")
    assert is_ai_trigger("יוסלס", "supergroup")

def test_no_false_positives():
    assert not is_ai_trigger("שאלתי אתמול את הבנק", "supergroup")
    assert not is_ai_trigger("/pension 5000", "private")
    assert not is_ai_trigger("קצר", "private")
    assert not is_ai_trigger(None, "private")

def test_clean():
    assert clean_ai_text("/ai@Tax_Free_world_bot מה זה TON") == "מה זה TON"
    assert clean_ai_text("שאל: איך חוסכים?") == "איך חוסכים?"
    assert clean_ai_text("שאל") == ""

def test_format_ai_response():
    from bot.text_format import format_ai_response as f
    assert f("**שלום** עולם") == "<b>שלום</b> עולם"
    assert f("מחיר < 5 וגם > 3") == "מחיר &lt; 5 וגם &gt; 3"
    assert f("## כותרת\nטקסט") == "כותרת\nטקסט"
    assert f("<b>כבר HTML</b>") == "<b>כבר HTML</b>"

def test_format_energy():
    from bot.energy import format_energy
    assert format_energy(0) == "0.0 ג׳אול"
    assert "ג׳אול" in format_energy(100)
    assert "וואט" in format_energy(100_000)
    assert "קוט" in format_energy(10_000_000)
