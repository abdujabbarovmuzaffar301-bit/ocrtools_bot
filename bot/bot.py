import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import json
from PIL import Image
import pytesseract
import io
import requests
from gtts import gTTS
import speech_recognition as sr
from pydub import AudioSegment

# Logging sozlamalari
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Foydalanuvchi ma'lumotlarini saqlash uchun
user_data_store = {}

# Tarjimalar
TRANSLATIONS = {
    'en': {
        'welcome': '👋 Welcome to Tools Bot!\n\nPlease select your language:',
        'language_selected': '✅ Language set to English',
        'subscribe_required': '⚠️ To use this bot, please subscribe to our channel first:',
        'subscribe_button': '📢 Subscribe to Channel',
        'check_subscription': '✔️ Check Subscription',
        'not_subscribed': '❌ You are not subscribed yet. Please subscribe and try again.',
        'main_menu': '🏠 Main Menu\n\nChoose a tool:',
        'tools': '🛠 Tools',
        'profile': '👤 Profile',
        'settings': '⚙️ Settings',
        'image_to_text': '📷➡️📝 Image to Text',
        'text_to_speech': '📝➡️🔊 Text to Speech',
        'speech_to_text': '🎤➡️📝 Speech to Text',
        'pdf_to_text': '📄➡️📝 PDF to Text',
        'image_converter': '🖼 Image Converter',
        'qr_generator': '🔲 QR Code Generator',
        'back': '🔙 Back',
        'send_image': '📷 Please send an image',
        'send_text': '📝 Please send text',
        'send_audio': '🎤 Please send audio/voice message',
        'processing': '⏳ Processing...',
        'error': '❌ Error occurred. Please try again.',
        'profile_info': '👤 Profile Info\n\n🆔 User ID: {user_id}\n👤 Username: @{username}\n🌐 Language: {language}\n📅 Member since: {date}',
        'change_language': '🌐 Change Language',
    },
    'ru': {
        'welcome': '👋 Добро пожаловать в Tools Bot!\n\nПожалуйста, выберите язык:',
        'language_selected': '✅ Язык установлен на Русский',
        'subscribe_required': '⚠️ Чтобы использовать бота, подпишитесь на наш канал:',
        'subscribe_button': '📢 Подписаться на канал',
        'check_subscription': '✔️ Проверить подписку',
        'not_subscribed': '❌ Вы еще не подписались. Пожалуйста, подпишитесь и попробуйте снова.',
        'main_menu': '🏠 Главное меню\n\nВыберите инструмент:',
        'tools': '🛠 Инструменты',
        'profile': '👤 Профиль',
        'settings': '⚙️ Настройки',
        'image_to_text': '📷➡️📝 Изображение в текст',
        'text_to_speech': '📝➡️🔊 Текст в речь',
        'speech_to_text': '🎤➡️📝 Речь в текст',
        'pdf_to_text': '📄➡️📝 PDF в текст',
        'image_converter': '🖼 Конвертер изображений',
        'qr_generator': '🔲 Генератор QR-кода',
        'back': '🔙 Назад',
        'send_image': '📷 Пожалуйста, отправьте изображение',
        'send_text': '📝 Пожалуйста, отправьте текст',
        'send_audio': '🎤 Пожалуйста, отправьте аудио/голосовое сообщение',
        'processing': '⏳ Обработка...',
        'error': '❌ Произошла ошибка. Пожалуйста, попробуйте снова.',
        'profile_info': '👤 Информация профиля\n\n🆔 ID: {user_id}\n👤 Имя: @{username}\n🌐 Язык: {language}\n📅 Дата регистрации: {date}',
        'change_language': '🌐 Изменить язык',
    },
    'uz': {
        'welcome': '👋 Tools Botga xush kelibsiz!\n\nIltimos, tilni tanlang:',
        'language_selected': '✅ Til O\'zbek tiliga o\'zgartirildi',
        'subscribe_required': '⚠️ Botdan foydalanish uchun avval kanalimizga obuna bo\'ling:',
        'subscribe_button': '📢 Kanalga obuna bo\'lish',
        'check_subscription': '✔️ Obunani tekshirish',
        'not_subscribed': '❌ Siz hali obuna bo\'lmadingiz. Iltimos, obuna bo\'ling va qayta urinib ko\'ring.',
        'main_menu': '🏠 Asosiy menyu\n\nQuralni tanlang:',
        'tools': '🛠 Qurollar',
        'profile': '👤 Profil',
        'settings': '⚙️ Sozlamalar',
        'image_to_text': '📷➡️📝 Rasmdan matn',
        'text_to_speech': '📝➡️🔊 Matndan ovoz',
        'speech_to_text': '🎤➡️📝 Ovozdan matn',
        'pdf_to_text': '📄➡️📝 PDFdan matn',
        'image_converter': '🖼 Rasm konvertor',
        'qr_generator': '🔲 QR kod yaratuvchi',
        'back': '🔙 Orqaga',
        'send_image': '📷 Iltimos, rasm yuboring',
        'send_text': '📝 Iltimos, matn yuboring',
        'send_audio': '🎤 Iltimos, audio/ovozli xabar yuboring',
        'processing': '⏳ Qayta ishlanmoqda...',
        'error': '❌ Xatolik yuz berdi. Qayta urinib ko\'ring.',
        'profile_info': '👤 Profil ma\'lumotlari\n\n🆔 Foydalanuvchi ID: {user_id}\n👤 Username: @{username}\n🌐 Til: {language}\n📅 A\'zo bo\'lgan sana: {date}',
        'change_language': '🌐 Tilni o\'zgartirish',
    },
    'es': {
        'welcome': '👋 ¡Bienvenido a Tools Bot!\n\nPor favor, seleccione su idioma:',
        'language_selected': '✅ Idioma establecido a Español',
        'subscribe_required': '⚠️ Para usar este bot, primero suscríbete a nuestro canal:',
        'subscribe_button': '📢 Suscribirse al canal',
        'check_subscription': '✔️ Verificar suscripción',
        'not_subscribed': '❌ Aún no estás suscrito. Por favor suscríbete e intenta de nuevo.',
        'main_menu': '🏠 Menú Principal\n\nElige una herramienta:',
        'tools': '🛠 Herramientas',
        'profile': '👤 Perfil',
        'settings': '⚙️ Configuración',
        'image_to_text': '📷➡️📝 Imagen a Texto',
        'text_to_speech': '📝➡️🔊 Texto a Voz',
        'speech_to_text': '🎤➡️📝 Voz a Texto',
        'pdf_to_text': '📄➡️📝 PDF a Texto',
        'image_converter': '🖼 Conversor de Imágenes',
        'qr_generator': '🔲 Generador de Código QR',
        'back': '🔙 Atrás',
        'send_image': '📷 Por favor envía una imagen',
        'send_text': '📝 Por favor envía texto',
        'send_audio': '🎤 Por favor envía audio/mensaje de voz',
        'processing': '⏳ Procesando...',
        'error': '❌ Ocurrió un error. Por favor intenta de nuevo.',
        'profile_info': '👤 Información de Perfil\n\n🆔 ID: {user_id}\n👤 Usuario: @{username}\n🌐 Idioma: {language}\n📅 Miembro desde: {date}',
        'change_language': '🌐 Cambiar idioma',
    },
    'ar': {
        'welcome': '👋 مرحبًا بك في Tools Bot!\n\nالرجاء اختيار لغتك:',
        'language_selected': '✅ تم تعيين اللغة إلى العربية',
        'subscribe_required': '⚠️ لاستخدام هذا البوت، يرجى الاشتراك في قناتنا أولاً:',
        'subscribe_button': '📢 اشترك في القناة',
        'check_subscription': '✔️ تحقق من الاشتراك',
        'not_subscribed': '❌ لم تشترك بعد. يرجى الاشتراك والمحاولة مرة أخرى.',
        'main_menu': '🏠 القائمة الرئيسية\n\nاختر أداة:',
        'tools': '🛠 الأدوات',
        'profile': '👤 الملف الشخصي',
        'settings': '⚙️ الإعدادات',
        'image_to_text': '📷➡️📝 صورة إلى نص',
        'text_to_speech': '📝➡️🔊 نص إلى كلام',
        'speech_to_text': '🎤➡️📝 كلام إلى نص',
        'pdf_to_text': '📄➡️📝 PDF إلى نص',
        'image_converter': '🖼 محول الصور',
        'qr_generator': '🔲 مولد رمز QR',
        'back': '🔙 رجوع',
        'send_image': '📷 يرجى إرسال صورة',
        'send_text': '📝 يرجى إرسال نص',
        'send_audio': '🎤 يرجى إرسال رسالة صوتية/صوت',
        'processing': '⏳ جاري المعالجة...',
        'error': '❌ حدث خطأ. يرجى المحاولة مرة أخرى.',
        'profile_info': '👤 معلومات الملف الشخصي\n\n🆔 المعرف: {user_id}\n👤 اسم المستخدم: @{username}\n🌐 اللغة: {language}\n📅 عضو منذ: {date}',
        'change_language': '🌐 تغيير اللغة',
    },
    'tr': {
        'welcome': '👋 Tools Bot\'a hoş geldiniz!\n\nLütfen dilinizi seçin:',
        'language_selected': '✅ Dil Türkçe olarak ayarlandı',
        'subscribe_required': '⚠️ Bu botu kullanmak için lütfen önce kanalımıza abone olun:',
        'subscribe_button': '📢 Kanala Abone Ol',
        'check_subscription': '✔️ Aboneliği Kontrol Et',
        'not_subscribed': '❌ Henüz abone olmadınız. Lütfen abone olun ve tekrar deneyin.',
        'main_menu': '🏠 Ana Menü\n\nBir araç seçin:',
        'tools': '🛠 Araçlar',
        'profile': '👤 Profil',
        'settings': '⚙️ Ayarlar',
        'image_to_text': '📷➡️📝 Resimden Metne',
        'text_to_speech': '📝➡️🔊 Metinden Sese',
        'speech_to_text': '🎤➡️📝 Sesten Metne',
        'pdf_to_text': '📄➡️📝 PDF\'den Metne',
        'image_converter': '🖼 Resim Dönüştürücü',
        'qr_generator': '🔲 QR Kod Oluşturucu',
        'back': '🔙 Geri',
        'send_image': '📷 Lütfen bir resim gönderin',
        'send_text': '📝 Lütfen metin gönderin',
        'send_audio': '🎤 Lütfen ses/sesli mesaj gönderin',
        'processing': '⏳ İşleniyor...',
        'error': '❌ Bir hata oluştu. Lütfen tekrar deneyin.',
        'profile_info': '👤 Profil Bilgileri\n\n🆔 Kullanıcı ID: {user_id}\n👤 Kullanıcı adı: @{username}\n🌐 Dil: {language}\n📅 Üyelik tarihi: {date}',
        'change_language': '🌐 Dili Değiştir',
    },
    'de': {
        'welcome': '👋 Willkommen bei Tools Bot!\n\nBitte wählen Sie Ihre Sprache:',
        'language_selected': '✅ Sprache auf Deutsch gesetzt',
        'subscribe_required': '⚠️ Um diesen Bot zu nutzen, abonnieren Sie bitte zuerst unseren Kanal:',
        'subscribe_button': '📢 Kanal abonnieren',
        'check_subscription': '✔️ Abonnement prüfen',
        'not_subscribed': '❌ Sie haben noch nicht abonniert. Bitte abonnieren Sie und versuchen Sie es erneut.',
        'main_menu': '🏠 Hauptmenü\n\nWählen Sie ein Tool:',
        'tools': '🛠 Werkzeuge',
        'profile': '👤 Profil',
        'settings': '⚙️ Einstellungen',
        'image_to_text': '📷➡️📝 Bild zu Text',
        'text_to_speech': '📝➡️🔊 Text zu Sprache',
        'speech_to_text': '🎤➡️📝 Sprache zu Text',
        'pdf_to_text': '📄➡️📝 PDF zu Text',
        'image_converter': '🖼 Bildkonverter',
        'qr_generator': '🔲 QR-Code-Generator',
        'back': '🔙 Zurück',
        'send_image': '📷 Bitte senden Sie ein Bild',
        'send_text': '📝 Bitte senden Sie Text',
        'send_audio': '🎤 Bitte senden Sie Audio/Sprachnachricht',
        'processing': '⏳ Wird bearbeitet...',
        'error': '❌ Ein Fehler ist aufgetreten. Bitte versuchen Sie es erneut.',
        'profile_info': '👤 Profilinformationen\n\n🆔 Benutzer-ID: {user_id}\n👤 Benutzername: @{username}\n🌐 Sprache: {language}\n📅 Mitglied seit: {date}',
        'change_language': '🌐 Sprache ändern',
    }
}

