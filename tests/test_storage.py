"""
Тесты для модуля storage
"""

import json
import os

import pytest

from src.hh_vacancy_parser.models.vacancy import Vacancy
from src.hh_vacancy_parser.storage.abstract_storage import AbstractStorage
from src.hh_vacancy_parser.storage.json_storage import JSONStorage


class TestAbstractStorage:
    """Тесты абстрактного класса Storage"""

    def test_storage_is_abstract(self):
        """Тест, что Storage является абстрактным классом"""
        with pytest.raises(TypeError):
            AbstractStorage()


class TestJSONStorage:
    """Тесты JSONStorage"""

    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.test_filename = "test_vacancies.json"
        self.storage = JSONStorage(self.test_filename)
        self.storage.clear()

    def teardown_method(self):
        """Очистка после каждого теста"""
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)

    def test_initialization(self):
        """Тест инициализации JSONStorage"""
        storage = JSONStorage("test.json")
        assert storage.filename == "test.json"

    def test_add_vacancy(self):
        """Тест добавления вакансии"""
        vacancy = Vacancy("Python Developer", "https://hh.ru/vacancy/123", 100000, 150000, "RUR")

        self.storage.add_vacancy(vacancy)

        # Проверяем, что файл создан и содержит данные
        assert os.path.exists(self.test_filename)
        with open(self.test_filename, "r", encoding="utf-8") as file:
            data = json.load(file)
            assert len(data) == 1
            assert data[0]["title"] == "Python Developer"

    def test_prevent_duplicates(self):
        """Тест предотвращения дубликатов"""
        vacancy = Vacancy("Python Developer", "https://hh.ru/vacancy/123", 100000, 150000, "RUR")

        # Добавляем дважды
        self.storage.add_vacancy(vacancy)
        self.storage.add_vacancy(vacancy)

        with open(self.test_filename, "r", encoding="utf-8") as file:
            data = json.load(file)
            assert len(data) == 1  # Дубликат не добавлен

    def test_get_vacancies(self):
        """Тест получения вакансий"""
        vacancy1 = Vacancy("Python Developer", "url1", 100000, 150000, "RUR", "Python development")
        vacancy2 = Vacancy("Java Developer", "url2", 120000, 180000, "RUR", "Java development")

        self.storage.add_vacancy(vacancy1)
        self.storage.add_vacancy(vacancy2)

        vacancies = self.storage.get_vacancies()
        assert len(vacancies) == 2
        assert isinstance(vacancies[0], Vacancy)

    def test_get_vacancies_with_filter(self):
        """Тест фильтрации вакансий"""
        vacancy1 = Vacancy("Python Developer", "url1", 100000, 150000, "RUR", "Python development")
        vacancy2 = Vacancy("Java Developer", "url2", 120000, 180000, "RUR", "Java development")

        self.storage.add_vacancy(vacancy1)
        self.storage.add_vacancy(vacancy2)

        # Фильтрация по ключевому слову
        python_vacancies = self.storage.get_vacancies({"keyword": "python"})
        assert len(python_vacancies) == 1
        assert python_vacancies[0].title == "Python Developer"

    def test_delete_vacancy(self):
        """Тест удаления вакансии"""
        vacancy = Vacancy("Python Developer", "https://hh.ru/vacancy/123", 100000, 150000, "RUR")

        self.storage.add_vacancy(vacancy)
        assert len(self.storage.get_vacancies()) == 1

        self.storage.delete_vacancy(vacancy)
        assert len(self.storage.get_vacancies()) == 0

    def test_clear_storage(self):
        """Тест очистки хранилища"""
        vacancy = Vacancy("Python Developer", "https://hh.ru/vacancy/123", 100000, 150000, "RUR")

        self.storage.add_vacancy(vacancy)
        assert os.path.exists(self.test_filename)

        self.storage.clear()
        assert not os.path.exists(self.test_filename)
