from dataclasses import replace

from inventory_app.errors import (
    DuplicateProductError,
    InsufficientStockError,
    ProductNotFoundError,
    ProductValidationError,
)
from inventory_app.models import DEFAULT_MINIMUM_STOCK, Product
from inventory_app.repository import InventoryRepository


class InventoryService:
    def __init__(self, repository: InventoryRepository) -> None:
        self._repository = repository
        self._products = repository.load()

    def list_products(self) -> tuple[Product, ...]:
        return tuple(self._products)

    def add_product(
        self,
        sku: str,
        name: str,
        quantity: int,
        minimum: int = DEFAULT_MINIMUM_STOCK,
    ) -> Product:
        product = Product(sku, name, quantity, minimum)
        if any(existing.sku == product.sku for existing in self._products):
            raise DuplicateProductError(f"Артикул {product.sku} уже существует.")

        updated_products = [*self._products, product]
        self._repository.save(updated_products)
        self._products = updated_products
        return product

    def get_product(self, sku: str) -> Product:
        index = self._find_product_index(sku)
        return self._products[index]

    def receive_stock(self, sku: str, amount: int) -> Product:
        self._validate_amount(amount)
        index = self._find_product_index(sku)
        product = self._products[index]
        updated = replace(product, quantity=product.quantity + amount)
        return self._save_replacement(index, updated)

    def issue_stock(self, sku: str, amount: int) -> Product:
        self._validate_amount(amount)
        index = self._find_product_index(sku)
        product = self._products[index]
        if amount > product.quantity:
            raise InsufficientStockError(
                f"Недостаточно товара {product.sku}: доступно {product.quantity}."
            )

        updated = replace(product, quantity=product.quantity - amount)
        return self._save_replacement(index, updated)

    def low_stock_products(self) -> tuple[Product, ...]:
        return tuple(product for product in self._products if product.quantity <= product.minimum)

    def _find_product_index(self, sku: str) -> int:
        normalized_sku = sku.strip()
        for index, product in enumerate(self._products):
            if product.sku == normalized_sku:
                return index
        raise ProductNotFoundError(f"Товар с артикулом {normalized_sku!r} не найден.")

    @staticmethod
    def _validate_amount(amount: int) -> None:
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ProductValidationError(
                "Количество операции должно быть целым числом больше нуля."
            )

    def _save_replacement(self, index: int, product: Product) -> Product:
        updated_products = self._products.copy()
        updated_products[index] = product
        self._repository.save(updated_products)
        self._products = updated_products
        return product
