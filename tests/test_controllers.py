"""Объединённые тесты для контроллеров приложения ЛБ9."""

import unittest
from unittest.mock import MagicMock
from controllers.currencycontroller import CurrencyController
from controllers.databasecontroller import CurrencyRatesCRUD


class TestCurrencyController(unittest.TestCase):
    """Тесты для CurrencyController с использованием mock."""

    def test_list_currencies(self):
        mock_db = MagicMock()
        mock_db.read_all.return_value = [{"id": 1, "char_code": "USD", "value": 90.0}]
        controller = CurrencyController(mock_db)

        result = controller.list_currencies()
        self.assertEqual(result[0]["char_code"], "USD")
        mock_db.read_all.assert_called_once()

    def test_add_currency(self):
        mock_db = MagicMock()
        mock_db.create.return_value = 1
        controller = CurrencyController(mock_db)

        new_id = controller.add_currency(
            {"num_code": "840", "char_code": "USD", "name": "Доллар США", "value": 90.0, "nominal": 1}
        )
        self.assertEqual(new_id, 1)
        mock_db.create.assert_called_once()

    def test_update_currency(self):
        mock_db = MagicMock()
        mock_db.update_value.return_value = 1
        controller = CurrencyController(mock_db)

        affected = controller.update_currency("USD", 100.5)
        self.assertEqual(affected, 1)
        mock_db.update_value.assert_called_once_with("USD", 100.5)

    def test_delete_currency(self):
        mock_db = MagicMock()
        mock_db.delete_by_id.return_value = 1
        controller = CurrencyController(mock_db)

        affected = controller.delete_currency(5)
        self.assertEqual(affected, 1)
        mock_db.delete_by_id.assert_called_once_with(5)


class TestCurrencyRatesCRUD(unittest.TestCase):
    """Интеграционные тесты для CurrencyRatesCRUD."""

    def setUp(self):
        self.db = CurrencyRatesCRUD()

    def test_seed_and_read(self):
        rows = [
            {"num_code": "840", "char_code": "USD", "name": "Доллар США", "value": 90.0, "nominal": 1},
            {"num_code": "978", "char_code": "EUR", "name": "Евро", "value": 91.0, "nominal": 1},
        ]
        self.db.seed(rows)
        data = self.db.read_all()
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["char_code"], "USD")

    def test_create_update_delete(self):
        new_id = self.db.create({"num_code": "840", "char_code": "USD", "name": "Доллар США", "value": 90.0, "nominal": 1})
        self.assertIsInstance(new_id, int)

        affected = self.db.update_value("USD", 95.5)
        self.assertEqual(affected, 1)

        rows = self.db.read_all()
        self.assertEqual(rows[0]["value"], 95.5)

        affected = self.db.delete_by_id(new_id)
        self.assertEqual(affected, 1)

        rows = self.db.read_all()
        self.assertEqual(len(rows), 0)


if __name__ == "__main__":
    unittest.main()
