# API-тестирование сервиса курьеров

Автотесты API сервиса курьеров: **Pytest**, **Requests**, **Pydantic**, **Allure Report**.
Тесты работают с локальным fake-сервером на Flask (`fake_api.py`), он поднимается автоматически.

## Структура проекта

```
.
├── api_client.py      # API-клиент: запросы, вложения в Allure, raise_for_status()
├── fake_api.py        # тестовый REST API на Flask
├── models.py          # Pydantic-модель курьера
├── conftest.py        # фикстуры (сервер, клиент, создание/удаление курьера) и Allure-хук
├── test_couriers.py   # тесты
├── pytest.ini
├── requirements.txt
├── .env / .env.example
└── README.md
```

## Установка

```
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # Linux / macOS
pip install -r requirements.txt
```

Создайте `.env` на основе `.env.example` (Windows: `copy .env.example .env`).

## Запуск тестов

```
pytest
```

Результаты для Allure сохраняются в папку `allure-results` (настроено в `pytest.ini`).

## Allure-отчёт

Нужен Allure Commandline (и Java):

```
allure serve allure-results
```

или

```
allure generate allure-results --clean -o allure-report
allure open allure-report
```

### Пример отчёта

![Allure-отчёт](docs/allure_report.png)

## Что проверяется

**Позитивные сценарии:** создание, получение, обновление и удаление курьера
(после удаления GET возвращает 404).

**Негативные сценарии:** создание без `first_name` (400), обновление несуществующего курьера (404).

**Обработка исключений клиентом:** `ConnectionError` при недоступном сервере,
`HTTPError` из `raise_for_status()` при ответе 404.

## Особенности

- Изоляция: каждый тест сам создаёт курьера с уникальными данными (фикстура `created_courier`)
  и удаляет его после завершения, тесты не зависят от порядка запуска.
- Allure: каждый тест разбит на шаги, к шагам приложены запросы и ответы API,
  есть метки Feature / Story / Severity.
- При падении теста хук `pytest_runtest_makereport` прикладывает причину ошибки,
  последний запрос и последний ответ.
- Pydantic: структура ответа проверяется через `CourierModel.model_validate()`,
  значения — через `assert`.
