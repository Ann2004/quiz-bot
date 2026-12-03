import logging
import os
import random
import re
import time

from dotenv import load_dotenv
import vk_api as vk
import redis
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.longpoll import VkLongPoll, VkEventType

from quiz_bot.quiz_loader import load_quiz

logger = logging.getLogger(__name__)

KEYBOARD = VkKeyboard(one_time=False)
KEYBOARD.add_button("Новый вопрос", color=VkKeyboardColor.PRIMARY)
KEYBOARD.add_button("Сдаться", color=VkKeyboardColor.NEGATIVE)
KEYBOARD.add_line()
KEYBOARD.add_button("Мой счет", color=VkKeyboardColor.SECONDARY)

def normalize(text: str) -> str:
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.split(".", 1)[0]
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def send_message(event, vk_api, message, keyboard=KEYBOARD):
    vk_api.messages.send(
        user_id=event.user_id,
        message=message,
        random_id=random.randint(1, 1000),
        keyboard=keyboard.get_keyboard() if keyboard else None,
    )


def send_new_question(event, vk_api, quiz, redis_client, user_states):
    question = random.choice(list(quiz))
    user_states[event.user_id] = {
        "awaiting_answer": True,
        "current_answer": quiz[question],
    }
    redis_client.set(f"user:{event.user_id}:question", question)
    send_message(event, vk_api, question)


def handle_new_question_request(event, vk_api, quiz, redis_client, user_states):
    send_new_question(event, vk_api, quiz, redis_client, user_states)


def handle_solution_attempt(event, vk_api, user_states):
    state = user_states.get(event.user_id)
    if not state or not state.get("awaiting_answer"):
        send_message(event, vk_api, "Сначала нажми «Новый вопрос».")
        return

    normalized_correct_answer = normalize(state["current_answer"])
    if normalize(event.text) == normalized_correct_answer:
        user_states.pop(event.user_id, None)
        send_message(
            event, vk_api,
            "Правильно! Поздравляю! Для следующего вопроса нажми «Новый вопрос».",
        )
        return

    send_message(event, vk_api, "Неправильно… Попробуешь ещё раз?")
    logger.info("Правильный ответ: %s", normalized_correct_answer)


def handle_give_up(event, vk_api, quiz, redis_client, user_states):
    state = user_states.pop(event.user_id, None)
    if state and state.get("current_answer"):
        send_message(event, vk_api, f"Правильный ответ: {state['current_answer']}")
        send_message(event, vk_api, "Следующий вопрос...")
    
    send_new_question(event, vk_api, quiz, redis_client, user_states)


def handle_message(event, vk_api, quiz, redis_client, user_states):
    text = event.text

    if text == "Новый вопрос":
        handle_new_question_request(event, vk_api, quiz, redis_client, user_states)
    elif text == "Сдаться":
        handle_give_up(event, vk_api, quiz, redis_client,user_states)
    elif text == "Мой счет":
        send_message(event, vk_api, "Тут скоро будет счёт.")
    else:
        handle_solution_attempt(event, vk_api, user_states)


def main() -> None:
    load_dotenv()
    vk_token = os.environ["VK_TOKEN"]
    redis_url = os.environ["REDIS_URL"]

    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )

    quiz = load_quiz()
    user_states = {}

    redis_client = redis.from_url(redis_url, decode_responses=True)

    vk_session = vk.VkApi(token=vk_token)
    vk_api = vk_session.get_api()
    longpoll = VkLongPoll(vk_session)

    try:
        while True:
            try:
                for event in longpoll.listen():
                    if event.type != VkEventType.MESSAGE_NEW or not event.to_me:
                        continue

                    handle_message(event, vk_api, quiz, redis_client, user_states)

            except Exception:
                logger.exception("VK-бот: ошибка longpoll")
                time.sleep(10)
                continue
    finally:
        redis_client.close()


if __name__ == "__main__":
    main()