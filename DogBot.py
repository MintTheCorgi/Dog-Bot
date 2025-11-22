import telebot
from telebot import types
import requests
import schedule
import time
import threading
import os

# Инициализация бота с токеном из переменных окружения
BOT_TOKEN = os.getenv('BOT_TOKEN', 'your-token-here')  # для локального тестирования
bot = telebot.TeleBot(BOT_TOKEN)  # Создание экземпляра бота

# Словарь для хранения настроек расписания пользователей
user_schedules = {}

def get_random_dog():
    """Получает случайное изображение собаки с Dog CEO API"""
    try:
        # Отправка запроса к API для получения случайной собаки
        response = requests.get('https://dog.ceo/api/breeds/image/random')
        data = response.json()  # Парсинг JSON ответа
        return data['message']  # Возвращаем URL изображения
    except:
        return None  # Возвращаем None в случае ошибки

def send_scheduled_dog(chat_id):
    """Отправляет изображение собаки по расписанию"""
    dog_photo = get_random_dog()  # Получаем случайное изображение собаки
    if dog_photo:
        # Отправляем фото с подписью
        bot.send_photo(chat_id, dog_photo, caption="🐕 Ваша ежедневная доза счастья! 🐕")

def schedule_checker():
    """Фоновая функция для проверки и выполнения запланированных задач"""
    while True:
        schedule.run_pending()  # Проверяем и выполняем задачи по расписанию
        time.sleep(1)  # Пауза 1 секунда между проверками

# Запуск планировщика в отдельном потоке (демон)
schedule_thread = threading.Thread(target=schedule_checker, daemon=True)
schedule_thread.start()

