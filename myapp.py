"""Веб-приложение для отслеживания курсов валют с CRUD на SQLite и рендерингом через Jinja2.

Запускает HTTP-сервер, обрабатывает GET-маршруты, рендерит HTML-страницы и
выполняет операции Create/Read/Update/Delete по сущности currency в базе SQLite (:memory:).
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from typing import Dict, List
import json

from jinja2 import Environment, PackageLoader, select_autoescape

from models import Author, User, Currency, UserCurrency, App
from utils.currencies_api import get_currencies
from utils.history_api import get_currency_history, history_cache_get

from controllers.databasecontroller import CurrencyRatesCRUD
from controllers.currencycontroller import CurrencyController


# Jinja2 окружение и шаблоны
env = Environment(loader=PackageLoader("myapp"), autoescape=select_autoescape())
template_index = env.get_template("index.html")
template_users = env.get_template("users.html")
template_user = env.get_template("user.html")
template_currencies = env.get_template("currencies.html")
template_author = env.get_template("author.html")

# Статические данные приложения
main_author = Author("Nuriakhmetov Rail", "P3121")
app = App("CurrenciesListApp", "1.0", main_author)

users: List[User] = [User("Jane Doe", "1"), User("John Doe", "2")]

# Карта известных валют (для инициализации)
CURRENCY_META: Dict[str, Dict[str, str]] = {
    "USD": {"id": "R01235", "num_code": "840", "name": "Доллар США"},
    "EUR": {"id": "R01239", "num_code": "978", "name": "Евро"},
}

# Логические подписки пользователей (связь user -> currency_id из ЦБ)
user_currencies: List[UserCurrency] = [
    UserCurrency("1", "1", "R01235"),
    UserCurrency("2", "2", "R01239"),
    UserCurrency("3", "1", "R01239"),
]

# SQLite и контроллер валют
db = CurrencyRatesCRUD()
currency_controller = CurrencyController(db)


def seed_db_from_api() -> None:
    """Заполняет таблицу currency начальными данными из API ЦБ РФ или дефолтами.

    Если реальный API недоступен, записывает базовые значения, чтобы приложение оставалось
    работоспособным и страницы корректно рендерились.
    """
    try:
        rates = get_currencies(list(CURRENCY_META.keys()))
        rows = [
            {
                "num_code": meta["num_code"],
                "char_code": code,
                "name": meta["name"],
                "value": float(rates.get(code, 0.0)),
                "nominal": 1,
            }
            for code, meta in CURRENCY_META.items()
        ]
        db.seed(rows)
    except Exception:
        rows = [
            {"num_code": "840", "char_code": "USD", "name": "Доллар США", "value": 90.0, "nominal": 1},
            {"num_code": "978", "char_code": "EUR", "name": "Евро", "value": 91.0, "nominal": 1},
        ]
        db.seed(rows)


# Инициализация данных при старте
seed_db_from_api()


class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    """Обработчик HTTP-запросов с маршрутами для страниц и CRUD-операций.

    Реализует:
    - Главную страницу, автора, список пользователей и карточку пользователя.
    - Read/List валют из SQLite.
    - Create новой валюты (через GET-форму).
    - Update курса валюты (через GET-форму).
    - Delete валюты по идентификатору.
    - JSON-эндпоинт истории курса валюты.
    """

    def do_GET(self) -> None:
        """Обрабатывает GET-запрос и делегирует в соответствующий маршрут.

        Параметры запроса парсятся через urllib.parse.parse_qs.
        В случае ошибки маршрута или обработки возвращает соответствующий HTTP-статус.
        """
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        try:
            if path == "/":
                html = template_index.render(
                    myapp=app.name,
                    author_name=app.author.name,
                    group=app.author.group,
                    navigation=[
                        {"caption": "Пользователи", "href": "/users"},
                        {"caption": "Валюты", "href": "/currencies"},
                        {"caption": "Автор", "href": "/author"},
                    ],
                )
                self._send_html(html)
                return

            if path == "/author":
                html = template_author.render(author=main_author)
                self._send_html(html)
                return

            if path == "/users":
                html = template_users.render(users=users)
                self._send_html(html)
                return

            if path == "/user":
                uid = query.get("id", [""])[0]
                user = next((u for u in users if u.id == uid), None)
                if not user:
                    self.send_error(404, "User not found")
                    return

                # Резолвим подписки пользователя к валютам (в БД они лежат по char_code)
                subs: List[Dict[str, object]] = []
                for uc in user_currencies:
                    if uc.user_id != uid:
                        continue
                    if uc.currency_id == "R01235":
                        found = currency_controller.get_currency("USD")
                    elif uc.currency_id == "R01239":
                        found = currency_controller.get_currency("EUR")
                    else:
                        found = None
                    if found:
                        subs.append(found)

                html = template_user.render(user=user, currencies=subs)
                self._send_html(html)
                return

            if path == "/currencies":
                html = template_currencies.render(currencies=currency_controller.list_currencies())
                self._send_html(html)
                return

            if path == "/currency/add":
                try:
                    data = {
                        "num_code": query.get("num_code", [""])[0],
                        "char_code": query.get("char_code", [""])[0].upper(),
                        "name": query.get("name", [""])[0],
                        "value": float(query.get("value", ["0"])[0]),
                        "nominal": int(query.get("nominal", ["1"])[0]),
                    }
                    if not data["num_code"] or not data["char_code"] or not data["name"]:
                        raise ValueError("Пустые поля недопустимы")
                    if len(data["char_code"]) != 3:
                        raise ValueError("CharCode должен состоять из 3 символов")

                    currency_controller.add_currency(data)
                except Exception:
                    # Игнорируем ошибки формы и перерисовываем таблицу
                    pass

                html = template_currencies.render(currencies=currency_controller.list_currencies())
                self._send_html(html)
                return

            if path == "/currency/update":
                if not query:
                    self.send_error(400, "Отсутствуют параметры для обновления")
                    return

                char_code, value_list = next(iter(query.items()))
                try:
                    value = float(value_list[0])
                except (ValueError, TypeError):
                    self.send_error(400, "Некорректное значение курса")
                    return

                currency_controller.update_currency(char_code.upper(), value)
                html = template_currencies.render(currencies=currency_controller.list_currencies())
                self._send_html(html)
                return

            if path == "/currency/delete":
                try:
                    currency_id = int(query.get("id", ["0"])[0])
                    currency_controller.delete_currency(currency_id)
                except Exception:
                    # Тихо игнорируем ошибку удаления и обновляем список
                    pass

                html = template_currencies.render(currencies=currency_controller.list_currencies())
                self._send_html(html)
                return

            if path == "/history":
                code = query.get("code", [""])[0]
                if not code:
                    self.send_error(400, "Missing code")
                    return

                cached = history_cache_get(code)
                if cached is not None:
                    self._send_json(cached)
                    return

                points = get_currency_history(code)
                self._send_json(points)
                return

            self.send_error(404, "Not Found")

        except Exception as exc:
            self.send_error(500, f"Internal Server Error: {exc}")

    def _send_html(self, html: str) -> None:
        """Отправляет HTML-ответ со статусом 200 OK.

        Параметры:
            html: Готовая HTML-строка для отправки клиенту.
        """
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def _send_json(self, obj) -> None:
        """Отправляет JSON-ответ со статусом 200 OK.

        Параметры:
            obj: Любой сериализуемый в JSON объект (список, словарь и т.д.).
        """
        payload = json.dumps(obj, ensure_ascii=False)
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(payload.encode("utf-8"))


def run() -> None:
    """Запускает HTTP-сервер на localhost:8080.

    Функция блокирует поток, пока сервер работает. Для интеграционных тестов
    сервер можно запускать в отдельном потоке.
    """
    httpd = HTTPServer(("localhost", 8080), SimpleHTTPRequestHandler)
    print("server is running on http://localhost:8080")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
