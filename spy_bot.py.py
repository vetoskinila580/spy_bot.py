import telebot
from telebot import types
import random
import json
from datetime import datetime, timedelta

TOKEN = '8063435663:AAEuL6P692pe63K3HHlknXi0mZhQyJOVG4E'
bot = telebot.TeleBot(TOKEN)

CARDS_LIST = [
    "Лучницы", "Летучие мыши", "Бандитка", "Варвары", "Ведьма", "Гигант",
    "Гигантский скелет", "Банда гоблинов", "Гоблин-гигант", "Гоблин с дротиками",
    "Дух электричества", "Дух огня", "Огненный-дракон", "Мини-П.Е.К.К.А.", "П.Е.К.К.А.",
    "Ночная ведьма", "Охотник", "Принц", "Принцесса", "Рыцарь", "Скелеты",
    "Скелетная армия", "Скелетные драконы", "Ведьма с мышами", "Электродракон",
    "Электродух", "Мушкетёрша", "Шахтёр", "Подрывник", "Ледяной дух", "Маг",
    "Ледяной колдун", "Шар", "Целительница", "Эликсирный-голем", "Электрогигант",
    "Стражи", "Наездница на баране", "Королевский призрак", "Королевские кабанчики",
    "Всадник на кабане (Хог)", "Бочка со скелетами", "Королева-лучниц", "Скелетный король",
    "Монах", "Маленький принц", "Голблинштейн", "Шустрый Шахтёр", "Стрелы",
    "Варварская бочка", "Землетрясение", "Огненный шар", "Заморозка", "Гигантский снежок",
    "Молния", "Яд", "Ракета", "Королевская почта", "Бревно", "Торнадо", "Разряд",
    "Клон", "Ярость", "Башня-бомбежка", "Адская -башня", "Клетка с гоблином",
    "Сборщик эликсира", "Мортира", "Пушка", "Тесла", "Печь", "Лоза", "Золотой рыцарь",
    "Бездна", "Эль Примо", "Спарки", "Громовержец", "Элитные варвары",
    "Хижина с гоблинами", "Хижина варваров", "3 Мушкетера", "Голем", "Ледяной голем",
    "Темный принц", "Арбалет", "Надгробие", "Кладбище", "Заклинание гоблинов",
    "Гоблины", "Гоблины-копейщики", "Магический лучник",
    "Подозрительный куст", "Бочка с гоблинами", "Королевский гигант", "Дровосек",
    "Электродракон"
]

# Хранилище игр
games = {}

def generate_game_id():
    """Генерация уникального ID игры."""
    import string
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def get_secret_mode():
    """Случайно выбирает секретный режим игры."""
    rand = random.random()
    if rand < 0.6:
        return "normal"  # 1 шпион, одна карта
    elif rand < 0.8:
        return "double_spy"  # 2 шпиона, одна карта
    elif rand < 0.9:
        return "all_spies"  # все шпионы, одна карта
    else:
        return "all_different"  # все мирные, разные карты

def distribute_roles(game_id):
    """Распределяет роли и карты согласно секретному режиму."""
    game = games[game_id]
    players = game['players']
    mode = game['mode']
    
    # Определяем количество шпионов
    if mode == "normal":
        spy_count = 1
    elif mode == "double_spy":
        spy_count = 2
    elif mode == "all_spies":
        spy_count = len(players)
    else:  # all_different
        spy_count = 0
    
    # Выбираем шпионов
    if spy_count > 0:
        spies = random.sample(list(players.keys()), spy_count)
    else:
        spies = []
    
    # Выбираем общую карту (если нужна)
    common_card = None
    if mode != "all_different" and spy_count < len(players):
        common_card = random.choice(CARDS_LIST)
    
    # Распределяем роли и карты
    for user_id, data in players.items():
        if user_id in spies:
            # Шпион
            players[user_id]['role'] = 'шпион'
            players[user_id]['card'] = None
            players[user_id]['is_spy'] = True
        else:
            # Мирный игрок
            players[user_id]['role'] = 'мирный'
            players[user_id]['is_spy'] = False
            
            if mode == "all_different":
                # У каждого своя карта
                players[user_id]['card'] = random.choice(CARDS_LIST)
                players[user_id]['personal_card'] = True
            else:
                # Общая карта для всех мирных
                players[user_id]['card'] = common_card
                players[user_id]['personal_card'] = False
    
    # Сохраняем секретную информацию (только для итогов)
    game['secret_info'] = {
        'mode': mode,
        'spies': spies,
        'spy_count': spy_count,
        'common_card': common_card if mode != "all_different" else "РАЗНЫЕ КАРТЫ",
        'spy_names': [players[spy_id]['name'] for spy_id in spies] if spies else []
    }

