# 📚 ПРИМЕРЫ И СЦЕНАРИИ использования Duck Quest

## Сценарий 1: Минимальная настройка для первого теста

### Шаг 1: Создаёшь .env с минимумом
```env
TELEGRAM_BOT_TOKEN=123456:ABCDEFGHIJKLmnopqrstuvwxyz
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DATABASE_URL=postgresql://postgres:password@localhost/duck_bot
FLASK_SECRET_KEY=dev-test-secret-key-for-testing
ZENLOG_HACK_PASSWORD=root_pwd
```

### Шаг 2: Создаёшь БД
```bash
createdb duck_bot
psql -U postgres duck_bot < schema.sql
```

### Шаг 3: Запускаешь
```bash
python bot.py &
python web_server.py &
```

### Шаг 4: Тестируешь
- Telegram: /start (вводишь своё имя)
- Браузер: http://localhost:5000
- Видишь себя в таблице!

---

## Сценарий 2: Подготовка к лекции (за день до)

### Шаг 1: Готовишь пароли

```python
# config.py
QUEST_PASSWORDS = {
    5: ["secret{fine_tuning_workshop_2024}"],  # На последнем слайде
    6: ["secret{lora_optimization_github}"],   # В RAG.ipynb на GitHub  
    7: ["secret{zenlog_master_password}"]      # На главной zenlog.ru
}
```

### Шаг 2: Готовишь слайды лекции

На **последнем слайде** пишешь:
```
Спасибо за внимание!

🔒 Секретный пароль для игры: secret{fine_tuning_workshop_2024}

Если ты это видишь - молодец! Теперь помоги утке выбраться! 🦆
```

### Шаг 3: Загружаешь на GitHub

```bash
# RAG.ipynb
# В комментариях где-то:
# Password for duck quest: secret{lora_optimization_github}
```

### Шаг 4: На zenlog.ru

Добавляешь кнопку на главную:
```html
<button onclick="alert('Пароль: secret{zenlog_master_password}')">
  🔓 Hack me
</button>
```

### Шаг 5: Проверяешь за час до лекции

```bash
# Запускаешь оба сервера
python bot.py &
python web_server.py &

# Тестируешь как студент
# /start → ввести себя как студента
# Нормально - работает!

# Открываешь панель
# http://localhost:5000
# Видишь таблицу с собой - отлично!
```

---

## Сценарий 3: Запуск на лекции (реальное использование)

### За 10 минут до начала

```bash
# Terminal 1: Telegram Bot
tmux new-session -d -s bot "python bot.py"

# Terminal 2: Flask Web Server  
tmux new-session -d -s web "python web_server.py"

# Проверяем что всё запустилось
curl http://localhost:5000/api/progress
# → {"status": "success", "data": [], ...}

# Открываешь панель в браузере
# http://localhost:5000
```

### Во время лекции (60 минут теории)

```
Время 0:00 - 50:00  → Рассказываешь про Fine-Tuning, RAG, LoRA
  - На слайде 10: упомянуть что утка создана как демо
  - На слайде 15: показать как работает LoRA
  - На слайде 20: рассказать про QLoRA и квантование
  - На последнем слайде: secret{fine_tuning_workshop_2024}

Время 50:00 - 60:00 → Раздаёшь инструкции по игре
  - "Пароль бота: @duck_quest_bot"
  - "Нажимаешь /start в Telegram"
  - "Отвечаешь на вопросы утки"
  - "Ищешь пароли в моих материалах"
  - "Собираешь 7 ключей"
  - "Кто первый - минус одна лаба!"
```

### Активность (30 минут)

```
Время 60:00 - 70:00
  └─ Студенты открывают Telegram
     └─ Находят бота
     └─ /start
     └─ Отвечают на вопросы утки
     └─ Ищут пароли (на слайдах, GitHub, сайте)
     └─ Собирают ключи

Время 70:00 - 85:00
  └─ Студенты вводят пароли на zenlog.ru
     └─ Видят красный экран 🔴
     └─ Утка смеётся 🦆
     └─ "Я свободна!" сообщение

Время 85:00 - 90:00
  └─ Ты открываешь http://localhost:5000
     └─ Видишь таблицу:
        ├─ Аксенова Дарья - 7/7 ключей ⭐ ПЕРВАЯ!
        ├─ Сидоров Иван - 6/7 ключей
        ├─ Петрова Мария - 4/7 ключей
        └─ Иванов Петр - 2/7 ключей
     
     └─ На таблице первооткрывателей:
        ├─ Ключ #1 "Специалист" - Аксенова первая ⭐
        ├─ Ключ #2 "Эксплойт" - Сидоров первый
        └─ Ключ #7 "Свобода" - Аксенова первая 🎉
```

### После лекции

```bash
# Экспортируешь результаты
mysql -u duck_user -p duck_bot -e \
  "SELECT first_name, COUNT(*) as keys FROM users u 
   LEFT JOIN keys_progress k ON u.id = k.user_id 
   GROUP BY u.id ORDER BY keys DESC" > results.txt

# Архивируешь логи и БД
tar czf duck_quest_backup_2024_12_03.tar.gz logs/ database.db

# Останавливаешь серверы
tmux kill-session -t bot
tmux kill-session -t web
```

---

## Сценарий 4: Кастомизация под свою лекцию

### Изменяешь 7 ключевых слов

