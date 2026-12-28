from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.routers.clicker import leaderboard_text

router = Router()

@router.message(Command("top"))
async def cmd_top(message: Message):
    await message.reply(await leaderboard_text())
