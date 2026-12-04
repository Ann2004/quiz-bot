import re


def normalize(text: str) -> str:
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.split(".", 1)[0]
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())
