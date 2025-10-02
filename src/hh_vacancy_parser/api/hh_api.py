"""
Класс для работы с API HeadHunter
"""

import json
from typing import Any, Dict, List, Optional

import requests

from .parser import Parser


class HH(Parser):
    """Класс для работы с API HeadHunter"""

    def __init__(self, file_worker: Any = None) -> None:
        """
        Инициализация парсера HH

        Args:
            file_worker: Объект для работы с файлами (опционально)
        """
        self.url = "https://api.hh.ru/vacancies"
        self.headers = {"User-Agent": "HH-User-Agent"}
        self.params: Dict[str, Any] = {
            "text": "",
            "page": 0,
            "per_page": 100,
            "area": 113,  # Россия
            "only_with_salary": False,
        }
        super().__init__(file_worker)

    def _connect(self, url: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Приватный метод для подключения к API HH

        Args:
            url: URL для запроса
            params: Параметры запроса

        Returns:
            Optional[Dict[str, Any]]: Ответ API или None при ошибке
        """
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data: Dict[str, Any] = response.json()  # ← ЯВНАЯ АННОТАЦИЯ ТИПА
            return data
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при подключении к API HH: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Ошибка декодирования JSON: {e}")
            return None

    def load_vacancies(self, keyword: str) -> None:
        """
        Загружает вакансии с HH.ru по ключевому слову

        Args:
            keyword: Ключевое слово для поиска вакансий
        """
        self.params["text"] = keyword
        self.params["page"] = 0
        self.vacancies = []

        print(f"Поиск вакансий по запросу: '{keyword}'")

        while self.params.get("page", 0) < 20:  # Ограничиваем 20 страницами
            data = self._connect(self.url, self.params)
            if not data:
                break

            page_vacancies = data.get("items", [])
            self.vacancies.extend(page_vacancies)

            # Логируем прогресс
            print(f"Загружено страница {self.params['page'] + 1}: {len(page_vacancies)} вакансий")

            # Проверяем, есть ли еще страницы
            pages = data.get("pages", 1)
            if self.params["page"] >= pages - 1:
                break

            self.params["page"] += 1

        print(f"Всего загружено вакансий: {len(self.vacancies)}")

    def get_vacancies(self) -> List[Dict[str, Any]]:
        """
        Возвращает список загруженных вакансий

        Returns:
            List[Dict[str, Any]]: Список вакансий в формате словарей
        """
        return self.vacancies
