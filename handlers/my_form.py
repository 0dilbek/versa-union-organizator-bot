from aiogram import Router, F
from aiogram.types import CallbackQuery
from keyboards.menu import back_menu
from storage.models import Form, User

router = Router()

@router.callback_query(F.data == "my_application")
async def my_form_call(call: CallbackQuery):
    user = await User.get_or_none(tg_id=call.from_user.id)
    form = None
    if user:
        form = await Form.filter(user=user, status="pending").order_by("-created_at").first()

    if form:
        await call.answer(
            "⏳ Arizangiz ko'rib chiqilmoqda. Natija shu bot orqali yuboriladi.",
            show_alert=True,
        )
        return

    await call.message.edit_text(
        "📋 <b>Mening arizam</b>\n\nSizda hozirda faol ariza yo'q.",
        parse_mode="HTML",
        reply_markup=back_menu,
    )
    await call.answer()
