import asyncio
import datetime
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from keyborads import asosiy_menu, bekor_qilish_menu
from database import Database




TOKEN = "your_token"


bot = Bot(token=TOKEN)
dp = Dispatcher()


def get_field(game, keys: list, index: int, default=""):
    if hasattr(game, 'items'):
        for key in keys:
            if key in game:
                return game[key]
            for k, v in game.items():
                k_str = k.decode('utf-8', errors='ignore') if isinstance(k, bytes) else str(k)
                if k_str.lower() == key.lower():
                    return v
        vals = list(game.values())
        if 0 <= index < len(vals):
            return vals[index]
    elif isinstance(game, (tuple, list)):
        if 0 <= index < len(game):
            return game[index]
    return default


@dp.message(Command("start"))
async def start_handler(message: Message):
    await message.answer("Assalomu alaykum! 👋\nMen O'yin Botman.\nKerakli o'yin nomini kiriting: ", reply_markup=asosiy_menu(), )


@dp.message(F.text == "📃 O'yinlar ro'yxati")
async def show_games(message: Message):
    try:
        games = await Database.game_list()
        
        if not games:
            await message.answer("Bazada o'yinlar topilmadi.")
            return

        # Debug xabari console uchun
        try:
            print(f"DEBUG: Bazadan kelgan o'yin ma'lumotlari: {games[0]}")
        except Exception:
            pass

        text = "🎮 <b>Mavjud o'yinlar ro'yxati:</b>\n\n"
        for game in games:
            game_id = get_field(game, ['id'], 0, 'Noma`lum')
            nomi = get_field(game, ['nomi', 'name'], 1, 'Noma`lum')
            turi = get_field(game, ['turi', 'type'], 2, 'Noma`lum')
            reyting = get_field(game, ['reyting', 'rating'], 3, '0')
            hajmi = get_field(game, ['hajmi', 'size'], 4, '0')
            yangilanish = get_field(game, ['yangilanish', 'yangilangan', 'date'], 5, 'Noma`lum')
            download_adress = get_field(game, ['download_adress', 'download_address', 'download_url', 'link'], 6, '#')

            text += (
                f"🆔 <b>ID:</b> {game_id}\n"
                f"🎮 <b>Nomi:</b> {nomi}\n"
                f"🔹 <b>Turi:</b> {turi}\n"
                f"⭐️ <b>Reyting:</b> {reyting}/5\n"
                f"💾 <b>Hajmi:</b> {hajmi} MB\n"
                f"📅 <b>Yangilangan:</b> {yangilanish}\n"
                f'🔗 <a href="{download_adress}">Yuklab olish</a>\n'
                f"{'—' * 20}\n"
            )
        
        await message.answer(text, parse_mode="HTML", disable_web_page_preview=True)
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {e}")
    

class AddGame(StatesGroup):
    waiting_for_data = State()


class SearchGame(StatesGroup):
    waiting_for_query = State()


class DeleteGame(StatesGroup):
    waiting_for_id = State()



@dp.message(F.text == "🚫 Bekor qilish")
async def cancel_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Jarayon bekor qilindi.", reply_markup=asosiy_menu())


@dp.message(F.text == "➕ O'yin qo'shish")
async def start_add_game(message: Message, state: FSMContext):
    await state.set_state(AddGame.waiting_for_data)
    await message.answer(
        "🎮 Yangi o'yin qo'shish uchun ma'lumotlarni quyidagi formatda, vergul bilan ajratib yuboring:\n\n"
        "`Nomi, Turi, Reyting (1-5), Hajmi (MB), Havola`\n\n"
        "**Misol:**\n"
        "`GTA 5, Ekshen, 5, 120, https://example.com/game`",
        parse_mode="Markdown",
        reply_markup=bekor_qilish_menu()
    )


