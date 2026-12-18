import re
import allure


@allure.step("Нормализовать полученный текст")
def tokenize_text(text: str) -> set[str]:
    """
    Разбивает текст на атомарные слова и хештеги по правилам поиска ВК.

    :param text: str — Исходный текст поста или поискового запроса.

    :return: set[str] —
        Множество уникальных токенов (слов и хештегов) в нижнем регистре.
    """
    text = text.lower()
    # Берем слова и хештеги (решетка
    # засчитывается, только если после неё идет буква, цифра или '_')
    tokens = re.findall(r"(?:#(?=[a-za-яё0-9_]))?[a-za-яё0-9_]+", text)
    # Убираем голые подчеркивания без решетки (например, '___')
    return {t for t in tokens if t != "_" * len(t)}


@allure.step("Нормализовать текст из спецсимволов")
def normalize_special_text(text: str) -> set[str]:
    """
    Для fallback-поиска: удаляет одиночные '#' (не приклеенные к слову/тегу)
    и разбивает текст по любым пробелам на отдельные блоки.

    :return: set[str]  —
        Список очищенных текстовых блоков в нижнем регистре.
    """
    without_lonely_hash = re.sub(r"#(?![a-za-яё0-9_])", " ", text.lower())
    return set(without_lonely_hash.split())
