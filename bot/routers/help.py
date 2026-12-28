from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from bot.ai_guide import AI_GUIDE

router = Router()

@router.message(Command("help"))
async def cmd_help(msg: Message):
    help_text = (
        "📋 <b>עזרה  Tax Free World Bot</b>\n\n"
        "<b>פקודות בסיסיות:</b>\n"
        "/start  התחלה / Onboarding\n"
        "/home  מסך הבית\n"
        "/profile  הפרופיל שלי\n"
        "/setwallet  חיבור ארנק TON\n"
        "/language  שינוי שפה\n\n"
        "<b>פיננסים:</b>\n"
        "/adde  הוספת הוצאה\n"
        "/budget  תקציב חודשי\n"
        "/pension  מחשבון פנסיה\n\n"
        "<b>קהילה:</b>\n"
        "/academy  אקדמיה פיננסית\n"
        "/familygroup  קבוצה משפחתית\n"
        "/top  טבלת מובילים\n\n"
        "<b>אחר:</b>\n"
        "/donate  תרומה לפרויקט\n"
        "/ai_guide  איך מדברים עם ה־AI (פרטי וקבוצה)\n"
        "/useless  AI יוסלס\n"
        "/app  Mini App"
    )
    await msg.answer(help_text, parse_mode="HTML")


def _guide_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="💬 לדבר עם ה־AI בפרטי",
            url="https://t.me/Tax_Free_world_bot?start=ai",
        )
    ]])

@router.message(Command("ai_guide"))
@router.message(F.text == "🤖 AI")
@router.message(F.text == "🤖 יוסלס AI")
async def cmd_ai_guide(msg: Message):
    await msg.answer(AI_GUIDE, parse_mode="HTML", reply_markup=_guide_keyboard())
