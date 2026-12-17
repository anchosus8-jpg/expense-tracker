from dataclasses import dataclass

from inventory_app.errors import ProductValidationError

DEFAULT_MINIMUM_STOCK = 5


@dataclass(frozen=True, slots=True)
class Product:
    sku: str
    name: str
    quantity: int
    minimum: int = DEFAULT_MINIMUM_STOCK

    def __post_init__(self) -> None:
        if not isinstance(self.sku, str) or not self.sku.strip():
            raise ProductValidationError("Артикул не может быть пустым.")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ProductValidationError("Название не может быть пустым.")
        if not isinstance(self.quantity, int) or isinstance(self.quantity, bool):
            raise ProductValidationError("Количество должно быть целым числом.")
        if not isinstance(self.minimum, int) or isinstance(self.minimum, bool):
            raise ProductValidationError("Минимальный остаток должен быть целым числом.")
        if self.quantity < 0:
            raise ProductValidationError("Количество не может быть отрицательным.")
        if self.minimum < 0:
            raise ProductValidationError("Минимальный остаток не может быть отрицательным.")

        object.__setattr__(self, "sku", self.sku.strip())
        object.__setattr__(self, "name", self.name.strip())

    def to_record(self) -> dict[str, str | int]:
        return {
            "sku": self.sku,
            "name": self.name,
            "quantity": self.quantity,
            "minimum": self.minimum,
        }