# Kanal konfiguratsiyasi (o'zingizning kanal username ini kiriting)
CHANNEL_USERNAME = "@orctools_news"  # Masalan: @mytoolschannel
CHANNEL_ID = -1003504483198  # Kanal ID raqami

def get_user_language(user_id):
    """Foydalanuvchi tilini olish"""
    return user_data_store.get(user_id, {}).get('language', 'en')

def get_text(user_id, key):
    """Tarjimani olish"""
    lang = get_user_language(user_id)
    return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)

async def check_subscription(user_id, context):
    """Foydalanuvchi obunani tekshirish"""
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

def get_language_keyboard():
    """Til tanlash klaviaturasi"""
    keyboard = [
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
         InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇺🇿 O'zbek", callback_data="lang_uz"),
         InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es")],
        [InlineKeyboardButton("🇸🇦 العربية", callback_data="lang_ar"),
         InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr")],
        [InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_subscription_keyboard(user_id):
    """Obuna klaviaturasi"""
    keyboard = [
        [InlineKeyboardButton(get_text(user_id, 'subscribe_button'), url=f"https://t.me/{CHANNEL_USERNAME[1:]}")],
        [InlineKeyboardButton(get_text(user_id, 'check_subscription'), callback_data="check_sub")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_main_keyboard(user_id):
    """Asosiy klaviatura"""
    keyboard = [
        [KeyboardButton(get_text(user_id, 'tools'))],
        [KeyboardButton(get_text(user_id, 'profile')), KeyboardButton(get_text(user_id, 'settings'))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_tools_keyboard(user_id):
    """Tools klaviaturasi"""
    keyboard = [
        [InlineKeyboardButton(get_text(user_id, 'image_to_text'), callback_data="tool_img2txt")],
        [InlineKeyboardButton(get_text(user_id, 'text_to_speech'), callback_data="tool_txt2speech")],
        [InlineKeyboardButton(get_text(user_id, 'speech_to_text'), callback_data="tool_speech2txt")],
        [InlineKeyboardButton(get_text(user_id, 'pdf_to_text'), callback_data="tool_pdf2txt")],
        [InlineKeyboardButton(get_text(user_id, 'image_converter'), callback_data="tool_imgconv")],
        [InlineKeyboardButton(get_text(user_id, 'qr_generator'), callback_data="tool_qr")],
        [InlineKeyboardButton(get_text(user_id, 'back'), callback_data="back_main")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start buyrug'i"""
    user_id = update.effective_user.id
    
    # Yangi foydalanuvchi uchun til tanlash
    if user_id not in user_data_store:
        user_data_store[user_id] = {
            'language': 'en',
            'username': update.effective_user.username or 'Unknown',
            'join_date': update.message.date.strftime('%Y-%m-%d')
        }
        await update.message.reply_text(
            TRANSLATIONS['en']['welcome'],
            reply_markup=get_language_keyboard()
        )
    else:
        # Obunani tekshirish
        is_subscribed = await check_subscription(user_id, context)
        if not is_subscribed:
            await update.message.reply_text(
                get_text(user_id, 'subscribe_required'),
                reply_markup=get_subscription_keyboard(user_id)
            )
        else:
            await update.message.reply_text(
                get_text(user_id, 'main_menu'),
                reply_markup=get_main_keyboard(user_id)
            )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Callback query handler"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    # Til tanlash
    if data.startswith('lang_'):
        lang_code = data.split('_')[1]
        if user_id not in user_data_store:
            user_data_store[user_id] = {
                'username': query.from_user.username or 'Unknown',
                'join_date': query.message.date.strftime('%Y-%m-%d')
            }
        user_data_store[user_id]['language'] = lang_code
        
        await query.edit_message_text(get_text(user_id, 'language_selected'))
        
        # Obunani tekshirish
        is_subscribed = await check_subscription(user_id, context)
        if not is_subscribed:
            await query.message.reply_text(
                get_text(user_id, 'subscribe_required'),
                reply_markup=get_subscription_keyboard(user_id)
            )
        else:
            await query.message.reply_text(
                get_text(user_id, 'main_menu'),
                reply_markup=get_main_keyboard(user_id)
            )
    
    # Obunani tekshirish
    elif data == 'check_sub':
        is_subscribed = await check_subscription(user_id, context)
        if is_subscribed:
            await query.edit_message_text(get_text(user_id, 'main_menu'))
            await query.message.reply_text(
                get_text(user_id, 'main_menu'),
                reply_markup=get_main_keyboard(user_id)
            )
        else:
            await query.answer(get_text(user_id, 'not_subscribed'), show_alert=True)
    
    # Toolsni tanlash
    elif data.startswith('tool_'):
        context.user_data['current_tool'] = data
        tool_messages = {
            'tool_img2txt': 'send_image',
            'tool_txt2speech': 'send_text',
            'tool_speech2txt': 'send_audio',
            'tool_pdf2txt': 'send_image',
            'tool_imgconv': 'send_image',
            'tool_qr': 'send_text'
        }
        await query.edit_message_text(get_text(user_id, tool_messages.get(data, 'send_image')))
    
    # Orqaga
    elif data == 'back_main':
        await query.edit_message_text(get_text(user_id, 'main_menu'))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xabarlarni qayta ishlash"""
    user_id = update.effective_user.id
    text = update.message.text
    
    # Obunani tekshirish
    is_subscribed = await check_subscription(user_id, context)
    if not is_subscribed:
        await update.message.reply_text(
            get_text(user_id, 'subscribe_required'),
            reply_markup=get_subscription_keyboard(user_id)
        )
        return
    
    # Tugmalar
    if text == get_text(user_id, 'tools'):
        await update.message.reply_text(
            get_text(user_id, 'main_menu'),
            reply_markup=get_tools_keyboard(user_id)
        )
    elif text == get_text(user_id, 'profile'):
        profile_text = get_text(user_id, 'profile_info').format(
            user_id=user_id,
            username=user_data_store.get(user_id, {}).get('username', 'Unknown'),
            language=get_user_language(user_id).upper(),
            date=user_data_store.get(user_id, {}).get('join_date', 'Unknown')
        )
        await update.message.reply_text(profile_text)
    elif text == get_text(user_id, 'settings'):
        keyboard = [
            [InlineKeyboardButton(get_text(user_id, 'change_language'), callback_data="change_lang")]
        ]
        await update.message.reply_text(
            get_text(user_id, 'settings'),
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Rasmlarni qayta ishlash"""
    user_id = update.effective_user.id
    current_tool = context.user_data.get('current_tool')
    
    if current_tool == 'tool_img2txt':
        await update.message.reply_text(get_text(user_id, 'processing'))
        try:
            # Rasmni yuklash
            photo_file = await update.message.photo[-1].get_file()
            photo_bytes = await photo_file.download_as_bytearray()
            
            # OCR
            image = Image.open(io.BytesIO(photo_bytes))
            text = pytesseract.image_to_string(image)
            
            if text.strip():
                await update.message.reply_text(f"📝 Extracted Text:\n\n{text}")
            else:
                await update.message.reply_text("❌ No text found in image")
        except Exception as e:
            logger.error(f"Error in image_to_text: {e}")
            await update.message.reply_text(get_text(user_id, 'error'))

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xatolarni qayta ishlash"""
    logger.error(f"Update {update} caused error {context.error}")

def main():
    """Botni ishga tushirish"""
    # Token
    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is not set!")
    
    # Application yaratish
    application = Application.builder().token(TOKEN).build()
    
    # Handlerlar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_error_handler(error_handler)
    
    # Botni ishga tushirish
    logger.info("Bot started!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()