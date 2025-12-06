"""Бизнес-логика для валют: обёртка над CurrencyRatesCRUD."""

from typing import Dict, List, Optional
from controllers.databasecontroller import CurrencyRatesCRUD


class CurrencyController:
    """
    Контроллер валют, использует CurrencyRatesCRUD для работы с БД.
    """

    def __init__(self, db: CurrencyRatesCRUD) -> None:
        self.db = db

    def list_currencies(self) -> List[Dict[str, object]]:
        """Список валют."""
        return self.db.read_all()

    def add_currency(self, data: Dict[str, object]) -> int:
        """Добавление валюты."""
        return self.db.create(data)

    def update_currency(self, char_code: str, value: float) -> int:
        """Обновление курса по символьному коду."""
        return self.db.update_value(char_code, value)

    def delete_currency(self, currency_id: int) -> int:
        """Удаление валюты по id."""
        return self.db.delete_by_id(currency_id)

    def get_currency(self, char_code: str) -> Optional[Dict[str, object]]:
        """Получить валюту по символьному коду."""
        return self.db.read_by_char_code(char_code)
