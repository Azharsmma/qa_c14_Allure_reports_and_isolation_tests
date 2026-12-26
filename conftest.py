import json
import os
import threading
import time
import uuid

import allure
import pytest
import requests
from dotenv import load_dotenv

from api_client import CourierAPIClient
from fake_api import app

load_dotenv()


# --- Существующая фикстура (НЕ МЕНЯЕТСЯ) ---
@pytest.fixture(scope="session")
def fake_server():
    """Запускает fake_api на порту 5001."""
    server_thread = threading.Thread(
        target=app.run,
        kwargs={"port": 5001, "debug": False, "use_reloader": False},
        daemon=True,
    )
    server_thread.start()
    time.sleep(0.5)
    yield


# --- Фикстуры для изоляции тестов ---

@pytest.fixture(scope="session")
def client(fake_server):
    """Создаёт клиент API один раз на всю тестовую сессию."""
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def unique_courier_data():
    """Уникальные данные курьера для каждого теста."""
    suffix = uuid.uuid4().hex[:8]
    phone = "+79" + str(uuid.uuid4().int)[:9]
    return {
        "first_name": f"Иван_{suffix}",
        "last_name": f"Петров_{suffix}",
        "phone": phone,
    }


@pytest.fixture
def created_courier(client, unique_courier_data):
    """Создаёт курьера через API перед тестом и удаляет его после теста."""
    with allure.step("Подготовка: создать курьера через API"):
        response = client.create_courier(unique_courier_data)
        courier_id = response["id"]

    yield courier_id, unique_courier_data

    with allure.step("Очистка: удалить курьера через API"):
        try:
            client.delete_courier(courier_id)
        except requests.exceptions.HTTPError:
            # Курьер уже удалён самим тестом (например, в тесте удаления)
            pass
        finally:
            pass


@pytest.fixture
def couriers_to_delete(client):
    """Список id курьеров, созданных прямо в тесте; удаляются после теста."""
    ids = []
    yield ids
    for courier_id in ids:
        try:
            client.delete_courier(courier_id)
        except requests.exceptions.HTTPError:
            pass
        finally:
            pass


# --- Allure-хук: диагностика при падении теста ---

@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    allure.attach(
        str(report.longrepr),
        name="Причина падения",
        attachment_type=allure.attachment_type.TEXT,
    )

    api_client = item.funcargs.get("client")
    if api_client is None:
        return

    if api_client.last_request is not None:
        allure.attach(
            json.dumps(api_client.last_request, ensure_ascii=False, indent=2),
            name="Последний запрос",
            attachment_type=allure.attachment_type.JSON,
        )
    if api_client.last_response is not None:
        allure.attach(
            json.dumps(api_client.last_response, ensure_ascii=False, indent=2),
            name="Последний ответ",
            attachment_type=allure.attachment_type.JSON,
        )
