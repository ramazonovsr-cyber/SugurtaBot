import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

# API TOKEN VA TELEGRAM ID (SARVARBEK RAMAZONOV)
API_TOKEN = '8824438093:AAHaAfPJ1KMTRIchupvT56dNt4SxJiA8IPo'
ADMIN_ID = 8824438093  # Barcha zayavkalar va hujjatlar boradigan Telegram ID

logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# State (Bosqichlar)
class OSAGOState(StatesGroup):
    region = State()
    vehicle = State()
    driver_limit = State()
    contact = State()

class ClaimState(StatesGroup):
    victim_name = State()
    contact = State()

# ----------------- RASMIY OSAGO TARIFLARI -----------------
PRICES = {
    'tashkent': {
        'engil': {'limited': '192,000 so\'m (1 yil) / 134,400 so\'m (6 oy)', 'unlimited': '384,000 so\'m (1 yil) / 268,800 so\'m (6 oy)'},
        'yuk': {'limited': '336,000 so\'m (1 yil) / 235,200 so\'m (6 oy)', 'unlimited': '672,000 so\'m (1 yil) / 470,400 so\'m (6 oy)'},
        'bus': {'limited': '384,000 so\'m (1 yil) / 268,800 so\'m (6 oy)', 'unlimited': '768,000 so\'m (1 yil) / 537,600 so\'m (6 oy)'},
        'moto': {'limited': '72,000 so\'m (1 yil) / 50,400 so\'m (6 oy)', 'unlimited': '144,000 so\'m (1 yil) / 100,800 so\'m (6 oy)'}
    },
    'region': {
        'engil': {'limited': '160,000 so\'m (1 yil) / 112,000 so\'m (6 oy)', 'unlimited': '320,000 so\'m (1 yil) / 224,000 so\'m (6 oy)'},
        'yuk': {'limited': '280,000 so\'m (1 yil) / 196,000 so\'m (6 oy)', 'unlimited': '560,000 so\'m (1 yil) / 392,000 so\'m (6 oy)'},
        'bus': {'limited': '320,000 so\'m (1 yil) / 224,000 so\'m (6 oy)', 'unlimited': '640,000 so\'m (1 yil) / 448,000 so\'m (6 oy)'},
        'moto': {'limited': '60,000 so\'m (1 yil) / 42,000 so\'m (6 oy)', 'unlimited': '120,000 so\'m (1 yil) / 84,000 so\'m (6 oy)'}
    },
    'foreign': {
        'engil': {'limited': '320,000 so\'m (1 yil) / 128,000 so\'m (2 oy)', 'unlimited': '640,000 so\'m (1 yil) / 256,000 so\'m (2 oy)'},
        'yuk': {'limited': '560,000 so\'m (1 yil) / 224,000 so\'m (2 oy)', 'unlimited': '1,120,000 so\'m (1 yil) / 448,000 so\'m (2 oy)'},
        'bus': {'limited': '640,000 so\'m (1 yil) / 256,000 so\'m (2 oy)', 'unlimited': '1,280,000 so\'m (1 yil) / 512,000 so\'m (2 oy)'},
        'moto': {'limited': '120,000 so\'m (1 yil) / 48,000 so\'m (2 oy)', 'unlimited': '240,000 so\'m (1 yil) / 96,000 so\'m (2 oy)'}
    }
}

# ----------------- MENYULAR -----------------
def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='🛡 Sug\'urta Turlari')],
            [KeyboardButton(text='📑 Sug\'urta da\'vosi holatini bilish')],
            [KeyboardButton(text='🚨 Sug\'urta Hodisasi Xabari'), KeyboardButton(text='📞 Menejer bilan bog\'lanish')]
        ],
        resize_keyboard=True
    )

def insurance_types_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='🚘 OSAGO Majburiy Sug\'urta')],
            [KeyboardButton(text='🏥 Baxtsiz hodisadan sug\'urta'), KeyboardButton(text='✈️ Sayohat sug\'urtasi')],
            [KeyboardButton(text='🩺 Tibbiy sug\'urta'), KeyboardButton(text='🚴‍♂️ Sportchilarni sug\'urtalash')],
            [KeyboardButton(text='🚘 KASKO (Ixtiyoriy avto)'), KeyboardButton(text='🏠 Uy-joy sug\'urtasi')],
            [KeyboardButton(text='🏭 OPO (Xavfli ishlab chiqarish)'), KeyboardButton(text='💼 Ish beruvchining fuqarolik javobgarligi')],
            [KeyboardButton(text='📋 Boshqa sug\'urta turlari')],
            [KeyboardButton(text='🔙 Bosh menyu')]
        ],
        resize_keyboard=True
    )

def phone_request_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='📱 Kontaktni ulashish', request_contact=True)],
            [KeyboardButton(text='🔙 Ortga')]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

