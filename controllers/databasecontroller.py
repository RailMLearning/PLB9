"""Контроллер для работы с SQLite: CRUD по таблице currency."""

import sqlite3
from typing import Dict, List, Optional


class CurrencyRatesCRUD:
    """
    Класс для CRUD-операций по таблице currency в SQLite (:memory:).

    Таблица:
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        num_code TEXT NOT NULL,
        char_code TEXT NOT NULL,
        name TEXT NOT NULL,
        value FLOAT,
        nominal INTEGER
    """

    def __init__(self) -> None:
        # В памяти — чистая БД на время жизни процесса
        self.con = sqlite3.connect(":memory:")
        self.cursor = self.con.cursor()
        self._create_tables()

    def _create_tables(self) -> None:
        """Создаёт таблицу currency, если она отсутствует."""
        self.con.execute(
            """
            CREATE TABLE IF NOT EXISTS currency(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                num_code TEXT NOT NULL,
                char_code TEXT NOT NULL,
                name TEXT NOT NULL,
                value FLOAT,
                nominal INTEGER
            )
            """
        )
        self.con.commit()

    def seed(self, rows: List[Dict[str, object]]) -> None:
        """Заполняет таблицу начальными данными (именованные параметры)."""
        sql = (
            "INSERT INTO currency(num_code, char_code, name, value, nominal) "
            "VALUES(:num_code, :char_code, :name, :value, :nominal)"
        )
        self.cursor.executemany(sql, rows)
        self.con.commit()

    def create(self, data: Dict[str, object]) -> int:
        """Добавляет валюту, возвращает id новой записи."""
        sql = (
            "INSERT INTO currency(num_code, char_code, name, value, nominal) "
            "VALUES(:num_code, :char_code, :name, :value, :nominal)"
        )
        self.cursor.execute(sql, data)
        self.con.commit()
        return int(self.cursor.lastrowid)

    def read_all(self) -> List[Dict[str, object]]:
        """Возвращает все валюты."""
        cur = self.cursor.execute("SELECT id, num_code, char_code, name, value, nominal FROM currency")
        return [
            {
                "id": int(r[0]),
                "num_code": str(r[1]),
                "char_code": str(r[2]),
                "name": str(r[3]),
                "value": float(r[4]) if r[4] is not None else 0.0,
                "nominal": int(r[5]) if r[5] is not None else 1,
            }
            for r in cur
        ]

    def read_by_char_code(self, char_code: str) -> Optional[Dict[str, object]]:
        """Возвращает валюту по символьному коду, либо None."""
        sql = "SELECT id, num_code, char_code, name, value, nominal FROM currency WHERE char_code = ?"
        cur = self.cursor.execute(sql, (char_code,))
        row = cur.fetchone()
        if not row:
            return None
        return {
            "id": int(row[0]),
            "num_code": str(row[1]),
            "char_code": str(row[2]),
            "name": str(row[3]),
            "value": float(row[4]) if row[4] is not None else 0.0,
            "nominal": int(row[5]) if row[5] is not None else 1,
        }

    def update_value(self, char_code: str, value: float) -> int:
        """Обновляет курс валюты по её символьному коду, возвращает число изменённых строк."""
        sql = "UPDATE currency SET value = ? WHERE char_code = ?"
        self.cursor.execute(sql, (value, char_code))
        self.con.commit()
        return int(self.cursor.rowcount)

    def delete_by_id(self, currency_id: int) -> int:
        """Удаляет валюту по её id, возвращает число удалённых строк."""
        sql = "DELETE FROM currency WHERE id = ?"
        self.cursor.execute(sql, (currency_id,))
        self.con.commit()
        return int(self.cursor.rowcount)
