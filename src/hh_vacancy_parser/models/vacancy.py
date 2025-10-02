"""
Модуль для работы с вакансиями
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class Vacancy:
    """Класс для работы с вакансиями"""

    __slots__ = (
        "title",
        "url",
        "salary_from",
        "salary_to",
        "currency",
        "description",
        "requirements",
    )

    def __init__(
        self,
        title: str,
        url: str,
        salary_from: Optional[int] = None,
        salary_to: Optional[int] = None,
        currency: Optional[str] = None,
        description: str = "",
        requirements: str = "",
    ):
        """
        Инициализация вакансии

        Args:
            title: Название вакансии
            url: Ссылка на вакансию
            salary_from: Нижняя граница зарплаты
            salary_to: Верхняя граница зарплаты
            currency: Валюта зарплаты
            description: Описание вакансии
            requirements: Требования
        """
        self.title = self._validate_title(title)
        self.url = self._validate_url(url)
        self.salary_from = salary_from or 0
        self.salary_to = salary_to or 0
        self.currency = currency or "Не указана"
        self.description = description
        self.requirements = requirements

    def _validate_title(self, title: str) -> str:
        """Валидация названия вакансии"""
        if not title or not isinstance(title, str):
            return "Название не указано"
        return title.strip()

    def _validate_url(self, url: str) -> str:
        """Валидация URL вакансии"""
        if not url or not isinstance(url, str):
            return "URL не указан"
        return url.strip()

    @property
    def salary_info(self) -> str:
        """Возвращает информацию о зарплате в читаемом формате"""
        if self.salary_from and self.salary_to:
            return f"{self.salary_from} - {self.salary_to} {self.currency}"
        elif self.salary_from:
            return f"от {self.salary_from} {self.currency}"
        elif self.salary_to:
            return f"до {self.salary_to} {self.currency}"
        else:
            return "Зарплата не указана"

    @classmethod
    def cast_to_object_list(cls, vacancies_data: List[Dict[str, Any]]) -> List[Vacancy]:
        """
        Преобразует список словарей из API в список объектов Vacancy

        Args:
            vacancies_data: Список вакансий из API HH

        Returns:
            List[Vacancy]: Список объектов Vacancy
        """
        vacancies = []
        for data in vacancies_data:
            # Парсим зарплату
            salary_data = data.get("salary")
            salary_from = salary_data.get("from") if salary_data else None
            salary_to = salary_data.get("to") if salary_data else None
            currency = salary_data.get("currency") if salary_data else None

            # Парсим описание и требования
            snippet = data.get("snippet", {})
            description = snippet.get("responsibility", "")
            requirements = snippet.get("requirement", "")

            vacancy = cls(
                title=data.get("name", ""),
                url=data.get("alternate_url", ""),
                salary_from=salary_from,
                salary_to=salary_to,
                currency=currency,
                description=description,
                requirements=requirements,
            )
            vacancies.append(vacancy)

        return vacancies

    # Методы сравнения по зарплате
    def __lt__(self, other: Vacancy) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary_from < other.salary_from

    def __le__(self, other: Vacancy) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary_from <= other.salary_from

    def __gt__(self, other: Vacancy) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary_from > other.salary_from

    def __ge__(self, other: Vacancy) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary_from >= other.salary_from

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return (
            self.title == other.title
            and self.url == other.url
            and self.salary_from == other.salary_from
        )

    def __str__(self) -> str:
        return f"{self.title}: {self.salary_info}"

    def __repr__(self) -> str:
        return f"Vacancy('{self.title}', '{self.url}', {self.salary_from}, {self.salary_to})"

    def to_dict(self) -> Dict[str, Any]:
        """Преобразует вакансию в словарь для сохранения"""
        return {
            "title": self.title,
            "url": self.url,
            "salary_from": self.salary_from,
            "salary_to": self.salary_to,
            "currency": self.currency,
            "description": self.description,
            "requirements": self.requirements,
        }
