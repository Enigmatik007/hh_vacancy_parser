"""
Тесты для функций фильтрации и сортировки
"""

from src.hh_vacancy_parser.models.vacancy import Vacancy
from src.hh_vacancy_parser.utils.filters import (
    filter_by_currency,
    filter_vacancies,
    get_top_vacancies,
    get_vacancies_by_salary,
    get_vacancies_with_salary,
    sort_vacancies,
)


class TestFilters:
    """Тесты функций фильтрации"""

    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.vacancies = [
            Vacancy(
                "Python Developer",
                "url1",
                100000,
                150000,
                "RUR",
                "Python development",
                "Python experience",
            ),
            Vacancy(
                "Java Developer",
                "url2",
                120000,
                180000,
                "RUR",
                "Java development",
                "Java experience",
            ),
            Vacancy(
                "Frontend Developer",
                "url3",
                80000,
                120000,
                "USD",
                "JavaScript development",
                "JS experience",
            ),
            Vacancy(
                "Backend Developer",
                "url4",
                None,
                None,
                None,
                "Backend development",
                "Backend skills",
            ),
        ]

    def test_filter_vacancies_with_keywords(self):
        """Тест фильтрации по ключевым словам"""
        filtered = filter_vacancies(self.vacancies, ["python"])
        assert len(filtered) == 1
        assert filtered[0].title == "Python Developer"

    def test_filter_vacancies_multiple_keywords(self):
        """Тест фильтрации по нескольким ключевым словам"""
        filtered = filter_vacancies(self.vacancies, ["developer", "python"])
        assert len(filtered) == 1
        assert filtered[0].title == "Python Developer"

    def test_filter_vacancies_no_keywords(self):
        """Тест фильтрации без ключевых слов"""
        filtered = filter_vacancies(self.vacancies, None)
        assert len(filtered) == len(self.vacancies)

    def test_get_vacancies_by_salary_range(self):
        """Тест фильтрации по диапазону зарплат"""
        filtered = get_vacancies_by_salary(self.vacancies, "90000-130000")
        # Должны остаться вакансии, которые пересекаются с диапазоном 90000-130000:
        # Python Developer: 100000-150000 → пересекается → проходит
        # Java Developer: 120000-180000 → пересекается → проходит
        # Frontend Developer: 80000-120000 → пересекается → проходит
        # Backend Developer: нет зарплаты → не проходит
        assert len(filtered) == 3
        # Проверяем что все вакансии действительно пересекаются с диапазоном
        for vacancy in filtered:
            assert not (vacancy.salary_to < 90000 or vacancy.salary_from > 130000)

    def test_get_vacancies_by_min_salary(self):
        """Тест фильтрации по минимальной зарплате"""
        filtered = get_vacancies_by_salary(self.vacancies, "110000")
        # Должны остаться вакансии, где верхняя граница >= 110000:
        # Python Developer: 100000-150000 → 150000 >= 110000 → проходит
        # Java Developer: 120000-180000 → 180000 >= 110000 → проходит
        # Frontend Developer: 80000-120000 → 120000 >= 110000 → проходит
        # Backend Developer: нет зарплаты → не проходит
        assert len(filtered) == 3
        assert all(vacancy.salary_to >= 110000 for vacancy in filtered)

    def test_sort_vacancies(self):
        """Тест сортировки вакансий"""
        sorted_vacancies = sort_vacancies(self.vacancies)
        salaries = [v.salary_from for v in sorted_vacancies if v.salary_from]
        assert salaries == sorted(salaries, reverse=True)

    def test_get_top_vacancies(self):
        """Тест получения топ N вакансий"""
        top_2 = get_top_vacancies(self.vacancies, 2)
        assert len(top_2) == 2

    def test_get_top_vacancies_no_limit(self):
        """Тест получения всех вакансий при отсутствии лимита"""
        all_vacancies = get_top_vacancies(self.vacancies, None)
        assert len(all_vacancies) == len(self.vacancies)

    def test_filter_by_currency(self):
        """Тест фильтрации по валюте"""
        rur_vacancies = filter_by_currency(self.vacancies, "RUR")
        assert len(rur_vacancies) == 2
        assert all(v.currency == "RUR" for v in rur_vacancies)

    def test_get_vacancies_with_salary(self):
        """Тест получения вакансий с указанной зарплатой"""
        with_salary = get_vacancies_with_salary(self.vacancies)
        assert len(with_salary) == 3
        assert all(v.salary_from > 0 or v.salary_to > 0 for v in with_salary)


class TestEdgeCases:
    """Тесты граничных случаев"""

    def test_empty_vacancies_list(self):
        """Тест работы с пустым списком вакансий"""
        empty_list = []
        assert filter_vacancies(empty_list, ["python"]) == []
        assert get_vacancies_by_salary(empty_list, "100000") == []
        assert sort_vacancies(empty_list) == []
        assert get_top_vacancies(empty_list, 5) == []

    def test_invalid_salary_range(self):
        """Тест обработки неверного формата зарплаты"""
        vacancies = [Vacancy("Test", "url", 100000, 150000, "RUR")]
        # Неверный формат должен вернуть пустой список (как реализовано в функции)
        result = get_vacancies_by_salary(vacancies, "invalid-format")
        assert len(result) == 0  # Исправлено: при неверном формате возвращается пустой список
