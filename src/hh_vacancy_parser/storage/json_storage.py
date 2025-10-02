"""
Класс для работы с JSON-файлами
"""

import json
import os
from typing import Any, Dict, List, Optional

from src.hh_vacancy_parser.models.vacancy import Vacancy

from .abstract_storage import AbstractStorage


class JSONStorage(AbstractStorage):
    """Класс для работы с вакансиями в JSON-файле"""

    def __init__(self, filename: Optional[str] = "data/vacancies.json") -> None:
        """
        Инициализация JSON хранилища

        Args:
            filename: Имя JSON файла для хранения данных
        """
        self.filename = filename
        self._ensure_directory_exists()

    def _ensure_directory_exists(self) -> None:
        """Создает директорию для файла, если она не существует"""
        if self.filename:
            directory = os.path.dirname(self.filename)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """
        Читает вакансии из JSON файла

        Returns:
            List[Dict[str, Any]]: Список вакансий в виде словарей
        """
        if not self.filename or not os.path.exists(self.filename):
            return []

        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
                # Добавляем проверку типа
                if isinstance(data, list):
                    return data
                else:
                    return []
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """
        Записывает вакансии в JSON файл

        Args:
            vacancies: Список вакансий для записи
        """
        if not self.filename:
            return

        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(vacancies, file, ensure_ascii=False, indent=2)

    def _is_duplicate(self, vacancy: Vacancy, vacancies_data: List[Dict[str, Any]]) -> bool:
        """
        Проверяет, есть ли дубликат вакансии

        Args:
            vacancy: Вакансия для проверки
            vacancies_data: Список существующих вакансий

        Returns:
            bool: True если дубликат найден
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
        Добавляет вакансию в JSON файл

        Args:
            vacancy: Объект вакансии для добавления
        """
        vacancies_data = self._read_vacancies()

        # Проверяем на дубликаты
        if not self._is_duplicate(vacancy, vacancies_data):
            vacancies_data.append(vacancy.to_dict())
            self._write_vacancies(vacancies_data)
            print(f"Вакансия '{vacancy.title}' добавлена в хранилище")
        else:
            print(f"Вакансия '{vacancy.title}' уже существует в хранилище")

    def get_vacancies(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """
        Возвращает вакансии по критериям

        Args:
            criteria: Словарь с критериями фильтрации

        Returns:
            List[Vacancy]: Список отфильтрованных вакансий
        """
        vacancies_data = self._read_vacancies()
        vacancies = [Vacancy(**data) for data in vacancies_data]

        if not criteria:
            return vacancies

        # Простая фильтрация по ключевым словам в описании
        filtered_vacancies = []
        for vacancy in vacancies:
            matches = True
            for key, value in criteria.items():
                if key == "keyword" and value:
                    search_text = (
                        f"{vacancy.title} {vacancy.description} {vacancy.requirements}".lower()
                    )
                    if value.lower() not in search_text:
                        matches = False
                        break
                elif key == "min_salary" and value:
                    if vacancy.salary_from < value:
                        matches = False
                        break

            if matches:
                filtered_vacancies.append(vacancy)

        return filtered_vacancies

    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """
        Удаляет вакансию из JSON файла

        Args:
            vacancy: Объект вакансии для удаления
        """
        vacancies_data = self._read_vacancies()

        # Ищем вакансию для удаления по URL и названию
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
        """Очищает JSON файл"""
        if self.filename and os.path.exists(self.filename):
            os.remove(self.filename)
            print("Хранилище очищено")
        else:
            print("Хранилище уже пустое")
