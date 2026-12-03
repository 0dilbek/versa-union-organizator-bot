from html import escape

from aiogram.types import CallbackQuery, ChatMemberUpdated
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import Bot, Dispatcher, Router, F
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from states.form import JoinRequestForm
from aiogram.fsm.context import FSMContext
from keyboards.menu import back_menu, build_join_ittifoq_menu
from config import ADMIN_IDS
from storage.models import Form, User

router = Router()

REQUIRED_ADMIN_RIGHTS = (
    "can_change_info",
    "can_delete_messages",
    "can_restrict_members",
    "can_invite_users",
    "can_pin_messages",
    "can_promote_members",
    "can_manage_video_chats",
)

BOT_PERMISSION_LABELS = (
    ("can_manage_chat", "Guruhni boshqarish"),
    ("can_change_info", "Guruh ma'lumotini o'zgartirish"),
    ("can_delete_messages", "Xabarlarni o'chirish"),
    ("can_restrict_members", "A'zolarni cheklash"),
    ("can_invite_users", "A'zolarni taklif qilish"),
    ("can_pin_messages", "Xabarlarni mahkamlash"),
    ("can_promote_members", "Admin tayinlash"),
    ("can_manage_video_chats", "Videochatlarni boshqarish"),
    ("can_manage_topics", "Mavzularni boshqarish"),
)


def details_keyboard(form_id: int, invite_link: str | None = None):
    keyboard = InlineKeyboardBuilder()
    if invite_link:
        keyboard.button(text="🔗 Guruhga o'tish", url=invite_link)
    keyboard.button(
        text="🔄 Ma'lumotlarni yangilash",
        callback_data=f"refresh_details:{form_id}",
    )
    keyboard.adjust(1)
    return keyboard.as_markup()


def accepted_keyboard(form_id: int):
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="📋 Batafsil", callback_data=f"details:{form_id}")
    return keyboard.as_markup()


def user_tag(user) -> str:
    name = escape(user.full_name or str(user.id))
    if user.username:
        username = escape(user.username)
        return f'{name} — <a href="https://t.me/{username}">@{username}</a>'
    return f'<a href="tg://user?id={user.id}">{name}</a>'


def build_group_details_text(chat, member_count: int, administrators, bot_member, bot_id: int) -> str:
    owner = next((member for member in administrators if member.status == "creator"), None)
    admins = [
        member
        for member in administrators
        if member.status == "administrator" and member.user.id != bot_id
    ]

    owner_text = user_tag(owner.user) if owner else "Aniqlanmadi"
    header_lines = [
        "📊 <b>Guruh haqida batafsil ma'lumot</b>",
        "",
        f"🏷 <b>Nomi:</b> {escape(chat.title or 'Nomsiz guruh')}",
        f"👥 <b>A'zolar soni:</b> {member_count}",
        f"👑 <b>Guruh egasi:</b> {owner_text}",
        "",
        "🛡 <b>Guruh adminlari:</b>",
    ]

    admin_lines = []
    if admins:
        for index, member in enumerate(admins, start=1):
            custom_title = (
                f" — {escape(member.custom_title)}" if member.custom_title else ""
            )
            admin_lines.append(f"{index}. {user_tag(member.user)}{custom_title}")
    else:
        admin_lines.append("Adminlar topilmadi.")

    permission_lines = ["", "🤖 <b>Botning guruhdagi ruxsatlari:</b>"]
    for field, label in BOT_PERMISSION_LABELS:
        allowed = bot_member.status == "administrator" and bool(
            getattr(bot_member, field, False)
        )
        permission_lines.append(f"{'✅' if allowed else '❌'} {label}")

    visible_admins = []
    for admin_line in admin_lines:
        candidate = "\n".join(
            header_lines + visible_admins + [admin_line] + permission_lines
        )
        if len(candidate) > 3900:
            remaining = len(admin_lines) - len(visible_admins)
            visible_admins.append(f"… yana {remaining} ta admin")
            break
        visible_admins.append(admin_line)

    return "\n".join(header_lines + visible_admins + permission_lines)

