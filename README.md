# Versa Union Ittifoq bot

Telegram guruhlarini Versa Union Ittifoqiga qo'shilish uchun qabul qiluvchi bot.

## O'rnatish

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` ichida `BOT_TOKEN` qiymatini BotFather bergan token bilan, `ADMIN_IDS`
qiymatini esa arizalarni ko'rib chiqadigan Telegram foydalanuvchi ID'lari bilan
almashtiring. Bir nechta ID vergul bilan ajratiladi. Standart holatda SQLite
ishlatiladi. Keyin botni ishga tushiring:

```bash
python bot.py
```

Admin arizalarni qabul qilishi uchun avval botga `/start` yuborgan bo'lishi kerak.

## Ishlash tartibi

1. Foydalanuvchi botning shaxsiy chatida **Ittifoqqa qo'shilish** tugmasini bosadi.
2. Botni o'zi boshqaradigan guruhga administrator qilib qo'shadi.
3. Bot guruh ma'lumotini foydalanuvchining vaqtinchalik context'ida saqlaydi va
   alohida xabar yubormaydi.
4. Foydalanuvchi **Tekshirish** tugmasini bosgandagina ariza `pending` holatda
   yaratiladi. Bir foydalanuvchida bir vaqtda faqat bitta faol ariza bo'ladi.
5. Admin botdagi tugmalar bilan arizani qabul qiladi yoki rad etadi.
6. Qabul qilingan arizada **Batafsil** tugmasi paydo bo'ladi. Unda guruh rasmi,
   a'zolar soni, egasi, adminlari, bot ruxsatlari va guruh havolasi ko'rsatiladi;
   ma'lumotlarni Telegram'dan qayta yangilash mumkin.
7. Foydalanuvchiga natija alohida xabar qilib yuboriladi. Qaror chiqarilgach
   **Mening arizam** bo'limi faol ariza yo'qligini ko'rsatadi va yangi ariza
   yuborish mumkin bo'ladi.
# versa-union-organizator-bot
# versa-union-organizator-bot
