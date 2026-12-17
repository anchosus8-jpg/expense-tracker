import json
from pathlib import Path
from typing import Protocol
from collections.abc import Sequence

from inventory_app.errors import InventoryStorageError, ProductValidationError
from inventory_app.models import DEFAULT_MINIMUM_STOCK, Product


class InventoryRepository(Protocol):
    def load(self) -> list[Product]: ...

    def save(self, products: Sequence[Product]) -> None: ...


class JsonInventoryRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[Product]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return []
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise InventoryStorageError(f"Не удалось прочитать файл склада: {error}") from error

        if not isinstance(data, list):
            raise InventoryStorageError("Файл склада должен содержать список товаров.")

        products: list[Product] = []
        for index, record in enumerate(data):
            if not isinstance(record, dict):
                raise InventoryStorageError(f"Запись товара #{index + 1} должна быть объектом.")

            sku = record.get("sku")
            name = record.get("name")
            quantity = record.get("quantity")
            minimum = record.get("minimum", DEFAULT_MINIMUM_STOCK)
            if (
                not isinstance(sku, str)
                or not isinstance(name, str)
                or not isinstance(quantity, int)
                or isinstance(quantity, bool)
                or not isinstance(minimum, int)
                or isinstance(minimum, bool)
            ):
                raise InventoryStorageError(f"У записи товара #{index + 1} неверные поля.")

            try:
                products.append(Product(sku, name, quantity, minimum))
            except ProductValidationError as error:
                raise InventoryStorageError(
                    f"Некорректная запись товара #{index + 1}: {error}"
                ) from error

        return products

    def save(self, products: Sequence[Product]) -> None:
        data = [product.to_record() for product in products]
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        except OSError as error:
            raise InventoryStorageError(f"Не удалось сохранить файл склада: {error}") from error
