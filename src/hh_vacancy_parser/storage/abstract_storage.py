"""
Абстрактный класс для работы с хранилищами данных
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.hh_vacancy_parser.models.vacancy import Vacancy


class AbstractStorage(ABC):
    """Абстрактный класс для работы с хранилищами данных"""

    @abstractmethod
    def __init__(self, filename: Optional[str] = None) -> None:
        """
        Инициализация хранилища

        Args:
            filename: Имя файла для хранения данных
        """
        self.filename = filename

    @abstractmethod
    def add_vacancy(self, vacancy: Vacancy) -> None:
        """
        Добавляет вакансию в хранилище

        Args:
            vacancy: Объект вакансии для добавления
        """
        pass

    @abstractmethod
    def get_vacancies(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """
        Возвращает вакансии по критериям

        Args:
            criteria: Словарь с критериями фильтрации

        Returns:
            List[Vacancy]: Список отфильтрованных вакансий
        """
        pass

    @abstractmethod
    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """
        Удаляет вакансию из хранилища

        Args:
            vacancy: Объект вакансии для удаления
        """
        pass

    @abstractmethod
    def clear(self) -> None:
        """Очищает хранилище"""
        pass
