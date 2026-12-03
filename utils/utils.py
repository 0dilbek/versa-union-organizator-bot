from aiogram.types import Message
from storage.models import Form, User

async def get_user_info(message: Message):
    user, _ = await User.update_or_create(
        tg_id=message.from_user.id,
        defaults={
            "full_name": message.from_user.full_name,
            "username": message.from_user.username
        }
    )
    return {
        "user_id": user.id,
        "telegram_id": user.tg_id,
        "full_name": user.full_name,
        "username": user.username,
    }

async def get_chat_info(message: Message):
    user, _ = await User.update_or_create(
        tg_id=message.from_user.id,
        defaults={
            "full_name": message.from_user.full_name,
            "username": message.from_user.username
        }
    )
    form, _ = await Form.update_or_create(
        user=user,
        chat_id=message.chat.id,
        defaults={
            "chat_title": message.chat.title,
            "chat_invite_link": message.chat.invite_link,
            "status": "pending",
        },
    )
    return {
        "chat_id": form.chat_id,
        "chat_title": form.chat_title,
        "chat_invite_link": form.chat_invite_link,
    }

async def update_chat_info_task(message: Message):
    chat_info = await get_chat_info(message)
    return chat_info
