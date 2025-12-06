import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from deep_translator import GoogleTranslator
import asyncio

logging.basicConfig(level=logging.INFO)


BOT_TOKEN = "8012525398:AAGtwd18VXvfN6swei5vIQZpeHR0WTMIy1w"


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


user_data = {}


def get_language_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇷🇺 Russian", callback_data="lang_ru")
        ],
        [
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇹🇷 Turkcha", callback_data="lang_tr")
        ]
    ])
    return keyboard


LANGUAGES = {
    "uz": "uz",
    "ru": "ru",
    "en": "en",
    "tr": "tr"
}

LANGUAGE_NAMES = {
    "uz": "🇺🇿 O'zbekcha",
    "ru": "🇷🇺 Russian",
    "en": "🇬🇧 English",
    "tr": "🇹🇷 Turkcha"
}


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    user_data[user_id] = {"from_lang": None, "to_lang": None}
    
    await message.answer(
        "🌍 <b>Tarjimon Bot - Sizga kerakli matnlarni tez va oson tarjima qiladi!</b>\n\n"
        "🧠 Matnlarni turli tillarga avtomatik tarjima qiladi.\n\n"
        "Qaysi tildan tarjima qilmoqchisiz?\n"
        "Avval manba tilini tanlang:",
        parse_mode="HTML",
        reply_markup=get_language_keyboard()
    )

@dp.callback_query(lambda c: c.data.startswith('lang_'))
async def process_language_selection(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    lang_code = callback.data.split('_')[1]
    
    if user_id not in user_data:
        user_data[user_id] = {"from_lang": None, "to_lang": None}
    
    if user_data[user_id]["from_lang"] is None:
        user_data[user_id]["from_lang"] = lang_code
        await callback.message.edit_text(
            f"✅ Siz UZ tilini tanladingiz: {LANGUAGE_NAMES[lang_code]}\n\n"
            f"Endi qaysi tilga tarjima qilishni xohlaysiz?",
            reply_markup=get_language_keyboard()
        )
    else:
        if lang_code == user_data[user_id]["from_lang"]:
            await callback.answer("⚠️ Bir xil tilni tanlash mumkin emas!", show_alert=True)
            return
        
        user_data[user_id]["to_lang"] = lang_code
        
        from_lang_name = LANGUAGE_NAMES[user_data[user_id]["from_lang"]]
        to_lang_name = LANGUAGE_NAMES[lang_code]
        
        await callback.message.edit_text(
            f"✅ <b>RU tilini tanladingiz:</b>\n\n"
            f"📤 Manba: {from_lang_name}\n"
            f"📥 Maqsad: {to_lang_name}\n\n"
            f"Endi tarjima qilmoqchi bo'lgan matnni yuboring!",
            parse_mode="HTML"
        )
    
    await callback.answer()

@dp.message()
async def translate_text(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in user_data or user_data[user_id]["from_lang"] is None or user_data[user_id]["to_lang"] is None:
        await message.answer(
            "⚠️ Avval tillarni tanlang!\n"
            "/start buyrug'ini bosing.",
            reply_markup=get_language_keyboard()
        )
        return
    
    text = message.text
    from_lang = user_data[user_id]["from_lang"]
    to_lang = user_data[user_id]["to_lang"]
    
    try:

        translator = GoogleTranslator(source=from_lang, target=to_lang)
        translated = translator.translate(text)
        
        await message.answer(translated)
        
        user_data[user_id] = {"from_lang": None, "to_lang": None}
        
        await message.answer(
            "Qaysi tildan tarjima qilmoqchisiz?\n"
            "Avval manba tilini tanlang:",
            reply_markup=get_language_keyboard()
        )
        
    except Exception as e:
        logging.error(f"Tarjima xatosi: {e}")
        await message.answer(
            "❌ Tarjima qilishda xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring."
        )

async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())





