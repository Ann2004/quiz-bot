import os
import random

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from quiz_loader import load_quiz

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["Новый вопрос", "Сдаться"],
        ["Мой счет"],
    ],
    resize_keyboard=True,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.message.reply_text(f"Привет, {user.first_name}! Я бот для викторин.", reply_markup=MAIN_KEYBOARD)


async def new_question(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    question = random.choice(list(QUIZ))
    context.user_data["current_question"] = question
    await update.message.reply_text(question, reply_markup=MAIN_KEYBOARD)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text

    if text == "Новый вопрос":
        await new_question(update, context)


def main() -> None:
    global QUIZ
    load_dotenv()
    tg_token = os.environ['TG_TOKEN']

    QUIZ = load_quiz()

    application = Application.builder().token(tg_token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling()


if __name__ == '__main__':
    main()