# ----------------- HANDLERLAR -----------------

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        f"Assalomu alaykum, **{message.from_user.first_name}**!\n\n"
        "🛡 **UZBEKINVEST / S.RAMAZONOV** rasmiy sug'urta botiga xush kelibsiz!\n\n"
        "Sizga va mulkingizga ishonchli hamda rasmiy sug'urta xizmatlarini taklif etamiz.\n"
        "Quyidagi menyudan kerakli bo'limni tanlang: 👇"
    )
    await message.answer(welcome_text, parse_mode='Markdown', reply_markup=main_menu())

@dp.message(F.text.in_(['🛡 Sug\'urta Turlari', '🔙 Ortga']))
async def show_insurance_types(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("👇 **Kerakli sug'urta turini tanlang:**", reply_markup=insurance_types_menu())

@dp.message(F.text == '🔙 Bosh menyu')
async def back_to_main(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Bosh menyu:", reply_markup=main_menu())

@dp.message(F.text == '📞 Menejer bilan bog\'lanish')
async def contact_manager(message: types.Message):
    manager_text = (
        "💼 **RASMIY SUG'URTA MENEJERI**\n\n"
        "👤 **Menejer:** Sarvarbek Ramazonov\n"
        "🏛 **Kompaniya:** UZBEKINVEST\n\n"
        "📞 **Aloqa telefonlari:**\n"
        "• +998 20 002 07 30\n"
        "• +998 20 002 07 40\n\n"
        "💬 **Telegram:** Sarvarbek Ramazonov\n"
        "⏰ **Ish vaqti:** 24/7 Xizmat ko'rsatish"
    )
    await message.answer(manager_text, parse_mode='Markdown')

# ----------------- SUG'URTA DA'VOISINI TEKSHIRISH -----------------

@dp.message(F.text == '📑 Sug\'urta da\'vosi holatini bilish')
async def claim_status_start(message: types.Message, state: FSMContext):
    await state.set_state(ClaimState.victim_name)
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text='🔙 Bosh menyu')]],
        resize_keyboard=True
    )
    await message.answer(
        "📑 **Sug'urta da'vosi holatini tekshirish**\n\n"
        "Iltimos, **jabrlanuvchining Ismi va Familiyasini** (yoki ariza/polis raqamini) kiriting:",
        reply_markup=kb
    )

@dp.message(ClaimState.victim_name)
async def process_victim_name(message: types.Message, state: FSMContext):
    if message.text == '🔙 Bosh menyu':
        await back_to_main(message, state)
        return
        
    await state.update_data(victim_name=message.text)
    await state.set_state(ClaimState.contact)
    
    await message.answer(
        "Rahmat! Operatorimiz siz bilan bog'lanishi uchun **pastdagi «📱 Kontaktni ulashish» tugmasini bosing** yoki amaldagi telefon raqamingizni yozib yuboring:",
        reply_markup=phone_request_menu()
    )

@dp.message(ClaimState.contact)
async def process_claim_contact(message: types.Message, state: FSMContext):
    if message.text == '🔙 Ortga':
        await claim_status_start(message, state)
        return

    phone = message.contact.phone_number if message.contact else message.text
    data = await state.get_data()
    victim_name = data.get('victim_name')
    await state.clear()

    response_text = (
        "✅ **So'rovingiz qabul qilindi!**\n\n"
        "💬 *Salom, mening ismim Sarvarbek! Sizga yordam berishdan xursandman.* 😊\n\n"
        f"👤 **Jabrlanuvchi:** {victim_name}\n"
        f"📱 **Telefon raqamingiz:** {phone}\n\n"
        "Hujjatlar va to'lov holati bo'yicha menejerimiz zudlik bilan siz bilan bog'lanib, to'liq ma'lumot beradi.\n\n"
        "📞 **Shoshilinch aloqa:**\n"
        "• +998 20 002 07 30\n"
        "• +998 20 002 07 40\n"
        "👤 **Menejer:** Sarvarbek Ramazonov"
    )
    await message.answer(response_text, parse_mode='Markdown', reply_markup=main_menu())

    # Adminga keladigan bildirishnoma
    admin_alert = (
        "🚨 **YANGI SUG'URTA DA'VOSI BO'YICHA SO'ROV!**\n\n"
        f"📑 **Jabrlanuvchi:** {victim_name}\n"
        f"📱 **Mijoz teli:** `{phone}`\n"
        f"👤 **Telegram profil:** {message.from_user.full_name} (@{message.from_user.username if message.from_user.username else 'Yo\'q'})"
    )
    try:
        await bot.send_message(ADMIN_ID, admin_alert, parse_mode='Markdown')
    except Exception as e:
        pass

