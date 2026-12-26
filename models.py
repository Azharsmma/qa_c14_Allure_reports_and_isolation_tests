from pydantic import BaseModel


class CourierModel(BaseModel):
    """Структура курьера: только поля, которые используются в тестах."""

    id: int
    first_name: str
    phone: str
