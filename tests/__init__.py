"""
API модуль для работы с внешними сервисами вакансий
"""

from src.hh_vacancy_parser.api.hh_api import HH
from src.hh_vacancy_parser.api.parser import Parser

__all__ = ["Parser", "HH"]
