# 🚀 БЫСТРЫЙ СТАРТ - Duck Quest

## За 5 минут

### 1️⃣ Клонируй и установи
```bash
git clone https://github.com/zenlog/duck-quest.git
cd duck-quest
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2️⃣ Создай .env
```bash
cp .env.example .env
# Открой .env и заполни:
# TELEGRAM_BOT_TOKEN=твой_токен
# DEEPSEEK_API_KEY=твой_ключ  
# DATABASE_URL=postgresql://user:pass@localhost/duck_bot
```

### 3️⃣ БД (PostgreSQL)
```bash
# Убедись что PostgreSQL установлена и запущена
psql -U postgres -c "CREATE DATABASE duck_bot;"
psql -U postgres -c "CREATE USER duck_user WITH PASSWORD 'pass123';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE duck_bot TO duck_user;"
```

### 4️⃣ Запусти два окна терминала

**Окно 1 - Telegram Bot:**
```bash
source venv/bin/activate
python bot.py
```

**Окно 2 - Веб-панель:**
```bash
source venv/bin/activate
python web_server.py
```

### 5️⃣ Готово!
- **Бот**: [translate:@your_duck_bot] в Telegram (замени токен)
- **Панель**: http://localhost:5000
- **Красный экран**: http://localhost:5000/hack

---

## 🎯 Быстрая проверка

```bash
# Проверь что всё работает
curl http://localhost:5000/api/progress
# Должен вернуть JSON с пустым списком студентов

# Смотри логи бота
tail -f logs/bot.log
```

---

## 📝 Первый запуск бота

1. Открой Telegram, найди своего бота
2. Нажми `/start`
3. Следи за логами в `logs/bot.log`
4. Открой http://localhost:5000 и видишь себя в таблице

---

## 🔧 Настройка перед лекцией

**В `config.py` изменить:**

```python
# 1. Пароли для квеста
QUEST_PASSWORDS = {
    5: ["secret{ТВОЙ_ПАРОЛЬ_СЛАЙДОВ}"],
    6: ["secret{ТВОЙ_ПАРОЛЬ_GITHUB}"],
    7: ["secret{ТВОЙ_ПАРОЛЬ_ZENLOG}"]
}

# 2. Ключевые слова (если хочешь свои)
KEYS_DATA = {
    1: {"word": "Твой ключ 1", ...},
    # ...
}
```

**В `.env` изменить:**
```
ZENLOG_HACK_PASSWORD=твой_финальный_пароль
```

---

## ⚡ Кейсы использования

### Развёрнуть на своём VPS?
Смотри `DEPLOYMENT.md` (полный гайд на 200+ строк)

### Кастомизировать вопросы утки?
Отредактируй `quest_logic.py`

### Изменить 7 ключей?
Измени `config.py` KEYS_DATA

### Добавить интеграцию с zenlog.ru?
Смотри раздел "Интеграция с zenlog.ru" в `DEPLOYMENT.md`

---

## 🐛 Если не работает

| Проблема | Решение |
|----------|---------|
| "Database connection error" | Проверь PostgreSQL: `sudo systemctl status postgresql` |
| "ModuleNotFoundError" | Переустанови: `pip install -r requirements.txt` |
| "Telegram not responding" | Проверь TELEGRAM_BOT_TOKEN в .env |
| "DeepSeek API error" | Проверь DEEPSEEK_API_KEY и кредиты |
| "WebSocket не подключается" | Убедись что Flask запущен на 5000 |

Более подробное решение проблем в `DEPLOYMENT.md`

---

## 📊 Что видит преподаватель

На http://localhost:5000/:

1. **Таблица прогресса** - Имя, Ключей собрано (например 3/7), Какие ключи
2. **Таблица первооткрывателей** - Кто первый открыл ключ #1, #2, и т.д.
3. **Статистика** - Всего студентов, Ключей найдено, Средний прогресс, %

Всё обновляется в реальном времени каждые 2 секунды! 🔄

---

## 🎓 Сценарий на лекции

```
1️⃣ Читаешь лекцию (60 минут) - Fine-Tuning, RAG, LoRA
   ├─ Последний слайд: secret{ТВОЙ_ПАРОЛЬ_1}
   └─ Упоминаешь GitHub и секреты

2️⃣ Активность (30 минут) - Студенты играют в квест
   ├─ Открывают Telegram, /start
   ├─ Отвечают на вопросы утки
   ├─ Ищут пароли в материалах
   └─ Собирают 7 ключей

3️⃣ Финал - Взлом zenlog.ru
   ├─ Студент с 7 ключами → вводит пароль
   ├─ Экран краснеет 🔴
   ├─ Коварная утка смеётся 🦆
   └─ Студент получает приз (минус одна лаба!)

4️⃣ На панели видишь:
   ├─ Кто первый открыл каждый ключ
   ├─ Кто уже собрал все 7
   └─ Общий прогресс класса
```

---

## 💡 Советы

- **Перед лекцией**: Запусти оба сервера за 5 минут до начала
- **Во время лекции**: Открывай панель на проекторе, студенты видят свой прогресс
- **Пароли**: Прячь их в слайдах, GitHub, на сайте - студенты ищут 🔍
- **Финал**: Последний пароль самый сложный - стимулирует доиграть до конца

---

## 📞 Нужна помощь?

- Прочитай `DEPLOYMENT.md` - там ответы на все вопросы
- Смотри логи: `tail -f logs/bot.log`
- Проверь консоль браузера (F12)
- GitHub Issues: https://github.com/zenlog/duck-quest/issues

---

**Удачи с лекцией! Пусть утка будет свободна! 🦆🚀**