@bot.message_handler(commands=['start'])
def start(message):
    """Обработчик команды /start - показывает начальное меню с выбором языка"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("🇷🇺 Русский")
    btn2 = types.KeyboardButton('🇬🇧 English')
    markup.add(btn1, btn2)
    bot.send_message(message.chat.id, "🇷🇺 Выберите язык / 🇬🇧 Choose your language", reply_markup=markup)

@bot.message_handler(content_types=['text'])
def handle_text(message):
    """Основной обработчик текстовых сообщений"""
    chat_id = message.chat.id

    # Обработка выбора русского языка
    if message.text == '🇷🇺 Русский':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton("👋 Поздороваться")
        btn2 = types.KeyboardButton("🐕 Случайная собака")
        btn3 = types.KeyboardButton("⏰ Настроить расписание")
        btn4 = types.KeyboardButton("❌ Отменить расписание")
        markup.add(btn1, btn2, btn3, btn4)
        bot.send_message(chat_id, "👋 Привет! Я твой помощник для снятия стресса и тревоги!", reply_markup=markup)

    # Обработка выбора английского языка
    elif message.text == '🇬🇧 English':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton("👋 Say hi")
        btn2 = types.KeyboardButton("🐕 Random dog")
        btn3 = types.KeyboardButton("⏰ Set schedule")
        btn4 = types.KeyboardButton("❌ Cancel schedule")
        markup.add(btn1, btn2, btn3, btn4)
        bot.send_message(chat_id, "👋 Hello! I am your assistant for relieving stress and anxiety!", reply_markup=markup)

    # Обработка приветствия на русском
    elif message.text == '👋 Поздороваться':
        bot.send_message(chat_id, "Привет! Рад тебя видеть! 😊\nНажми '🐕 Случайная собака' для фото собаки!")

    # Обработка приветствия на английском
    elif message.text == '👋 Say hi':
        bot.send_message(chat_id, "Hello! Nice to see you! 😊\nPress '🐕 Random dog' for a dog photo!")

    # Обработка запроса на отправку случайной собаки
    elif message.text == '🐕 Случайная собака' or message.text == '🐕 Random dog':
        bot.send_message(chat_id, "Ищу милую собачку... 🐕")
        dog_photo = get_random_dog()  # Получаем фото собаки
        if dog_photo:
            bot.send_photo(chat_id, dog_photo, caption="Вот ваша собачка! 🐶")
        else:
            bot.send_message(chat_id, "Не удалось загрузить фото собаки 😔")

    # Обработка настройки расписания
    elif message.text == '⏰ Настроить расписание' or message.text == '⏰ Set schedule':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton("🕘 Каждое утро (9:00)")
        btn2 = types.KeyboardButton("🕛 Каждый день (12:00)")
        btn3 = types.KeyboardButton("🕔 Каждый вечер (17:00)")
        btn4 = types.KeyboardButton("↩️ Назад")
        markup.add(btn1, btn2, btn3, btn4)

        # Отправка сообщения на соответствующем языке
        if message.text == '⏰ Настроить расписание':
            bot.send_message(chat_id, "Выберите время для автоматической отправки фото собак:", reply_markup=markup)
        else:
            bot.send_message(chat_id, "Choose time for automatic dog photos:", reply_markup=markup)

    # Обработка отмены расписания
    elif message.text == '❌ Отменить расписание' or message.text == '❌ Cancel schedule':
        # Очищаем все задачи расписания для данного пользователя
        schedule.clear(chat_id)
        # Удаляем пользователя из словаря расписаний
        if chat_id in user_schedules:
            del user_schedules[chat_id]

        # Подтверждение отмены на соответствующем языке
        if message.text == '❌ Отменить расписание':
            bot.send_message(chat_id, "✅ Расписание отменено")
        else:
            bot.send_message(chat_id, "✅ Schedule cancelled")

    # Установка расписания на утро 9:00
    elif message.text == '🕘 Каждое утро (9:00)':
        schedule.every().day.at("09:00").do(send_scheduled_dog, chat_id).tag(chat_id)
        user_schedules[chat_id] = "09:00"  # Сохраняем настройки пользователя
        bot.send_message(chat_id, "✅ Буду присылать собачек каждое утро в 9:00! 🌅")
        show_main_menu(chat_id, "ru")  # Возвращаем в главное меню

    # Установка расписания на день 12:00
    elif message.text == '🕛 Каждый день (12:00)':
        schedule.every().day.at("12:00").do(send_scheduled_dog, chat_id).tag(chat_id)
        user_schedules[chat_id] = "12:00"
        bot.send_message(chat_id, "✅ Буду присылать собачек каждый день в 12:00! ☀️")
        show_main_menu(chat_id, "ru")

    # Установка расписания на вечер 17:00
    elif message.text == '🕔 Каждый вечер (17:00)':
        schedule.every().day.at("17:00").do(send_scheduled_dog, chat_id).tag(chat_id)
        user_schedules[chat_id] = "17:00"
        bot.send_message(chat_id, "✅ Буду присылать собачек каждый вечер в 17:00! 🌇")
        show_main_menu(chat_id, "ru")

    # Обработка кнопки "Назад"
    elif message.text == '↩️ Назад':
        show_main_menu(chat_id, "ru")

def show_main_menu(chat_id, language):
    """Показывает главное меню на выбранном языке"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    # Создание меню на русском языке
    if language == "ru":
        btn1 = types.KeyboardButton("👋 Поздороваться")
        btn2 = types.KeyboardButton("🐕 Случайная собака")
        btn3 = types.KeyboardButton("⏰ Настроить расписание")
        btn4 = types.KeyboardButton("❌ Отменить расписание")
        markup.add(btn1, btn2, btn3, btn4)
        bot.send_message(chat_id, "Главное меню:", reply_markup=markup)
    # Создание меню на английском языке
    else:
        btn1 = types.KeyboardButton("👋 Say hi")
        btn2 = types.KeyboardButton("🐕 Random dog")
        btn3 = types.KeyboardButton("⏰ Set schedule")
        btn4 = types.KeyboardButton("❌ Cancel schedule")
        markup.add(btn1, btn2, btn3, btn4)
        bot.send_message(chat_id, "Main menu:", reply_markup=markup)

# Запуск бота
print("Бот запущен...")
bot.polling(none_stop=True, interval=0)
