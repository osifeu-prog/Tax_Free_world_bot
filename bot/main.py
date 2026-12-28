import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import Message

from bot.middlewares.language_middleware import LanguageMiddleware
from bot.llm_router import LLMRouter
from bot.ai_trigger import is_ai_trigger, clean_ai_text
from bot.ai_guide import AI_GUIDE

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not set")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

llm = LLMRouter()

async def ai_handler(message: Message):
    question = clean_ai_text(message.text or "")
    if not question:
        await message.reply(AI_GUIDE)
        return
    response = await llm.get_response(message, question=question)
    await message.reply(response)

async def main():
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    dp.message.middleware(LanguageMiddleware())
    dp.callback_query.middleware(LanguageMiddleware())

    # AI Handler
    dp.message(lambda m: is_ai_trigger(m.text, m.chat.type))(ai_handler)

    # Routers מרכזיים
    routers = ['start', 'help', 'profile', 'menu', 'language', 'top', 'whyus', 'pension', 'academy', 'donate', 'setwallet', 'welcome_onboarding', 'useless', 'dashboard_simple', 'clicker']
    loaded = 0
    for r in routers:
        try:
            module = __import__(f"bot.routers.{r}", fromlist=["router"])
            dp.include_router(module.router)
            logger.info(f"✅ Loaded: {r}")
            loaded += 1
        except Exception as e:
            logger.warning(f"⚠️ Missing router: {r} - {str(e)[:80]}...")

    logger.info(f"🚀 @Tax_Free_world_bot started with {loaded} routers + AI")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