@router.callback_query(F.data == "join_ittifoq")
async def join_ittifoq_call(call: CallbackQuery, state: FSMContext, bot: Bot):
    user = await User.get_or_none(tg_id=call.from_user.id)
    if user and await Form.filter(user=user, status="pending").exists():
        await call.answer(
            "Sizda ko'rib chiqilayotgan ariza mavjud. Avval uning natijasini kuting.",
            show_alert=True,
        )
        return

    bot_info = await bot.get_me()
    await call.message.edit_text("""📝 VERSA UNION ITTIFOQqa qo'shilish arizasi

🤖 1/2. Botni guruhingizga qo'shib, unga to'liq adminlik bering (anonimlikdan tashqari barcha huquqlar).

➕ Quyidagi tugma orqali qo'shsangiz, kerakli huquqlar avtomatik taklif qilinadi.
❗️ Botni guruhga o'zingiz qo'shishingiz kerak va siz o'sha guruhning egasi yoki admini bo'lishingiz shart.

Guruh nomi, havolasi va egasi guruhning o'zidan avtomatik aniqlanadi.

Tayyor bo'lgach, «✅ Tekshirish» tugmasini bosing.
""", reply_markup=build_join_ittifoq_menu(bot_info.username))
    await state.set_state(JoinRequestForm.start)
    await call.answer()


async def save_group(event: ChatMemberUpdated, bot: Bot, dispatcher: Dispatcher) -> bool:
    if event.chat.type not in {"group", "supergroup"}:
        return False
    if event.new_chat_member.status != "administrator":
        return False

    actor_membership = await bot.get_chat_member(event.chat.id, event.from_user.id)
    if actor_membership.status not in {"creator", "administrator"}:
        return False

    user = await User.get_or_none(tg_id=event.from_user.id)
    if user and await Form.filter(user=user, status="pending").exists():
        return False

    invite_link = event.chat.invite_link
    if not invite_link:
        try:
            invite_link = await bot.export_chat_invite_link(event.chat.id)
        except (TelegramBadRequest, TelegramForbiddenError):
            invite_link = None

    level = "owner" if actor_membership.status == "creator" else "admin"
    state = dispatcher.fsm.get_context(
        bot=bot,
        chat_id=event.from_user.id,
        user_id=event.from_user.id,
    )
    await state.update_data(
        detected_group={
            "chat_id": event.chat.id,
            "chat_title": event.chat.title,
            "chat_invite_link": invite_link,
            "level": level,
        }
    )
    await state.set_state(JoinRequestForm.start)
    return True


@router.my_chat_member()
async def bot_membership_changed(
    event: ChatMemberUpdated,
    bot: Bot,
    dispatcher: Dispatcher,
):
    await save_group(event, bot, dispatcher)


