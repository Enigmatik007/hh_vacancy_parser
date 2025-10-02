"""
Вспомогательные функции для фильтрации и сортировки вакансий
"""

from typing import List, Optional

from src.hh_vacancy_parser.models.vacancy import Vacancy


def filter_vacancies(
    vacancies: List[Vacancy], filter_words: Optional[List[str]] = None
) -> List[Vacancy]:
    """
    Фильтрует вакансии по ключевым словам в описании

    Args:
        vacancies: Список вакансий для фильтрации
        filter_words: Список ключевых слов для поиска

    Returns:
        List[Vacancy]: Отфильтрованный список вакансий
    """
    if not filter_words:
        return vacancies

    filtered_vacancies = []
    for vacancy in vacancies:
        # Собираем весь текст для поиска
        search_text = (f"{vacancy.title} {vacancy.description} {vacancy.requirements}").lower()

        # Проверяем, содержатся ли все ключевые слова в тексте
        if all(word.lower() in search_text for word in filter_words if word.strip()):
            filtered_vacancies.append(vacancy)

    return filtered_vacancies


def get_vacancies_by_salary(
    vacancies: List[Vacancy], salary_range: Optional[str] = None
) -> List[Vacancy]:
    """
    Фильтрует вакансии по диапазону зарплат

    Args:
        vacancies: Список вакансий для фильтрации
        salary_range: Диапазон зарплат в формате "100000-150000" или "100000" для минимальной зарплаты

    Returns:
        List[Vacancy]: Отфильтрованный список вакансий
    """
    if not salary_range:
        return vacancies

    try:
        # Парсим диапазон зарплат
        if "-" in salary_range:
            salary_from_str, salary_to_str = salary_range.split("-")
            min_salary = int(salary_from_str.strip())
            max_salary = int(salary_to_str.strip())
        else:
            # Если указана одна цифра - ищем от этой суммы
            min_salary = int(salary_range.strip())
            max_salary = None  # Без верхней границы

        filtered_vacancies = []
        for vacancy in vacancies:
            # Пропускаем вакансии без зарплаты
            if vacancy.salary_from is None and vacancy.salary_to is None:
                continue

            # Проверяем разные сценарии:
            # 1. Если указаны обе границы - проверяем пересечение диапазонов
            # 2. Если указана только нижняя граница - проверяем её
            # 3. Если указана только верхняя граница - проверяем её

            vacancy_passes = False

            if vacancy.salary_from is not None and vacancy.salary_to is not None:
                # Обе границы указаны - проверяем пересечение диапазонов
                if max_salary is None:
                    # Без верхней границы - проверяем только нижнюю
                    if vacancy.salary_from >= min_salary:
                        vacancy_passes = True
                else:
                    # С верхней границей - проверяем пересечение
                    if not (vacancy.salary_to < min_salary or vacancy.salary_from > max_salary):
                        vacancy_passes = True
            elif vacancy.salary_from is not None:
                # Только нижняя граница - проверяем её
                if max_salary is None:
                    if vacancy.salary_from >= min_salary:
                        vacancy_passes = True
                else:
                    if vacancy.salary_from >= min_salary and vacancy.salary_from <= max_salary:
                        vacancy_passes = True
            elif vacancy.salary_to is not None:
                # Только верхняя граница - проверяем её
                if max_salary is None:
                    if vacancy.salary_to >= min_salary:
                        vacancy_passes = True
                else:
                    if vacancy.salary_to >= min_salary and vacancy.salary_to <= max_salary:
                        vacancy_passes = True

            if vacancy_passes:
                filtered_vacancies.append(vacancy)

        return filtered_vacancies

    except (ValueError, AttributeError):
        print("Ошибка: неверный формат диапазона зарплат")
        return vacancies


def sort_vacancies(vacancies: List[Vacancy]) -> List[Vacancy]:
    """
    Сортирует вакансии по убыванию зарплаты

    Args:
        vacancies: Список вакансий для сортировки

    Returns:
        List[Vacancy]: Отсортированный список вакансий
    """
    return sorted(vacancies, reverse=True)


def get_top_vacancies(vacancies: List[Vacancy], top_n: Optional[int] = None) -> List[Vacancy]:
    """
    Возвращает топ N вакансий

    Args:
        vacancies: Список вакансий
        top_n: Количество вакансий для возврата

    Returns:
        List[Vacancy]: Список топ N вакансий
    """
    if not top_n or top_n <= 0:
        return vacancies

    return vacancies[:top_n]


def print_vacancies(vacancies: List[Vacancy]) -> None:
    """
    Выводит вакансии в читаемом формате

    Args:
        vacancies: Список вакансий для вывода
    """
    if not vacancies:
        print("Вакансии не найдены")
        return

    print(f"\nНайдено вакансий: {len(vacancies)}")
    print("=" * 80)

    for i, vacancy in enumerate(vacancies, 1):
        print(f"{i}. {vacancy.title}")
        print(f"   Зарплата: {vacancy.salary_info}")
        print(f"   Ссылка: {vacancy.url}")

        if vacancy.description:
            # Обрезаем длинное описание
            desc = (
                vacancy.description[:100] + "..."
                if len(vacancy.description) > 100
                else vacancy.description
            )
            print(f"   Описание: {desc}")

        print("-" * 40)


def filter_by_currency(vacancies: List[Vacancy], currency: str) -> List[Vacancy]:
    """
    Фильтрует вакансии по валюте зарплаты

    Args:
        vacancies: Список вакансий для фильтрации
        currency: Валюта для фильтрации (RUR, USD, EUR, etc.)

    Returns:
        List[Vacancy]: Отфильтрованный список вакансий
    """
    return [v for v in vacancies if v.currency and v.currency.upper() == currency.upper()]


def get_vacancies_with_salary(vacancies: List[Vacancy]) -> List[Vacancy]:
    """
    Возвращает только вакансии с указанной зарплатой

    Args:
        vacancies: Список вакансий для фильтрации

    Returns:
        List[Vacancy]: Список вакансий с указанной зарплатой
    """
    return [v for v in vacancies if v.salary_from > 0 or v.salary_to > 0]
