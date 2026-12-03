from html import escape

from aiogram.types import Message, CallbackQuery
from aiogram import Router, F
from keyboards.menu import start_menu
from aiogram.fsm.context import FSMContext
from aiogram.filters import CommandStart

router = Router()


def welcome_text(full_name: str) -> str:
    return f"""<tg-emoji emoji-id="5431420156532235514">⚜️</tg-emoji> Versa Union ITTIFOQ <tg-emoji emoji-id="5431420156532235514">⚜️</tg-emoji>
Xush kelibsiz, {escape(full_name)}!
Bu oddiy bot emas — bu tartib, hurmat va birlik ramzi.
🛡 Versa Union ITTIFOQ safiga xush kelibsiz.
<tg-emoji emoji-id="5462912132351797094">📌</tg-emoji> Barcha kerakli bo'limlar quyidagi menyuda mavjud.

<tg-emoji emoji-id="5431449001532594346">⚡️</tg-emoji> Kuch — birlikda.
<tg-emoji emoji-id="5156877291397055163">👑</tg-emoji> Hurmat — sadoqatda.
<tg-emoji emoji-id="5460729485806544570">🔥</tg-emoji> G'alaba — Versa Union ITTIFOQ bilan.
"""

@router.message(CommandStart())
async def start_handler(message: Message):
    if message.chat.type != "private":
        return
    await message.answer(
        welcome_text(message.from_user.full_name),
        parse_mode="HTML",
        reply_markup=start_menu,
    )

@router.callback_query(F.data == "reject")
async def reject_handler(call: CallbackQuery, state: FSMContext):
    if await state.get_state() is not None:
        await state.clear()
    await call.message.edit_text(
        welcome_text(call.from_user.full_name),
        parse_mode="HTML",
        reply_markup=start_menu,
    )
    await call.answer()
