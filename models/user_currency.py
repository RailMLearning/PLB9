"""Модель подписки пользователя на валюту."""

class UserCurrency:
    """
    Связь пользователь—валюта.

    Атрибуты:
        id: уникальный идентификатор связи.
        user_id: идентификатор пользователя.
        currency_id: идентификатор валюты (например, R01235 для USD).
    """

    def __init__(self, id: str, user_id: str, currency_id: str) -> None:
        self.id = id
        self.user_id = user_id
        self.currency_id = currency_id

    @property
    def id(self) -> str:
        """ID связи."""
        return self.__id

    @id.setter
    def id(self, val: str) -> None:
        if isinstance(val, str) and val.strip():
            self.__id = val.strip()
        else:
            raise ValueError("Ошибка при задании ID связи")

    @property
    def user_id(self) -> str:
        """ID пользователя."""
        return self.__user_id

    @user_id.setter
    def user_id(self, val: str) -> None:
        if isinstance(val, str) and val.strip():
            self.__user_id = val.strip()
        else:
            raise ValueError("Ошибка при задании user_id")

    @property
    def currency_id(self) -> str:
        """ID валюты (VAL_NM_RQ из ЦБ)."""
        return self.__currency_id

    @currency_id.setter
    def currency_id(self, val: str) -> None:
        if isinstance(val, str) and val.strip():
            self.__currency_id = val.strip()
        else:
            raise ValueError("Ошибка при задании currency_id")
