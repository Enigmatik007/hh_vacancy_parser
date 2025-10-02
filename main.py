"""
Главный модуль для взаимодействия с пользователем
Парсер вакансий с HH.ru
"""

from src.hh_vacancy_parser.api.hh_api import HH
from src.hh_vacancy_parser.models.vacancy import Vacancy
from src.hh_vacancy_parser.storage.json_storage import JSONStorage
from src.hh_vacancy_parser.utils.filters import (
    filter_vacancies,
    get_top_vacancies,
    get_vacancies_by_salary,
    print_vacancies,
    sort_vacancies,
)


def search_and_save_vacancies(hh_api: HH, storage: JSONStorage, query: str) -> list[Vacancy]:
    """Загружает вакансии по запросу, сохраняет в хранилище и возвращает список"""
    hh_api.load_vacancies(query)
    vacancies_data = hh_api.get_vacancies()

    if not vacancies_data:
        return []

    vacancies = Vacancy.cast_to_object_list(vacancies_data)

    storage.clear()  # очищаем старые данные
    for vacancy in vacancies:
        storage.add_vacancy(vacancy)

    return vacancies


def apply_filters(vacancies: list[Vacancy]) -> list[Vacancy]:
    """Применяет фильтры, вводимые пользователем"""
    # Количество вакансий для вывода
    try:
        top_n_input = input(
            "Введите количество вакансий для вывода в топ N (Enter - все): "
        ).strip()
        top_n = int(top_n_input) if top_n_input else None
    except ValueError:
        print("⚠️ Неверный формат числа, будут показаны все вакансии")
        top_n = None

    # Ключевые слова
    filter_words_input = input(
        "Введите ключевые слова для фильтрации вакансий (через пробел): "
    ).strip()
    filter_words = filter_words_input.split() if filter_words_input else None

    # Диапазон зарплат
    salary_range = (
        input("Введите диапазон зарплат (например: 100000-150000 или 100000): ").strip() or None
    )

    filtered = vacancies
    if filter_words:
        filtered = filter_vacancies(filtered, filter_words)
        print(f"После фильтрации по ключевым словам: {len(filtered)} вакансий")

    if salary_range:
        filtered = get_vacancies_by_salary(filtered, salary_range)
        print(f"После фильтрации по зарплате: {len(filtered)} вакансий")

    if not filtered:
        print("❌ После применения фильтров вакансии не найдены")
        return []

    # сортировка и топ
    sorted_vacancies = sort_vacancies(filtered)
    return get_top_vacancies(sorted_vacancies, top_n)


def show_additional_options(storage: JSONStorage, hh_api: HH, query: str) -> None:
    """Меню дополнительных опций"""
    while True:
        print("\n" + "=" * 40)
        print("ДОПОЛНИТЕЛЬНЫЕ ОПЦИИ")
        print("=" * 40)
        print("1. Новый поиск")
        print("2. Очистить хранилище")
        print("3. Показать все сохранённые вакансии")
        print("4. Выйти")

        choice = input("\nВыберите опцию (1-4): ").strip()

        if choice == "1":
            return "new_search"

        elif choice == "2":
            storage.clear()
            print("✅ Хранилище очищено")

        elif choice == "3":
            all_vacancies = storage.get_vacancies()
            if all_vacancies:
                print(f"\n📊 Всего сохранено вакансий: {len(all_vacancies)}")
                print_vacancies(all_vacancies[:10])
                if len(all_vacancies) > 10:
                    print(f"... и ещё {len(all_vacancies) - 10} вакансий")
            else:
                print("📭 Хранилище пустое")

        elif choice == "4":
            print("👋 Выход из программы")
            return "exit"

        else:
            print("❌ Неверный выбор, попробуйте снова")


def user_interaction() -> None:
    """Основное взаимодействие с пользователем"""
    print("=" * 60)
    print("        ПАРСЕР ВАКАНСИЙ С HH.RU")
    print("=" * 60)

    hh_api = HH()
    storage = JSONStorage()

    while True:
        query = input("\nВведите поисковый запрос для поиска вакансий: ").strip()
        if not query:
            print("⚠️ Поисковый запрос не может быть пустым!")
            continue

        print(f"\n🔍 Ищем вакансии по запросу: '{query}'...")
        vacancies = search_and_save_vacancies(hh_api, storage, query)

        if not vacancies:
            print("❌ Вакансии не найдены! Попробуйте другой запрос.")
            continue

        print(f"✅ Загружено {len(vacancies)} вакансий и сохранено в хранилище")

        top_vacancies = apply_filters(vacancies)
        if top_vacancies:
            print("\n" + "=" * 60)
            print("РЕЗУЛЬТАТЫ ПОИСКА")
            print("=" * 60)
            print_vacancies(top_vacancies)

        # меню дополнительных опций
        action = show_additional_options(storage, hh_api, query)
        if action == "exit":
            break
        elif action == "new_search":
            continue


def main() -> None:
    """Главная функция"""
    try:
        user_interaction()
    except KeyboardInterrupt:
        print("\n\n⚠️ Программа прервана пользователем")
    finally:
        print("\nСпасибо за использование парсера вакансий!")


if __name__ == "__main__":
    main()
