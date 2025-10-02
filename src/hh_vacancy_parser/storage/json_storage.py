"""
Класс для работы с JSON-файлами
"""

import json
import os
from typing import Any, Dict, List, Optional

from src.hh_vacancy_parser.models.vacancy import Vacancy
from src.hh_vacancy_parser.utils.filters import (  # используем проверенную логику фильтрации
    get_vacancies_by_salary,
)

from .abstract_storage import AbstractStorage


class JSONStorage(AbstractStorage):
    """Класс для работы с вакансиями в JSON-файле"""

    def __init__(self, filename: Optional[str] = "data/vacancies.json") -> None:
        """
        Инициализирует хранилище JSON.

        Args:
            filename: Путь к JSON-файлу для хранения вакансий. По умолчанию "data/vacancies.json"
        """
        self.filename = filename
        self._ensure_directory_exists()

    def _ensure_directory_exists(self) -> None:
        """Создает директорию для файла, если она не существует."""
        if self.filename:
            directory = os.path.dirname(self.filename)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """
        Читает вакансии из JSON-файла.

        Returns:
            Список словарей с данными вакансий
        """
        if not self.filename or not os.path.exists(self.filename):
            return []

        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, list):
                    return data
                else:
                    return []
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """
        Записывает вакансии в JSON-файл.

        Args:
            vacancies: Список словарей с данными вакансий для записи
        """
        if not self.filename:
            return

        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(vacancies, file, ensure_ascii=False, indent=2)

    def _is_duplicate(self, vacancy: Vacancy, vacancies_data: List[Dict[str, Any]]) -> bool:
        """
        Проверяет, существует ли вакансия в хранилище.

        Args:
            vacancy: Вакансия для проверки
            vacancies_data: Данные вакансий из хранилища

        Returns:
            True если вакансия уже существует, иначе False
        """
        for existing_vacancy in vacancies_data:
            if (
                existing_vacancy.get("url") == vacancy.url
                and existing_vacancy.get("title") == vacancy.title
            ):
                return True
        return False

    def add_vacancy(self, vacancy: Vacancy) -> None:
        """
        Добавляет вакансию в хранилище.

        Args:
            vacancy: Вакансия для добавления
        """
        vacancies_data = self._read_vacancies()

        if not self._is_duplicate(vacancy, vacancies_data):
            vacancies_data.append(vacancy.to_dict())
            self._write_vacancies(vacancies_data)
            print(f"Вакансия '{vacancy.title}' добавлена в хранилище")
        else:
            print(f"Вакансия '{vacancy.title}' уже существует в хранилище")

    def get_vacancies(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """
        Получает вакансии из хранилища с возможностью фильтрации.

        Args:
            criteria: Критерии фильтрации (ключевые слова, диапазон зарплат)

        Returns:
            Список отфильтрованных вакансий
        """
        vacancies_data = self._read_vacancies()
        vacancies = [Vacancy(**data) for data in vacancies_data]

        if not criteria:
            return vacancies

        keyword = criteria.get("keyword")
        salary_range = criteria.get("salary_range") or criteria.get("min_salary")

        filtered_vacancies = vacancies

        if keyword:
            filtered = []
            for vacancy in filtered_vacancies:
                search_text = (
                    f"{getattr(vacancy, 'title', '')} {getattr(vacancy, 'description', '')} {getattr(vacancy, 'requirements', '')}"
                ).lower()
                if keyword.lower() in search_text:
                    filtered.append(vacancy)
            filtered_vacancies = filtered

        if salary_range:
            try:
                filtered_vacancies = get_vacancies_by_salary(filtered_vacancies, str(salary_range))
            except Exception:
                filtered_vacancies = []

        return filtered_vacancies

    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """
        Удаляет вакансию из хранилища.

        Args:
            vacancy: Вакансия для удаления
        """
        vacancies_data = self._read_vacancies()

        initial_count = len(vacancies_data)
        vacancies_data = [
            v
            for v in vacancies_data
            if not (v.get("url") == vacancy.url and v.get("title") == vacancy.title)
        ]

        if len(vacancies_data) < initial_count:
            self._write_vacancies(vacancies_data)
            print(f"Вакансия '{vacancy.title}' удалена из хранилища")
        else:
            print(f"Вакансия '{vacancy.title}' не найдена в хранилище")

    def clear(self) -> None:
        """Очищает хранилище, удаляя файл с вакансиями."""
        if self.filename and os.path.exists(self.filename):
            os.remove(self.filename)
            print("Хранилище очищено")
        else:
            print("Хранилище уже пустое")