# ----------------- SUG'URTA HODISASI -----------------
@dp.message(F.text == '🚨 Sug\'urta Hodisasi Xabari')
async def insurance_claim(message: types.Message):
    claim_text = (
        "🚨 **SUG'URTA HODISASI (YTX yoki Talafot) SODIR BO'LGANDA:**\n\n"
        "1️⃣ **Tinchlikni saqlang** va voqea joyini ruxsatsiz tark etmang.\n"
        "2️⃣ **YHQ xodimlarini** (102) va Zarur bo'lsa **Tez tibbiy yordamni** (103) chaqiring.\n"
        "3️⃣ Voqea joyini va zararlangan mulkni **atroflicha foto/videoga oling**.\n"
        "4️⃣ **Zudlik bilan menejerimizga qo'ng'iroq qiling:**\n\n"
        "📞 **+998 20 002 07 30**\n"
        "📞 **+998 20 002 07 40**\n\n"
        "👤 **Menejer:** Sarvarbek Ramazonov"
    )
    await message.answer(claim_text, parse_mode='Markdown')

# ----------------- BOSHQA SUG'URTA TURLARI -----------------
OTHER_INSURANCES = [
    '🏥 Baxtsiz hodisadan sug\'urta', '✈️ Sayohat sug\'urtasi', '🩺 Tibbiy sug\'urta',
    '🚴‍♂️ Sportchilarni sug\'urtalash', '🚘 KASKO (Ixtiyoriy avto)', '🏠 Uy-joy sug\'urtasi',
    '🏭 OPO (Xavfli ishlab chiqarish)', '💼 Ish beruvchining fuqarolik javobgarligi',
    '📋 Boshqa sug\'urta turlari'
]

@dp.message(F.text.in_(OTHER_INSURANCES))
async def redirect_other_insurances(message: types.Message):
    insurance_name = message.text
    response_text = (
        f"✅ **{insurance_name}** tanlandi.\n\n"
        "💬 *Salom, mening ismim Sarvarbek! Sizga yordam berishdan xursandman.* 😊\n\n"
        "Ushbu sug'urta polisini tezkor va rasmiy rasmiylashtirish uchun operatorimiz siz bilan bog'lanadi.\n\n"
        "To'g'ridan-to'g'ri bog'lanish uchun telefon raqamlarimiz:\n"
        "📞 **+998 20 002 07 30**\n"
        "📞 **+998 20 002 07 40**\n\n"
        "👤 **Menejer:** Sarvarbek Ramazonov"
    )
    await message.answer(response_text, parse_mode='Markdown')
    
    admin_alert = (
        "🔔 **YANGI SUG'URTA BUYURTMASI!**\n\n"
        f"📌 **Xizmat:** {insurance_name}\n"
        f"👤 **Mijoz:** {message.from_user.full_name}\n"
        f"💬 **Telegram:** @{message.from_user.username if message.from_user.username else 'Yo\'q'}"
    )
    try:
        await bot.send_message(ADMIN_ID, admin_alert, parse_mode='Markdown')
    except Exception as e:
        pass

# ----------------- OSAGO KALKULYATORI -----------------

@dp.message(F.text == '🚘 OSAGO Majburiy Sug\'urta')
async def osago_start(message: types.Message, state: FSMContext):
    await state.set_state(OSAGOState.region)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='📍 Toshkent shahri va Toshkent viloyati')],
            [KeyboardButton(text='🏛 Boshqa viloyatlar')],
            [KeyboardButton(text='🌐 Chet el avtotransportlari')],
            [KeyboardButton(text='🔙 Ortga')]
        ],
        resize_keyboard=True
    )
    await message.answer("🚘 **OSAGO Majburiy Sug'urta**\n\nIltimos, avtotransport ro'yxatdan o'tgan **hududni tanlang:**", reply_markup=kb)

@dp.message(OSAGOState.region)
async def osago_set_region(message: types.Message, state: FSMContext):
    if message.text == '🔙 Ortga':
        await state.clear()
        await show_insurance_types(message, state)
        return

    region_key = 'tashkent' if 'Toshkent' in message.text else ('foreign' if 'Chet el' in message.text else 'region')
    await state.update_data(region=region_key, region_name=message.text)
    await state.set_state(OSAGOState.vehicle)

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='🚗 Yengil avtomobil'), KeyboardButton(text='🚚 Yuk avtomobili')],
            [KeyboardButton(text='🚌 Avtobus va Mikroavtobus'), KeyboardButton(text='🏍 Mototsikl / Traktor')],
            [KeyboardButton(text='🔙 Ortga')]
        ],
        resize_keyboard=True
    )
    await message.answer("Transport vositasi **turini tanlang:**", reply_markup=kb)

