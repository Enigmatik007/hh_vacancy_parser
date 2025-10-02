"""
Парсер вакансий с HH.ru
"""

from .api.hh_api import HH
from .api.parser import Parser
from .models.vacancy import Vacancy

__all__ = ["Parser", "HH", "Vacancy"]
