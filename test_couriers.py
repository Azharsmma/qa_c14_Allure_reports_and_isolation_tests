import allure
import pytest
import requests

from models import CourierModel


@allure.feature("Курьеры")
class TestCourierClient:
    """Позитивные и негативные сценарии API курьеров."""

    # --- Позитивные тесты ---

    @allure.story("Создание курьера")
    @allure.title("Создание курьера с уникальными данными")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_courier(self, client, unique_courier_data, couriers_to_delete):
        with allure.step("Создать курьера через API"):
            response = client.create_courier(unique_courier_data)
            couriers_to_delete.append(response["id"])

        with allure.step("Проверить структуру ответа через Pydantic"):
            courier = CourierModel.model_validate(response)

        with allure.step("Проверить данные созданного курьера"):
            assert courier.first_name == unique_courier_data["first_name"]
            assert courier.phone == unique_courier_data["phone"]

    @allure.story("Получение курьера")
    @allure.title("Получение курьера по id")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_courier_by_id(self, client, created_courier):
        courier_id, courier_data = created_courier

        with allure.step(f"Получить курьера с id={courier_id}"):
            response = client.get_courier_by_id(courier_id)

        with allure.step("Проверить структуру ответа через Pydantic"):
            courier = CourierModel.model_validate(response)

        with allure.step("Проверить, что получен нужный курьер"):
            assert courier.id == courier_id
            assert courier.first_name == courier_data["first_name"]

    @allure.story("Обновление курьера")
    @allure.title("Обновление имени курьера")
    @allure.severity(allure.severity_level.NORMAL)
    def test_update_courier(self, client, created_courier):
        courier_id, _ = created_courier
        new_name = "Пётр"

        with allure.step(f"Изменить имя курьера на «{new_name}»"):
            response = client.update_courier(courier_id, {"first_name": new_name})

        with allure.step("Проверить структуру ответа через Pydantic"):
            courier = CourierModel.model_validate(response)

        with allure.step("Проверить, что имя изменилось"):
            assert courier.id == courier_id
            assert courier.first_name == new_name

    @allure.story("Удаление курьера")
    @allure.title("Удалённый курьер недоступен: GET возвращает 404")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_courier(self, client, created_courier):
        courier_id, _ = created_courier

        with allure.step(f"Удалить курьера с id={courier_id}"):
            client.delete_courier(courier_id)

        with allure.step("Проверить, что GET удалённого курьера возвращает 404"):
            with pytest.raises(requests.exceptions.HTTPError, match="404"):
                client.get_courier_by_id(courier_id)

    # --- Негативные тесты: ответы сервера ---

    @allure.story("Создание курьера")
    @allure.title("Создание курьера без first_name возвращает 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_courier_without_required_field(self, client):
        with allure.step("Создать курьера без обязательного поля first_name"):
            with pytest.raises(requests.exceptions.HTTPError, match="400"):
                client.create_courier({"last_name": "Безымянный"})

    @allure.story("Обновление курьера")
    @allure.title("Обновление несуществующего курьера возвращает 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_update_nonexistent_courier(self, client):
        with allure.step("Обновить курьера с несуществующим id"):
            with pytest.raises(requests.exceptions.HTTPError, match="404"):
                client.update_courier(99999, {"first_name": "Призрак"})


@allure.feature("Обработка исключений клиентом")
class TestClientExceptions:
    """Как CourierAPIClient ведёт себя при ошибках во время запроса."""

    @allure.story("Ошибка подключения")
    @allure.title("Недоступный сервер: клиент выбрасывает ConnectionError")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_connection_error(self, client, monkeypatch):
        def raise_connection_error(*args, **kwargs):
            raise requests.exceptions.ConnectionError("Сервер курьеров недоступен")

        with allure.step("Сымитировать недоступность сервера"):
            monkeypatch.setattr(requests, "get", raise_connection_error)

        with allure.step("Запросить курьера и проверить ConnectionError"):
            with pytest.raises(requests.exceptions.ConnectionError, match="недоступен"):
                client.get_courier_by_id(1)

    @allure.story("Ошибка HTTP")
    @allure.title("Несуществующий курьер: raise_for_status() в клиенте выбрасывает HTTPError")
    @allure.severity(allure.severity_level.NORMAL)
    def test_http_error(self, client):
        with allure.step("Запросить несуществующего курьера и проверить HTTPError 404"):
            with pytest.raises(requests.exceptions.HTTPError, match="404"):
                client.get_courier_by_id(99999)
