"""
API модуль для работы с внешними сервисами вакансий
"""

from .hh_api import HH
from .parser import Parser

__all__ = ["Parser", "HH"]