@router.callback_query(F.data == "check_group_status")
async def check_group_status(call: CallbackQuery, state: FSMContext, bot: Bot):
    user = await User.get_or_none(tg_id=call.from_user.id)
    if user and await Form.filter(user=user, status="pending").exists():
        await call.answer(
            "Sizda ko'rib chiqilayotgan ariza mavjud. Avval uning natijasini kuting.",
            show_alert=True,
        )
        return

    data = await state.get_data()
    group = data.get("detected_group")
    if not group:
        await call.answer(
            "Guruh topilmadi. Botni guruhga to'liq administrator qilib qo'shing.",
            show_alert=True,
        )
        return

    try:
        bot_member = await bot.get_chat_member(group["chat_id"], bot.id)
        applicant = await bot.get_chat_member(group["chat_id"], call.from_user.id)
    except (TelegramBadRequest, TelegramForbiddenError):
        await call.answer("Guruh ma'lumotini tekshirib bo'lmadi", show_alert=True)
        return

    if bot_member.status != "administrator":
        await call.answer("Botga to'liq administrator huquqini bering", show_alert=True)
        return
    if any(not getattr(bot_member, right, False) for right in REQUIRED_ADMIN_RIGHTS):
        await call.answer("Botga so'ralgan barcha administrator huquqlarini bering", show_alert=True)
        return
    if applicant.status not in {"creator", "administrator"}:
        await call.answer("Siz guruh egasi yoki administratori bo'lishingiz kerak", show_alert=True)
        return

    user, _ = await User.update_or_create(
        tg_id=call.from_user.id,
        defaults={
            "full_name": call.from_user.full_name,
            "username": call.from_user.username,
        },
    )
    form, created = await Form.get_or_create(
        user=user,
        chat_id=group["chat_id"],
        defaults={
            "chat_title": group.get("chat_title"),
            "chat_invite_link": group.get("chat_invite_link"),
            "level": "owner" if applicant.status == "creator" else "admin",
            "status": "pending",
        },
    )
    if not created:
        form.chat_title = group.get("chat_title")
        form.chat_invite_link = group.get("chat_invite_link")
        form.level = "owner" if applicant.status == "creator" else "admin"
        form.status = "pending"
        await form.save(
            update_fields=["chat_title", "chat_invite_link", "level", "status"]
        )

    await state.clear()
    await call.message.edit_text(
        "✅ <b>Guruh muvaffaqiyatli tekshirildi!</b>\n\n"
        f"Guruh: <b>{escape(form.chat_title or 'Nomsiz guruh')}</b>\n"
        "Ariza holati: ⏳ Ko'rib chiqilmoqda\n\n"
        "Natija shu bot orqali yuboriladi.",
        parse_mode="HTML",
        reply_markup=back_menu,
    )
    await call.answer()

    await notify_admins(bot, form, user)


async def notify_admins(bot: Bot, form: Form, user: User) -> None:
    if not ADMIN_IDS:
        return

    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✅ Qabul qilish", callback_data=f"review:accepted:{form.id}")
    keyboard.button(text="❌ Rad etish", callback_data=f"review:rejected:{form.id}")
    keyboard.adjust(2)

    username = f"@{escape(user.username)}" if user.username else "mavjud emas"
    link = escape(form.chat_invite_link) if form.chat_invite_link else "mavjud emas"
    text = (
        "🆕 <b>Yangi ittifoq arizasi</b>\n\n"
        f"Guruh: <b>{escape(form.chat_title or 'Nomsiz guruh')}</b>\n"
        f"Havola: {link}\n"
        f"Arizachi: <b>{escape(user.full_name or str(user.tg_id))}</b>\n"
        f"Username: {username}\n"
        f"Darajasi: {escape(form.level or 'noma’lum')}"
    )
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, text, reply_markup=keyboard.as_markup())
        except (TelegramBadRequest, TelegramForbiddenError):
            continue


@router.callback_query(F.data.startswith("review:"))
async def review_application(call: CallbackQuery, bot: Bot):
    if call.from_user.id not in ADMIN_IDS:
        await call.answer("Bu amal faqat adminlar uchun", show_alert=True)
        return

    try:
        _, decision, raw_form_id = call.data.split(":", maxsplit=2)
        form_id = int(raw_form_id)
    except (AttributeError, ValueError):
        await call.answer("Noto'g'ri so'rov", show_alert=True)
        return

    if decision not in {"accepted", "rejected"}:
        await call.answer("Noto'g'ri qaror", show_alert=True)
        return

    form = await Form.get_or_none(id=form_id).prefetch_related("user")
    if not form:
        await call.answer("Ariza topilmadi", show_alert=True)
        return
    if form.status != "pending":
        if form.status == "accepted":
            await call.message.edit_reply_markup(
                reply_markup=accepted_keyboard(form.id)
            )
            await call.answer("Ariza qabul qilingan")
            return
        await call.answer("Bu ariza avval ko'rib chiqilgan", show_alert=True)
        return

    form.status = decision
    await form.save(update_fields=["status"])
    label = "✅ Qabul qilindi" if decision == "accepted" else "❌ Rad etildi"
    await call.message.edit_text(
        f"{call.message.html_text}\n\n<b>Natija: {label}</b>",
        reply_markup=accepted_keyboard(form.id) if decision == "accepted" else None,
    )
    await call.answer(label)

    try:
        await bot.send_message(
            form.user.tg_id,
            f"{label}\n\n<b>{escape(form.chat_title or 'Guruh')}</b> uchun arizangiz "
            f"{'qabul qilindi.' if decision == 'accepted' else 'rad etildi.'}",
        )
    except (TelegramBadRequest, TelegramForbiddenError):
        pass


