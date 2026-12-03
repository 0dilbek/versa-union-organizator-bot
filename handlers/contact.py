from aiogram.types import CallbackQuery
from aiogram import Router, F
from keyboards.menu import back_menu, family_menu

router = Router()

@router.callback_query(F.data == "versa_union_family")
async def versa_union_family_call(call: CallbackQuery):
    await call.message.edit_text('Versa Union Familyda <tg-emoji emoji-id="5886451926995833684">⬇️</tg-emoji>', parse_mode="HTML", reply_markup=family_menu)
    await call.answer()

@router.callback_query(F.data == "about_ittifoq")
async def about_ittifoq_call(call: CallbackQuery):
    await call.message.edit_text("""Ittifoqqa taklif

Assalomu alaykum!
Biz kuchli Mafia guruhlarini birlashtirish uchun xalqaro Mafia Ittifoqini tuzyapmiz.

Ittifoq qo'llab-quvvatlash, himoya, turnirlar, rivojlanish va o'zaro savdo tamoyillariga asoslangan.
Guruhingiz mustaqil bo'lib qoladi — ammo hech qachon yolg'iz bo'lmaydi.

Qo'shilish yoki batafsil ma'lumot olishga qiziqasizmi?

@

🤝 Ittifoq nima va u nega kerak?

Ittifoq o'zaro yordam va himoya uchun tuzilgan.
Qiyin vaziyatlarda biz birga bo'lamiz va bir-birimizga yordam beramiz.

Yolg'iz odam ko'p narsaga erisha olmaydi.
Ammo birlashib harakat qilsak, Ittifoqdagi har bir guruh yanada kuchli va faol bo'ladi.

✅ Guruhingiz himoyada bo'ladi.
✅ Jamoadoshlaringizga hech kim aralasha olmaydi.
✅ Agar kimdir guruhingizga zarar yetkazishga yoki spam qilishga urinsa — bizga murojaat qilasiz, har qanday holatda yordam beramiz.

Birga o'samiz.
Birga ustunlik qilamiz.
Birga har bir Ittifoq guruhini elita darajasiga olib chiqamiz. 🖤♟

🔱 Ittifoqning maqsadlari

1️⃣ Ittifoqni kengaytirish
Mustaqil Mafia guruhlarini Ittifoqqa qo'shib, kuchli global tarmoq yaratish. ☑️

2️⃣ Guruhlar faolligini oshirish
Ittifoqdagi guruhlarni yanada faol, raqobatbardosh va qiziqarli qilish. ☑️

3️⃣ Turnirlar tashkil etish
Mafia o'yinlariga bo'lgan qiziqishni 2 barobar oshirib, sog'lom raqobat muhitini yaratish. ☑️

4️⃣ Savdo va hamkorlikni rivojlantirish
Guruhlar o'rtasida hamkorlikni, reklama va o'zaro o'sishni kuchaytirish. ☑️
""", reply_markup=back_menu)
    await call.answer()
