"""
Тесты для класса Vacancy
"""

from src.hh_vacancy_parser.models.vacancy import Vacancy


class TestVacancy:
    """Тесты для класса Vacancy"""

    def test_vacancy_creation(self):
        """Тест создания вакансии"""
        vacancy = Vacancy(
            title="Python Developer",
            url="https://hh.ru/vacancy/123",
            salary_from=100000,
            salary_to=150000,
            currency="RUR",
            description="Разработка Python приложений",
            requirements="Опыт работы от 3 лет",
        )

        assert vacancy.title == "Python Developer"
        assert vacancy.url == "https://hh.ru/vacancy/123"
        assert vacancy.salary_from == 100000
        assert vacancy.salary_to == 150000
        assert vacancy.currency == "RUR"

    def test_vacancy_without_salary(self):
        """Тест создания вакансии без зарплаты"""
        vacancy = Vacancy(title="Python Developer", url="https://hh.ru/vacancy/123")

        assert vacancy.salary_from == 0
        assert vacancy.salary_to == 0
        assert vacancy.salary_info == "Зарплата не указана"

    def test_salary_info(self):
        """Тест форматирования информации о зарплате"""
        # Зарплата от и до
        vacancy1 = Vacancy("Test", "url", 100000, 150000, "RUR")
        assert vacancy1.salary_info == "100000 - 150000 RUR"

        # Только от
        vacancy2 = Vacancy("Test", "url", 100000, None, "RUR")
        assert vacancy2.salary_info == "от 100000 RUR"

        # Только до
        vacancy3 = Vacancy("Test", "url", None, 150000, "RUR")
        assert vacancy3.salary_info == "до 150000 RUR"

    def test_comparison_methods(self):
        """Тест методов сравнения вакансий"""
        vacancy_low = Vacancy("Low", "url1", 50000, 70000, "RUR")
        vacancy_high = Vacancy("High", "url2", 100000, 150000, "RUR")

        assert vacancy_low < vacancy_high
        assert vacancy_high > vacancy_low
        assert vacancy_low <= vacancy_high
        assert vacancy_high >= vacancy_low

    def test_cast_to_object_list(self):
        """Тест преобразования данных API в объекты Vacancy"""
        api_data = [
            {
                "name": "Python Developer",
                "alternate_url": "https://hh.ru/vacancy/123",
                "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
                "snippet": {
                    "responsibility": "Разработка приложений",
                    "requirement": "Опыт работы 3+ года",
                },
            }
        ]

        vacancies = Vacancy.cast_to_object_list(api_data)

        assert len(vacancies) == 1
        assert isinstance(vacancies[0], Vacancy)
        assert vacancies[0].title == "Python Developer"
        assert vacancies[0].salary_from == 100000
