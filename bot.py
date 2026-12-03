from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import BOT_TOKEN, validate_config
from asyncio import run
from handlers import contact, form, my_form, start
from storage.repository import close_db, init_db

dp = Dispatcher()
dp["dispatcher"] = dp
dp.include_routers(start.router, form.router, my_form.router, contact.router)

async def main():
    validate_config()
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    try:
        await init_db()
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await close_db()
        await bot.session.close()

if __name__ == "__main__":
    run(main())