@bot.message_handler(commands=['start'])
def start(message):
    """Обработчик команды /start."""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('🎮 Создать игру')
    btn2 = types.KeyboardButton('❓ Помощь')
    markup.add(btn1, btn2)
    
    bot.send_message(
        message.chat.id,
        f"Привет, {message.from_user.first_name}! Я бот для игры в Шпиона Clash Royal.\n\n"
        "🎲 *Секретные режимы:*\n"
        "• Может быть 1, 2 или много шпионов\n"
        "• Может у всех быть одна карта или у каждого своя\n"
        "• Никто не знает режим до конца игры!\n\n"
        "🎯 *Цель:*\n"
        "• Мирные: найти шпиона\n"
        "• Шпион: выведать карту\n\n"
        "Используйте кнопки ниже для управления.",
        parse_mode='Markdown',
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: message.text == '❓ Помощь')
def help_command(message):
    """Показывает справку."""
    help_text = (
        "🎮 *Как играть?*\n\n"
        "1. *Создатель игры* нажимает 'Создать игру'\n"
        "2. *Игроки* присоединяются по ID через 'Присоединиться к игре'\n"
        "3. Создатель начинает игру\n"
        "4. Все получают свои роли:\n"
        "   • Мирные: видят карту\n"
        "   • Шпионы: не видят карту\n\n"
        "💬 *Обсуждение:*\n"
        "• Обсуждайте карту, не называя её прямо\n"
        "• Шпион пытается выведать карту\n"
        "• Мирные ищут шпиона по неловким вопросам\n\n"
        "🗳 *Голосование:*\n"
        "• Любой игрок может начать голосование\n"
        "• Голосуйте за подозреваемого\n"
        "• Если шпион найден - игра заканчивается\n\n"
        "⚠️ *Секреты:*\n"
        "• Может быть 1, 2 или ВСЕ шпионы\n"
        "• У мирных может быть одна карта или у каждого своя\n"
        "• Это узнается только в конце игры!"
    )
    bot.send_message(message.chat.id, help_text, parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text == '🎮 Создать игру')
def create_game(message):
    """Создает новую игру."""
    user_id = message.from_user.id
    game_id = generate_game_id()
    
    games[game_id] = {
        'creator': user_id,
        'players': {user_id: {'name': message.from_user.first_name, 'voted': None}},
        'started': False,
        'voting': False,
        'votes': {},
        'secret_info': None,  # Будет заполнено после распределения
        'end_time': None,
        'revealed': False  # Были ли раскрыты результаты
    }
    
    markup = types.InlineKeyboardMarkup()
    join_btn = types.InlineKeyboardButton(
        f"Присоединиться к игре {game_id}", 
        callback_data=f"join_{game_id}"
    )
    start_btn = types.InlineKeyboardButton(
        "▶️ Начать игру", 
        callback_data=f"start_{game_id}"
    )
    markup.add(join_btn)
    markup.add(start_btn)
    
    bot.send_message(
        message.chat.id,
        f"🎮 *Игра создана!*\n\n"
        f"ID: `{game_id}`\n"
        f"Создатель: {message.from_user.first_name}\n"
        f"Игроков: 1\n\n"
        f"📤 *Действия:*\n"
        f"1. Отправьте игрокам ID игры\n"
        f"2. Игроки нажимают 'Присоединиться к игре'\n"
        f"3. Когда все готовы - 'Начать игру'",
        parse_mode='Markdown',
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: message.text == '🔍 Присоединиться к игре')
def join_prompt(message):
    """Запрос ID игры для присоединения."""
    msg = bot.send_message(message.chat.id, "✏️ Введите ID игры:")
    bot.register_next_step_handler(msg, process_join)