@dp.message(AddGame.waiting_for_data)
async def process_add_game_data(message: Message, state: FSMContext):
    text = message.text
    parts = [p.strip() for p in text.split(",")]
    
    if len(parts) != 5:
        await message.answer(
            "⚠️ Ma'lumotlar formati noto'g'ri.\n"
            "Iltimos, ma'lumotlarni vergul (,) bilan ajratib, 5 ta qismda yuboring:\n"
            "`Nomi, Turi, Reyting, Hajmi, Havola`"
        )
        return

    nomi, turi, reyting_str, hajmi_str, download_adress = parts


    if not nomi:
        await message.answer("⚠️ O'yin nomi bo'sh bo'lmasligi kerak. Qaytadan urinib ko'ring:")
        return

    try:
        reyting = int(reyting_str)
        if not (1 <= reyting <= 5):
            raise ValueError()
    except ValueError:
        await message.answer("⚠️ Reyting 1 dan 5 gacha bo'lgan butun son bo'lishi kerak. Qaytadan urinib ko'ring:")
        return

    try:
        hajmi = int(hajmi_str)
        if hajmi <= 0:
            raise ValueError()
    except ValueError:
        await message.answer("⚠️ O'yin hajmi musbat butun son bo'lishi kerak. Qaytadan urinib ko'ring:")
        return

    if not (download_adress.startswith("http://") or download_adress.startswith("https://")):
        await message.answer("⚠️ Havola manzili noto'g'ri (http:// yoki https:// bilan boshlanishi kerak). Qaytadan urinib ko'ring:")
        return

    yangilanish = datetime.date.today().strftime("%Y-%m-%d")

    try:
        await Database.add_game(
            nomi=nomi,
            turi=turi,
            reyting=reyting,
            hajmi=hajmi,
            yangilanish=yangilanish,
            download_adress=download_adress
        )
        await message.answer("🎉 Yangi o'yin muvaffaqiyatli qo'shildi!", reply_markup=asosiy_menu())
        await state.clear()
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {str(e)}", reply_markup=asosiy_menu())
        await state.clear()
    


@dp.message(F.text == "🔎 Qidiruv")
async def start_search(message: Message, state: FSMContext):
    await state.set_state(SearchGame.waiting_for_query)
    await message.answer("🔎 Qidirayotgan o'yin nomi yoki turini kiriting (masalan: GTA 5 yoki Ekshen):", reply_markup=bekor_qilish_menu())


@dp.message(SearchGame.waiting_for_query)
async def process_search(message: Message, state: FSMContext):
    try:
        query = message.text.strip()
        
        if not query:
            await message.answer("⚠️ Iltimos, qidiruv matnini kiriting:")
            return

        games = await Database.search_games(query)
        
        if not games:
            await message.answer(f"⚠️ '{query}' bo'yicha hech qanday o'yin topilmadi.", reply_markup=asosiy_menu())
            await state.clear()
            return

        
        try:
            print(f"DEBUG (Search): Bazadan kelgan o'yin ma'lumotlari: {games[0]}")
        except Exception:
            pass

        text = f"🔎 <b>'{query}' so'rovi bo'yicha topilgan o'yinlar:</b>\n\n"
        for game in games:
            nomi = get_field(game, ['nomi', 'name'], 1, 'Noma`lum')
            turi = get_field(game, ['turi', 'type'], 2, 'Noma`lum')
            reyting = get_field(game, ['reyting', 'rating'], 3, '0')
            hajmi = get_field(game, ['hajmi', 'size'], 4, '0')
            yangilanish = get_field(game, ['yangilanish', 'yangilangan', 'date'], 5, 'Noma`lum')
            download_adress = get_field(game, ['download_adress', 'download_address', 'download_url', 'link'], 6, '#')

            text += (
                f"🎮 <b>Nomi:</b> {nomi}\n"
                f"🔹 <b>Turi:</b> {turi}\n"
                f"⭐️ <b>Reyting:</b> {reyting}/5\n"
                f"💾 <b>Hajmi:</b> {hajmi} MB\n"
                f"📅 <b>Yangilangan:</b> {yangilanish}\n"
                f'🔗 <a href="{download_adress}">Yuklab olish</a>\n'
                f"{'—' * 20}\n"
            )
        
        await message.answer(text, parse_mode="HTML", disable_web_page_preview=True, reply_markup=asosiy_menu())
        await state.clear()
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {e}", reply_markup=asosiy_menu())
        await state.clear()


@dp.message(F.text == "🗑️ O'yin o'chirish")
async def start_delete_game(message: Message, state: FSMContext):
    await state.set_state(DeleteGame.waiting_for_id)
    await message.answer("O'chirmoqchi bo'lgan o'yiningiz ID raqamini kiriting:", reply_markup=bekor_qilish_menu())


@dp.message(DeleteGame.waiting_for_id)
async def process_delete_game(message: Message, state: FSMContext):
    game_id = message.text
    try:
        await Database.delete_game(game_id)
        await message.answer("✅ O'yin muvaffaqiyatli o'chirildi!", reply_markup=asosiy_menu())
        await state.clear()
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {e}", reply_markup=asosiy_menu())
        await state.clear()


async def main():
    print('Bot ishga tushdi')
    try:
        await Database.create_table()
        print("Ma'lumotlar bazasi va jadvallar tekshirildi/yaratildi.")
    except Exception as e:
        print(f"Bazani yaratish/tekshirishda xatolik yuz berdi: {e}")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())