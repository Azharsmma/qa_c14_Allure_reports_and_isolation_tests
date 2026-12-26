import json

import allure
import requests


class CourierAPIClient:
    def __init__(self, base_url: str, auth_token: str):
        self.base_url = base_url
        self.auth_token = auth_token
        # Последний запрос и ответ — для диагностики при падении теста
        self.last_request = None
        self.last_response = None

    def _get_auth_header(self):
        if not self.auth_token:
            raise ValueError("AUTH_TOKEN не задан")
        return {"Authorization": f"Bearer {self.auth_token}"}

    @staticmethod
    def _attach_json(name, data):
        allure.attach(
            json.dumps(data, ensure_ascii=False, indent=2),
            name=name,
            attachment_type=allure.attachment_type.JSON,
        )

    def _send(self, method: str, url: str, body: dict = None):
        """Отправляет запрос, прикладывает запрос и ответ в Allure и проверяет статус."""
        headers = self._get_auth_header()
        if body is not None:
            headers["Content-Type"] = "application/json"

        self.last_request = {"method": method, "url": url, "body": body}
        self.last_response = None
        self._attach_json(f"Запрос {method} {url}", self.last_request)

        send = getattr(requests, method.lower())
        response = send(url, headers=headers, json=body)

        try:
            response_body = response.json()
        except ValueError:
            response_body = response.text
        self.last_response = {"status_code": response.status_code, "body": response_body}
        self._attach_json(f"Ответ {response.status_code}", self.last_response)

        response.raise_for_status()
        return response_body

    def get_courier_by_id(self, courier_id: int):
        return self._send("GET", f"{self.base_url}/couriers/{courier_id}")

    def create_courier(self, data: dict):
        return self._send("POST", f"{self.base_url}/couriers", data)

    def update_courier(self, courier_id: int, data: dict):
        """Обновляет данные курьера (частичное обновление)."""
        return self._send("PATCH", f"{self.base_url}/couriers/{courier_id}", data)

    def delete_courier(self, courier_id: int):
        result = self._send("DELETE", f"{self.base_url}/couriers/{courier_id}")
        return result or None
