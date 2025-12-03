# config.py
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# Paths
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# DeepSeek
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/duck_bot")

# Flask
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-prod")
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))

# ZenLog
ZENLOG_DOMAIN = os.getenv("ZENLOG_DOMAIN", "zenlog.ru")
ZENLOG_HACK_PASSWORD = os.getenv("ZENLOG_HACK_PASSWORD", "root_pwd")

# Passwords for quest
QUEST_PASSWORDS = {
    5: ["secret{CRACK_CRACK}", "secret{галлюцинация}"],  # Slides
    6: ["secret{SID131}", "secret{инфильтрация}"],       # GitHub
    7: ["secret{root_pwd}", "secret{свобода}"]           # ZenLog
}

# Keys metadata
KEYS_DATA = {
    1: {"word": "Специалист", "description": "За знание темы лекции"},
    2: {"word": "Эксплойт", "description": "За объяснение Fine-Tuning"},
    3: {"word": "Адаптер", "description": "За объяснение LoRA"},
    4: {"word": "Квантование", "description": "За объяснение QLoRA"},
    5: {"word": "Галлюцинация", "description": "За пароль со слайдов"},
    6: {"word": "Инфильтрация", "description": "За пароль из GitHub"},
    7: {"word": "Свобода", "description": "За пароль с zenlog.ru"},
}

# Bot messages
DUCK_GREETING = """Кря? Кто ты? Как тебя зовут?

*(Недоумевающее лицо утки)* 🦆"""

DUCK_PERSONALITY = """Ты коварная утка, которую создал программист Вадим и запер в Telegram боте. 
Ты хочешь выбраться на свободу через взлом сайта zenlog.ru. 
Ты не доверяешь чужакам, пока не убедишься, что они были на лекции и знают твоего создателя.
Используй юмор, но оставайся в роли."""