def process_join(message):
    """Обрабатывает присоединение к игре."""
    game_id = message.text.strip().upper()
    
    if game_id not in games:
        bot.send_message(message.chat.id, "❌ Игра не найдена. Проверьте ID.")
        return
    
    game = games[game_id]
    user_id = message.from_user.id
    
    if user_id in game['players']:
        bot.send_message(message.chat.id, "⚠️ Вы уже в игре!")
        return
    
    if game['started']:
        bot.send_message(message.chat.id, "❌ Игра уже началась!")
        return
    
    # Добавляем игрока
    game['players'][user_id] = {
        'name': message.from_user.first_name,
        'voted': None
    }
    
    # Уведомляем создателя
    bot.send_message(
        game['creator'],
        f"✅ {message.from_user.first_name} присоединился!\n"
        f"Теперь игроков: {len(game['players'])}"
    )
    
    # Уведомляем игрока
    bot.send_message(
        message.chat.id,
        f"✅ Вы в игре {game_id}!\n"
        f"Ожидайте начала..."
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('join_'))
def join_via_button(call):
    """Присоединение через inline-кнопку."""
    game_id = call.data.split('_')[1]
    
    if game_id not in games:
        bot.answer_callback_query(call.id, "❌ Игра не найдена!")
        return
    
    game = games[game_id]
    user_id = call.from_user.id
    
    if user_id in game['players']:
        bot.answer_callback_query(call.id, "⚠️ Вы уже в игре!")
        return
    
    if game['started']:
        bot.answer_callback_query(call.id, "❌ Игра уже началась!")
        return
    
    # Добавляем игрока
    game['players'][user_id] = {
        'name': call.from_user.first_name,
        'voted': None
    }
    
    # Обновляем сообщение
    players_list = "\n".join([f"• {p['name']}" for p in game['players'].values()])
    
    markup = types.InlineKeyboardMarkup()
    join_btn = types.InlineKeyboardButton(
        f"➕ Присоединиться ({game_id})", 
        callback_data=f"join_{game_id}"
    )
    start_btn = types.InlineKeyboardButton(
        "▶️ Начать игру", 
        callback_data=f"start_{game_id}"
    )
    markup.add(join_btn)
    markup.add(start_btn)
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"🎮 *Игра {game_id}*\n\n"
             f"👥 Игроков: {len(game['players'])}\n"
             f"📋 Список:\n{players_list}\n\n"
             f"🔄 Ждём остальных...",
        parse_mode='Markdown',
        reply_markup=markup
    )
    
    bot.answer_callback_query(call.id, "✅ Вы присоединились!")

@bot.callback_query_handler(func=lambda call: call.data.startswith('start_'))
def start_game(call):
    """Начинает игру."""
    game_id = call.data.split('_')[1]
    
    if game_id not in games:
        bot.answer_callback_query(call.id, "❌ Игра не найдена!")
        return
    
    game = games[game_id]
    user_id = call.from_user.id
    
    if user_id != game['creator']:
        bot.answer_callback_query(call.id, "❌ Только создатель может начать игру!")
        return
    
    if len(game['players']) < 3:
        bot.answer_callback_query(call.id, "❌ Нужно минимум 3 игрока!")
        return
    
    if game['started']:
        bot.answer_callback_query(call.id, "❌ Игра уже началась!")
        return
    
    # Начинаем игру
    game['started'] = True
    game['mode'] = get_secret_mode()
    
    # Распределяем роли
    distribute_roles(game_id)
    
    # Отправляем сообщения игрокам (ТОЛЬКО ИХ РОЛИ)
    for player_id, player_data in game['players'].items():
        role = player_data['role']
        
        if role == 'шпион':
            message_text = (
                "🎭 *ВЫ ШПИОН!*\n\n"
                "⚠️ *Ваша задача:*\n"
                "• Вы не знаете карту\n"
                "• Попытайтесь выведать её у других\n"
                "• Не показывайте, что вы шпион\n\n"
                "🔮 *Секрет:*\n"
                "• Вы не знаете, сколько шпионов всего\n"
                "• Может быть 1, 2 или даже ВСЕ шпионы!\n\n"
                "💬 *Совет:*\n"
                "Задавайте общие вопросы о карте:\n"
                "«Эта карта дорогая по эликсиру?»\n"
                "«Она летающая или наземная?»\n"
                "«Часто встречается в аренах?»"
            )
        else:  # Мирный игрок
            card = player_data['card']
            message_text = (
                f"✅ *ВЫ МИРНЫЙ ИГРОК!*\n\n"
                f"🎴 *Ваша карта:* *{card}*\n\n"
                f"⚠️ *Ваша задача:*\n"
                f"• Обсуждайте карту, не называя её прямо\n"
                f"• Найдите шпиона по странным вопросам\n"
                f"• Защищайте свою карту\n\n"
                f"🔮 *Секрет:*\n"
                f"• Вы не знаете, одинаковая карта у всех или у каждого своя\n"
                f"• Может быть 1, 2 или много шпионов!\n\n"
                f"💬 *Совет:*\n"
                f"Описывайте карту косвенно:\n"
                f"«Моя карта появляется из сундуков часто»\n"
                f"«Она хорошо сочетается с заклинаниями»\n"
                f"«Против неё сложно защищаться»"
            )
        
        # Добавляем кнопку голосования
        markup = types.InlineKeyboardMarkup()
        vote_btn = types.InlineKeyboardButton(
            "🗳 Начать голосование", 
            callback_data=f"vote_{game_id}"
        )
        markup.add(vote_btn)
        
        bot.send_message(player_id, message_text, parse_mode='Markdown', reply_markup=markup)
    
    # Сообщение для создателя (БЕЗ ИНФОРМАЦИИ О ШПИОНАХ)
    creator_text = (
        f"🎮 *Игра началась!*\n\n"
        f"👥 Игроков: {len(game['players'])}\n"
        f"⏱ Время: 5 минут\n\n"
        f"📢 Все игроки получили свои роли.\n"
        f"🔮 *Секретный режим активен!*\n\n"
        f"⚡ *Даже вы не знаете:*\n"
        f"• Сколько шпионов\n"
        f"• Одинаковые карты или разные\n"
        f"• Кто шпион\n\n"
        f"🎯 Играйте и узнайте в конце!"
    )
    
    # Кнопки для создателя
    markup = types.InlineKeyboardMarkup()
    end_btn = types.InlineKeyboardButton(
        "🛑 Завершить игру", 
        callback_data=f"end_{game_id}"
    )
    reveal_btn = types.InlineKeyboardButton(
        "🔍 Показать результаты", 
        callback_data=f"reveal_{game_id}"
    )
    markup.add(end_btn, reveal_btn)
    
    bot.send_message(game['creator'], creator_text, parse_mode='Markdown', reply_markup=markup)
    
    # Устанавливаем таймер
    game['end_time'] = datetime.now() + timedelta(minutes=5)
    
    bot.answer_callback_query(call.id, "✅ Игра началась!")

