import html
import time

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message,
)
from sqlalchemy import text

from bot.ai_guide import AI_GUIDE
from bot.database.session import async_session
from bot.energy import format_energy

router = Router()
_ready = False
_last_tap = {}

async def _ensure_table(s):
    global _ready
    if not _ready:
        await s.execute(text(
            "CREATE TABLE IF NOT EXISTS button_clicks ("
            "user_id INTEGER PRIMARY KEY, name TEXT, clicks INTEGER DEFAULT 0)"
        ))
        _ready = True

async def _tap(user) -> tuple:
    name = user.first_name or user.username or "אנונימי"
    async with async_session() as s:
        await _ensure_table(s)
        await s.execute(text(
            "INSERT INTO button_clicks (user_id, name, clicks) VALUES (:uid, :name, 1) "
            "ON CONFLICT(user_id) DO UPDATE SET clicks = clicks + 1, name = :name"
        ), {"uid": user.id, "name": name})
        await s.commit()
        mine = (await s.execute(text(
            "SELECT clicks FROM button_clicks WHERE user_id = :uid"
        ), {"uid": user.id})).scalar()
        total = (await s.execute(text(
            "SELECT COALESCE(SUM(clicks), 0) FROM button_clicks"
        ))).scalar()
        top = (await s.execute(text(
            "SELECT name, clicks FROM button_clicks ORDER BY clicks DESC LIMIT 5"
        ))).all()
    return mine, total, top

def _render(name, mine, total, top) -> str:
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    board = "\n".join(
        f"{medals[i]} {html.escape(n or '?')} — {c:,} לחיצות · {format_energy(c)}"
        for i, (n, c) in enumerate(top)
    )
    return (
        "🔘 <b>הכפתור הרגיל</b>\n"
        "הוא לא עושה כלום. זה כל הקטע.\n\n"
        f"👤 {html.escape(name)}: <b>{mine:,}</b> לחיצות · שרפת ≈ {format_energy(mine)}\n"
        f"👥 כולם יחד: <b>{total:,}</b> לחיצות · ≈ {format_energy(total)}\n\n"
        f"🏆 <b>טבלת המובילים</b>\n{board}"
    )

def _keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔘 לחץ שוב", callback_data="clicker:tap")],
        [InlineKeyboardButton(text="🗺 מפת האוצר", callback_data="clicker:map"),
         InlineKeyboardButton(text="🤖 איך מדברים עם ה־AI", callback_data="clicker:ai")],
    ])

MAP_TEXT = (
    "🗺 <b>מפת האוצר</b>\n\n"
    "🤖 AI בקבוצה: <code>שאל מה זה TON?</code>\n"
    "📈 /pension — מחשבון פנסיה\n"
    "🎓 /academy — אקדמיה פיננסית\n"
    "🏠 /home — דשבורד\n"
    "🏆 /top — מובילי הכפתור\n"
    "📋 /help — כל הפקודות"
)

@router.message(F.text == "כפתור רגיל")
@router.message(Command("click"))
async def cmd_click(msg: Message):
    mine, total, top = await _tap(msg.from_user)
    await msg.answer(
        _render(msg.from_user.first_name or "?", mine, total, top),
        reply_markup=_keyboard(),
    )

@router.callback_query(F.data == "clicker:tap")
async def cb_tap(callback: CallbackQuery):
    now = time.monotonic()
    if now - _last_tap.get(callback.from_user.id, 0) < 0.7:
        await callback.answer("לאט לאט, החשמל לא חינם ⚡")
        return
    _last_tap[callback.from_user.id] = now
    mine, total, top = await _tap(callback.from_user)
    await callback.answer(f"לחיצה #{mine:,} · ≈ {format_energy(mine)}")
    try:
        await callback.message.edit_text(
            _render(callback.from_user.first_name or "?", mine, total, top),
            reply_markup=_keyboard(),
        )
    except Exception:
        pass

@router.callback_query(F.data == "clicker:map")
async def cb_map(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(MAP_TEXT)

@router.callback_query(F.data == "clicker:ai")
async def cb_ai(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(AI_GUIDE)

async def leaderboard_text() -> str:
    async with async_session() as s:
        await _ensure_table(s)
        await s.commit()
        total = (await s.execute(text(
            "SELECT COALESCE(SUM(clicks), 0) FROM button_clicks"
        ))).scalar()
        top = (await s.execute(text(
            "SELECT name, clicks FROM button_clicks ORDER BY clicks DESC LIMIT 10"
        ))).all()
    if not top:
        return "🏆 עוד אף אחד לא לחץ. שלח /click או לחץ על הכפתור הרגיל 🔘"
    lines = "\n".join(
        f"{i + 1}. {html.escape(n or '?')} — {c:,} · {format_energy(c)}"
        for i, (n, c) in enumerate(top)
    )
    return f"🏆 <b>מובילי הכפתור הרגיל</b>\n{lines}\n\n👥 סה״כ {total:,} לחיצות · ≈ {format_energy(total)}"
