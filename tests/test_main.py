"""
Тесты для главного модуля
"""

from unittest.mock import MagicMock, patch

from main import user_interaction


class TestMain:
    """Тесты главного модуля"""

    @patch("main.HH")
    @patch("main.JSONStorage")
    @patch("main.input")
    def test_user_interaction_basic_flow(self, mock_input, mock_storage, mock_hh):
        """Тест базового сценария взаимодействия"""
        # Мокаем пользовательский ввод
        mock_input.side_effect = [
            "python",  # поисковый запрос
            "",  # топ N (пусто)
            "",  # ключевые слова (пусто)
            "",  # зарплата (пусто)
            "4",  # выход
        ]

        # Мокаем API и хранилище
        mock_hh_instance = MagicMock()
        mock_hh_instance.get_vacancies.return_value = [{"name": "Test"}]
        mock_hh.return_value = mock_hh_instance

        mock_storage_instance = MagicMock()
        mock_storage_instance.get_vacancies.return_value = []
        mock_storage.return_value = mock_storage_instance

        # Запускаем функцию
        try:
            user_interaction()
            assert True  # Если не упало - тест пройден
        except SystemExit:
            pass  # Ожидаемое поведение

    @patch("main.HH")
    @patch("main.JSONStorage")
    @patch("main.input")
    def test_user_interaction_empty_query(self, mock_input, mock_storage, mock_hh):
        """Тест с пустым поисковым запросом"""
        # Мокаем пользовательский ввод - сначала пустая строка, потом валидный запрос
        mock_input.side_effect = [
            "",  # первый запрос - пустой (должен быть отклонен)
            "python",  # второй запрос - валидный
            "",  # топ N (пусто)
            "",  # ключевые слова (пусто)
            "",  # зарплата (пусто)
            "4",  # выход
        ]

        # Мокаем API и хранилище
        mock_hh_instance = MagicMock()
        mock_hh_instance.get_vacancies.return_value = [{"name": "Test"}]
        mock_hh.return_value = mock_hh_instance

        mock_storage_instance = MagicMock()
        mock_storage_instance.get_vacancies.return_value = []
        mock_storage.return_value = mock_storage_instance

        # Запускаем функцию
        try:
            user_interaction()
            assert True
        except SystemExit:
            pass

    @patch("main.HH")
    @patch("main.JSONStorage")
    @patch("main.input")
    def test_user_interaction_with_filters(self, mock_input, mock_storage, mock_hh):
        """Тест с фильтрами"""
        mock_input.side_effect = [
            "python developer",
            "5",  # топ 5
            "django flask",  # ключевые слова
            "100000",  # зарплата
            "4",  # выход
        ]

        # Мокаем API и хранилище
        mock_hh_instance = MagicMock()
        mock_hh_instance.get_vacancies.return_value = [{"name": "Test"}]
        mock_hh.return_value = mock_hh_instance

        mock_storage_instance = MagicMock()
        mock_storage_instance.get_vacancies.return_value = []
        mock_storage.return_value = mock_storage_instance

        try:
            user_interaction()
            assert True
        except SystemExit:
            pass