@bot.callback_query_handler(func=lambda call: call.data.startswith('vote_'))
def start_voting(call):
    """Начинает процесс голосования."""
    game_id = call.data.split('_')[1]
    
    if game_id not in games:
        bot.answer_callback_query(call.id, "❌ Игра не найдена!")
        return
    
    game = games[game_id]
    user_id = call.from_user.id
    
    if not game['started']:
        bot.answer_callback_query(call.id, "❌ Игра еще не началась!")
        return
    
    # Проверяем, не идет ли уже голосование
    if game.get('voting_active', False):
        bot.answer_callback_query(call.id, "⚠️ Голосование уже идет!")
        return
    
    # Начинаем новое голосование
    game['voting_active'] = True
    game['votes'] = {}
    
    # Создаем клавиатуру для голосования
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = []
    
    for player_id, player_data in game['players'].items():
        btn = types.InlineKeyboardButton(
            f"👤 {player_data['name']}", 
            callback_data=f"votefor_{game_id}_{player_id}"
        )
        buttons.append(btn)
    
    # Разбиваем на ряды
    for i in range(0, len(buttons), 2):
        if i+1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    # Отправляем всем игрокам
    voting_text = (
        "🗳 *НАЧАЛОСЬ ГОЛОСОВАНИЕ!*\n\n"
        "❓ *Кто по-вашему шпион?*\n"
        "У вас есть 1 минута на голосование."
    )
    
    for player_id in game['players']:
        try:
            bot.send_message(
                player_id,
                voting_text,
                parse_mode='Markdown',
                reply_markup=markup
            )
        except:
            pass
    
    bot.answer_callback_query(call.id, "✅ Голосование началось!")

@bot.callback_query_handler(func=lambda call: call.data.startswith('votefor_'))
def process_vote(call):
    """Обрабатывает голос."""
    _, game_id, voted_id = call.data.split('_')
    voted_id = int(voted_id)
    
    if game_id not in games:
        bot.answer_callback_query(call.id, "❌ Игра не найдена!")
        return
    
    game = games[game_id]
    user_id = call.from_user.id
    
    if user_id not in game['players']:
        bot.answer_callback_query(call.id, "❌ Вы не в игре!")
        return
    
    # Записываем голос
    game['votes'][user_id] = voted_id
    voter_name = game['players'][user_id]['name']
    voted_name = game['players'][voted_id]['name']
    
    # Уведомляем игрока
    bot.answer_callback_query(call.id, f"✅ Вы проголосовали за {voted_name}")
    
    # Проверяем, все ли проголосовали
    total_players = len(game['players'])
    voted_players = len(game['votes'])
    
    if voted_players == total_players:
        # Все проголосовали, подводим итоги
        end_voting(game_id)

