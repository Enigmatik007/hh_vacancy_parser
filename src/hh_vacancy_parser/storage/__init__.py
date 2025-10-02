"""
Модуль для работы с хранилищами данных
"""

from .abstract_storage import AbstractStorage
from .json_storage import JSONStorage

__all__ = ["AbstractStorage", "JSONStorage"]
