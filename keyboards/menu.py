from aiogram.utils.keyboard import InlineKeyboardBuilder

start_menu = InlineKeyboardBuilder()
start_menu.button(text="🤝 Ittifoqqa qo'shilish", callback_data="join_ittifoq")
start_menu.button(text="📋 Mening arizam", callback_data="my_application")
start_menu.button(text="ℹ️ Ittifoq haqida", callback_data="about_ittifoq")
start_menu.button(text="🌐 Versa Union Family", callback_data="versa_union_family")
start_menu.adjust(1)
start_menu = start_menu.as_markup()

def build_join_ittifoq_menu(bot_username: str):
    builder = InlineKeyboardBuilder()
    permissions = (
        "change_info+delete_messages+restrict_members+invite_users+pin_messages+"
        "promote_members+manage_video_chats+manage_chat"
    )
    builder.button(
        text="➕ Botni guruhga qo'shish",
        url=f"https://t.me/{bot_username}?startgroup=versa_union&admin={permissions}",
    )
    builder.button(text="✅ Tekshirish", callback_data="check_group_status")
    builder.button(text="❌ Bekor qilish", callback_data="reject")
    builder.adjust(1)
    return builder.as_markup()

back_menu = InlineKeyboardBuilder()
back_menu.button(text="⬅️ Orqaga", callback_data="reject")
back_menu = back_menu.as_markup()

family_menu = InlineKeyboardBuilder()
family_menu.button(text="owner", url="https://t.me/VersaCreator", icon_custom_emoji_id="5330277804175013746", style="primary")
family_menu.button(text="Versa Union Ittifoqi", callback_data="about_ittifoq", icon_custom_emoji_id="5222444124698853913", style="danger")
family_menu.button(text="org", url="https://t.me/Alegarx_uz", icon_custom_emoji_id="5886451926995833684", style="success")
family_menu.button(text="reyd kap", url="https://t.me/khamrayev_u", icon_custom_emoji_id="5886451926995833684", style="success")
family_menu.button(text="rek kap", url="https://t.me/Khaleemov", icon_custom_emoji_id="5886451926995833684", style="success")
family_menu.button(text="⬅️ Orqaga", callback_data="reject")
family_menu.adjust(1, 1, 3)
family_menu = family_menu.as_markup()
