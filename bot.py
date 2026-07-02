import telebot
import sqlite3
from telebot import types

TOKEN = "8983631381:AAE8zRISPeJfI3T2D59YSqdtOOqFACyl0PQ"
bot = telebot.TeleBot(TOKEN)

# Ko'p tilli matnlar lug'ati
TEXTS = {
    'uz': {
        'welcome': "Salom! Fayllarni saqlash botiga xush kelibsiz. Davom etish uchun quyidagilardan birini tanlang:",
        'reg': "Ro'yxatdan o'tish",
        'login': "Tizimga kirish",
        'enter_login': "Yangi login kiriting:",
        'enter_pass': "Endi parol kiriting:",
        'login_taken': "Bu login allaqachon band. Boshqa login kiriting:",
        'reg_success': "Muvaffaqiyatli ro'yxatdan o'tdingiz! Endi 'Tizimga kirish' tugmasini bosing.",
        'enter_your_login': "Loginingizni kiriting:",
        'enter_your_pass': "Parolingizni kiriting:",
        'wrong_auth': "Login yoki parol noto'g'ri. Qaytadan urinib ko'ring.",
        'auth_success': "Xush kelibsiz, {}! Endi menga istalgan rasm, video, audio yoki hujjat yuborishingiz mumkin, men ularni saqlab qo'yaman.",
        'view_files': "Fayllarimni ko'rish",
        'logout': "Chiqish",
        'logged_out': "Siz tizimdan chiqdingiz.",
        'please_login': "Iltimos, avval tizimga kiring!",
        'unknown_file': "Noma'lum",
        'saved': "✅ '{}' muvaffaqiyatli saqlandi!",
        'no_files': "Sizda hali saqlangan fayllar yo'q.",
        'your_files': "Sizning saqlangan fayllaringiz:",
        'error_file': "Faylni yuborishda xatolik: {}"
    },
    'ru': {
        'welcome': "Привет! Добро пожаловать в бот для хранения файлов. Выберите одно из следующих действий для продолжения:",
        'reg': "Регистрация",
        'login': "Войти в систему",
        'enter_login': "Введите новый логин:",
        'enter_pass': "Теперь введите пароль:",
        'login_taken': "Этот логин уже занят. Введите другой логин:",
        'reg_success': "Вы успешно зарегистрировались! Теперь нажмите кнопку 'Войти в систему'.",
        'enter_your_login': "Введите ваш логин:",
        'enter_your_pass': "Введите ваш пароль:",
        'wrong_auth': "Неверный логин или пароль. Попробуйте еще раз.",
        'auth_success': "Добро пожаловать, {}! Теперь вы можете отправлять мне любые фото, видео, аудио или документы, и я их сохраню.",
        'view_files': "Посмотреть мои файлы",
        'logout': "Выйти",
        'logged_out': "Вы вышли из системы.",
        'please_login': "Пожалуйста, сначала войдите в систему!",
        'unknown_file': "Неизвестно",
        'saved': "✅ '{}' успешно сохранено!",
        'no_files': "У вас еще нет сохраненных файлов.",
        'your_files': "Ваши сохраненные файлы:",
        'error_file': "Ошибка при отправке файла: {}"
    },
    'en': {
        'welcome': "Hello! Welcome to the file storage bot. Select one of the options below to continue:",
        'reg': "Register",
        'login': "Log In",
        'enter_login': "Enter a new username:",
        'enter_pass': "Now enter a password:",
        'login_taken': "This username is already taken. Enter another one:",
        'reg_success': "Successfully registered! Now click the 'Log In' button.",
        'enter_your_login': "Enter your username:",
        'enter_your_pass': "Enter your password:",
        'wrong_auth': "Incorrect username or password. Please try again.",
        'auth_success': "Welcome, {}! Now you can send me any photo, video, audio, or document, and I will save it.",
        'view_files': "View my files",
        'logout': "Log Out",
        'logged_out': "You have logged out.",
        'please_login': "Please log in first!",
        'unknown_file': "Unknown",
        'saved': "✅ '{}' successfully saved!",
        'no_files': "You don't have any saved files yet.",
        'your_files': "Your saved files:",
        'error_file': "Error sending file: {}"
    }
}

# Ma'lumotlar bazasini yaratish va sozlash
def init_db():
    conn = sqlite3.connect("save_bot.db")
    cursor = conn.cursor()
    # Foydalanuvchilar jadvali (til ustuni qo'shildi)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        login TEXT UNIQUE,
        password TEXT,
        lang TEXT DEFAULT 'uz'
    )
    """)
    # Fayllar jadvali
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        file_id TEXT,
        file_name TEXT,
        file_type TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    conn.commit()
    conn.close()

init_db()

user_sessions = {}  # {chat_id: user_id}
user_langs = {}     # {chat_id: lang_code}

def get_lang(chat_id):
    return user_langs.get(chat_id, 'uz')

def main_keyboard(lang):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton(TEXTS[lang]['reg'])
    btn2 = types.KeyboardButton(TEXTS[lang]['login'])
    markup.add(btn1, btn2)
    return markup

def session_keyboard(lang):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton(TEXTS[lang]['view_files'])
    btn2 = types.KeyboardButton(TEXTS[lang]['logout'])
    markup.add(btn1, btn2)
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn_uz = types.InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="lang_uz")
    btn_ru = types.InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")
    btn_en = types.InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")
    markup.add(btn_uz, btn_ru, btn_en)
    bot.send_message(message.chat.id, "Please select your language / Илтимос, тилни танlang / Пожалуйста, выберите язык:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("lang_"))
def set_language(call):
    lang = call.data.split("_")[1]
    user_langs[call.message.chat.id] = lang
    bot.delete_message(call.message.chat.id, call.message.message_id)
    bot.send_message(call.message.chat.id, TEXTS[lang]['welcome'], reply_markup=main_keyboard(lang))

@bot.message_handler(func=lambda message: message.text in [TEXTS['uz']['reg'], TEXTS['ru']['reg'], TEXTS['en']['reg']])
def register_start(message):
    lang = get_lang(message.chat.id)
    bot.send_message(message.chat.id, TEXTS[lang]['enter_login'])
    bot.register_next_step_handler(message, get_reg_login)

def get_reg_login(message):
    lang = get_lang(message.chat.id)
    login = message.text.strip()
    conn = sqlite3.connect("save_bot.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users 
