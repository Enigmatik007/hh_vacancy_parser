"""
Тесты для API классов
"""

from unittest.mock import Mock, patch

import pytest
import requests

from src.hh_vacancy_parser.api.hh_api import HH
from src.hh_vacancy_parser.api.parser import Parser


class TestParser:
    """Тесты абстрактного класса Parser"""

    def test_parser_is_abstract(self):
        """Тест, что Parser является абстрактным классом"""
        with pytest.raises(TypeError):
            Parser()  # Нельзя создать экземпляр абстрактного класса

    def test_parser_abstract_methods(self):
        """Тест наличия абстрактных методов"""
        assert hasattr(Parser, "load_vacancies")
        assert hasattr(Parser, "get_vacancies")
        assert hasattr(Parser, "_connect")


class TestHH:
    """Тесты класса HH"""

    def test_hh_inheritance(self):
        """Тест, что HH наследуется от Parser"""
        assert issubclass(HH, Parser)

    def test_hh_initialization(self):
        """Тест инициализации HH"""
        hh = HH()
        assert hh.url == "https://api.hh.ru/vacancies"
        assert hh.headers["User-Agent"] == "HH-User-Agent"
        assert hh.params["per_page"] == 100
        assert hh.params["area"] == 113

    @patch("src.hh_vacancy_parser.api.hh_api.requests.get")
    def test_connect_success(self, mock_get):
        """Тест успешного подключения к API"""
        # Мокаем ответ API
        mock_response = Mock()
        mock_response.json.return_value = {"items": [], "found": 0, "pages": 1}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        hh = HH()
        result = hh._connect("https://api.hh.ru/vacancies", {"text": "python"})

        assert result == {"items": [], "found": 0, "pages": 1}
        mock_get.assert_called_once()

    @patch("src.hh_vacancy_parser.api.hh_api.requests.get")
    def test_connect_failure(self, mock_get):
        """Тест неудачного подключения к API"""
        # Бросаем правильное исключение
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")

        hh = HH()
        result = hh._connect("https://api.hh.ru/vacancies", {"text": "python"})

        assert result is None

    @patch("src.hh_vacancy_parser.api.hh_api.HH._connect")
    def test_load_vacancies(self, mock_connect):
        """Тест загрузки вакансий"""
        # Мокаем ответ API с двумя страницами
        mock_connect.side_effect = [
            {
                "items": [{"id": "1", "name": "Python Developer"}],
                "pages": 2,
                "found": 2,
            },
            {
                "items": [{"id": "2", "name": "Python Senior"}],
                "pages": 2,
                "found": 2,
            },
        ]

        hh = HH()
        hh.load_vacancies("python")

        assert len(hh.vacancies) == 2
        assert hh.vacancies[0]["name"] == "Python Developer"
        assert hh.vacancies[1]["name"] == "Python Senior"

    def test_get_vacancies(self):
        """Тест получения вакансий"""
        hh = HH()
        hh.vacancies = [{"id": "1", "name": "Test Vacancy"}]

        result = hh.get_vacancies()
        assert result == [{"id": "1", "name": "Test Vacancy"}]