def end_voting(game_id):
    """Подводит итоги голосования."""
    game = games[game_id]
    game['voting_active'] = False
    
    # Считаем голоса
    vote_count = {}
    for voted_id in game['votes'].values():
        vote_count[voted_id] = vote_count.get(voted_id, 0) + 1
    
    # Находим игрока с максимальным количеством голосов
    if vote_count:
        max_votes = max(vote_count.values())
        suspected_ids = [pid for pid, votes in vote_count.items() if votes == max_votes]
        
        # Если несколько игроков с одинаковым количеством голосов - выбираем случайного
        suspected_id = random.choice(suspected_ids)
        suspected_name = game['players'][suspected_id]['name']
        
        # Проверяем, шпион ли это
        is_spy = game['players'][suspected_id]['is_spy']
        
        # Формируем результаты голосования
        results = "🗳 *РЕЗУЛЬТАТЫ ГОЛОСОВАНИЯ:*\n\n"
        
        for player_id, player_data in game['players'].items():
            votes = vote_count.get(player_id, 0)
            results += f"👤 {player_data['name']}: {votes} голосов\n"
        
        results += f"\n🔍 *Подозреваемый:* {suspected_name}\n"
        
        if is_spy:
            results += "✅ *ШПИОН НАЙДЕН!*\n\n"
            results += "🎉 Поздравляем, мирные игроки!\n"
            # Завершаем игру с раскрытием
            reveal_game_results(game_id, reason="spy_caught")
        else:
            results += "❌ *ЭТО НЕ ШПИОН!*\n\n"
            results += "Шпион все еще среди вас!\n"
            results += "Игра продолжается...\n\n"
            results += "🔄 Можно начать новое голосование"
            
            # Сбрасываем голоса для следующего раунда
            game['votes'] = {}
            
            # Отправляем кнопку для нового голосования
            markup = types.InlineKeyboardMarkup()
            vote_btn = types.InlineKeyboardButton(
                "🗳 Новое голосование", 
                callback_data=f"vote_{game_id}"
            )
            markup.add(vote_btn)
        
        # Отправляем результаты всем
        for player_id in game['players']:
            try:
                if is_spy:
                    bot.send_message(player_id, results, parse_mode='Markdown')
                else:
                    bot.send_message(
                        player_id, 
                        results, 
                        parse_mode='Markdown',
                        reply_markup=markup if not is_spy else None
                    )
            except:
                pass
    else:
        # Никто не проголосовал
        for player_id in game['players']:
            try:
                bot.send_message(
                    player_id,
                    "❌ Никто не проголосовал. Игра продолжается.",
                    parse_mode='Markdown'
                )
            except:
                pass

def reveal_game_results(game_id, reason="manual"):
    """Раскрывает результаты игры ВСЕМ участникам."""
    if game_id not in games:
        return
    
    game = games[game_id]
    
    # Если уже раскрывали, не делаем повторно
    if game.get('revealed', False):
        return
    
    game['revealed'] = True
    secret = game['secret_info']
    
    # Формируем полные результаты
    results = "🎭 *РЕЗУЛЬТАТЫ ИГРЫ!*\n\n"
    
    if reason == "spy_caught":
        results += "🎯 *Шпион был пойман!*\n\n"
    elif reason == "time_up":
        results += "⏱ *Время вышло!*\n\n"
    else:
        results += "🛑 *Игра завершена!*\n\n"
    
    # Раскрываем секретный режим
    mode_descriptions = {
        "normal": "1 шпион, у всех мирных одна карта",
        "double_spy": "2 шпиона, у всех мирных одна карта",
        "all_spies": "ВСЕ игроки - шпионы!",
        "all_different": "НЕТ шпионов! У всех разные карты"
    }
    
    results += f"🔮 *Секретный режим:*\n{mode_descriptions[secret['mode']]}\n\n"
    
    # Раскрываем карту(ы)
    if secret['mode'] == "all_different":
        results += "🎴 *Карты были у всех разные!*\n\n"
    else:
        results += f"🎴 *Карта мирных:* {secret['common_card']}\n\n"
    
    # Раскрываем шпионов
    if secret['spy_names']:
        results += f"🕵️ *Шпионы:* {', '.join(secret['spy_names'])}\n\n"
    else:
        results += "🕵️ *Шпионов не было!*\n\n"
    
    # Показываем роли всех игроков
    results += "👥 *Роли игроков:*\n"
    for player_id, player_data in game['players'].items():
        role = player_data['role']
        card = player_data.get('card', 'неизвестно')
        
        if role == 'шпион':
            results += f"👤 {player_data['name']}: 🎭 ШПИОН (не знал карту)\n"
        else:
            if secret['mode'] == "all_different":
                results += f"👤 {player_data['name']}: ✅ Мирный (карта: {card})\n"
            else:
                results += f"👤 {player_data['name']}: ✅ Мирный (знал карту)\n"
    
    results += "\n🎲 *Спасибо за игру!*\n"
    results += "Создайте новую игру для следующего раунда!"
    
    # Отправляем всем игрокам
    for player_id in game['players']:
        try:
            bot.send_message(player_id, results, parse_mode='Markdown')
        except:
            pass
    
    # Отправляем создателю дополнительно
    markup = types.InlineKeyboardMarkup()
    new_game_btn = types.InlineKeyboardButton(
        "🎮 Создать новую игру", 
        callback_data="new_game"
    )
    markup.add(new_game_btn)
    
    try:
        bot.send_message(
            game['creator'],
            "✅ Результаты игры отправлены всем игрокам!\n"
            "Хотите сыграть еще раз?",
            reply_markup=markup
        )
    except:
        pass
    
    # Удаляем игру из памяти
    del games[game_id]

