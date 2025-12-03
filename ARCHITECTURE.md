# 🏗️ АРХИТЕКТУРА Duck Quest

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        СТУДЕНТЫ (Клиенты)                       │
│                                                                  │
│  ┌─────────────────┐              ┌──────────────────┐          │
│  │  Telegram App   │              │  Веб-браузер      │          │
│  │  (Telegram Bot) │              │  (Dashboard)     │          │
│  └────────┬────────┘              └────────┬─────────┘          │
│           │                               │                     │
│           │ Telegram API                  │ HTTP + WebSocket    │
│           │                               │                     │
└───────────┼───────────────────────────────┼─────────────────────┘
            │                               │
            │                               │
┌───────────▼───────────────────────────────▼─────────────────────┐
│                  BACKEND (Наш сервер)                            │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │           bot.py (Telegram Handler)                      │   │
│  │  - ConversationHandler: GREETING → VERIFY → QUEST       │   │
│  │  - Сохранение сообщений в БД                            │   │
│  │  - Выдача ключей за правильные ответы                  │   │
│  │  - Интеграция с quest_logic.py                          │   │
│  └──────────────┬──────────────────────────────────────────┘   │
│                 │                                                │
│  ┌──────────────▼──────────────────────────────────────────┐   │
│  │         web_server.py (Flask + Socket.IO)               │   │
│  │  - GET  /              → dashboard.html                 │   │
│  │  - GET  /hack          → hacked.html                    │   │
│  │  - GET  /api/progress  → JSON студентов                │   │
│  │  - GET  /api/stats     → JSON первооткрывателей        │   │
│  │  - POST /api/hack-verify → проверка пароля             │   │
│  │  - WebSocket: auto_progress_update каждые 2s          │   │
│  └──────────────┬──────────────────────────────────────────┘   │
│                 │                                                │
│  ┌──────────────▼──────────────────────────────────────────┐   │
│  │         quest_logic.py (Бизнес-логика)                 │   │
│  │  - Проверка знаний студента                            │   │
│  │  - Выдача ключей по номерам                            │   │
│  │  - Проверка пароля и извлечение secret{...}           │   │
│  └──────────────┬──────────────────────────────────────────┘   │
│                 │                                                │
│  ┌──────────────▼──────────────────────────────────────────┐   │
│  │         ai_engine.py (DeepSeek API)                    │   │
│  │  - async generate_response() → Chat completion         │   │
│  │  - analyze_answer() → проверка корректности            │   │
│  └──────────────┬──────────────────────────────────────────┘   │
│                 │                                                │
│  ┌──────────────▼──────────────────────────────────────────┐   │
│  │         database.py (SQLAlchemy ORM)                   │   │
│  │  Models:                                               │   │
│  │  - User: telegram_id, username, created_at             │   │
│  │  - Message: user_id, role, content, timestamp          │   │
│  │  - KeyProgress: user_id, key_number, obtained_at       │   │
│  │  - GlobalStats: key_number, first_user_id, opened_at  │   │
│  └──────────────┬──────────────────────────────────────────┘   │
│                 │                                                │
└─────────────────┼────────────────────────────────────────────────┘
                  │
                  │ SQL Queries
                  │
┌─────────────────▼────────────────────────────────────────────────┐
│              PostgreSQL Database (Persistence)                    │
│                                                                  │
│  ┌───────────┐  ┌──────────┐  ┌─────────────┐  ┌────────────┐ │
│  │  users    │  │ messages │  │  keys_prog  │  │ glob_stats │ │
│  │           │  │          │  │             │  │            │ │
│  │ id (PK)   │  │ id (PK)  │  │ id (PK)     │  │ id (PK)    │ │
│  │ telegram_ │  │ user_id  │  │ user_id (FK)│  │ key_number │ │
│  │ id (UNQ) │  │ role     │  │ key_number  │  │ first_user │ │
│  │ username │  │ content  │  │ key_word    │  │ opened_at  │ │
│  │ created  │  │ time     │  │ obtained_at │  │            │ │
│  │          │  │          │  │             │  │            │ │
│  └───────────┘  └──────────┘  └─────────────┘  └────────────┘ │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│         External Services (API)                                │
│                                                                │
│  ┌──────────────────┐        ┌──────────────────┐             │
│  │  DeepSeek API    │        │  Telegram API    │             │
│  │ (Chat/Completion)│        │  (Bot Token)     │             │
│  │                  │        │                  │             │
│  │  LLM Responses   │        │  Send/Receive    │             │
│  │  Answer Analysis │        │  Messages        │             │
│  └──────────────────┘        └──────────────────┘             │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

## Data Flow: Student Journey

