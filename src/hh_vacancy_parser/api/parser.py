"""
Абстрактный класс для работы с API вакансий
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class Parser(ABC):
    """Абстрактный класс для работы с API сервисов с вакансиями"""

    @abstractmethod
    def __init__(self, file_worker: Any = None) -> None:
        """
        Инициализация парсера

        Args:
            file_worker: Объект для работы с файлами (опционально)
        """
        self.file_worker = file_worker
        self.vacancies: List[Dict[str, Any]] = []

    @abstractmethod
    def load_vacancies(self, keyword: str) -> None:
        """
        Загружает вакансии по ключевому слову

        Args:
            keyword: Ключевое слово для поиска вакансий
        """
        pass

    @abstractmethod
    def get_vacancies(self) -> List[Dict[str, Any]]:
        """
        Возвращает список вакансий

        Returns:
            List[Dict[str, Any]]: Список вакансий в формате словарей
        """
        pass

    @abstractmethod
    def _connect(self, url: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Приватный метод для подключения к API

        Args:
            url: URL для запроса
            params: Параметры запроса

        Returns:
            Optional[Dict[str, Any]]: Ответ API или None при ошибке
        """
        pass
