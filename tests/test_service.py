import pytest

from inventory_app.errors import (
    DuplicateProductError,
    InsufficientStockError,
    ProductNotFoundError,
    ProductValidationError,
)
from inventory_app.models import Product
from inventory_app.service import InventoryService
from tests.helpers import MemoryInventoryRepository


def test_add_product_persists_new_product(
    service: InventoryService,
    repository: MemoryInventoryRepository,
) -> None:
    product = service.add_product(" A-1 ", " Box ", 8, 2)

    assert product == Product("A-1", "Box", 8, 2)
    assert repository.products == [product]


def test_add_product_rejects_duplicate_sku(service: InventoryService) -> None:
    service.add_product("A-1", "Box", 8)

    with pytest.raises(DuplicateProductError):
        service.add_product("A-1", "Another box", 2)


def test_add_product_rejects_negative_initial_quantity(service: InventoryService) -> None:
    with pytest.raises(ProductValidationError):
        service.add_product("A-1", "Box", -1)


def test_receive_stock_updates_quantity(service: InventoryService) -> None:
    service.add_product("A-1", "Box", 8)

    result = service.receive_stock("A-1", 4)

    assert result.quantity == 12


@pytest.mark.parametrize("amount", [0, -3])
def test_receive_stock_rejects_non_positive_amount(
    service: InventoryService,
    amount: int,
) -> None:
    service.add_product("A-1", "Box", 8)

    with pytest.raises(ProductValidationError):
        service.receive_stock("A-1", amount)


def test_issue_stock_updates_quantity(service: InventoryService) -> None:
    service.add_product("A-1", "Box", 8)

    result = service.issue_stock("A-1", 3)

    assert result.quantity == 5


def test_issue_stock_rejects_amount_above_available_quantity(
    service: InventoryService,
) -> None:
    service.add_product("A-1", "Box", 2)

    with pytest.raises(InsufficientStockError):
        service.issue_stock("A-1", 3)


def test_stock_operations_reject_unknown_sku(service: InventoryService) -> None:
    with pytest.raises(ProductNotFoundError):
        service.receive_stock("unknown", 1)


def test_low_stock_includes_products_at_minimum_boundary(service: InventoryService) -> None:
    service.add_product("A-1", "Box", 5, 5)
    service.add_product("A-2", "Tape", 6, 5)

    assert [product.sku for product in service.low_stock_products()] == ["A-1"]


def test_product_rejects_empty_name() -> None:
    with pytest.raises(ProductValidationError):
        Product("A-1", "  ", 1)
