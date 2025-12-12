# bot.py
"""
Telegram бот с LangGraph для игры про утку
"""
import asyncio
import logging
import httpx
from typing import Any, Dict, Optional
from datetime import datetime

from telegram import MessageEntity, Update, Chat, Sticker
from telegram.helpers import escape_markdown
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes,
    filters, ConversationHandler
)

import config
from config import STICKERS
from database import (
    init_db, get_user_by_telegram_id, create_user, save_message,
    get_messages_with_user, give_key_to_user, User, get_session, clear_context
)
import ai_engine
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
        self.handling_users = set()

    async def check_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        for i in config.NEXT_STAGE_MESSAGES:
            for msg in config.NEXT_STAGE_MESSAGES[i]:
                if msg['type'] == 'text':
                    await update.message.reply_text(msg['content'], parse_mode=ParseMode.MARKDOWN_V2)
                elif msg['type'] == 'sticker':
                    await update.message.reply_sticker(msg['file_id'])

    async def handle_sticker(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.info("Sticker id: " + update.message.sticker.file_id)

    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        db_user = get_user_by_telegram_id(user.id)
        clear_context(db_user)

        await self.app.bot.send_message(update.effective_chat.id, 'Контекст очищен!')

        # Отправляем приветствие утки
        await update.message.reply_sticker(STICKERS['what?'])
        await update.message.reply_text(config.DUCK_GREETING)

        # Сохраняем это как системное сообщение
        save_message(db_user.id, "system", config.DUCK_PERSONALITY)
        save_message(db_user.id, "system", config.SYSTEM_PROMPTS[config.DG__GREETING])
        save_message(db_user.id, "user", "Привет!")
        save_message(db_user.id, "bot", config.DUCK_GREETING)
    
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
            await update.message.reply_sticker(STICKERS['what?'])
            await update.message.reply_text(config.DUCK_GREETING)

            # Сохраняем это как системное сообщение
            save_message(db_user.id, "system", config.DUCK_PERSONALITY)
            save_message(db_user.id, "system", config.SYSTEM_PROMPTS[config.DG__GREETING])
            save_message(db_user.id, "user", update.message.text)
            save_message(db_user.id, "bot", config.DUCK_GREETING)

        else:
            await self.app.bot.set_message_reaction(update.effective_chat.id, update.message.id, '🗿')

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id in self.handling_users:
            await context.bot.setMessageReaction(update.effective_chat.id, update.message.id, "🗿")
            await update.message.reply_text("⏳ Я еще обрабатываю ваше предыдущее сообщение и не могу обработать одновременно два сообщения. Сообщение, помеченное 🗿 проигнорировано")
            return
        
        user = get_user_by_telegram_id(update.effective_user.id)
    
        if user is None:
            return await self.start_command(update, context)

        self.handling_users.add(update.effective_user.id)
        
        save_message(user.id, "user", update.message.text)
        messages = get_messages_with_user(user)
        
        # Флаг для остановки анимации
        typing_active = True
        
        async def send_typing_periodically():
            """Отправляет typing action каждые 5 секунд"""
            while typing_active:
                await context.bot.send_chat_action(
                    chat_id=update.effective_chat.id,
                    action=ChatAction.TYPING
                )
                await asyncio.sleep(4)  # Отправляем каждые 4 сек (действие живет 5 сек)
        
        # Запускаем анимацию в фоне
        typing_task = asyncio.create_task(send_typing_periodically())
        
        try:
            # Запускаем AI в отдельной задаче
            res = await asyncio.to_thread(ai_engine.invoke, messages)
            print(res)
            save_message(user.id, "bot", res['response'])
            reaction = res.get('message_reaction', '').strip()
            if len(reaction) == 1 and reaction in config.REACTION_LINE:
                save_message(user.id, "bot", "поставлена реакция: " + reaction)
                await context.bot.setMessageReaction(update.effective_chat.id, update.message.id, reaction)
            await update.message.reply_text(res['response'])
            if res['next_stage']:
                if user.state == config.DG__END:
                    return
                for msg in config.NEXT_STAGE_MESSAGES[user.state]:
                    if msg['type'] == 'text':
                        save_message(user.id, "bot", msg['content'])
                        await update.message.reply_text(msg['content'], parse_mode=ParseMode.MARKDOWN_V2)
                    elif msg['type'] == 'sticker':
                        await update.message.reply_sticker(msg['file_id'])
                
                key_progress = give_key_to_user(user.id, user.state, config.KEYS[user.state])
                with get_session() as session:
                    user = session.query(User).get(user.id)
                    user.state += 1
                    session.commit()

                save_message(user.id, "system", config.SYSTEM_PROMPTS[user.state])
                if user.state == config.DG__END:
                    async with httpx.AsyncClient() as client:
                        await client.get(f"{config.ZENLOG_URL}/hack?hacked=true", timeout=5.0)
        finally:
            self.handling_users.remove(update.effective_user.id)
            typing_active = False
            typing_task.cancel()

    def run(self):
        """Запуск бота"""
        # Инициализируем БД
        init_db()

        # Создаём приложение
        self.app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

        self.app.add_handler(CommandHandler("_check", self.check_command))
        self.app.add_handler(CommandHandler("clear", self.clear_command))
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(MessageHandler(filters.Sticker.ALL, self.handle_sticker))
        self.app.add_handler(MessageHandler(filters.TEXT, self.handle_message))

        logger.info("🤖 Duck Bot started! Running...")
        self.app.run_polling()

if __name__ == "__main__":
    bot = DuckBotGame()
    bot.run()