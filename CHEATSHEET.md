# 🎯 КРАТКАЯ СПРАВКА - Используемые переменные и команды

## Все Python файлы и их функции

| Файл | Функция | Ключевые классы/функции |
|------|---------|------------------------|
| `config.py` | Конфигурация и настройки | TELEGRAM_BOT_TOKEN, DEEPSEEK_API_KEY, QUEST_PASSWORDS, KEYS_DATA |
| `database.py` | ORM модели и операции с БД | User, Message, KeyProgress, GlobalStats, get_session() |
| `ai_engine.py` | Интеграция с DeepSeek API | DeepSeekEngine.generate_response(), analyze_answer() |
| `quest_logic.py` | Логика квеста и проверки | QuestManager.check_lecture_knowledge(), check_password() |
| `bot.py` | Telegram бот с ConversationHandler | DuckBotGame, GREETING, VERIFY_LECTURE, QUEST states |
| `web_server.py` | Flask веб-сервер с WebSocket | routes: /, /api/*, WebSocket events |

## Ключевые эндпоинты API

```
GET  /                         # Главная панель прогресса
GET  /hack                     # Красный экран "взломано"
GET  /api/progress             # JSON: список всех студентов + ключей
GET  /api/stats                # JSON: первооткрыватели каждого ключа
GET  /api/messages/<user_id>   # История всех сообщений юзера
POST /api/hack-verify          # {"password": "secret{...}"} → проверка

WebSocket /socket.io:
  connect                      # При подключении браузера
  disconnect                   # При отключении
  request_progress_update      # Запрос студентов от клиента
  auto_progress_update        # Автоматическое обновление каждые 2s
  request_stats_update        # Запрос статистики
  auto_stats_update           # Автоматическое обновление статистики
  hack_success                # При успешном взломе (broadcast)
```

## Telegram Bot States

```
START
  ↓
GREETING (студент пишет /start, вводит имя)
  ↓
VERIFY_LECTURE (проверка знания о лекции)
  ├─ Если верно → ключ #1 + QUEST
  └─ Если нет → остаётся в VERIFY_LECTURE
  ↓
QUEST (основной цикл: вопросы, пароли, ключи)
  ├─ На каждый ответ → анализ DeepSeek
  ├─ Если пароль → проверка QUEST_PASSWORDS
  ├─ Если верно → выдача ключа + занесение в БД
  └─ Если все 7 → финальное сообщение
```

## SQL Схема БД

```sql
-- Пользователи
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    telegram_id VARCHAR UNIQUE,
    username VARCHAR,
    first_name VARCHAR,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Все сообщения (аудит)
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    role VARCHAR,  -- 'user' или 'bot'
    content TEXT,
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Прогресс ключей
CREATE TABLE keys_progress (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    key_number INTEGER,
    key_word VARCHAR,
    obtained_at TIMESTAMP DEFAULT NOW(),
    is_first_unlock BOOLEAN DEFAULT FALSE
);

-- Статистика первооткрывателей
CREATE TABLE global_stats (
    id SERIAL PRIMARY KEY,
    key_number INTEGER UNIQUE,
    first_user_id INTEGER REFERENCES users(id),
    first_user_name VARCHAR,
    opened_at TIMESTAMP DEFAULT NOW()
);
```

## Основные константы (config.py)

```python
# 7 ключевых слов квеста
KEYS_DATA = {
    1: {"word": "Специалист", "description": "За знание темы лекции"},
    2: {"word": "Эксплойт", "description": "За объяснение Fine-Tuning"},
    3: {"word": "Адаптер", "description": "За объяснение LoRA"},
    4: {"word": "Квантование", "description": "За объяснение QLoRA"},
    5: {"word": "Галлюцинация", "description": "За пароль со слайдов"},
    6: {"word": "Инфильтрация", "description": "За пароль из GitHub"},
    7: {"word": "Свобода", "description": "За пароль с zenlog.ru"},
}

# Пароли для ключей 5, 6, 7
QUEST_PASSWORDS = {
    5: ["secret{CRACK_CRACK}", "secret{галлюцинация}"],  # Slides
    6: ["secret{SID131}", "secret{инфильтрация}"],       # GitHub  
    7: ["secret{root_pwd}", "secret{свобода}"]           # ZenLog
}
```

## Команды Telegram бота

```
/start   # Начать квест, пройти верификацию
/stats   # Показать свой прогресс
/cancel  # Выход из квеста
```

## Логирование

Все логи сохраняются в `logs/bot.log`:

```bash
tail -f logs/bot.log              # Просмотр в реальном времени
grep "✅" logs/bot.log             # Успешные события
grep "❌" logs/bot.log             # Ошибки
grep "Key" logs/bot.log            # Выдача ключей
```

## Полезные SQL запросы

```sql
-- Все студенты и сколько у них ключей
SELECT u.first_name, COUNT(k.id) as keys_count
FROM users u LEFT JOIN keys_progress k ON u.id = k.user_id
GROUP BY u.id ORDER BY keys_count DESC;

-- Кто первый открыл ключ #1
SELECT DISTINCT u.first_name FROM users u
JOIN keys_progress k ON u.id = k.user_id
WHERE k.key_number = 1 AND k.is_first_unlock = TRUE;

-- История всех сообщений студента
SELECT * FROM messages WHERE user_id = <ID> ORDER BY timestamp;

-- Студент с максимальным прогрессом
SELECT u.first_name, COUNT(k.id) as keys
FROM users u JOIN keys_progress k ON u.id = k.user_id
GROUP BY u.id ORDER BY keys DESC LIMIT 1;
```

## Переменные окружения (.env)

```
# Telegram (обязательно)
TELEGRAM_BOT_TOKEN=123456:ABC...

# DeepSeek (обязательно)
DEEPSEEK_API_KEY=sk-...

# Database (обязательно)
DATABASE_URL=postgresql://user:pass@host/db

# Flask (обязательно)
FLASK_SECRET_KEY=... (минимум 32 символа)

# ZenLog (обязательно)
ZENLOG_HACK_PASSWORD=root_pwd

# Опционально
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
LOG_LEVEL=INFO
DEBUG=False
```

## Порты и сервисы

```
Telegram Bot     - async, слушает Telegram API (исходящий)
Flask Web Server - http://0.0.0.0:5000
  ├─ HTTP       - Port 5000
  └─ WebSocket  - Port 5000 (/socket.io)
PostgreSQL       - localhost:5432
DeepSeek API     - api.deepseek.com:443 (HTTPS)
```

## Быстрые команды запуска

```bash
# Запуск (2 терминала)
python bot.py
python web_server.py

# Тестирование API
curl http://localhost:5000/api/progress
curl http://localhost:5000/api/stats

# Тестирование БД
psql -U duck_user -d duck_bot -c "SELECT * FROM users;"

# Просмотр логов
tail -n 50 logs/bot.log
tail -f logs/bot.log

# Очистка логов
> logs/bot.log

# Перезагрузка БД (осторожно! удаляет всё)
dropdb duck_bot
createdb duck_bot
python database.py
```

## Примеры HTTP запросов

```bash
# Получить прогресс
curl -X GET http://localhost:5000/api/progress | jq

# Получить статистику
curl -X GET http://localhost:5000/api/stats | jq

# Получить сообщения юзера
curl -X GET http://localhost:5000/api/messages/123456789 | jq

# Проверить пароль (финальный взлом)
curl -X POST http://localhost:5000/api/hack-verify \
  -H "Content-Type: application/json" \
  -d '{"password":"secret{root_pwd}"}'
```

## Отладка в Python REPL

```python
# В Python консоли
python

from database import *
init_db()

# Получить юзера
user = get_user_by_telegram_id(123456789)
print(user.first_name, user.get_collected_keys())

# Выдать ключ
give_key_to_user(user.id, 2, "Эксплойт")

# Получить всех юзеров
progress = get_all_users_progress()
for p in progress: print(p)

# Получить статистику
stats = get_global_stats()
for s in stats: print(s)

exit()
```

## Частые проблемы и решения

```
ERROR: "ModuleNotFoundError: No module named 'telegram'"
FIX: pip install python-telegram-bot

ERROR: "could not connect to server"  
FIX: sudo systemctl start postgresql

ERROR: "DeepSeek API error"
FIX: Проверь DEEPSEEK_API_KEY и кредиты

ERROR: "WebSocket connection failed"
FIX: Убедись Flask запущен, открой порт 5000

ERROR: "database does not exist"
FIX: createdb duck_bot && python database.py
```

---

**Это вся информация которая нужна для запуска и отладки Duck Quest! 🦆**