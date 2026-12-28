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
