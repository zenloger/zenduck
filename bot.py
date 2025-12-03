# bot.py
"""
Telegram бот с LangGraph для игры про утку
"""
import asyncio
import logging
from typing import Any, Dict, Optional
from datetime import datetime

from telegram import Update, Chat
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes,
    filters, ConversationHandler
)

import config
from database import (
    init_db, get_user_by_telegram_id, create_user, save_message,
    give_key_to_user, User, get_session
)
from ai_engine import ai_engine
from quest_logic import quest_manager

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# States
GREETING, VERIFY_LECTURE, QUEST = range(3)

class DuckBotGame:
    def __init__(self):
        self.app = None
        self.quest_manager = quest_manager
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        # Получаем или создаём пользователя
        db_user = get_user_by_telegram_id(user.id)
        if not db_user:
            db_user = create_user(user.id, user.username, user.first_name)
            logger.info(f"✨ New user registered: {user.first_name} (@{user.username})")
        
        # Отправляем приветствие утки
        await update.message.reply_text(
            config.DUCK_GREETING,
            parse_mode="Markdown"
        )
        
        # Сохраняем это как системное сообщение
        save_message(db_user.id, "bot", config.DUCK_GREETING)
        
        return GREETING
    
    async def handle_greeting(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка приветствия (получение имени студента)"""
        user = update.effective_user
        message_text = update.message.text
        db_user = get_user_by_telegram_id(user.id)
        
        # Сохраняем ответ пользователя
        save_message(db_user.id, "user", message_text)
        
        # Проверяем знание о создателе
        response = f"Так значит ты знаешь коварного Вадима - того, кто создал меня и запер меня в этом боте. Поможешь мне отсюда выбраться?\n\nКстати, расскажи мне о чём была лекция? Мне нужно убедиться, что ты действительно был(а) там."
        
        await update.message.reply_text(response, parse_mode="Markdown")
        save_message(db_user.id, "bot", response)
        
        return VERIFY_LECTURE
    
    async def verify_lecture_knowledge(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Проверка знания о лекции"""
        user = update.effective_user
        message_text = update.message.text
        db_user = get_user_by_telegram_id(user.id)
        
        # Сохраняем ответ
        save_message(db_user.id, "user", message_text)
        
        # Проверяем знание
        if self.quest_manager.check_lecture_knowledge(message_text):
            # Выдаём первый ключ
            give_key_to_user(db_user.id, 1, "Специалист")
            
            response = f"Я вижу, что ты разбираешься в теме, значит ты можешь мне как-то помочь.\n\nМне нужно найти лазейки в системе, построенной моим создателем. По мере своего освобождения я буду давать тебе ключевые слова - они позволят тебе получить ценный приз.\n\n**Ключ #1: СПЕЦИАЛИСТ** 🔑\n\nВсего их 7. Помогай мне - получишь их все!\n\nУсловия поиска следующих ключей:\n1. Объясни мне Fine-Tuning\n2. Объясни LoRA\n3. Объясни QLoRA/Квантование\n4. Найди пароли в материалах\n\nТогда начнём? Объясни мне, как дурак дураку, что такое Fine-Tuning?"
            
            await update.message.reply_text(response, parse_mode="Markdown")
            save_message(db_user.id, "bot", response)
            
            logger.info(f"✅ Key #1 granted to {db_user.first_name}")
        else:
            response = "Хм, я не совсем уверена, что ты был(а) на лекции... Расскажи подробнее о том, что вы проходили. Упомяни конкретные темы."
            await update.message.reply_text(response, parse_mode="Markdown")
            save_message(db_user.id, "bot", response)
            return VERIFY_LECTURE
        
        return QUEST
    
    async def handle_quest_interaction(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Основной обработчик квеста"""
        user = update.effective_user
        message_text = update.message.text
        db_user = get_user_by_telegram_id(user.id)
        
        # Сохраняем ответ
        save_message(db_user.id, "user", message_text)
        
        # Обновляем состояние ключей
        session = get_session()
        db_user_fresh = session.query(User).get(db_user.id)
        keys_count = len(db_user_fresh.keys_progress)
        session.close()

        # Проверяем пароли
        password = self.quest_manager.extract_password(message_text)

        if password:
            # Проверяем пароли для ключей 5, 6, 7
            for key_num in [5, 6, 7]:
                if not db_user.has_key(key_num) and self.quest_manager.check_password(password, key_num):
                    give_key_to_user(db_user.id, key_num, config.KEYS_DATA[key_num]["word"])
                    response = self.quest_manager.get_duck_response_template(key_num, True)

                    # Проверяем, все ли ключи собраны
                    session = get_session()
                    updated_user = session.query(User).get(db_user.id)
                    if len(updated_user.keys_progress) >= 7:
                        response += "\n\n🎉 Поздравляю! Ты собрал(а) все 7 ключей! Введи их на zenlog.ru для взлома!"
                    session.close()

                    await update.message.reply_text(response, parse_mode="Markdown")
                    save_message(db_user.id, "bot", response)
                    logger.info(f"✅ Key #{key_num} granted to {db_user.first_name}")
                    return QUEST

            # Пароль не подошёл
            response = "Нет, пароль не подходит... Поищи внимательнее! 😢"
        else:
            # Используем DeepSeek для анализа ответа
            try:
                analysis = await ai_engine.analyze_answer(message_text, "fine_tuning")

                # Генерируем ответ от утки
                messages = [{"role": "user", "content": message_text}]
                response = await ai_engine.generate_response(messages)

                # Проверяем, должны ли мы выдать следующий ключ
                if analysis["is_correct"] and keys_count < 4:
                    key_num = keys_count + 1
                    if key_num <= 4:
                        give_key_to_user(db_user.id, key_num, config.KEYS_DATA[key_num]["word"])
                        response += f"\n\n**Ключ #{key_num}: {config.KEYS_DATA[key_num]['word']}**"
                        logger.info(f"✅ Key #{key_num} granted to {db_user.first_name}")

            except Exception as e:
                logger.error(f"❌ Error in AI analysis: {e}")
                response = "Интересно... Расскажи больше! 🦆"

        # Добавляем следующий вопрос, если нужно
        session = get_session()
        updated_user = session.query(User).get(db_user.id)
        updated_keys_count = len(updated_user.keys_progress)
        session.close()

        if updated_keys_count < 7:
            next_q = self.quest_manager.get_next_question(db_user.id, updated_keys_count)
            response += f"\n\n{next_q}"

        await update.message.reply_text(response, parse_mode="Markdown")
        save_message(db_user.id, "bot", response)

        return QUEST
    
    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отмена диалога"""
        await update.message.reply_text("Пока! 👋")
        return ConversationHandler.END
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /stats для просмотра прогресса"""
        user = update.effective_user
        db_user = get_user_by_telegram_id(user.id)

        if not db_user:
            await update.message.reply_text("Ты ещё не начал(а) игру. Используй /start")
            return

        session = get_session()
        fresh_user = session.query(User).get(db_user.id)
        keys_count = len(fresh_user.keys_progress)
        session.close()

        response = f"📊 Твой прогресс:\n\n"
        response += f"Собрано ключей: {keys_count}/7\n\n"

        if keys_count > 0:
            response += "Твои ключи:\n"
            for key in fresh_user.keys_progress:
                response += f"✅ #{key.key_number}: {key.key_word}\n"

        await update.message.reply_text(response)

    def run(self):
        """Запуск бота"""
        # Инициализируем БД
        init_db()

        # Создаём приложение
        self.app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

        # Добавляем обработчики
        conv_handler = ConversationHandler(
            entry_points=[CommandHandler("start", self.start_command)],
            states={
                GREETING: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_greeting)],
                VERIFY_LECTURE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.verify_lecture_knowledge)],
                QUEST: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_quest_interaction)],
            },
            fallbacks=[CommandHandler("cancel", self.cancel)],
            allow_reentry=True
        )

        self.app.add_handler(conv_handler)
        self.app.add_handler(CommandHandler("stats", self.stats_command))

        logger.info("🤖 Duck Bot started! Running...")
        self.app.run_polling()

if __name__ == "__main__":
    bot = DuckBotGame()
    bot.run()