async def send_group_details(
    call: CallbackQuery,
    bot: Bot,
    form: Form,
    refresh: bool,
) -> None:
    try:
        chat = await bot.get_chat(form.chat_id)
        member_count = await bot.get_chat_member_count(form.chat_id)
        administrators = await bot.get_chat_administrators(form.chat_id)
        bot_member = await bot.get_chat_member(form.chat_id, bot.id)
    except (TelegramBadRequest, TelegramForbiddenError):
        await call.answer(
            "Guruh ma'lumotlarini olib bo'lmadi. Bot hali ham guruhda ekanini tekshiring.",
            show_alert=True,
        )
        return

    invite_link = chat.invite_link or form.chat_invite_link
    if not invite_link and getattr(chat, "username", None):
        invite_link = f"https://t.me/{chat.username}"
    if not invite_link:
        try:
            invite_link = await bot.export_chat_invite_link(form.chat_id)
        except (TelegramBadRequest, TelegramForbiddenError):
            invite_link = None

    if invite_link != form.chat_invite_link or chat.title != form.chat_title:
        form.chat_invite_link = invite_link
        form.chat_title = chat.title
        await form.save(update_fields=["chat_invite_link", "chat_title"])

    text = build_group_details_text(
        chat,
        member_count,
        administrators,
        bot_member,
        bot.id,
    )
    keyboard = details_keyboard(form.id, invite_link)

    if refresh:
        await call.message.edit_text(text, reply_markup=keyboard)
        await call.answer("Ma'lumotlar yangilandi")
        return

    if chat.photo:
        try:
            await bot.send_photo(
                chat_id=call.message.chat.id,
                photo=chat.photo.big_file_id,
                caption=f"🖼 <b>{escape(chat.title or 'Guruh')}</b>",
            )
        except (TelegramBadRequest, TelegramForbiddenError):
            pass

    await bot.send_message(
        chat_id=call.message.chat.id,
        text=text,
        reply_markup=keyboard,
    )
    await call.answer()


async def get_accepted_form(call: CallbackQuery, prefix: str) -> Form | None:
    if call.from_user.id not in ADMIN_IDS:
        await call.answer("Bu amal faqat adminlar uchun", show_alert=True)
        return None
    try:
        form_id = int(call.data.removeprefix(prefix))
    except (AttributeError, ValueError):
        await call.answer("Noto'g'ri so'rov", show_alert=True)
        return None

    form = await Form.get_or_none(id=form_id, status="accepted")
    if not form:
        await call.answer("Tasdiqlangan ariza topilmadi", show_alert=True)
        return None
    return form


@router.callback_query(F.data.startswith("details:"))
async def group_details(call: CallbackQuery, bot: Bot):
    form = await get_accepted_form(call, "details:")
    if form:
        await send_group_details(call, bot, form, refresh=False)


@router.callback_query(F.data.startswith("refresh_details:"))
async def refresh_group_details(call: CallbackQuery, bot: Bot):
    form = await get_accepted_form(call, "refresh_details:")
    if form:
        await send_group_details(call, bot, form, refresh=True)