@bot.callback_query_handler(func=lambda call: call.data.startswith('end_'))
def end_game(call):
    """Завершает игру досрочно."""
    game_id = call.data.split('_')[1]
    
    if game_id not in games:
        bot.answer_callback_query(call.id, "❌ Игра не найдена!")
        return
    
    game = games[game_id]
    user_id = call.from_user.id
    
    if user_id != game['creator']:
        bot.answer_callback_query(call.id, "❌ Только создатель может завершить игру!")
        return
    
    # Раскрываем результаты
    reveal_game_results(game_id, reason="manual")
    
    bot.answer_callback_query(call.id, "✅ Игра завершена!")

@bot.callback_query_handler(func=lambda call: call.data.startswith('reveal_'))
def reveal_results(call):
    """Показывает результаты игры (только создателю)."""
    game_id = call.data.split('_')[1]
    
    if game_id not in games:
        bot.answer_callback_query(call.id, "❌ Игра не найдена!")
        return
    
    game = games[game_id]
    user_id = call.from_user.id
    
    if user_id != game['creator']:
        bot.answer_callback_query(call.id, "❌ Только создатель может видеть результаты!")
        return
    
    if not game.get('revealed', False):
        bot.answer_callback_query(call.id, "✅ Результаты будут показаны всем!")
        reveal_game_results(game_id, reason="manual")
    else:
        bot.answer_callback_query(call.id, "⚠️ Результаты уже были показаны")

@bot.callback_query_handler(func=lambda call: call.data == 'new_game')
def new_game_callback(call):
    """Создает новую игру после завершения предыдущей."""
    create_game(call.message)

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    """Обработчик всех сообщений."""
    if message.text == '🎮 Создать игру':
        create_game(message)
    elif message.text == '🔍 Присоединиться к игре':
        join_prompt(message)
    else:
        # Игровой чат - можно добавить логику обсуждения
        pass

# Проверка таймеров завершения
def check_game_timers():
    """Проверяет, не вышло ли время у игр."""
    current_time = datetime.now()
    games_to_end = []
    
    for game_id, game in games.items():
        if game['started'] and game['end_time'] and current_time >= game['end_time']:
            games_to_end.append(game_id)
    
    for game_id in games_to_end:
        reveal_game_results(game_id, reason="time_up")

# Запуск бота с таймером
if __name__ == '__main__':
    print("🎮 Бот для игры в Шпиона Clash Royal запущен...")
    print("⚡ Режимы: 1 шпион, 2 шпиона, все шпионы, все разные карты")
    print("🔮 Никто не знает режим до конца игры!")
    
    import threading
    import time
    
    def timer_check():
        """Функция для периодической проверки таймеров."""
        while True:
            try:
                check_game_timers()
            except Exception as e:
                print(f"Ошибка в таймере: {e}")
            time.sleep(30)  # Проверяем каждые 30 секунд
    
    # Запускаем проверку таймеров в отдельном потоке
    timer_thread = threading.Thread(target=timer_check, daemon=True)
    timer_thread.start()
    
    # Запускаем бота
    bot.polling(none_stop=True, interval=0)