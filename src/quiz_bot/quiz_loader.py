import re
from pathlib import Path


def load_quiz() -> dict[str, str]:
    path = next(Path("quiz_questions").glob("*.txt"))
    with open(path, "r", encoding="KOI8-R") as quiz_file:
        quiz_contents = quiz_file.read()

    quiz_blocks = quiz_contents.split("\n\n\n")

    quiz = {}
    for block in quiz_blocks:
        if "Вопрос" not in block:
            continue

        match = re.search(r"Вопрос\s+\d+\s*:", block)
        after_question_header = block[match.end():]
        question = after_question_header.split("Ответ:")[0].strip()

        answer_part = block.split("Ответ:", 1)[1]
        for sep in ("Источник:", "Комментарий:", "Автор:"):
            answer_part = answer_part.split(sep)[0]
        answer = answer_part.strip()

        question = " ".join(question.split())
        answer = " ".join(answer.split())

        quiz[question] = answer

    return quiz
