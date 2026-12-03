from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite://db.sqlite3").strip()


def _parse_admin_ids(value: str) -> set[int]:
    try:
        return {int(item.strip()) for item in value.split(",") if item.strip()}
    except ValueError as exc:
        raise RuntimeError("ADMIN_IDS faqat vergul bilan ajratilgan raqamlardan iborat bo'lishi kerak.") from exc


ADMIN_IDS = _parse_admin_ids(os.getenv("ADMIN_IDS", ""))


def validate_config() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN topilmadi. .env fayliga BOT_TOKEN=... qiymatini kiriting."
        )
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL bo'sh bo'lishi mumkin emas.")
    if not ADMIN_IDS:
        raise RuntimeError(
            "ADMIN_IDS topilmadi. .env fayliga kamida bitta Telegram admin ID kiriting."
        )
