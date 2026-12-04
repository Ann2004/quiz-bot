# Бот викторин
Telegram и ВК бот, который задаёт случайный вопрос из базы и проверяет ответ пользователя на правильность.

### Возможности
- Кнопка «Новый вопрос» - показывает новый вопрос и ожидает ответ от пользователя.
- Кнопка «Сдаться» - Если верный ответ угадать не получается, данная кнопка показывает правильный ответ, после чего выдаёт следующий вопрос.
- Случайный вопрос выбирается из текстового файла `quiz_questions/*.txt`. Можно указать другой путь к файлу.
- Выданный пользователю вопрос сохраняется в Redis

### Установка
В папке проекта создайте .env файл со следующими переменными окружения:
```
TG_TOKEN=your-tg-bot-token
REDIS_URL=your-redis-url
VK_TOKEN=your-vk-chat-token
```
- TG_TOKEN - Создайте Telegram бот, используя [BotFather](https://telegram.me/BotFather), и получите API токен бота.
- REDIS_URL - строка подключения к серверу Redis (установить [Redis локально](https://redis-docs.ru/operate/oss_and_stack/install/install-redis/) или [Redislabs](https://redislabs.com/)).
- VK_TOKEN - Создайте сообщество во Вконтакте и получите API ключ сообщества.

Можно указать путь к текстовому файлу с вопросами и ответами викторины:
```
QUIZ_FILE_PATH=file_path
```
По умолчанию текстовый файл читается из `quiz_questions/`

### Создание виртуального окружения

В качестве пакетного менеджера в проекте используется [uv](https://docs.astral.sh/uv/).

[Установите uv](https://gitlab.dvmn.org/root/fastapi-articles/-/wikis/Uv-package-manager#1-%D1%83%D1%81%D1%82%D0%B0%D0%BD%D0%BE%D0%B2%D0%BA%D0%B0-uv) и в корне репозитория выполните команду:

```
$ uv sync
```
[uv](https://docs.astral.sh/uv/) создаст виртуальное окружение, установит необходимую версию Python и все необходимые зависимости.

После этого активируйте виртуальное окружение в текущей сессии терминала:

```
$ source .venv/bin/activate  # для Linux
$ .\.venv\Scripts\activate  # Для Windows
$ source .venv/Scripts/activate # Для Git Bash
```

### Telegram бот
Запустите скрипт из командной строки:
```
python src/quiz_bot/tg_bot.py
```

Пример бота в Телеграм - [@historyQuizz_dvmnBot](https://t.me/historyQuizz_dvmnBot)

![ТГ-бот](screenshots/tg_bot.png)

### ВК бот
Запустите скрипт из командной строки:
```
python src/quiz_bot/vk_bot.py
```

Пример бота в ВК - https://vk.ru/club242101970

![ВК-бот](screenshots/vk_bot.png)