@dp.message(OSAGOState.vehicle)
async def osago_set_vehicle(message: types.Message, state: FSMContext):
    if message.text == '🔙 Ortga':
        await osago_start(message, state)
        return

    v_map = {'🚗 Yengil avtomobil': 'engil', '🚚 Yuk avtomobili': 'yuk', '🚌 Avtobus va Mikroavtobus': 'bus', '🏍 Mototsikl / Traktor': 'moto'}
    v_key = v_map.get(message.text, 'engil')
    
    await state.update_data(vehicle=v_key, vehicle_name=message.text)
    await state.set_state(OSAGOState.driver_limit)

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='👥 Cheklangan (5 kishigacha)'), KeyboardButton(text='♾ Cheklanmagan (VIP)')],
            [KeyboardButton(text='🔙 Ortga')]
        ],
        resize_keyboard=True
    )
    await message.answer("Haydovchilar soni bo'yicha **cheklov turini tanlang:**", reply_markup=kb)

@dp.message(OSAGOState.driver_limit)
async def osago_finish(message: types.Message, state: FSMContext):
    if message.text == '🔙 Ortga':
        await state.set_state(OSAGOState.vehicle)
        await message.answer("Transport vositasi turini qayta tanlang.")
        return

    data = await state.get_data()
    region_key = data['region']
    vehicle_key = data['vehicle']
    limit_key = 'limited' if 'Cheklangan' in message.text else 'unlimited'

    price_info = PRICES[region_key][vehicle_key][limit_key]
    await state.update_data(price_info=price_info, limit_text=message.text)
    
    await state.set_state(OSAGOState.contact)

    result_text = (
        "📊 **Sizning OSAGO sug'urta hisob-kitobingiz:**\n\n"
        f"📍 **Hudud:** {data['region_name']}\n"
        f"🚘 **Transport:** {data['vehicle_name']}\n"
        f"👥 **Cheklov:** {message.text}\n"
        f"💰 **Sug'urta mukofoti:** **{price_info}**\n\n"
        "───────────────────────\n"
        "💬 **Salom, mening ismim Sarvarbek! Sizga yordam berishdan xursandman.** 😊\n\n"
        "Polisni 5 daqiqada rasmiylashtirish uchun pastdagi **«📱 Kontaktni ulashish»** tugmasini bosing yoki telefon raqamingizni yozib qoldiring:"
    )
    await message.answer(result_text, parse_mode='Markdown', reply_markup=phone_request_menu())

@dp.message(OSAGOState.contact)
async def osago_contact_received(message: types.Message, state: FSMContext):
    if message.text == '🔙 Ortga':
        await state.set_state(OSAGOState.driver_limit)
        await message.answer("Cheklov turini qayta tanlang.")
        return

    phone = message.contact.phone_number if message.contact else message.text
    data = await state.get_data()
    await state.clear()

    final_text = (
        "✅ **Rahmat! Ma'lumotlaringiz muvaffaqiyatli qabul qilindi.**\n\n"
        "Endi menga quyidagi **hujjatlar rasmini** shu chatga yuboring:\n"
        "📄 1. Texnik pasport (Texpasport) - old va orqa tomoni\n"
        "🪪 2. Pasport yoki ID karta\n"
        "🪪 3. Haydovchilik guvohnomasi (Prava)\n\n"
        "📞 **Menejer aloqa:** +998 20 002 07 30 / +998 20 002 07 40\n"
        "👤 **Menejer:** Sarvarbek Ramazonov"
    )
    await message.answer(final_text, reply_markup=main_menu())

    # Adminga keladigan to'liq zayavka
    admin_notification = (
        "🚨 **YANGI OSAGO POLIS BUYURTMASI!**\n\n"
        f"👤 **Mijoz:** {message.from_user.full_name}\n"
        f"📱 **Tel:** `{phone}`\n"
        f"📍 **Hudud:** {data.get('region_name')}\n"
        f"🚘 **Transport:** {data.get('vehicle_name')}\n"
        f"👥 **Cheklov:** {data.get('limit_text')}\n"
        f"💰 **Hisoblangan narx:** {data.get('price_info')}\n"
        f"💬 **Telegram:** @{message.from_user.username if message.from_user.username else 'Yo\'q'}"
    )
    try:
        await bot.send_message(ADMIN_ID, admin_notification, parse_mode='Markdown')
    except Exception as e:
        pass

# ----------------- AVTO-FORWARD (MIJOZ RASMI YOKI XABARINI SIZGA YUBORISH) -----------------
@dp.message()
async def forward_all_user_messages(message: types.Message):
    # Agar xabar sizdan (Admin) bo'lmasa, uni sizga (ADMIN_ID) yo'naltiradi
    if message.from_user.id != ADMIN_ID:
        try:
            await message.forward(chat_id=ADMIN_ID)
            await message.answer("✅ Hujjat / Xabaringiz qabul qilindi. Menejerimiz tez orada javob beradi!")
        except Exception as e:
            pass

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())