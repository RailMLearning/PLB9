Нуриахметов Раиль P3121

Цель работы

    Реализовать CRUD (Create, Read, Update, Delete) для сущностей бизнес-логики приложения.
    Освоить работу с SQLite в памяти (:memory:) через модуль sqlite3.
    Понять принципы первичных и внешних ключей и их роль в связях между таблицами.
    Выделить контроллеры для работы с БД и для рендеринга страниц в отдельные модули.
    Использовать архитектуру MVC и соблюдать разделение ответственности.
    Отображать пользователям таблицу с валютами, на которые они подписаны.
    Реализовать полноценный роутер, который обрабатывает GET-запросы и выполняет сохранение/обновление данных и рендеринг страниц.
    Научиться тестировать функционал на примере сущностей currency и user с использованием unittest.mock.



Описание моделей и связей:

Author — хранит имя и учебную группу автора.

App — хранит название приложения, версию и автора.

User — хранит идентификатор и имя пользователя.

Currency — хранит идентификаторы, коды, название, курс и номинал валюты.

UserCurrency — связь между пользователем и валютой (подписка).

Связи:
user_currency.user_id → внешний ключ на user.id.

user_currency.currency_id → внешний ключ на currency.id.

Таким образом, пользователь может быть подписан на несколько валют, а валюта может иметь несколько подписчиков.



Структура проекта:
```
LB9/
│── myapp.py              # главный файл, маршрутизация и запуск сервера
│── controllers/
│   ├── databasecontroller.py   # работа с SQLite, CRUD
│   └── currencycontroller.py   # бизнес-логика валют
│── models/
│   ├── author.py
│   ├── app.py
│   ├── user.py
│   ├── currency.py
│   └── user_currency.py
│── templates/
│   ├── index.html
│   ├── author.html
│   ├── users.html
│   ├── user.html
│   └── currencies.html
│── utils/
│   ├── currencies_api.py       # получение курсов валют из ЦБ РФ
│   └── history_api.py          # история курсов валют
│── tests/
│   ├── test_controllers.py
│   ├── test_models.py
│   ├── test_utils.py
│   ├── test_history.py
│   └── test_controller.py
```



Реализация CRUD с SQL-запросами

Create
```
INSERT INTO currency(num_code, char_code, name, value, nominal)
VALUES(:num_code, :char_code, :name, :value, :nominal);
```

Read
```
SELECT id, num_code, char_code, name, value, nominal FROM currency;
```

Update
```
UPDATE currency SET value = ? WHERE char_code = ?;
```

Delete
```
DELETE FROM currency WHERE id = ?;
```



<img width="766" height="392" alt="изображение" src="https://github.com/user-attachments/assets/37708232-a31d-4a26-8318-eaaff26a59f5" />
<img width="1115" height="1320" alt="изображение" src="https://github.com/user-attachments/assets/35f67bdd-11f7-44b4-8a34-85f594c63914" />
<img width="364" height="322" alt="изображение" src="https://github.com/user-attachments/assets/fbfda693-1ad1-4b15-9ffe-b5532eada657" />
<img width="2127" height="679" alt="изображение" src="https://github.com/user-attachments/assets/5c6be41d-e53a-40d6-85e0-e0f1e33ec11e" />
<img width="2118" height="683" alt="изображение" src="https://github.com/user-attachments/assets/bab5f9ea-ddf9-4a75-81f3-6c110cd12921" />



```
python -m unittest discover -s tests
```

Покрытие:

Модели: test_models.py

База (CRUD): test_database.py

Контроллер логики (с моками БД): test_controller_logic_mock.py

Утилиты API (с моками): test_utils_mock.py

История и кеш (с моками): test_history_mock.py

Шаблоны (мок Jinja2): test_templates_mock.py

Особенности:

Для мок‑интеграционных тестов используются отдельные порты: 8091, 8092.

<img width="1306" height="356" alt="изображение" src="https://github.com/user-attachments/assets/7e900685-0813-40d0-b642-61bf72acb426" />




Выводы
В работе реализован полный цикл CRUD для сущности Currency с использованием SQLite в памяти.

Архитектура MVC позволила разделить ответственность между моделями, контроллерами и представлениями.

Использование параметризованных SQL-запросов обеспечивает безопасность от SQL-инъекций.

Реализован роутер, который обрабатывает GET-запросы и связывает бизнес-логику с HTML-шаблонами.

Пользователь может просматривать список валют, добавлять новые, обновлять курс и удалять записи.

Тестирование с unittest.mock подтвердило корректность работы контроллеров и взаимодействие с базой данных.
