import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.enums import ChatMemberStatus
import asyncio

# --- SOZLAMALAR ---
BOT_TOKEN = "8750814892:AAEv5hoc19kyZ8666A8RBxnBcEo8peFLLtE"  # @BotFather'dan olingan token

# Majburiy obuna kanallari ro'yxati (Bot ushbu kanallarda ADMIN bo'lishi shart!)
CHANNELS = [
    {"name": "1-Kanal", "url": "https://t.me/IZX_DUBBING", "id": "@IZX_DUBBING"}
]

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)


# --- ANIME BAZASI (Ma'lumotlar va Video Fayllar) ---
# Kanalingizga yuklangan video postlarining FILE_ID sini shu yerga yozasiz.
ANIME_DATABASE = {
    "1": {  # Anime kodi: 1
        "title": "Qishloqlik kuchli loyd",
        "photo": "https://telegra.ph/file/example.jpg",  # Yoki Telegram file_id
        "caption": (
            "<b>Qishloqlik kuchli loyd</b>\n"
            "───────────────\n"
            "► <b>Qism:</b> 12 ta\n"
            "► <b>Holati:</b> 🔶 OnGoing\n"
            "► <b>Ovoz:</b> SystemAnimelar\n"
            "► <b>Janrlari:</b> Jangari, sarguzasht, isekai\n"
            "► <b>Ko'rishlar:</b> 84"
        ),
        "episodes": {
            # Har bir qism uchun videoning Telegram file_id si
            "1": "BAACAgIAAxkBAAE...", 
            "2": "BAACAgIAAxkBAAE...",
            "3": "BAACAgIAAxkBAAE...",
            # Barcha 12 ta qism shu tarza qo'shiladi...
        }
    }
}


# --- TEKSHIRISH FUNKSIYASI (Majburiy Obuna) ---
async def check_subscription(user_id: int) -> bool:
    for channel in CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=channel["id"], user_id=user_id)
            if member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
                return False
        except Exception:
            return False
    return True

def get_sub_keyboard():
    keyboard = []
    for ch in CHANNELS:
        keyboard.append([InlineKeyboardButton(text=f"❗️ Obuna bo'lish", url=ch["url"])])
    keyboard.append([InlineKeyboardButton(text="🔄 Tekshirish", callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# --- BOT BUYRUQLARI VA ISHLASH MANTIQI ---

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    is_sub = await check_subscription(message.from_user.id)
    if not is_sub:
        await message.answer(
            "❗️ **Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling!**",
            reply_markup=get_sub_keyboard(),
            parse_mode="Markdown"
        )
    else:
        await message.answer("Xush kelibsiz! Anime ko'rish uchun kodingizni yuboring (Masalan: `1`).")


@dp.callback_query(F.data == "check_sub")
async def check_sub_callback(call: CallbackQuery):
    is_sub = await check_subscription(call.from_user.id)
    if is_sub:
        await call.message.delete()
        await call.message.answer("Rahmat! Endi anime kodini yuborishingiz mumkin.")
    else:
        await call.answer("Barcha kanallarga obuna bo'lmadingiz!", show_alert=True)


# --- ANIME KODI KELGANDA (1-RASM) ---
@dp.message(F.text)
async def get_anime_by_code(message: types.Message):
    is_sub = await check_subscription(message.from_user.id)
    if not is_sub:
        await message.answer("❗️ Avval kanallarga obuna bo'ling!", reply_markup=get_sub_keyboard())
        return

    code = message.text.strip()
    if code in ANIME_DATABASE:
        anime = ANIME_DATABASE[code]
        
        # Tomosha qilish va Ortga tugmasi
        ikb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="▶️ Tomosha qilish", callback_data=f"watch_{code}")],
            [InlineKeyboardButton(text="🔙 Ortga", callback_data="go_home")]
        ])
        
        # Anime haqida ma'lumot va rasmini yuborish
        await message.answer_photo(
            photo=anime["photo"],
            caption=anime["caption"],
            parse_mode="HTML",
            reply_markup=ikb
        )
    else:
        await message.answer("Afsuski, bunday kodli anime topilmadi.")


# --- TOMOSHA QILISH TUGMASI BOSILGANDA (QISMLAR TUGMALARI) ---
@dp.callback_query(F.data.startswith("watch_"))
async def show_episodes(call: CallbackQuery):
    code = call.data.split("_")[1]
    anime = ANIME_DATABASE[code]

    # Qismlar tugmalarini chiqarish (Grid formatida)
    buttons = []
    row = []
    for ep in anime["episodes"].keys():
        row.append(InlineKeyboardButton(text=f"[{ep}]", callback_data=f"ep_{code}_{ep}"))
        if len(row) == 5: # Har bir qatorda 5 tadan tugma
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
        
    buttons.append([InlineKeyboardButton(text="🔙 Ortga", callback_data=f"back_to_info_{code}")])

    await call.message.edit_caption(
        caption=f"<b>{anime['title']}</b>\nQismni tanlang:",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )


# --- QISM TANLANGANDA VIDEONI YUBORISH (2-RASM) ---
@dp.callback_query(F.data.startswith("ep_"))
async def send_episode_video(call: CallbackQuery):
    _, code, ep_num = call.data.split("_")
    anime = ANIME_DATABASE[code]
    video_id = anime["episodes"].get(ep_num)

    if video_id:
        await call.message.answer_video(
            video=video_id,
            caption=f"<b>{anime['title']}</b>\n<i>{ep_num} - qism</i>",
            parse_mode="HTML"
        )
        await call.answer()
    else:
        await call.answer("Bu qism hali yuklanmagan!", show_alert=True)


# --- ORTGA TUGMALARI ---
@dp.callback_query(F.data.startswith("back_to_info_"))
async def back_to_info(call: CallbackQuery):
    code = call.data.split("_")[3]
    anime = ANIME_DATABASE[code]
    
    ikb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ Tomosha qilish", callback_data=f"watch_{code}")],
        [InlineKeyboardButton(text="🔙 Ortga", callback_data="go_home")]
    ])
    
    await call.message.edit_caption(
        caption=anime["caption"],
        parse_mode="HTML",
        reply_markup=ikb
    )

@dp.callback_query(F.data == "go_home")
async def go_home(call: CallbackQuery):
    await call.message.delete()
    await call.message.answer("Bosh sahifadasiz. Qayta kod kiriting.")


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
