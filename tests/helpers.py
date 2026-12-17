from collections.abc import Sequence

from inventory_app.models import Product


class MemoryInventoryRepository:
    def __init__(self, products: Sequence[Product] = ()) -> None:
        self.products = list(products)

    def load(self) -> list[Product]:
        return self.products.copy()

    def save(self, products: Sequence[Product]) -> None:
        self.products = list(products)