```
┌─ Студент пишет /start ─┐
│                         │
├─ bot.py получает       │
│  update от Telegram     │
│                         │
├─ create_user() в БД    │
│  (если новый)           │
│                         │
├─ Отправляем DUCK_      │
│  GREETING в Telegram    │
│                         │
├─ save_message() в БД   │
│  (роль: bot)            │
│                         │
├─ Переход в GREETING    │
│  state                  │
│                         │
└─ Ожидаем ответ─────────┘

┌─ Студент отвечает ─┐
│                     │
├─ handle_greeting() │
│                     │
├─ quest_logic.py:   │
│  check_lecture_     │
│  knowledge()        │
│                     │
├─ ЕСЛИ ВЕРНО:       │
│  give_key_to_user()│
│  (key #1)          │
│                     │
│  ├─ INSERT в       │
│  │  KeyProgress   │
│  │                 │
│  └─ CHECK если     │
│     first → INSERT │
│     в GlobalStats  │
│                     │
├─ Переход в QUEST  │
│  state              │
│                     │
└─ Оправляем答────────┘

┌─ Цикл QUEST state ─┐
│                     │
├─ Студент отвечает  │
├─ Анализ через      │
│  DeepSeek API       │
├─ ЕСЛИ пароль:      │
│  - extract_         │
│    password()       │
│  - check_           │
│    password()       │
│  - ЕСЛИ верно →     │
│    give_key()       │
│                     │
├─ ЕСЛИ все 7 ключей:│
│  - Отправляем      │
│    финальное сообще│
│  - Студент вводит  │
│    пароль на сайте │
│                     │
└─ REPEAT ───────────┘

┌─ Финальный взлом ─┐
│                    │
├─ Студент входит   │
│  на zenlog.ru      │
│                    │
├─ POST на          │
│  /api/hack-verify  │
│  с password=...    │
│                    │
├─ Проверяем пароль │
│                    │
├─ ЕСЛИ верно:      │
│  - emit broadcast  │
│    'hack_success'  │
│  - WebSocket на    │
│    всех клиентов   │
│                    │
├─ Отправляем       │
│  redirect на /hack │
│                    │
└─ Показываем кре   │
   красный экран ────┘

┌─ Real-Time на панели─┐
│                       │
├─ Web browser открыт  │
│  http://localhost:... │
│                       │
├─ socket.io подключен │
│  (WebSocket)          │
│                       │
├─ Каждые 2 секунды:  │
│  - Запрос            │
│    /api/progress    │
│  - Запрос            │
│    /api/stats       │
│                       │
├─ socket.emit()       │
│  'auto_progress_..   │
│  broadcast всем      │
│                       │
├─ JavaScript          │
│  обновляет таблицы   │
│                       │
└─ Учитель видит рост  │
   прогресса в реал─────┘
```

## Component Dependencies

```
bot.py
  ├── config.py (settings, personalities, passwords)
  ├── database.py (User, Message, KeyProgress models)
  ├── quest_logic.py (check_lecture, check_password, get_response)
  ├── ai_engine.py (DeepSeek integration)
  └── telegram.ext (ConversationHandler, filters)

web_server.py
  ├── config.py
  ├── database.py (get_all_users_progress, get_global_stats)
  ├── flask (app, routes, WebSocket)
  ├── flask_socketio (Socket.IO for real-time)
  └── templates/ (dashboard.html, hacked.html)

quest_logic.py
  ├── config.py (QUEST_PASSWORDS, KEYS_DATA)
  └── database.py (KeyProgress for history)

ai_engine.py
  ├── httpx (async HTTP for DeepSeek)
  ├── config.py (DEEPSEEK_API_KEY, MODEL)
  └── asyncio

database.py
  ├── sqlalchemy (ORM, models)
  ├── psycopg2 (PostgreSQL driver)
  └── config.py (DATABASE_URL)
```

## Deployment Architecture (Production)

```
                    ┌──────────────────┐
                    │  Telegram Users  │
                    │  (Telegram App)  │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │ Telegram API     │
                    │ (Cloud)          │
                    └────────┬─────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
    ┌────▼────┐      ┌───────▼──────┐    ┌──────▼──┐
    │ Nginx    │      │ Duck Bot     │    │ Flask   │
    │ Reverse  │◄────►│ (systemd)    │    │ WebApp  │
    │ Proxy    │      │              │    │ (gunic) │
    │(Port 80) │      └──────────────┘    └──────┬──┘
    └────┬─────┘                                  │
         │                                   ┌────▼────┐
         │                                   │  Socket │
         │                                   │   .IO   │
         │                                   └─────────┘
         │
    ┌────▼──────────────────────────┐
    │  Students (Web Browsers)      │
    │  http://yourdomain.com/       │
    │                               │
    │  ├─ Dashboard (progress)      │
    │  ├─ Stats (first_openers)     │
    │  └─ Hack (red screen)         │
    └───────────────────────────────┘

    ┌─────────────────────────────┐
    │  PostgreSQL Database        │
    │  (localhost:5432)           │
    │                             │
    │  users, messages, keys_..   │
    └──────────────┬──────────────┘
                   │
          Backups & Logs
```

## Environment & Configuration

```
.env (Read by all modules)
  ├─ TELEGRAM_BOT_TOKEN
  ├─ DEEPSEEK_API_KEY
  ├─ DATABASE_URL
  ├─ FLASK_SECRET_KEY
  └─ ZENLOG_HACK_PASSWORD

config.py (Central config)
  ├─ Paths
  ├─ API credentials
  ├─ Database settings
  ├─ Game parameters (QUEST_PASSWORDS, KEYS_DATA)
  ├─ Bot messages (DUCK_GREETING, DUCK_PERSONALITY)
  └─ External services

requirements.txt
  ├─ Bot: telegram, aiogram, langgraph
  ├─ Web: flask, flask-socketio
  ├─ DB: sqlalchemy, psycopg2
  ├─ AI: httpx
  └─ Utils: python-dotenv, pydantic
```

## State Management (Per User)

```
quest_manager.conversation_state = {
    user_id: {
        "stage": "greeting"|"verify_lecture"|"quest",
        "verified": True|False,
        "keys_collected": set([1, 2, 3]),
        "attempted_passwords": set(["secret{wrong}"])
    }
}

Database State:
  - User: base info + created_at
  - Messages: full history for audit
  - KeyProgress: when each key was earned
  - GlobalStats: who was first for each key
```

---

**Архитектура спроектирована для масштабируемости, отладки и простой кастомизации! 🚀**