import logging
import os
import random
import re

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import redis.asyncio as redis

from quiz_bot.quiz_loader import load_quiz

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["Новый вопрос", "Сдаться"],
        ["Мой счет"],
    ],
    resize_keyboard=True,
)


def normalize(text: str) -> str:
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.split(".", 1)[0]
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.message.reply_text(f"Привет, {user.first_name}! Я бот для викторин.", reply_markup=MAIN_KEYBOARD)


async def new_question(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    quiz = context.application.bot_data["quiz"]
    redis_client = context.application.bot_data["redis"]
    
    question = random.choice(list(quiz))
    context.user_data["current_question"] = question
    context.user_data["current_answer"] = quiz[question]

    await redis_client.set(f"user:{update.effective_user.id}:question", question)

    await update.message.reply_text(question, reply_markup=MAIN_KEYBOARD)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text

    if text == "Новый вопрос":
        await new_question(update, context)
        return

    correct_answer = context.user_data.get("current_answer")
    if correct_answer is None:
        await update.message.reply_text("Сначала нажми «Новый вопрос».", reply_markup=MAIN_KEYBOARD)
        return

    normalized_correct_answer = normalize(correct_answer)
    if normalize(text) == normalized_correct_answer:
        context.user_data.pop("current_answer", None)
        await update.message.reply_text(
            "Правильно! Поздравляю! Для следующего вопроса нажми «Новый вопрос».",
            reply_markup=MAIN_KEYBOARD,
        )
    else:
        await update.message.reply_text(
            "Неправильно… Попробуешь ещё раз?",
            reply_markup=MAIN_KEYBOARD,
        )
        logging.info("Правильный ответ: %s", normalized_correct_answer)


async def post_shutdown(application: Application) -> None:
    await application.bot_data["redis"].aclose()


async def current(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Получить вопрос, сохранённый в Redis для текущего пользователя."""
    redis_client = context.application.bot_data["redis"]
    question = await redis_client.get(f"user:{update.effective_user.id}:question")

    if question is None:
        logging.info("[user %s] вопроса в БД нет", update.effective_user.id)
    else:
        logging.info("[user %s] вопрос: %s", update.effective_user.id, question)


def main() -> None:
    load_dotenv()
    tg_token = os.environ['TG_TOKEN']
    redis_url = os.environ["REDIS_URL"]

    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)

    application = Application.builder().token(tg_token).post_shutdown(post_shutdown).build()

    redis_client = redis.from_url(redis_url, decode_responses=True)

    application.bot_data["redis"] = redis_client
    application.bot_data["quiz"] = load_quiz()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("current", current))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling()


if __name__ == '__main__':
    main()
