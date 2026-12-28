JOULES_PER_CLICK = 1.2
ILS_PER_KWH = 0.65

def format_energy(clicks: int) -> str:
    joules = clicks * JOULES_PER_CLICK
    if joules < 1000:
        return f"{joules:,.1f} ג׳אול"
    wh = joules / 3600
    if wh < 1000:
        return f"{wh:,.2f} וואט־שעה"
    kwh = wh / 1000
    return f"{kwh:,.3f} קוט״ש ({kwh * ILS_PER_KWH:,.2f} ₪)"
