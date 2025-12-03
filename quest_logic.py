# quest_logic.py
"""
Логика квеста и управление ключами
"""
import re
from config import QUEST_PASSWORDS, KEYS_DATA
from database import give_key_to_user, KeyProgress, User, get_session

class QuestManager:
    def __init__(self):
        self.passwords = QUEST_PASSWORDS
        self.keys_data = KEYS_DATA
        self.conversation_state = {}  # Хранит состояние диалога для каждого юзера
    
    def get_user_state(self, user_id):
        """Получить состояние пользователя"""
        if user_id not in self.conversation_state:
            self.conversation_state[user_id] = {
                "stage": "greeting",  # greeting, verify_lecture, key_questions, quest
                "verified": False,
                "keys_collected": set(),
            }
        return self.conversation_state[user_id]
    
    def check_lecture_knowledge(self, answer: str) -> bool:
        """
        Проверяет, знает ли пользователь что говорилось на лекции
        Ищет ключевые слова: RAG, Fine-Tuning, LoRA, дообучение
        """
        keywords = ["rag", "fine-tuning", "fine tuning", "lora", "qlora", "дообучение", 
                   "адаптер", "параметр", "заморож"]
        answer_lower = answer.lower()
        
        return sum(1 for kw in keywords if kw in answer_lower) >= 2
    
    def check_password(self, password: str, key_number: int) -> bool:
        """
        Проверяет, правильный ли пароль для ключа
        """
        if key_number not in self.passwords:
            return False
        
        valid_passwords = self.passwords[key_number]
        password_lower = password.lower().strip()
        
        return any(pwd.lower() in password_lower or password_lower in pwd.lower() 
                  for pwd in valid_passwords)
    
    def extract_password(self, text: str) -> str:
        """
        Извлекает пароль из текста (формат: secret{...})
        """
        match = re.search(r'secret\{([^}]+)\}', text, re.IGNORECASE)
        if match:
            return f"secret{{{match.group(1)}}}"
        return None
    
    def get_duck_response_template(self, key_number: int, success: bool = True) -> str:
        """
        Возвращает шаблон ответа утки при выдаче ключа
        """
        if success:
            key_word = self.keys_data[key_number]["word"]
            responses = {
                1: f"Я вижу, что ты разбираешься в теме, значит ты можешь мне как-то помочь. Держи первое ключевое слово **#1: {key_word}** 🔑",
                2: f"Интересный способ... Может, и правда пригодится. Держи ключ **#2: {key_word}** 🔑",
                3: f"Эффективность... Значит, можно дообучать быстро и незаметно. Полезно. Держи ключ **#3: {key_word}** 🔑",
                4: f"Ясно. Он жертвует точностью ради скорости и доступности. Держи ещё один технический ключ **#4: {key_word}** 🔑",
                5: f"Да, этот пароль подходит. Держи своё ключевое слово **#5: {key_word}** 🔑",
                6: f"Отлично! Я получила доступ к его материалам. Держи ключ **#6: {key_word}** 🔑",
                7: f"ДА! Я получила свободный доступ в интернет! Спасибо за помощь :) 🦆\nВажное слово **#7: {key_word}** - это твоя магия для взлома сайта!"
            }
            return responses.get(key_number, f"Ключ #{key_number}: {key_word}")
        else:
            return "Нет, пароль не подходит... Поищи ещё 😢"
    
    def get_next_question(self, user_id: int, keys_count: int) -> str:
        """
        Возвращает следующий вопрос утки в зависимости от ключей
        """
        questions = {
            1: "Объясни мне, как дурак дураку, что такое Fine-Tuning. Мне нужно понять принципы, чтобы найти слабые места в коде моего создателя.",
            2: "Какие инструменты и технологии можно использовать для реализации Fine-Tuning?",
            3: "Я обнаружила странные маленькие модули в своей нейросети. Они как паразиты, но очень лёгкие. Что это? И, главное, какой в них главный практический плюс?",
            4: "Мой создатель последнее время шептал про 'квантование' и смеялся, что теперь я могу работать даже на слабом железе. Что это за магия?",
            5: "Мне известно, что Вадим запрятал пароль на последнем слайде презентации. Найди его для меня! Формат: secret{password}",
            6: "Второй пароль находится среди его блокнотов на GitHub. Ссылка: https://github.com/zenlog/ Поищи в файле RAG.ipynb",
            7: "Последний пароль находится в его базе знаний на zenlog.ru. Найди его там!"
        }
        
        return questions.get(keys_count + 1, "Продолжим игру! Что-нибудь ещё помнишь о лекции? 🦆")

def grant_key_to_user(user_id: int, key_number: int):
    """
    Выдаёт ключ пользователю
    """
    key_word = KEYS_DATA[key_number]["word"]
    try:
        give_key_to_user(user_id, key_number, key_word)
        return True
    except Exception as e:
        print(f"❌ Error granting key: {e}")
        return False

# Инстанс для использования
quest_manager = QuestManager()