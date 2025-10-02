"""
Вспомогательные функции для фильтрации и сортировки вакансий
"""

import re
from typing import Any, List, Optional, Tuple

from src.hh_vacancy_parser.models.vacancy import Vacancy


def _clean_int(value: Any) -> Optional[int]:
    """
    Преобразует значение в целое число, очищая от форматирования.

    Args:
        value: Значение для преобразования

    Returns:
        Целое число или None если преобразование невозможно
    """
    if value is None:
        return None
    if isinstance(value, (int, float)):
        try:
            return int(value)
        except Exception:
            return None
    if isinstance(value, str):
        s = value.strip()
        s = s.replace("\xa0", "").replace(" ", "").replace(",", "")
        m = re.search(r"(-?\d+)", s)
        if m:
            try:
                return int(m.group(1))
            except Exception:
                return None
    return None


def _get_vacancy_salary_bounds(vacancy: Vacancy) -> Tuple[Optional[int], Optional[int]]:
    """
    Извлекает границы зарплаты из вакансии.

    Args:
        vacancy: Вакансия для анализа

    Returns:
        Кортеж (минимальная зарплата, максимальная зарплата)
    """
    s_from = None
    s_to = None

    if hasattr(vacancy, "salary_from"):
        s_from = getattr(vacancy, "salary_from")
    if hasattr(vacancy, "salary_to"):
        s_to = getattr(vacancy, "salary_to")

    salary_attr = getattr(vacancy, "salary", None)
    if isinstance(salary_attr, dict):
        if s_from is None:
            s_from = salary_attr.get("from")
        if s_to is None:
            s_to = salary_attr.get("to")

    s_from = _clean_int(s_from)
    s_to = _clean_int(s_to)

    return s_from, s_to


def _parse_salary_range(salary_range: str) -> Optional[Tuple[int, Optional[int]]]:
    """
    Парсит строку диапазона зарплат.

    Args:
        salary_range: Строка диапазона зарплат в формате "100000" или "100000-150000"

    Returns:
        Кортеж (минимальная зарплата, максимальная зарплата) или None при ошибке
    """
    if not salary_range or not salary_range.strip():
        return None

    s = salary_range.strip()
    if "-" in s:
        parts = s.split("-", 1)
        try:
            low = int(parts[0].strip().replace("\xa0", "").replace(" ", "").replace(",", ""))
            high = int(parts[1].strip().replace("\xa0", "").replace(" ", "").replace(",", ""))
        except ValueError:
            return None
        if low > high:
            low, high = high, low
        return low, high
    else:
        try:
            low = int(s.replace("\xa0", "").replace(" ", "").replace(",", ""))
            return low, None
        except ValueError:
            return None


def filter_vacancies(
    vacancies: List[Vacancy], filter_words: Optional[List[str]] = None
) -> List[Vacancy]:
    """
    Фильтрует вакансии по ключевым словам.

    Args:
        vacancies: Список вакансий для фильтрации
        filter_words: Список ключевых слов для поиска

    Returns:
        Отфильтрованный список вакансий
    """
    if not filter_words:
        return vacancies

    filtered_vacancies: List[Vacancy] = []
    for vacancy in vacancies:
        search_text = (
            f"{getattr(vacancy, 'title', '')} {getattr(vacancy, 'description', '')} {getattr(vacancy, 'requirements', '')}"
        ).lower()

        words = [w.lower() for w in filter_words if w and w.strip()]
        if not words:
            continue

        if all(word in search_text for word in words):
            filtered_vacancies.append(vacancy)

    return filtered_vacancies


def get_vacancies_by_salary(vacancies: List[Vacancy], salary_range: str) -> List[Vacancy]:
    """
    Фильтрует вакансии по диапазону зарплат.

    Args:
        vacancies: Список вакансий для фильтрации
        salary_range: Диапазон зарплат в формате "100000" или "100000-150000"

    Returns:
        Отфильтрованный список вакансий
    """
    parsed = _parse_salary_range(salary_range)
    if parsed is None:
        print("❌ Неверный формат диапазона зарплат. Ожидается '100000' или '100000-150000'")
        return []

    user_min, user_max = parsed  # user_max может быть None

    filtered: List[Vacancy] = []

    for vacancy in vacancies:
        vac_from, vac_to = _get_vacancy_salary_bounds(vacancy)

        if vac_from is None and vac_to is None:
            continue

        vac_lower = vac_from if vac_from is not None else -(10**18)
        vac_upper = vac_to if vac_to is not None else 10**18

        if user_max is None:
            if vac_upper >= user_min and vac_lower <= 10**18:
                filtered.append(vacancy)
        else:
            if not (vac_upper < user_min or vac_lower > user_max):
                filtered.append(vacancy)

    return filtered


def sort_vacancies(vacancies: List[Vacancy]) -> List[Vacancy]:
    """
    Сортирует вакансии по убыванию зарплаты.

    Args:
        vacancies: Список вакансий для сортировки

    Returns:
        Отсортированный список вакансий
    """
    try:
        return sorted(vacancies, reverse=True)
    except Exception:

        def _key(v: Vacancy) -> int:
            val = getattr(v, "salary_from", None)
            return int(val) if val is not None else -(10**9)

        return sorted(vacancies, key=_key, reverse=True)


def get_top_vacancies(vacancies: List[Vacancy], top_n: Optional[int] = None) -> List[Vacancy]:
    """
    Возвращает топ N вакансий.

    Args:
        vacancies: Список вакансий
        top_n: Количество вакансий для возврата

    Returns:
        Список топ N вакансий
    """
    if not top_n or top_n <= 0:
        return vacancies
    return vacancies[:top_n]


def print_vacancies(vacancies: List[Vacancy]) -> None:
    """
    Выводит вакансии в консоль в читаемом формате.

    Args:
        vacancies: Список вакансий для вывода
    """
    if not vacancies:
        print("Вакансии не найдены")
        return

    print(f"\nНайдено вакансий: {len(vacancies)}")
    print("=" * 80)

    for i, vacancy in enumerate(vacancies, 1):
        title = getattr(vacancy, "title", "<Без названия>")
        salary_info = getattr(vacancy, "salary_info", None) or getattr(vacancy, "salary", None)
        url = getattr(vacancy, "url", "<ссылка отсутствует>")
        description = getattr(vacancy, "description", "") or ""

        print(f"{i}. {title}")
        print(f"   Зарплата: {salary_info}")
        print(f"   Ссылка: {url}")

        if description:
            desc = description[:100] + "..." if len(description) > 100 else description
            print(f"   Описание: {desc}")

        print("-" * 40)


def filter_by_currency(vacancies: List[Vacancy], currency: str) -> List[Vacancy]:
    """
    Фильтрует вакансии по валюте зарплаты.

    Args:
        vacancies: Список вакансий для фильтрации
        currency: Код валюты (например, "RUB", "USD")

    Returns:
        Отфильтрованный список вакансий
    """
    return [
        v
        for v in vacancies
        if getattr(v, "currency", None) and getattr(v, "currency", "").upper() == currency.upper()
    ]


def get_vacancies_with_salary(vacancies: List[Vacancy]) -> List[Vacancy]:
    """
    Возвращает вакансии с указанной зарплатой.

    Args:
        vacancies: Список вакансий для фильтрации

    Returns:
        Список вакансий с указанной зарплатой
    """
    result: List[Vacancy] = []
    for v in vacancies:
        s_from, s_to = _get_vacancy_salary_bounds(v)
        if (s_from is not None and s_from > 0) or (s_to is not None and s_to > 0):
            result.append(v)
    return result