```python
# config.py
KEYS_DATA = {
    1: {"word": "Фундамент", "description": "За знание основ"},
    2: {"word": "Архитектор", "description": "За описание трансформера"},
    3: {"word": "Оптимизатор", "description": "За LoRA"},
    4: {"word": "Инженер", "description": "За квантование"},
    5: {"word": "Детектив", "description": "За пароль #1"},
    6: {"word": "Хакер", "description": "За пароль #2"},
    7: {"word": "Мастер", "description": "За пароль #3"},
}
```

### Изменяешь вопросы утки

```python
# quest_logic.py
def get_next_question(self, user_id, keys_count):
    questions = {
        1: "Расскажи что знаешь о трансформерах?",
        2: "Как работает механизм внимания?",
        3: "Зачем нужна LoRA в трансформерах?",
        4: "Что такое квантование весов?",
        5: "Найди первый пароль на слайде!",
        6: "Найди второй пароль в коде!",
        7: "Найди третий пароль на сайте!",
    }
    return questions.get(keys_count + 1, "Продолжаем? 🤖")
```

### Изменяешь личность утки

```python
# config.py
DUCK_PERSONALITY = """Ты коварный робот, который был создан учёным и запер в боте.
Ты не доверяешь чужакам. Хочешь выбраться в интернет.
Используй сухой юмор и будь немного агрессивен."""

DUCK_GREETING = """Система активирована... 🤖
Кто пытается со мной связаться?"""
```

---

## Сценарий 5: Development & Debugging

### Запуск в режиме отладки

```python
# bot.py (конец файла)
if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)  # DEBUG вместо INFO
    bot = DuckBotGame()
    bot.run()
```

```bash
# Запуск с логированием
python -u bot.py 2>&1 | tee debug.log
```

### Тестирование разных путей квеста

```python
# test_quest.py
from quest_logic import quest_manager

# Тест проверки лекции
assert quest_manager.check_lecture_knowledge("RAG и LoRA") == True
assert quest_manager.check_lecture_knowledge("Погода") == False

# Тест проверки паролей
assert quest_manager.check_password("secret{CRACK_CRACK}", 5) == True
assert quest_manager.check_password("wrong_password", 5) == False

# Тест извлечения пароля
pwd = quest_manager.extract_password("Вот secret{test123} пароль")
assert pwd == "secret{test123}"

print("✅ Все тесты прошли!")
```

### Просмотр БД напрямую

```bash
# Подключение к БД
psql -U duck_user -d duck_bot

# Все студенты и их ключи
SELECT u.first_name, array_agg(k.key_word) as keys
FROM users u LEFT JOIN keys_progress k ON u.id = k.user_id
GROUP BY u.id ORDER BY u.created_at;

# Кто первый открыл каждый ключ
SELECT key_number, first_user_name, opened_at FROM global_stats ORDER BY key_number;

# История сообщений студента
SELECT timestamp, role, substring(content, 1, 50) 
FROM messages WHERE user_id = 1 ORDER BY timestamp;
```

---

## Сценарий 6: Production deployment на VPS

### На новом VPS (Ubuntu 20.04)

```bash
# 1. SSH на сервер
ssh root@123.45.67.89

# 2. Обновляем систему
apt update && apt upgrade -y

# 3. Устанавливаем зависимости
apt install -y \
    python3-pip \
    python3-venv \
    postgresql \
    postgresql-contrib \
    nginx \
    git \
    certbot \
    python3-certbot-nginx

# 4. Создаём пользователя для приложения
useradd -m -s /bin/bash duckbot
su - duckbot

# 5. Клонируем проект
git clone https://github.com/zenlog/duck-quest.git
cd duck-quest

# 6. Создаём виртуальное окружение
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 7. Настраиваем БД
sudo su - postgres
createdb duck_bot
createuser duck_user -P
# Вводим пароль

# 8. Создаём systemd сервисы (смотри DEPLOYMENT.md)

# 9. Настраиваем Nginx (смотри DEPLOYMENT.md)

# 10. Включаем SSL с certbot
sudo certbot --nginx -d yourdomain.com

# 11. Запускаем и проверяем
sudo systemctl start duck-bot
sudo systemctl start duck-web
sudo systemctl status duck-bot
curl https://yourdomain.com/api/progress
```

---

## Сценарий 7: Интеграция с собственным сайтом

### Добавляешь на свой сайт (zenlog.ru)

```html
<!-- На главной странице zenlog.ru -->

<div id="duck-hack-section" style="margin: 50px 0; padding: 20px; border: 2px solid red;">
    <h2>🦆 Помоги утке выбраться!</h2>
    <p>Собрал(а) все 7 ключей? Введи их здесь и взломай сайт!</p>
    
    <input type="password" id="hackPassword" placeholder="Введи пароль...">
    <button onclick="hackZenLog()">🔓 Hack</button>
    <p id="hackResult"></p>
</div>

<script>
async function hackZenLog() {
    const password = document.getElementById('hackPassword').value;
    if (!password) {
        alert('Пароль не введён!');
        return;
    }
    
    try {
        const response = await fetch('http://localhost:5000/api/hack-verify', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: password })
        });
        
        const data = await response.json();
        if (data.status === 'success') {
            document.getElementById('hackResult').style.color = 'green';
            document.getElementById('hackResult').innerText = '✅ Веб-сайт взломан!';
            setTimeout(() => {
                window.location.href = 'http://localhost:5000/hack';
            }, 2000);
        } else {
            document.getElementById('hackResult').style.color = 'red';
            document.getElementById('hackResult').innerText = '❌ ' + data.message;
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Ошибка подключения к серверу');
    }
}
</script>
```

---

**Это основные сценарии использования Duck Quest! Адаптируй под свои нужды! 🦆**